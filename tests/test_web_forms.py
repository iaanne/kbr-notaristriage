"""Interact with the Streamlit widgets and the live Pellet reasoner."""
from pathlib import Path

import pytest

from test_pellet_runtime import AJB, WARIS, BALIK, KUASA
from test_pellet_runtime import PROTEGE

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "web/app.py"
pytestmark = pytest.mark.skipif(
    not (PROTEGE / "plugins/com.clarkparsia.protege.plugin.pellet-2.2.0.jar").exists(),
    reason="Uji form memerlukan Pellet 2.2.0",
)


def open_module(task):
    at = AppTest.from_file(str(APP), default_timeout=15).run()
    assert {b.key for b in at.button if b.key and b.key.startswith("lay_")} == {
        "lay_waris", "lay_balik_nama", "lay_ajb", "lay_kuasa",
    }
    at.button(key="lay_" + task).click().run()
    assert not at.exception
    assert at.selectbox(key=f"case_{task}").value == "Kasus baru"
    return at


def submit(at):
    next(b for b in at.button if b.label == "Jalankan penalaran").click().run()
    assert not at.exception
    return "\n".join(md.value for md in at.markdown)


@pytest.mark.parametrize(("task", "code"), [
    ("waris", "RS09"), ("balik_nama", "RB32"), ("ajb", "RJ48"), ("kuasa", "RK34"),
])
def test_blank_forms_report_unknown(task, code):
    at = open_module(task)
    result = submit(at)
    assert "Perlu verifikasi" in result
    assert code in result
    assert "Siap ditinjau profesional" not in result


def test_ajb_ready_then_blocked_after_editing_the_same_case():
    at = open_module("ajb")
    short = {"penjual_pemilik": "pemilik", "objek_cocok": "objek",
             "objek_warisan": "objek_waris", "warisan_selesai": "waris_selesai",
             "persetujuan_diperlukan": "perlu_setuju"}
    extra = {"pihak_cakap", "pembeli_layak", "harta_bersama"}
    for key, value in AJB.items():
        widget = f"fakta_ajb_baru_ajb_{key}" if key in extra else f"ajb_{short.get(key, key)}_baru_ajb"
        at.selectbox(key=widget).select(value)
    assert "RJ42" in submit(at)
    assert at.session_state["ajb_lolos"]
    assert len(at.get("download_button")) == 1
    at.selectbox(key="ajb_blokir_baru_ajb").select("Ya")
    assert "RJ47" in submit(at)
    assert not at.session_state["ajb_lolos"]
    assert not at.get("download_button")


def test_waris_runs_pellet_before_showing_fraction_calculation():
    at = open_module("waris")
    for key in ("rezim", "dokumen_lengkap", "harta_bersama_dipisah", "calon_lain"):
        at.selectbox(key=f"fakta_waris_baru_waris_{key}").select(WARIS[key])
    next(b for b in at.selectbox if b.label == "Sengketa").select("Tidak")
    next(b for b in at.selectbox if b.label == "Fakta lengkap").select("Ya")
    next(b for b in at.number_input if b.label == "Harta kotor").set_value(12000000)
    next(b for b in at.number_input if b.label == "Anak perempuan").set_value(1)
    result = submit(at)
    assert "RW01" in result and "RS24" in result and "ASAL MASALAH" in result
    next(b for b in at.selectbox if b.label == "Sengketa").select("Ya")
    result = submit(at)
    assert "RS04" in result and "ASAL MASALAH" not in result


def test_transfer_form_reports_document_for_hibah():
    at = open_module("balik_nama")
    at.selectbox(key="bn_alasan_baru_balik_nama").select("Hibah")
    result = submit(at)
    assert "RB04" in result
    assert any("akta hibah" in str(x.value).lower() for x in at.markdown)


def test_power_of_attorney_form_reports_expired_mandate():
    at = open_module("kuasa")
    at.selectbox(key="fakta_kuasa_baru_kuasa_kuasa_aktif").select("Tidak")
    result = submit(at)
    assert "RK29" in result
    assert "Rujuk profesional" in result
    assert any("pencabutan" in str(x.value) for x in at.markdown)


def test_will_financial_output_and_unknown_consent_are_ontology_driven():
    at = open_module("waris")
    for key in ("rezim", "dokumen_lengkap", "harta_bersama_dipisah", "calon_lain"):
        at.selectbox(key=f"fakta_waris_baru_waris_{key}").select(WARIS[key])
    at.selectbox(key="fakta_waris_baru_waris_wasiat_jelas").select("Ya")
    for label, value in {"Sengketa": "Tidak", "Fakta lengkap": "Ya",
                         "Semua ahli waris setuju wasiat?": "Tidak",
                         "Penerima wasiat termasuk ahli waris?": "Tidak"}.items():
        next(w for w in at.selectbox if w.label == label).select(value)
    for label, value in {"Harta kotor": 600000000, "Biaya jenazah": 5000000,
                         "Utang pewaris": 10000000, "Nilai wasiat": 300000000,
                         "Anak perempuan": 1}.items():
        next(w for w in at.number_input if w.label == label).set_value(value)
    result = submit(at)
    assert "RT03" in result and "RT02" in result
    assert any("390000000" in str(w.value) for w in at.get("json"))
    next(w for w in at.selectbox if w.label == "Semua ahli waris setuju wasiat?").select("Belum diketahui")
    result = submit(at)
    assert "RT21" in result and "ASAL MASALAH" not in result


@pytest.mark.parametrize(("task", "kind"), [
    ("waris", "Surat Keterangan Waris"),
    ("balik_nama", "Surat Permohonan Balik Nama"),
    ("kuasa", "Surat Kuasa"),
])
def test_generator_cannot_bypass_submitted_case_blockers(task, kind):
    at = open_module(task)
    # Submit the real example form with its unresolved evidence, then visit
    # the generator directly instead of using the module's gated draft button.
    cases = at.selectbox(key=f"case_{task}")
    cases.select(cases.options[1]).run()
    result = submit(at)
    assert "Siap ditinjau profesional" not in result
    at.session_state["surat_jenis"] = kind
    at.button(key="nav_surat").click().run()
    assert not at.exception
    assert not at.get("download_button")
    assert any("Draf ditahan" in str(w.value) for w in at.warning)


@pytest.mark.parametrize(('task', 'kind', 'ready', 'correction'), [
    ('balik_nama', 'Surat Permohonan Balik Nama', BALIK, {'blokir': 'Ya'}),
    ('kuasa', 'Surat Kuasa', KUASA, {'kuasa_aktif': 'Tidak'}),
])
def test_generator_rechecks_a_prepared_draft_against_latest_facts(task, kind, ready, correction):
    at = open_module(task)
    case_id = f'baru_{task}'
    at.session_state[f'hasil_{task}_{case_id}'] = ready
    at.session_state[f'draf_{task}_{case_id}'] = ready
    at.session_state['surat_jenis'] = kind
    at.session_state['surat_case'] = case_id
    at.button(key='nav_surat').click().run()
    assert not at.exception
    assert len(at.get('download_button')) == 2
    # Even a stale draft left in session state cannot bypass the current facts.
    at.session_state[f'hasil_{task}_{case_id}'] = ready | correction
    at.run()
    assert not at.exception
    assert not at.get('download_button')
    assert any('Draf ditahan' in str(w.value) for w in at.warning)


def test_radd_blocks_and_corrected_heir_reopens_draft_in_both_views():
    at = open_module("waris")
    for key in ("rezim", "dokumen_lengkap", "harta_bersama_dipisah", "calon_lain"):
        at.selectbox(key=f"fakta_waris_baru_waris_{key}").select(WARIS[key])
    next(w for w in at.selectbox if w.label == "Sengketa").select("Tidak")
    next(w for w in at.selectbox if w.label == "Fakta lengkap").select("Ya")
    for label, value in {"Harta kotor": 12_000_000, "Suami": 1, "Anak perempuan": 1}.items():
        next(w for w in at.number_input if w.label == label).set_value(value)
    blocked = submit(at)
    assert "RA05" in blocked and "ASAL MASALAH" not in blocked
    assert not any(b.label == "Buat draf surat keterangan waris" for b in at.button)
    next(w for w in at.number_input if w.label == "Anak laki-laki").set_value(1)
    corrected = submit(at)
    assert "RA03" in corrected and "ASAL MASALAH" in corrected
    next(b for b in at.button if b.label == "Buat draf surat keterangan waris").click().run()
    assert not at.exception and len(at.get("download_button")) == 2
    assert any("12.000.000" in str(md.value) for md in at.markdown)

    # Move from the corrected facts back to the radd configuration while the
    # old draft still exists. The generator must use the submitted facts.
    current = at.session_state["hasil_waris_baru_waris"]
    at.session_state["hasil_waris_baru_waris"] = current | {
        "ahli_waris": current["ahli_waris"] | {"anak_laki_laki": 0},
    }
    at.run()
    assert not at.exception and not at.get("download_button")
    assert any("Draf ditahan" in str(w.value) for w in at.warning)


def test_unsubmitted_example_never_downloads_through_generator():
    at = open_module("kuasa")
    at.button(key="nav_surat").click().run()
    assert not at.exception and not at.get("download_button")
    assert any("Jalankan penalaran" in str(w.value) for w in at.info)


def test_direct_ajb_generator_does_not_trust_stale_readiness_or_draft_data():
    at = open_module("ajb")
    at.session_state["ajb_lolos"] = True
    at.session_state["ajb_case"] = "baru_ajb"
    at.session_state["ajb_data"] = AJB
    at.session_state["surat_jenis"] = "Akta Jual Beli"
    at.session_state["surat_case"] = "baru_ajb"
    at.session_state["hasil_ajb_baru_ajb"] = AJB | {"blokir": "Ya"}
    at.button(key="nav_surat").click().run()
    assert not at.exception and not at.get("download_button")
    assert any("Draf ditahan" in str(w.value) for w in at.warning)
    at.session_state["hasil_ajb_baru_ajb"] = AJB | {"objek_warisan": "Tidak"}
    at.run()
    assert not at.exception and len(at.get("download_button")) == 2
    assert any("Objek berasal dari warisan: Tidak" in str(md.value) for md in at.markdown)


def test_corrected_demo_kuasa_draft_uses_current_limits_instead_of_example_mandate():
    at = open_module("kuasa")
    at.session_state["hasil_kuasa_perkara_kuasa_1"] = KUASA
    at.button(key="nav_surat").click().run()
    assert not at.exception and len(at.get("download_button")) == 2
    assert any("tanpa kewenangan mengalihkan hak" in str(md.value) for md in at.markdown)
    assert not any("melakukan tindakan yang diperlukan untuk pengalihan hak" in str(md.value)
                   for md in at.markdown)

"""Exercise the React API with the existing Pellet reasoner on synthetic cases."""

from pathlib import Path
import os
import shutil
import sys

import pytest

pytest.importorskip("httpx")
pytest.importorskip("fastapi")

from fastapi.testclient import TestClient

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))
from api import app
from pellet_runtime import PROTEGE as LINUX_PROTEGE


@pytest.fixture
def client():
    with TestClient(app) as browser:
        yield browser


@pytest.fixture
def live_client(client):
    if os.name == "nt":
        from windows_pellet import JARS, PLUGIN_NAME, PROTEGE

        if not ((PROTEGE / "plugins" / PLUGIN_NAME).exists() and
                (JARS / "xz-1.9.jar").exists() and (JARS / "trove4j-3.0.3.jar").exists()
                and shutil.which("javac")):
            pytest.skip("Siapkan Protégé, Pellet dan Java untuk uji penalaran Windows.")
    elif not (LINUX_PROTEGE / "plugins/com.clarkparsia.protege.plugin.pellet-2.2.0.jar").exists():
        pytest.skip("Siapkan runtime Pellet untuk uji penalaran.")
    return client


def analyze(client, task, facts):
    case = {"task": task, "case_id": "baru_" + task}
    response = client.post("/api/analyze", json=case | {"facts": facts})
    assert response.status_code == 200, response.text
    result = response.json()
    return case | {"revision": result["revision"]}, result["report"]


def test_catalog_validation_and_direct_draft_gate(client):
    services = client.get("/api/services").json()
    assert [service["id"] for service in services] == ["waris", "balik_nama", "ajb", "kuasa"]
    assert len(client.get("/api/rules").json()) == 261
    assert len(client.get("/api/knowledge").json()["questions"]) == 17
    assert client.get("/api/ontology").json()
    case = {"task": "waris", "case_id": "baru_waris"}
    assert client.post("/api/analyze", json=case | {"facts": {"harta_kotor": -1}}).status_code == 422
    assert client.post("/api/analyze", json=case | {"facts": {}}).status_code == 422
    assert client.post("/api/draft", json=case | {"revision": "none"}).status_code == 409


@pytest.mark.parametrize(("task", "code"), [("balik_nama", "RB32"), ("ajb", "RJ48"), ("kuasa", "RK34")])
def test_missing_facts_and_simulation_cannot_unlock_draft(live_client, task, code):
    key, report = analyze(live_client, task, {})
    assert code in {entry["aturan"] for entry in report["jejak"]}
    assert not report["boleh_buat_draf"]
    assert live_client.post("/api/draft", json=key).status_code == 409
    assert live_client.post("/api/simulate", json=key).status_code == 200
    assert live_client.post("/api/draft", json=key).status_code == 409


def test_radd_blocker_reassessment_and_downloads(live_client):
    services = live_client.get("/api/services").json()
    incomplete = services[0]["cases"][-1]
    assert "harta_kotor" not in incomplete["facts"]
    example = live_client.post("/api/analyze", json={
        "task": "waris", "case_id": incomplete["id"], "facts": incomplete["facts"],
    })
    assert example.status_code == 200, example.text
    assert not example.json()["report"]["boleh_buat_draf"]
    heirs = {
        field["key"]: 0 for group in services[0]["groups"]
        for field in group["fields"] if field.get("parent")
    }
    heirs.update(suami=1, anak_perempuan=1)
    waris = {"rezim": "KHI", "fakta_lengkap": "Ya", "ada_sengketa": "Tidak",
             "dokumen_lengkap": "Ya", "harta_bersama_dipisah": "Ya", "calon_lain": "Tidak",
             "harta_kotor": 12_000_000, "biaya_jenazah": 0, "hutang": 0, "wasiat": 0,
             "ahli_waris": heirs}
    key, report = analyze(live_client, "waris", waris)
    assert "RA05" in {entry["aturan"] for entry in report["jejak"]}
    assert report["simulasi_waris"] is None
    assert live_client.post("/api/draft", json=key).status_code == 409

    prev_key = key
    key, report = analyze(live_client, "waris", waris | {"ahli_waris": heirs | {"anak_laki_laki": 1}})
    codes = {entry["aturan"] for entry in report["jejak"]}
    assert "RA03" in codes and "RA05" not in codes
    assert report["simulasi_waris"]["bagian"]
    assert live_client.post("/api/draft?format=docx", json=prev_key).status_code == 409
    preview = live_client.post("/api/draft", json=key)
    assert preview.status_code == 200, preview.text
    assert preview.json()["title"] == "Draf Surat Keterangan Waris"
    docx = live_client.post("/api/draft?format=docx", json=key)
    assert docx.status_code == 200 and docx.content[:2] == b"PK"
    plain = live_client.post("/api/draft?format=txt", json=key)
    assert plain.status_code == 200 and "Surat Keterangan Waris" in plain.text
    with TestClient(app) as other_session:
        assert other_session.post("/api/draft", json=key).status_code == 409
    assert live_client.post("/api/invalidate", json=key).status_code == 204
    assert live_client.post("/api/draft?format=docx", json=key).status_code == 409


@pytest.mark.parametrize(("sibling", "label", "expected", "other"), [
    ("saudara_perempuan_kandung", "Saudara perempuan kandung", "RW32", "RW33"),
    ("saudara_laki_laki_kandung", "Saudara laki-laki kandung", "RW32", "RW33"),
    ("saudara_perempuan_seayah", "Saudara perempuan seayah", "RW33", "RW32"),
    ("saudara_laki_laki_seayah", "Saudara laki-laki seayah", "RW33", "RW32"),
])
def test_sibling_fields_reach_pellet(live_client, sibling, label, expected, other):
    waris = live_client.get("/api/services").json()[0]
    fields = {field["key"]: field["label"] for group in waris["groups"]
              for field in group["fields"] if field.get("parent") == "ahli_waris"}
    assert fields[sibling] == label
    heirs = dict.fromkeys(fields, 0) | {"anak_perempuan": 1, sibling: 1}
    facts = {"rezim": "KHI", "fakta_lengkap": "Ya", "ada_sengketa": "Tidak",
             "dokumen_lengkap": "Ya", "harta_bersama_dipisah": "Ya", "calon_lain": "Tidak",
             "harta_kotor": 12_000_000, "biaya_jenazah": 0, "hutang": 0, "wasiat": 0,
             "ahli_waris": heirs}
    if sibling.endswith("_kandung"):
        # Previously submitted clients have no separate seayah keys.
        facts["ahli_waris"] = {key: count for key, count in heirs.items()
                               if not key.endswith("_seayah")}
    key, report = analyze(live_client, "waris", facts)
    codes = {entry["aturan"] for entry in report["jejak"]}
    assert expected in codes and other not in codes
    assert report["status"] == "Perlu verifikasi"
    assert report["simulasi_waris"] is None
    assert live_client.post("/api/draft", json=key).status_code == 409


@pytest.mark.parametrize(("task", "facts", "title"), [
    ("balik_nama",
     {"alasan": "Jual beli", "identitas": "Ya", "dokumen_dasar": "Ya",
      "sertifikat": "Ya", "objek_cocok": "Ya", "pajak": "Ya", "blokir": "Tidak",
      "sengketa": "Tidak", "objek_warisan": "Tidak", "pemohon_layak": "Ya",
      "bukti_hak_cocok": "Ya", "bebas_beban": "Ya"},
     "Draf Surat Permohonan Balik Nama"),
    ("ajb", {"pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
             "objek_cocok": "Ya", "pajak": "Ya", "bphtb": "Ya", "pph": "Ya",
             "sengketa": "Tidak", "blokir": "Tidak", "objek_warisan": "Ya",
             "warisan_selesai": "Ya", "persetujuan_diperlukan": "Tidak",
             "ppat": "Ya", "hak_tanggungan": "Ya", "ppat_wilayah": "Ya",
             "ppat_benturan": "Ya", "harta_bersama": "Tidak",
             "pihak_cakap": "Ya", "pembeli_layak": "Ya"},
     "Draf Akta Jual Beli"),
    ("kuasa", {"identitas_pemberi": "Ya", "identitas_penerima": "Ya",
               "tujuan": "Dokumen", "lingkup": "Ya", "objek_jelas": "Ya",
               "masa_berlaku": "Ya", "pengalihan": "Tidak", "substitusi": "Tidak",
               "pemberi_berwenang": "Ya", "tindakan_sesuai": "Ya", "kuasa_aktif": "Ya",
               "benturan_wakil": "Tidak", "jenis_mandat": "Khusus",
               "tindakan_diminta": "Pengurusan"},
     "Draf Surat Kuasa"),
])
def test_ready_case_has_document_preview(live_client, task, facts, title):
    key, report = analyze(live_client, task, facts)
    assert report["boleh_buat_draf"], report
    response = live_client.post("/api/draft", json=key)
    assert response.status_code == 200, response.text
    assert response.json()["title"] == title

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROTEGE = next((path for path in (
    Path(r"C:\Aplikasi\Protege-5.2.0\Protege-5.2.0"),
    Path.home() / "Applications/Protege-5.2.0-linux/Protege-5.2.0",
) if path.is_dir()), Path("__missing_protege__"))
if not (PROTEGE / "plugins/com.clarkparsia.protege.plugin.pellet-2.2.0.jar").exists():
    pytest.skip("Integrasi Pellet memerlukan Protégé 5.2.0 lokal", allow_module_level=True)

sys.path.insert(0, str(ROOT / "web"))
import pellet_runtime  # noqa: E402


from ontology_model import rules

AJB = {"pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
       "objek_cocok": "Ya", "pajak": "Ya", "bphtb": "Ya", "pph": "Ya",
       "sengketa": "Tidak", "blokir": "Tidak", "objek_warisan": "Ya",
       "warisan_selesai": "Ya", "persetujuan_diperlukan": "Tidak",
       "ppat": "Ya", "hak_tanggungan": "Ya", "ppat_wilayah": "Ya",
       "ppat_benturan": "Ya", "harta_bersama": "Tidak", "pihak_cakap": "Ya", "pembeli_layak": "Ya"}
BALIK = {"alasan": "jual beli", "identitas": "Ya", "dokumen_dasar": "Ya",
         "sertifikat": "Ya", "objek_cocok": "Ya", "pajak": "Ya",
         "blokir": "Tidak", "sengketa": "Tidak", "objek_warisan": "Tidak",
         "pemohon_layak": "Ya", "bukti_hak_cocok": "Ya", "bebas_beban": "Ya"}
KUASA = {"identitas_pemberi": "Ya", "identitas_penerima": "Ya", "tujuan": "Dokumen",
         "lingkup": "Ya", "objek_jelas": "Ya", "masa_berlaku": "Ya", "pengalihan": "Tidak",
         "substitusi": "Tidak", "pemberi_berwenang": "Ya", "tindakan_sesuai": "Ya",
         "kuasa_aktif": "Ya", "benturan_wakil": "Tidak", "jenis_mandat": "Khusus", "tindakan_diminta": "Pengurusan"}
WARIS = {"rezim":"KHI","fakta_lengkap":"Ya","ada_sengketa":"Tidak","dokumen_lengkap":"Ya",
         "harta_bersama_dipisah":"Ya","calon_lain":"Tidak","ahli_waris":{"anak_perempuan":1},
         "harta_kotor":12000000,"biaya_jenazah":0,"hutang":0,"wasiat":0}

READY = "status_siapDiperiksaProfesional"
REVIEW = "status_perluVerifikasi"
REFER = "status_rujukProfesional"
MISSING = "status_dokumenBelumLengkap"

# Complete, missing, invalid, contradictory, complex, boundary, and corrected
# facts. Assertions exercise the ontology through the same adapter as the web.
CASES = [
    ("waris", WARIS, READY, "RS24"),
    ("waris", WARIS, READY, "RW01"),
    ("waris", WARIS | {"harta_bersama_dipisah": "Belum diketahui"}, REVIEW, "RS22"),
    ("waris", WARIS | {"ada_sengketa": "Ya"}, REFER, "RS04"),
    ("waris", WARIS | {"rezim": "KUHPerdata"}, REVIEW, "RO09"),
    ("waris", WARIS | {"ahli_waris": {"suami": 1, "istri": 1}}, REVIEW, "RS23"),
    ("waris", WARIS | {"ahli_waris": {"ahli_waris_pengganti": 1}}, REFER, "RS19"),
    ("waris", WARIS | {"ahli_waris": {}}, REVIEW, "RS25"),
    ("balik_nama", BALIK, READY, "RB34"),
    ("balik_nama", BALIK | {"alasan": "Belum diketahui"}, REVIEW, "RB32"),
    ("balik_nama", BALIK | {"alasan": "Waris"}, REVIEW, "RB42"),
    ("balik_nama", BALIK | {"alasan": "Waris", "objek_warisan": "Ya", "warisan_selesai": "Tidak"}, REFER, "RB30"),
    ("balik_nama", BALIK | {"alasan": "Waris", "objek_warisan": "Ya", "warisan_selesai": "Ya"}, READY, "RB35"),
    ("balik_nama", BALIK | {"alasan": "pemecahan"}, REVIEW, "RB07"),
    ("balik_nama", BALIK | {"bukti_hak_cocok": "Tidak"}, REFER, "RB38"),
    ("ajb", AJB, READY, "RJ42"),
    ("ajb", AJB | {"blokir": "Ya"}, REFER, "RJ47"),
    ("ajb", AJB | {"pihak_cakap": "Belum diketahui"}, REVIEW, "RJ44"),
    ("ajb", AJB | {"pembeli_layak": "Tidak"}, REFER, "RJ45"),
    ("ajb", AJB | {"harta_bersama": "Ya"}, REVIEW, "RJ50"),
    ("ajb", AJB | {"harta_bersama": "Ya", "persetujuan_diperlukan": "Ya",
                   "pasangan_setuju": "Tidak"}, MISSING, "RJ49"),
    ("ajb", AJB | {"harta_bersama": "Ya", "persetujuan_diperlukan": "Ya",
                   "pasangan_setuju": "Ya"}, READY, "RJ30"),
    ("kuasa", KUASA, READY, "RK24"),
    ("kuasa", KUASA | {"kuasa_aktif": "Tidak"}, REFER, "RK29"),
    ("kuasa", KUASA | {"kuasa_aktif": "Belum diketahui"}, REVIEW, "RK30"),
    ("kuasa", KUASA | {"jenis_mandat": "Umum", "pengalihan": "Ya"}, REFER, "RK31"),
    ("kuasa", KUASA | {"tindakan_diminta": "Tanda tangan AJB"}, REVIEW, "RK33"),
    ("kuasa", KUASA | {"benturan_wakil": "Ya"}, REFER, "RK35"),
]

RULES = {r["kode"]: r for r in rules()}


@pytest.mark.parametrize(("task", "data", "status", "code"), CASES, ids=[c[3] for c in CASES])
def test_pellet_conclusions_and_audit(task, data, status, code):
    inferred = pellet_runtime.infer_task(task, data)
    assert inferred["status"] == status
    assert status in inferred["status_terinferensi"]
    assert code in inferred["aturan"]
    assessment = pellet_runtime.assess_task(task, data, RULES)
    assert assessment["boleh_buat_draf"] == (status == READY)
    rule = RULES[code]
    trace = next(row for row in assessment["jejak"] if row["aturan"] == code)
    assert rule["sumber"] and rule["status"] == "draf"
    assert trace["detail"]
    if rule["tindakan"]:
        assert trace["detail"] == rule["tindakan"]


def test_transfer_basis_entails_different_documents():
    expected = {"jual beli": "dok_AJB", "hibah": "dok_aktaHibah", "lelang": "dok_risalahLelang"}
    for basis, doc in expected.items():
        result = pellet_runtime.infer_task("balik_nama", BALIK | {"alasan": basis})
        assert doc in result["dokumen"]


def test_scope_has_exactly_four_modules():
    from konten import TASKS, TASK_PROTOCOL, CQS
    expected = {"waris", "balik_nama", "ajb", "kuasa"}
    assert {item["id"] for item in TASKS} == set(TASK_PROTOCOL) == set(pellet_runtime.TASKS) == expected
    assert {cq["task"] for cq in CQS} == expected


def test_pellet_sibling_brother_asabah_and_amounts():
    case = WARIS | {"ahli_waris": {"suami": 1, "saudara_laki_laki_kandung": 1}}
    result = pellet_runtime.assess_task("waris", case, RULES)
    assert result["boleh_buat_draf"] is True
    assert "RA11" in {row["aturan"] for row in result["jejak"]}
    rows = result["simulasi_waris"]["bagian"]
    assert {row["ahli"]: (row["bagian"], row["nominal"]) for row in rows} == {
        "suami": ("1/2", "6000000"), "saudara_laki_laki_1": ("1/2", "6000000")}


def test_pellet_sibling_with_child_is_referred_for_review():
    case = WARIS | {"ahli_waris": {"anak_perempuan": 1, "saudara_laki_laki_kandung": 1}}
    result = pellet_runtime.assess_task("waris", case, RULES)
    assert result["boleh_buat_draf"] is False
    assert result["status"] == "Perlu verifikasi"
    assert "RW32" in {row["aturan"] for row in result["jejak"]}


def test_pellet_mixed_full_and_paternal_sibling_groups_are_held():
    case = WARIS | {"ahli_waris": {"saudara_laki_laki_kandung": 1,
                                     "saudara_laki_laki_seayah": 1}}
    result = pellet_runtime.assess_task("waris", case, RULES)
    assert result["boleh_buat_draf"] is False
    assert "RW27" in {row["aturan"] for row in result["jejak"]}


def test_siblings_do_not_clear_other_unverified_heirs():
    case = WARIS | {"calon_lain": "Ya",
                    "ahli_waris": {"suami": 1, "saudara_laki_laki_kandung": 1}}
    result = pellet_runtime.assess_task("waris", case, RULES)
    assert result["boleh_buat_draf"] is False
    assert result["status"] == "Rujuk profesional"

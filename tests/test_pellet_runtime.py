import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PROTEGE = Path.home() / "Applications/Protege-5.2.0-linux/Protege-5.2.0"
if not (PROTEGE / "plugins/com.clarkparsia.protege.plugin.pellet-2.2.0.jar").exists():
    pytest.skip("Integrasi Pellet memerlukan Protégé 5.2.0 lokal", allow_module_level=True)

sys.path.insert(0, str(ROOT / "web"))
import pellet_runtime  # noqa: E402


@pytest.mark.parametrize(
    ("task", "data", "expected_status", "expected_rule"),
    [
        ("ajb", {
            "pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
            "objek_cocok": "Ya", "pajak": "Ya", "bphtb": "Ya", "pph": "Ya",
            "sengketa": "Tidak", "blokir": "Tidak", "objek_warisan": "Ya",
            "warisan_selesai": "Ya", "persetujuan_diperlukan": "Tidak",
            "ppat": "Ya", "hak_tanggungan": "Ya", "ppat_wilayah": "Ya",
            "ppat_benturan": "Ya",
        }, "status_siapDiperiksaProfesional", "RJ42"),
        ("balik_nama", {
            "alasan": "jual beli", "identitas": "Ya", "dokumen_dasar": "Ya",
            "sertifikat": "Ya", "objek_cocok": "Ya", "pajak": "Ya",
            "blokir": "Tidak", "sengketa": "Tidak", "objek_warisan": "Tidak",
        }, "status_siapDiperiksaProfesional", "RB34"),
        ("kuasa", {
            "identitas_pemberi": "Ya", "identitas_penerima": "Ya", "tujuan": "Dokumen",
            "lingkup": "Ya", "objek_jelas": "Ya", "masa_berlaku": "Ya",
            "pengalihan": "Tidak", "substitusi": "Tidak",
        }, "status_siapDiperiksaProfesional", "RK24"),
        ("lintas", {
            "layanan": ["Pewarisan", "Balik Nama"], "hubungan": "waris_ke_balik_nama",
            "keluaran_sebelumnya": "Ya", "satu_perkara": "Ya",
        }, "status_perluVerifikasi", "RO26"),
    ],
)
def test_live_pellet_infers_form_facts(task, data, expected_status, expected_rule):
    result = pellet_runtime.infer_task(task, data)
    assert result["status"] == expected_status
    assert expected_rule in result["aturan"]

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "web"))

import task_reasoning  # noqa: E402


class TestTaskReasoning(unittest.TestCase):
    def test_balik_nama_hanya_siap_tinjau_jika_semua_gates_lulus(self):
        hasil = task_reasoning.assess_balik_nama({
            "alasan": "jual beli",
            "identitas": "Ya",
            "dokumen_dasar": "Ya",
            "sertifikat": "Ya",
            "objek_cocok": "Ya",
            "pajak": "Ya",
            "blokir": "Tidak",
            "sengketa": "Tidak",
        })
        self.assertEqual(hasil["status"], "Siap ditinjau profesional")
        self.assertTrue(hasil["boleh_buat_draf"])

    def test_sengketa_menahan_balik_nama(self):
        hasil = task_reasoning.assess_balik_nama({
            "alasan": "jual beli",
            "identitas": "Ya",
            "dokumen_dasar": "Ya",
            "sertifikat": "Ya",
            "objek_cocok": "Ya",
            "pajak": "Ya",
            "blokir": "Tidak",
            "sengketa": "Ya",
        })
        self.assertEqual(hasil["status"], "Rujuk profesional")
        self.assertFalse(hasil["boleh_buat_draf"])

    def test_belum_diketahui_tidak_dianggap_tidak_ada(self):
        hasil = task_reasoning.assess_balik_nama({
            "alasan": "jual beli",
            "identitas": "Ya",
            "dokumen_dasar": "Ya",
            "sertifikat": "Ya",
            "objek_cocok": "Ya",
            "pajak": "Belum diketahui",
            "blokir": "Tidak",
            "sengketa": "Tidak",
        })
        self.assertEqual(hasil["status"], "Perlu verifikasi")

    def test_ajb_memeriksa_persetujuan_hanya_jika_dinyatakan_perlu(self):
        hasil = task_reasoning.assess_ajb({
            "pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
            "objek_cocok": "Ya", "pajak": "Ya", "sengketa": "Tidak",
            "objek_warisan": "Tidak", "ppat": "Ya",
            "persetujuan_diperlukan": "Tidak", "pasangan_setuju": "Belum diketahui",
            "hak_tanggungan": "Ya", "bphtb": "Ya", "pph": "Ya",
            "ppat_wilayah": "Ya", "ppat_benturan": "Ya",
        })
        self.assertEqual(hasil["status"], "Siap ditinjau profesional")
        self.assertTrue(hasil["boleh_buat_draf"])
        self.assertEqual(hasil["gerbang_lulus"], 6)
        self.assertEqual(hasil["jumlah_fakta"], len(hasil["jejak"]))

    def test_ajb_hak_tanggungan_menahan_draf(self):
        data = {
            "pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
            "objek_cocok": "Ya", "pajak": "Ya", "sengketa": "Tidak",
            "objek_warisan": "Tidak", "ppat": "Ya",
            "persetujuan_diperlukan": "Tidak", "pasangan_setuju": "Ya",
            "hak_tanggungan": "Tidak", "bphtb": "Ya", "pph": "Ya",
            "ppat_wilayah": "Ya", "ppat_benturan": "Ya",
        }
        hasil = task_reasoning.assess_ajb(data)
        self.assertEqual(hasil["status"], "Rujuk profesional")
        self.assertFalse(hasil["boleh_buat_draf"])
        self.assertTrue(any("hak tanggungan" in x.lower() for x in hasil["laporan_kesiapan"]))

    def test_ajb_bphtb_belum_lengkap(self):
        data = {
            "pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
            "objek_cocok": "Ya", "pajak": "Ya", "sengketa": "Tidak",
            "objek_warisan": "Tidak", "ppat": "Ya",
            "persetujuan_diperlukan": "Tidak", "pasangan_setuju": "Ya",
            "hak_tanggungan": "Ya", "bphtb": "Tidak", "pph": "Ya",
            "ppat_wilayah": "Ya", "ppat_benturan": "Ya",
        }
        hasil = task_reasoning.assess_ajb(data)
        self.assertEqual(hasil["status"], "Dokumen belum lengkap")
        self.assertFalse(hasil["boleh_buat_draf"])

    def test_simulasi_ajb_mencapai_enam_gerbang(self):
        hasil = task_reasoning.assess_ajb(task_reasoning.clean_data("ajb", {}))
        self.assertEqual(hasil["status"], "Siap ditinjau profesional")
        self.assertEqual(hasil["gerbang_lulus"], 6)
        self.assertTrue(hasil["boleh_buat_draf"])

    def test_kuasa_pengalihan_hak_rujuk_profesional(self):
        hasil = task_reasoning.assess_kuasa({
            "identitas_pemberi": "Ya", "identitas_penerima": "Ya",
            "tujuan": "AJB", "lingkup": "Ya", "objek_jelas": "Ya",
            "masa_berlaku": "Ya", "pengalihan": "Ya", "substitusi": "Tidak",
        })
        self.assertEqual(hasil["status"], "Rujuk profesional")
        self.assertFalse(hasil["boleh_buat_draf"])

    def test_lintas_layanan_tidak_menganggap_urutan_otomatis_pasti(self):
        hasil = task_reasoning.assess_lintas({
            "layanan": ["Pewarisan", "Balik Nama"],
            "hubungan": "waris_ke_balik_nama",
            "keluaran_sebelumnya": "Ya",
            "satu_perkara": "Ya",
        })
        self.assertEqual(hasil["status"], "Siap ditinjau profesional")
        self.assertEqual(hasil["urutan_usulan"], ["Pewarisan", "Balik Nama"])
        self.assertTrue(any("bukan putusan hukum" in x for x in hasil["catatan"]))


if __name__ == "__main__":
    unittest.main()

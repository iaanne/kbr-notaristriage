import sys
import unittest
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "demo"))

import pembagi  # noqa: E402


def tabel(hasil):
    return {
        row["ahli"]: Fraction(row["pembilang"], row["penyebut"])
        for row in hasil["bagian"]
    }


class TestPembagi(unittest.TestCase):
    def test_kasus_inti_anak_campuran(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 600_000_000,
            "biaya_jenazah": 5_000_000,
            "hutang": 10_000_000,
            "ahli_waris": {
                "istri": 1, "ibu": 1, "ayah": 1,
                "anak_laki_laki": 1, "anak_perempuan": 1,
            },
        })
        self.assertEqual(h["status"], "pas")
        b = tabel(h)
        self.assertEqual(b["istri_1"], Fraction(1, 8))
        self.assertEqual(b["ibu"], Fraction(1, 6))
        self.assertEqual(b["ayah"], Fraction(1, 6))
        self.assertEqual(b["anak_laki_laki_1"], Fraction(13, 36))
        self.assertEqual(b["anak_perempuan_1"], Fraction(13, 72))
        self.assertEqual(sum(b.values()), 1)
        self.assertEqual(h["asal_masalah"], 24)
        self.assertEqual(h["penyebut_akhir"], 72)

    def test_aul_dua_anak_perempuan(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 480_000_000,
            "ahli_waris": {
                "suami": 1, "ibu": 1, "ayah": 1,
                "anak_perempuan": 2,
            },
        })
        self.assertEqual(h["status"], "aul")
        b = tabel(h)
        self.assertEqual(b["suami"], Fraction(1, 5))
        self.assertEqual(b["anak_perempuan_1"], Fraction(4, 15))
        self.assertEqual(b["anak_perempuan_2"], Fraction(4, 15))
        self.assertEqual(b["ibu"], Fraction(2, 15))
        self.assertEqual(b["ayah"], Fraction(2, 15))
        self.assertEqual(sum(b.values()), 1)

    def test_ibu_sepertiga_dari_sisa(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100_000_000,
            "ahli_waris": {"istri": 1, "ibu": 1, "ayah": 1},
        })
        b = tabel(h)
        self.assertEqual(h["status"], "pas")
        self.assertEqual(b["istri_1"], Fraction(1, 4))
        self.assertEqual(b["ibu"], Fraction(1, 4))
        self.assertEqual(b["ayah"], Fraction(1, 2))

    def test_ibu_dan_ayah_tanpa_anak(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100_000_000,
            "ahli_waris": {"ibu": 1, "ayah": 1},
        })
        b = tabel(h)
        self.assertEqual(b["ibu"], Fraction(1, 3))
        self.assertEqual(b["ayah"], Fraction(2, 3))

    def test_anak_perempuan_tunggal_radd(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100_000_000,
            "ahli_waris": {"anak_perempuan": 1},
        })
        b = tabel(h)
        self.assertEqual(b["anak_perempuan_1"], Fraction(1))

    def test_istri_dan_anak_perempuan_radd(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100_000_000,
            "ahli_waris": {"istri": 1, "anak_perempuan": 1},
        })
        b = tabel(h)
        self.assertEqual(b["istri_1"], Fraction(1, 8))
        self.assertEqual(b["anak_perempuan_1"], Fraction(7, 8))

    def test_wasiat_dibatasi_sepertiga(self):
        t = pembagi.hitung_tirkah({
            "harta_kotor": 600_000_000,
            "biaya_jenazah": 5_000_000,
            "hutang": 10_000_000,
            "wasiat": 300_000_000,
            "semua_ahli_waris_setuju_wasiat": False,
            "wasiat_untuk_ahli_waris": False,
        })
        self.assertEqual(t["tirkah"], 585_000_000)
        self.assertEqual(t["batas_wasiat"], 195_000_000)
        self.assertEqual(t["wasiat_berlaku"], 195_000_000)
        self.assertEqual(t["tirkah_bersih"], 390_000_000)

    def test_wasiat_untuk_ahli_waris_tanpa_setuju(self):
        t = pembagi.hitung_tirkah({
            "harta_kotor": 90_000_000,
            "wasiat": 10_000_000,
            "wasiat_untuk_ahli_waris": True,
            "semua_ahli_waris_setuju_wasiat": False,
        })
        self.assertEqual(t["wasiat_berlaku"], 0)
        self.assertEqual(t["tirkah_bersih"], 90_000_000)

    def test_saudaralaki_laki_mendapat_sisa_setelah_suami(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 120_000_000,
            "wasiat": 0,
            "ahli_waris": {"suami": 1, "saudara_laki_laki_kandung": 1},
        })
        self.assertEqual(h["status"], "pas")
        b = tabel(h)
        self.assertEqual(b["suami"], Fraction(1, 2))
        self.assertEqual(b["saudara_laki_laki_1"], Fraction(1, 2))

    def test_kombinasi_kandung_dan_seayah_ditahan_tidak_digandakan(self):
        h = pembagi.hitung_bagian({"saudara_laki_laki_kandung": 1,
                                   "saudara_laki_laki_seayah": 1})
        self.assertEqual(h["status"], "perlu_verifikasi")
        self.assertIn("Kombinasi saudara kandung dan seayah", h["alasan"][0])

    def test_sengketa_ditahan(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100_000_000,
            "ada_sengketa": True,
            "ahli_waris": {"istri": 1},
        })
        self.assertEqual(h["status"], "rujuk_profesional")

    def test_bukan_khi_ditahan(self):
        h = pembagi.hitung({
            "rezim": "BW",
            "harta_kotor": 100_000_000,
            "ahli_waris": {"istri": 1},
        })
        self.assertEqual(h["status"], "perlu_verifikasi")

    def test_dua_istri_membagi_bagian_pasangan(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 120_000_000,
            "ahli_waris": {"istri": 2, "anak_laki_laki": 1},
        })
        self.assertEqual(h["status"], "pas")
        b = tabel(h)
        self.assertEqual(b["istri_1"], Fraction(1, 16))
        self.assertEqual(b["istri_2"], Fraction(1, 16))
        self.assertEqual(b["anak_laki_laki_1"], Fraction(7, 8))

    def test_ayah_menerima_sisa_bersama_anak_perempuan(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 120_000_000,
            "ahli_waris": {"ayah": 1, "anak_perempuan": 1},
        })
        b = tabel(h)
        self.assertEqual(b["anak_perempuan_1"], Fraction(1, 2))
        self.assertEqual(b["ayah"], Fraction(1, 2))
        self.assertEqual(sum(b.values()), 1)

    def test_ayah_menerima_sisa_setelah_bagian_anak_perempuan_dan_istri(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 120_000_000,
            "ahli_waris": {"istri": 1, "ayah": 1, "anak_perempuan": 1},
        })
        b = tabel(h)
        self.assertEqual(b["istri_1"], Fraction(1, 8))
        self.assertEqual(b["anak_perempuan_1"], Fraction(1, 2))
        self.assertEqual(b["ayah"], Fraction(3, 8))

    def test_harta_negatif_ditahan(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100,
            "biaya_jenazah": -1,
            "ahli_waris": {"istri": 1},
        })
        self.assertEqual(h["status"], "perlu_verifikasi")

    def test_istri_lebih_dari_empat_ditahan(self):
        h = pembagi.hitung({
            "rezim": "KHI",
            "harta_kotor": 100,
            "ahli_waris": {"istri": 5},
        })
        self.assertEqual(h["status"], "perlu_verifikasi")

    def test_harta_wajib_diketahui(self):
        h = pembagi.hitung({"rezim": "KHI", "ahli_waris": {"istri": 1}})
        self.assertEqual(h["status"], "perlu_verifikasi")

    def test_uang_dihitung_tanpa_kesalahan_float(self):
        t = pembagi.hitung_tirkah({
            "harta_kotor": "0.30",
            "biaya_jenazah": "0.10",
            "hutang": "0.10",
            "wasiat": "0",
        })
        self.assertEqual(t["tirkah"], Decimal("0.10"))

    def test_wasiat_positif_dengan_penerima_tidak_diketahui_ditahan(self):
        t = pembagi.hitung_tirkah({
            "harta_kotor": 90_000_000,
            "wasiat": 10_000_000,
            "semua_ahli_waris_setuju_wasiat": False,
            "wasiat_untuk_ahli_waris": "belum diketahui",
        })
        self.assertEqual(t["status"], "perlu_verifikasi")

    def test_asal_masalah_mengikuti_penyebut_pecahan(self):
        h = pembagi.hitung_bagian({"suami": 1, "ibu": 1, "ayah": 1})
        self.assertEqual(h["asal_masalah"], 6)


if __name__ == "__main__":
    unittest.main()

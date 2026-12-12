"""Membaca fakta perkara dari Turtle, lalu memanggil pembagi.py."""
from __future__ import annotations

import sys
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

import rdflib

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pembagi  # noqa: E402

BASE = "https://example.org/kbr/legalisasi-dokumen#"
NS = rdflib.Namespace(BASE)


def _obj(g, s, prop):
    o = g.value(s, NS[prop])
    if o is None:
        return None
    return str(o).split("#")[-1]


def _num(g, s, prop, default=0):
    o = g.value(s, NS[prop])
    if o is None or o.toPython() is None:
        return default
    value = o.toPython()
    if isinstance(value, (int, Decimal)):
        return value
    return Decimal(str(value))


def _ya(g, s, prop):
    return _obj(g, s, prop) == "nilai_ya"


def _status_ya(g, s, prop):
    value = _obj(g, s, prop)
    if value in {"", "nilai_belumDiketahui"}:
        return "belum diketahui"
    if value == "nilai_ya":
        return "ya"
    if value == "nilai_tidak":
        return "tidak"
    return "belum diketahui"


def baca_perkara(path: str, nama: str) -> dict:
    g = rdflib.Graph()
    g.parse(path, format="turtle")
    s = NS[nama]

    def n(prop, default=0):
        return _num(g, s, prop, default)

    return {
        "rezim": "KHI" if _obj(g, s, "memakaiRezim") == "rezim_KHI" else "LAIN",
        "harta_kotor": n("hartaKotor"),
        "biaya_jenazah": n("biayaJenazah"),
        "hutang": n("hutangPewaris"),
        "wasiat": n("nilaiWasiat"),
        "semua_ahli_waris_setuju_wasiat": _status_ya(g, s, "nilaiPersetujuanSemuaAhliWaris"),
        "wasiat_untuk_ahli_waris": _status_ya(g, s, "wasiatUntukAhliWaris"),
        "fakta_lengkap": _status_ya(g, s, "nilaiFaktaLengkap"),
        "ada_sengketa": _status_ya(g, s, "nilaiAdaSengketa"),
        "ahli_waris": {
            "suami": 1 if _ya(g, s, "nilaiAdaDuda") else 0,
            "istri": 1 if _ya(g, s, "nilaiAdaJanda") else 0,
            "ibu": 1 if _ya(g, s, "nilaiAdaIbu") else 0,
            "ayah": 1 if _ya(g, s, "nilaiAdaAyah") else 0,
            "anak_laki_laki": int(n("jumlahAnakLakiLaki")),
            "anak_perempuan": int(n("jumlahAnakPerempuan")),
            "saudara_seibu": int(n("jumlahSaudaraSeibu")),
            "saudara_perempuan_kandung": int(n("jumlahSaudaraPerempuan")),
            "saudara_laki_laki_kandung": 1 if _ya(g, s, "nilaiAdaSaudaraLakiLaki") else 0,
            "ahli_waris_pengganti": 1 if _ya(g, s, "nilaiAdaAhliWarisPengganti") else 0,
        },
    }


def total_ontologi(path: str, nama: str) -> Fraction | None:
    g = rdflib.Graph()
    g.parse(path, format="turtle")
    s = NS[nama]
    p = g.value(s, NS["jumlahPembilang"])
    q = g.value(s, NS["jumlahPenyebut"])
    if p is None or q is None:
        return None
    return Fraction(int(p.toPython()), int(q.toPython()))


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else str(
        Path(__file__).resolve().parents[1] / "ontology" / "legalisasi-dokumen.ttl"
    )
    for nama in ("perkara_waris_1", "perkara_waris_2", "perkara_waris_3"):
        kasus = baca_perkara(path, nama)
        hasil = pembagi.hitung(kasus)
        print("=" * 60)
        print(nama)
        print(pembagi.format_tabel(hasil))
        t = total_ontologi(path, nama)
        if t is not None and hasil.get("status") in {"pas", "aul"}:
            hitung = hasil["total_sebelum_normalisasi"]
            if hitung == "1":
                hitung_f = Fraction(1)
            else:
                p, q = hitung.split("/")
                hitung_f = Fraction(int(p), int(q))
            print(f"Total ontology: {t} | Total pembagi: {hitung_f} | cocok={t == hitung_f}")
        print()


if __name__ == "__main__":
    main()

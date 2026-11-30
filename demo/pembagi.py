"""Mesin pembagi waris KHI dengan pecahan eksak.

Lingkup v0.1: keluarga inti (pasangan, ibu, ayah, anak).
Ahli waris di luar lingkup itu ditahan dengan status perlu_verifikasi,
bukan ditebak.
"""
from __future__ import annotations

from fractions import Fraction
from math import lcm
from typing import Any


def fstr(x: Fraction) -> str:
    if x.denominator == 1:
        return str(x.numerator)
    return f"{x.numerator}/{x.denominator}"


def _lcm_denoms(values: list[Fraction]) -> int:
    d = 1
    for v in values:
        d = lcm(d, v.denominator)
    return d


def _bagian(hasil: dict[str, dict[str, Any]], kunci: str, nilai: Fraction,
            dasar: str, catatan: str = "") -> None:
    if kunci in hasil:
        lama = hasil[kunci]
        lama["nilai"] += nilai
        lama["dasar"] = f"{lama['dasar']}; {dasar}" if dasar else lama["dasar"]
        if catatan:
            lama["catatan"] = f"{lama['catatan']} {catatan}".strip()
    else:
        hasil[kunci] = {"nilai": nilai, "dasar": dasar, "catatan": catatan}


def hitung_tirkah(kasus: dict[str, Any]) -> dict[str, Any]:
    harta = float(kasus.get("harta_kotor", 0))
    biaya = float(kasus.get("biaya_jenazah", 0))
    utang = float(kasus.get("hutang", 0))
    wasiat = float(kasus.get("wasiat", 0))
    setuju = bool(kasus.get("semua_ahli_waris_setuju_wasiat", False))
    untuk_ahli_waris = bool(kasus.get("wasiat_untuk_ahli_waris", False))

    tirkah = harta - biaya - utang
    if tirkah < 0:
        return {
            "status": "perlu_verifikasi",
            "alasan": ["Harta kotor lebih kecil dari biaya jenazah dan utang."],
        }

    batas = tirkah / 3.0
    catatan: list[str] = []
    if untuk_ahli_waris and not setuju:
        wasiat_berlaku = 0.0
        catatan.append("Wasiat kepada ahli waris tanpa persetujuan semua ahli waris tidak berlaku (KHI 195 ayat 3).")
    elif wasiat > batas and not setuju:
        wasiat_berlaku = batas
        catatan.append("Wasiat melebihi sepertiga dan tidak disetujui semua ahli waris, dibatasi sepertiga (KHI 195 ayat 2 dan 201).")
    else:
        wasiat_berlaku = wasiat

    return {
        "status": "ok",
        "harta_kotor": harta,
        "biaya_jenazah": biaya,
        "hutang": utang,
        "tirkah": tirkah,
        "batas_wasiat": batas,
        "wasiat_diminta": wasiat,
        "wasiat_berlaku": wasiat_berlaku,
        "tirkah_bersih": tirkah - wasiat_berlaku,
        "catatan": catatan,
    }


def hitung_bagian(ahli: dict[str, int]) -> dict[str, Any]:
    """Hitung bagian waris KHI untuk keluarga inti.

    Kunci ahli: suami, istri, ibu, ayah, anak_laki_laki, anak_perempuan,
    saudara_seibu, saudara_perempuan_kandung, saudara_laki_laki_kandung,
    saudara_perempuan_seayah, saudara_laki_laki_seayah, cucu_laki_laki,
    cucu_perempuan, kakek, nenek, ahli_waris_pengganti.
    """
    luar_lingkup = {
        "saudara_seibu": "saudara seibu",
        "saudara_perempuan_kandung": "saudara perempuan kandung",
        "saudara_laki_laki_kandung": "saudara laki-laki kandung",
        "saudara_perempuan_seayah": "saudara perempuan seayah",
        "saudara_laki_laki_seayah": "saudara laki-laki seayah",
        "cucu_laki_laki": "cucu laki-laki",
        "cucu_perempuan": "cucu perempuan",
        "kakek": "kakek",
        "nenek": "nenek",
        "ahli_waris_pengganti": "ahli waris pengganti",
    }
    hadir_luar = [label for k, label in luar_lingkup.items() if int(ahli.get(k, 0)) > 0]
    if hadir_luar:
        return {
            "status": "perlu_verifikasi",
            "alasan": [
                "v0.1 pembagi belum menghitung: " + ", ".join(hadir_luar) + ".",
                "Tambahkan aturan dan uji manual sebelum angka dipakai.",
            ],
            "bagian": {},
        }

    suami = int(ahli.get("suami", 0))
    istri = int(ahli.get("istri", 0))
    ibu = int(ahli.get("ibu", 0))
    ayah = int(ahli.get("ayah", 0))
    anak_lk = int(ahli.get("anak_laki_laki", 0))
    anak_pr = int(ahli.get("anak_perempuan", 0))

    if suami + istri > 1:
        return {"status": "perlu_verifikasi", "alasan": ["Suami dan istri tidak boleh hadir bersamaan."], "bagian": {}}
    if ibu > 1 or ayah > 1 or suami > 1:
        return {"status": "perlu_verifikasi", "alasan": ["Jumlah ibu, ayah, atau suami tidak valid."], "bagian": {}}
    if any(v < 0 for v in (suami, istri, ibu, ayah, anak_lk, anak_pr)):
        return {"status": "perlu_verifikasi", "alasan": ["Jumlah ahli waris tidak boleh negatif."], "bagian": {}}
    if suami + istri + ibu + ayah + anak_lk + anak_pr == 0:
        return {"status": "perlu_verifikasi", "alasan": ["Tidak ada ahli waris yang didukung v0.1."], "bagian": {}}

    ada_anak = (anak_lk + anak_pr) > 0
    bagian: dict[str, dict[str, Any]] = {}

    # Pasangan
    if suami:
        _bagian(bagian, "suami", Fraction(1, 2) if not ada_anak else Fraction(1, 4),
                "KHI 179")
    if istri:
        total = Fraction(1, 4) if not ada_anak else Fraction(1, 8)
        per_istri = total / istri
        for i in range(1, istri + 1):
            _bagian(bagian, f"istri_{i}", per_istri, "KHI 180")

    # Ibu
    if ibu:
        if ada_anak:
            _bagian(bagian, "ibu", Fraction(1, 6), "KHI 178 ayat (1)",
                    "Ada anak.")
        elif ayah and (suami or istri):
            sisa = Fraction(1) - (Fraction(1, 2) if suami else Fraction(1, 4))
            _bagian(bagian, "ibu", sisa / 3, "KHI 178 ayat (2)",
                    "Sepertiga dari sisa setelah pasangan, bersama ayah.")
        else:
            _bagian(bagian, "ibu", Fraction(1, 3), "KHI 178 ayat (1)",
                    "Tidak ada anak dan kurang dari dua saudara.")

    # Ayah
    if ayah:
        if ada_anak:
            _bagian(bagian, "ayah", Fraction(1, 6), "KHI 177", "Ada anak.")
        else:
            _bagian(bagian, "ayah", Fraction(1, 3), "KHI 177",
                    "Tidak ada anak; sisa diberikan sebagai ashabah.")

    # Anak
    if anak_lk:
        # sisa setelah bagian tetap; pembagi 2:1
        tetap = sum((v["nilai"] for v in bagian.values()), Fraction(0))
        sisa = Fraction(1) - tetap
        if sisa < 0:
            return {"status": "aul", "alasan": ["Bagian tetap melebihi satu."], "bagian": bagian}
        unit = sisa / (2 * anak_lk + anak_pr)
        for i in range(1, anak_lk + 1):
            _bagian(bagian, f"anak_laki_laki_{i}", unit * 2, "KHI 176",
                    "Sisa dibagi 2:1 dengan anak perempuan.")
        for i in range(1, anak_pr + 1):
            _bagian(bagian, f"anak_perempuan_{i}", unit, "KHI 176",
                    "Sisa dibagi 2:1 dengan anak laki-laki.")
    elif anak_pr:
        total = Fraction(1, 2) if anak_pr == 1 else Fraction(2, 3)
        per_anak = total / anak_pr
        for i in range(1, anak_pr + 1):
            _bagian(bagian, f"anak_perempuan_{i}", per_anak, "KHI 176",
                    "Anak perempuan tanpa anak laki-laki.")

    if not bagian:
        return {"status": "perlu_verifikasi", "alasan": ["Tidak ada bagian yang dapat dihitung."], "bagian": {}}

    total_awal = sum((v["nilai"] for v in bagian.values()), Fraction(0))
    total = total_awal
    status = "pas"

    # Sisa: ashabah ayah, atau radd
    if total < 1:
        sisa = Fraction(1) - total
        if ayah and not ada_anak:
            _bagian(bagian, "ayah", sisa, "KHI 177, fikih ashabah",
                    "Sisa untuk ayah sebagai ashabah.")
            total = Fraction(1)
        else:
            # radd: sisa dibagi proporsional kepada selain pasangan
            penerima = {k: v for k, v in bagian.items()
                        if not k.startswith("suami") and not k.startswith("istri")}
            if not penerima:
                return {
                    "status": "perlu_verifikasi",
                    "alasan": ["Sisa harta hanya ada pada pasangan; radd kepada pasangan tidak disepakati."],
                    "bagian": bagian,
                }
            dasar = sum((v["nilai"] for v in penerima.values()), Fraction(0))
            for k, v in penerima.items():
                _bagian(bagian, k, sisa * (v["nilai"] / dasar),
                        "KHI 193", "Radd proporsional.")
            total = Fraction(1)
            status = "radd"

    if total > 1:
        status = "aul"
        for v in bagian.values():
            v["nilai"] /= total

    # Rapikan tabel
    rows = []
    for k, v in bagian.items():
        rows.append({
            "ahli": k,
            "bagian": fstr(v["nilai"]),
            "pembilang": v["nilai"].numerator,
            "penyebut": v["nilai"].denominator,
            "dasar": v["dasar"],
            "catatan": v["catatan"],
        })

    asal = _lcm_denoms([v["nilai"] for v in bagian.values()])
    if total_awal > 1:
        total_str = f"{int(total_awal * 24)}/24"
    else:
        total_str = fstr(total_awal)
    return {
        "status": status,
        "asal_masalah": 24,
        "penyebut_akhir": asal,
        "total_sebelum_normalisasi": total_str,
        "bagian": rows,
        "alasan": [],
    }


def hitung(kasus: dict[str, Any]) -> dict[str, Any]:
    if kasus.get("rezim", "KHI") != "KHI":
        return {"status": "perlu_verifikasi",
                "alasan": ["v0.1 hanya menghitung rezim KHI."]}
    if kasus.get("ada_sengketa"):
        return {"status": "rujuk_profesional",
                "alasan": ["Ada sengketa; pembagian final ditahan."]}
    if not kasus.get("fakta_lengkap", True):
        return {"status": "perlu_verifikasi",
                "alasan": ["Fakta belum lengkap."]}

    t = hitung_tirkah(kasus)
    if t.get("status") != "ok":
        return t

    b = hitung_bagian(kasus.get("ahli_waris", {}))
    if b.get("status") in {"perlu_verifikasi", "rujuk_profesional"}:
        return {**b, "tirkah": t}

    return {
        "status": b["status"],
        "tirkah": t,
        "asal_masalah": b["asal_masalah"],
        "penyebut_akhir": b.get("penyebut_akhir"),
        "total_sebelum_normalisasi": b["total_sebelum_normalisasi"],
        "bagian": b["bagian"],
        "alasan": b.get("alasan", []),
    }


def format_tabel(hasil: dict[str, Any]) -> str:
    if hasil.get("status") in {"perlu_verifikasi", "rujuk_profesional"}:
        return "STATUS: " + hasil["status"] + "\n" + "\n".join("- " + a for a in hasil.get("alasan", []))
    t = hasil["tirkah"]
    lines = [
        f"Status: {hasil['status']}",
        f"Harta kotor: {t['harta_kotor']:,.0f}",
        f"Biaya jenazah: {t['biaya_jenazah']:,.0f}",
        f"Hutang: {t['hutang']:,.0f}",
        f"Tirkah: {t['tirkah']:,.0f}",
        f"Batas wasiat 1/3: {t['batas_wasiat']:,.0f}",
        f"Wasiat berlaku: {t['wasiat_berlaku']:,.0f}",
        f"Tirkah bersih: {t['tirkah_bersih']:,.0f}",
        f"Asal masalah: {hasil['asal_masalah']}",
        f"Penyebut akhir: {hasil.get('penyebut_akhir', '-')}",
        f"Total sebelum normalisasi: {hasil['total_sebelum_normalisasi']}",
        "",
        "Ahli waris:",
    ]
    for row in hasil["bagian"]:
        lines.append(
            f"- {row['ahli']}: {row['bagian']} [{row['dasar']}] {row['catatan']}".strip()
        )
    return "\n".join(lines)

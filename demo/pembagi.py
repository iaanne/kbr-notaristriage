"""Mesin pembagi waris KHI dengan pecahan eksak.

    Menghitung keluarga inti dan beberapa kelompok saudara menurut KHI.
    Jenis ahli waris di luar lingkup hitung ditahan untuk verifikasi profesional.
"""
from __future__ import annotations

from decimal import Decimal, InvalidOperation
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


def _uang(kasus: dict[str, Any], nama: str, wajib: bool = False) -> Decimal | None:
    if nama not in kasus:
        return None if wajib else Decimal(0)
    try:
        nilai = Decimal(str(kasus[nama]))
    except (InvalidOperation, TypeError, ValueError):
        return None
    if not nilai.is_finite() or nilai < 0:
        return None
    return nilai


def _nilai_ya(nilai: Any, bawaan: bool | None = False) -> bool | None:
    if nilai is None:
        return bawaan
    if nilai is True:
        return True
    if nilai is False:
        return False
    if isinstance(nilai, str):
        nilai = nilai.strip().lower()
        if nilai in {"ya", "true"}:
            return True
        if nilai in {"tidak", "false"}:
            return False
    if isinstance(nilai, str) and nilai in {
        "belum diketahui", "belum_diketahui", "tidak diketahui", "",
    }:
        return None
    return None


def hitung_tirkah(kasus: dict[str, Any]) -> dict[str, Any]:
    harta = _uang(kasus, "harta_kotor", wajib=True)
    biaya = _uang(kasus, "biaya_jenazah")
    utang = _uang(kasus, "hutang")
    wasiat = _uang(kasus, "wasiat")
    if any(v is None for v in (harta, biaya, utang, wasiat)):
        return {
            "status": "perlu_verifikasi",
            "alasan": ["Nilai harta, biaya, utang, dan wasiat harus diketahui serta tidak boleh negatif."],
        }

    if wasiat == 0:
        setuju = False
        untuk_ahli_waris = False
    else:
        setuju = _nilai_ya(kasus.get("semua_ahli_waris_setuju_wasiat"), bawaan=None)
        untuk_ahli_waris = _nilai_ya(kasus.get("wasiat_untuk_ahli_waris"), bawaan=None)
        if setuju is None or untuk_ahli_waris is None:
            return {
                "status": "perlu_verifikasi",
                "alasan": ["Status persetujuan atau hubungan penerima wasiat dengan ahli waris belum diketahui."],
            }

    tirkah = harta - biaya - utang
    if tirkah < 0:
        return {
            "status": "perlu_verifikasi",
            "alasan": ["Harta kotor lebih kecil dari biaya jenazah dan utang."],
        }

    batas = tirkah / Decimal(3)
    catatan: list[str] = []
    if untuk_ahli_waris and not setuju:
        wasiat_berlaku = Decimal(0)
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


def bagian_tetap(ahli: dict[str, int]) -> dict[str, Any]:
    """Siapkan bagian tetap keluarga inti sebelum aul atau pembagian sisa.

    Kunci ahli: suami, istri, ibu, ayah, anak_laki_laki, anak_perempuan,
    saudara_seibu, saudara_perempuan_kandung, saudara_laki_laki_kandung,
    saudara_perempuan_seayah, saudara_laki_laki_seayah, cucu_laki_laki,
    cucu_perempuan, kakek, nenek, ahli_waris_pengganti.
    """
    luar_lingkup = {
        "cucu_laki_laki": "cucu laki-laki",
        "cucu_perempuan": "cucu perempuan",
        "kakek": "kakek",
        "nenek": "nenek",
        "ahli_waris_pengganti": "ahli waris pengganti",
    }
    try:
        hitung_ahli = {k: int(v) for k, v in ahli.items()}
    except (TypeError, ValueError, OverflowError):
        return {
            "status": "perlu_verifikasi",
            "alasan": ["Jumlah ahli waris harus berupa bilangan bulat yang diketahui."],
            "bagian": {},
        }
    if any(v < 0 for v in hitung_ahli.values()):
        return {
            "status": "perlu_verifikasi",
            "alasan": ["Jumlah ahli waris tidak boleh negatif."],
            "bagian": {},
        }
    if any(isinstance(v, bool) or hitung_ahli[k] != v for k, v in ahli.items()):
        return {
            "status": "perlu_verifikasi",
            "alasan": ["Jumlah ahli waris harus berupa bilangan bulat."],
            "bagian": {},
        }
    hadir_luar = [label for k, label in luar_lingkup.items() if hitung_ahli.get(k, 0) > 0]
    if hadir_luar:
        return {
            "status": "perlu_verifikasi",
            "alasan": [
                "v0.1 pembagi belum menghitung: " + ", ".join(hadir_luar) + ".",
                "Tambahkan aturan dan uji manual sebelum angka dipakai.",
            ],
            "bagian": {},
        }

    suami = hitung_ahli.get("suami", 0)
    istri = hitung_ahli.get("istri", 0)
    ibu = hitung_ahli.get("ibu", 0)
    ayah = hitung_ahli.get("ayah", 0)
    anak_lk = hitung_ahli.get("anak_laki_laki", 0)
    anak_pr = hitung_ahli.get("anak_perempuan", 0)
    saudara_seibu = hitung_ahli.get("saudara_seibu", 0)
    saudari_kandung = hitung_ahli.get("saudara_perempuan_kandung", 0)
    saudara_kandung = hitung_ahli.get("saudara_laki_laki_kandung", 0)
    saudari_seayah = hitung_ahli.get("saudara_perempuan_seayah", 0)
    saudara_seayah = hitung_ahli.get("saudara_laki_laki_seayah", 0)
    if saudara_kandung and saudara_seayah:
        return {"status": "perlu_verifikasi", "alasan": [
            "Kombinasi saudara kandung dan seayah memerlukan urutan serta klasifikasi yang belum dimodelkan; minta tinjauan ahli."], "bagian": {}}
    ada_saudara = saudara_seibu + saudari_kandung + saudara_kandung + saudari_seayah + saudara_seayah

    if suami and istri:
        return {"status": "perlu_verifikasi", "alasan": ["Data tidak boleh mencatat suami dan istri pewaris secara bersamaan."], "bagian": {}}
    if ibu > 1 or ayah > 1 or suami > 1 or istri > 4:
        return {"status": "perlu_verifikasi", "alasan": ["Jumlah pasangan, ibu, atau ayah tidak valid; jumlah istri dibatasi paling banyak empat."], "bagian": {}}
    if any(v < 0 for v in (suami, istri, ibu, ayah, anak_lk, anak_pr)):
        return {"status": "perlu_verifikasi", "alasan": ["Jumlah ahli waris tidak boleh negatif."], "bagian": {}}
    if suami + istri + ibu + ayah + anak_lk + anak_pr + ada_saudara == 0:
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
        if ada_anak or ada_saudara >= 2:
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

    if anak_pr and not anak_lk:
        total = Fraction(1, 2) if anak_pr == 1 else Fraction(2, 3)
        for i in range(1, anak_pr + 1):
            _bagian(bagian, f"anak_perempuan_{i}", total / anak_pr, "KHI 176",
                    "Anak perempuan tanpa anak laki-laki.")
    if saudara_seibu and not (ada_anak or ayah):
        total = Fraction(1, 6) if saudara_seibu == 1 else Fraction(1, 3)
        for i in range(1, saudara_seibu + 1):
            _bagian(bagian, f"saudara_seibu_{i}", total / saudara_seibu, "KHI 181")
    if not ayah and not anak_lk and not saudara_kandung:
        if saudari_kandung:
            total = Fraction(1, 2) if saudari_kandung == 1 else Fraction(2, 3)
            for i in range(1, saudari_kandung + 1):
                _bagian(bagian, f"saudara_perempuan_kandung_{i}", total / saudari_kandung, "KHI 182")
        elif saudari_seayah and not saudara_seayah:
            total = Fraction(1, 2) if saudari_seayah == 1 else Fraction(2, 3)
            for i in range(1, saudari_seayah + 1):
                _bagian(bagian, f"saudara_perempuan_seayah_{i}", total / saudari_seayah, "KHI 182")
    return {
        "status": "ok",
        "bagian": bagian,
        "jumlah_ahli": hitung_ahli,
        "asal_masalah": _lcm_denoms([v["nilai"] for v in bagian.values()]),
        "total": sum((v["nilai"] for v in bagian.values()), Fraction(0)),
    }


def hitung_bagian(ahli: dict[str, int]) -> dict[str, Any]:
    """Hitung simulasi pecahan dengan hitungan tetap yang sama dengan adapter web."""
    awal = bagian_tetap(ahli)
    if awal["status"] != "ok":
        return awal
    bagian = awal["bagian"]
    asal_masalah = awal["asal_masalah"]
    counts = awal["jumlah_ahli"]
    ayah = counts.get("ayah", 0)
    anak_lk = counts.get("anak_laki_laki", 0)
    anak_pr = counts.get("anak_perempuan", 0)
    saudara_lk = counts.get("saudara_laki_laki_kandung", 0) + counts.get("saudara_laki_laki_seayah", 0)
    saudara_pr = counts.get("saudara_perempuan_kandung", 0) + counts.get("saudara_perempuan_seayah", 0)
    ada_anak = (anak_lk + anak_pr) > 0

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
    elif saudara_lk and not ayah and not ada_anak:
        tetap = sum((v["nilai"] for v in bagian.values()), Fraction(0))
        sisa = Fraction(1) - tetap
        unit = sisa / (2 * saudara_lk + saudara_pr)
        for label, count, units in (("saudara_laki_laki", saudara_lk, 2),
                                    ("saudara_perempuan", saudara_pr, 1)):
            for i in range(1, count + 1):
                _bagian(bagian, f"{label}_{i}", unit * units, "KHI 182",
                        "Sisa dibagi dengan perbandingan laki-laki 2 dan perempuan 1.")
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
        elif ayah and anak_pr and not anak_lk:
            _bagian(bagian, "ayah", sisa, "KHI 177, fikih ashabah",
                    "Sisa setelah bagian anak perempuan diberikan kepada ayah sebagai ashabah.")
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

    penyebut_akhir = _lcm_denoms([v["nilai"] for v in bagian.values()])
    total_str = fstr(total_awal)
    return {
        "status": status,
        "asal_masalah": asal_masalah,
        "penyebut_akhir": penyebut_akhir,
        "total_sebelum_normalisasi": total_str,
        "bagian": rows,
        "alasan": [],
    }


def hitung(kasus: dict[str, Any]) -> dict[str, Any]:
    if kasus.get("rezim", "KHI") != "KHI":
        return {"status": "perlu_verifikasi",
                "alasan": ["v0.1 hanya menghitung rezim KHI."]}
    sengketa = _nilai_ya(kasus.get("ada_sengketa"), bawaan=False)
    fakta_lengkap = _nilai_ya(kasus.get("fakta_lengkap"), bawaan=True)
    if sengketa is True:
        return {"status": "rujuk_profesional",
                "alasan": ["Ada sengketa; pembagian final ditahan."]}
    if sengketa is None or fakta_lengkap is None:
        return {"status": "perlu_verifikasi",
                "alasan": ["Status sengketa atau kelengkapan fakta belum diketahui."]}
    if not fakta_lengkap:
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

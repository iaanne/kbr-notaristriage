"""Alur pemeriksaan bertahap yang konservatif untuk task non-waris."""
from __future__ import annotations

from typing import Any


YA = "ya"
TIDAK = "tidak"
UNKNOWN = "belum diketahui"

_STAGES = [
    "Ruang lingkup",
    "Pihak dan kewenangan",
    "Bukti dan dokumen",
    "Objek dan prasyarat",
    "Risiko dan pengecualian",
    "Tinjauan profesional",
]


def _value(data: dict[str, Any], key: str) -> str:
    value = data.get(key, UNKNOWN)
    if isinstance(value, bool):
        return YA if value else TIDAK
    value = str(value).strip().lower()
    aliases = {
        "ya": YA, "ada": YA, "lengkap": YA, "sesuai": YA, "setuju": YA,
        "tidak": TIDAK, "tidak ada": TIDAK, "belum lengkap": TIDAK,
        "tidak sesuai": TIDAK, "tidak setuju": TIDAK,
        "belum diketahui": UNKNOWN, "tidak diketahui": UNKNOWN, "": UNKNOWN,
    }
    return aliases.get(value, value)


def _check(rule: str, phase: str, name: str, value: str, *,
           yes: str = "lulus", no: str = "belum_lengkap",
           yes_detail: str = "Fakta dicatat.",
           no_detail: str = "Fakta atau dokumen perlu dilengkapi.",
           unknown_detail: str = "Fakta belum diketahui; jangan simpulkan ya atau tidak.",
           unknown_rule: str | None = None) -> dict[str, str]:
    if value == YA:
        return {"aturan": rule, "tahap": phase, "nama": name,
                "hasil": yes, "detail": yes_detail}
    if value == TIDAK:
        return {"aturan": rule, "tahap": phase, "nama": name,
                "hasil": no, "detail": no_detail}
    return {"aturan": unknown_rule or rule, "tahap": phase, "nama": name,
            "hasil": "perlu_verifikasi", "detail": unknown_detail}


def _finish(task: str, checks: list[dict[str, str]], *,
            can_draft: bool = False, notes: list[str] | None = None) -> dict[str, Any]:
    hasil = {c["hasil"] for c in checks}
    if "rujuk_profesional" in hasil:
        status = "Rujuk profesional"
        next_step = "Tahan keputusan otomatis dan minta pemeriksaan profesional."
    elif "belum_lengkap" in hasil:
        status = "Dokumen belum lengkap"
        next_step = "Lengkapi butir yang ditandai, lalu jalankan pemeriksaan ulang."
    elif "perlu_verifikasi" in hasil:
        status = "Perlu verifikasi"
        next_step = "Pastikan fakta yang belum diketahui sebelum melanjutkan."
    else:
        status = "Siap ditinjau profesional"
        next_step = "Bawa ringkasan dan bukti sumber ke profesional untuk pemeriksaan."

    stages = []
    for phase in _STAGES:
        group = [c for c in checks if c["tahap"] == phase]
        if not group:
            stage_status = "Lulus pemeriksaan awal" if phase == _STAGES[0] else "Belum dilakukan"
        elif any(c["hasil"] == "rujuk_profesional" for c in group):
            stage_status = "Tertahan"
        elif any(c["hasil"] == "belum_lengkap" for c in group):
            stage_status = "Belum lengkap"
        elif any(c["hasil"] == "perlu_verifikasi" for c in group):
            stage_status = "Perlu verifikasi"
        elif phase == _STAGES[-1]:
            stage_status = "Menunggu tinjauan profesional"
        else:
            stage_status = "Lulus pemeriksaan awal"
        stages.append({"nama": phase, "status": stage_status})

    level = 1
    for stage in stages[:-1]:
        if stage["status"] == "Lulus pemeriksaan awal":
            level += 1
        else:
            break
    counts = {kind: sum(1 for c in checks if c["hasil"] == kind)
              for kind in ("lulus", "belum_lengkap", "perlu_verifikasi", "rujuk_profesional")}
    blockers = [c for c in checks if c["hasil"] != "lulus"]
    return {
        "task": task,
        "status": status,
        "level": level,
        "jumlah_level": len(_STAGES),
        "gerbang_lulus": sum(1 for s in stages
                             if s["status"] in {"Lulus pemeriksaan awal",
                                                "Menunggu tinjauan profesional"}),
        "tahap_berikutnya": next(
            (s["nama"] for s in stages if s["status"] != "Lulus pemeriksaan awal"),
            _STAGES[-1],
        ),
        "langkah_berikutnya": next_step,
        "tahap": stages,
        "jejak": checks,
        "catatan": notes or [],
        "jumlah_fakta": len(checks),
        "fakta_lulus": counts["lulus"],
        "fakta_belum_lengkap": counts["belum_lengkap"],
        "fakta_perlu_verifikasi": counts["perlu_verifikasi"],
        "fakta_rujuk": counts["rujuk_profesional"],
        "penghambat": blockers,
        "laporan_kesiapan": [f'{c["nama"]}: {c["detail"]}' for c in blockers],
        "boleh_buat_draf": can_draft and status == "Siap ditinjau profesional",
    }


def assess_balik_nama(data: dict[str, Any]) -> dict[str, Any]:
    reason = str(data.get("alasan", "belum diketahui"))
    checks = [
        _check("RB32", "Ruang lingkup", "Alasan peralihan", YA if reason != "belum diketahui" else UNKNOWN,
               yes_detail=f"Alasan peralihan dicatat: {reason}.",
               unknown_detail="Pilih alasan peralihan terlebih dahulu."),
        _check("RB16", "Pihak dan kewenangan", "Identitas pihak", _value(data, "identitas"),
               unknown_rule="RB17"),
        _check("RB18", "Bukti dan dokumen", "Dokumen dasar peralihan", _value(data, "dokumen_dasar"),
               unknown_rule="RB19",
               no_detail="Dokumen yang membuktikan dasar peralihan belum tersedia."),
        _check("RB20", "Bukti dan dokumen", "Sertifikat", _value(data, "sertifikat"),
               unknown_rule="RB21",
               no_detail="Sertifikat atau bukti hak belum tersedia."),
        _check("RB22", "Objek dan prasyarat", "Kesesuaian data objek", _value(data, "objek_cocok"),
               no="perlu_verifikasi",
               unknown_rule="RB23",
               no_detail="Data objek berbeda; selesaikan pemeriksaan identitas dan data pertanahan."),
        _check("RB24", "Objek dan prasyarat", "Status kewajiban pajak", _value(data, "pajak"),
               unknown_rule="RB25",
               no_detail="Status pajak belum lengkap."),
        _check("RB26", "Risiko dan pengecualian", "Blokir atau sita", _value(data, "blokir"),
               yes="rujuk_profesional", no="lulus",
               unknown_rule="RB27",
               yes_detail="Blokir atau sita terindikasi; status harus ditinjau profesional."),
        _check("RB28", "Risiko dan pengecualian", "Sengketa", _value(data, "sengketa"),
               yes="rujuk_profesional", no="lulus",
               unknown_rule="RB29",
               yes_detail="Sengketa terindikasi; status harus ditinjau profesional."),
    ]
    if reason == "waris":
        checks.append(_check(
            "RB30", "Risiko dan pengecualian", "Penyelesaian hak waris",
            _value(data, "warisan_selesai"), no="rujuk_profesional",
            unknown_rule="RB31",
            no_detail="Pembagian atau penetapan hak waris belum selesai.",
        ))
    return _finish("Balik Nama", checks, can_draft=True)


def assess_ajb(data: dict[str, Any]) -> dict[str, Any]:
    diwariskan = _value(data, "objek_warisan")
    checks = [
        _check("RJ11", "Pihak dan kewenangan", "Kelengkapan pihak", _value(data, "pihak"),
               unknown_rule="RJ12",
               no_detail="Identitas atau data pihak belum lengkap."),
        _check("RJ13", "Pihak dan kewenangan", "Kewenangan penjual", _value(data, "penjual_pemilik"),
               no="rujuk_profesional",
               unknown_rule="RJ14",
               no_detail="Penjual tidak tercatat sebagai pemilik; hentikan penyusunan kesimpulan."),
        _check("RJ15", "Bukti dan dokumen", "Sertifikat", _value(data, "sertifikat"),
               unknown_rule="RJ16",
               no_detail="Sertifikat atau bukti hak belum tersedia."),
        _check("RJ17", "Objek dan prasyarat", "Kesesuaian data objek", _value(data, "objek_cocok"),
               no="perlu_verifikasi",
               unknown_rule="RJ18",
               no_detail="Data objek belum cocok dan perlu diverifikasi."),
        _check("RJ19", "Objek dan prasyarat", "Status kewajiban pajak", _value(data, "pajak"),
               unknown_rule="RJ20",
               no_detail="Status pajak belum lengkap."),
        _check("RJ09", "Objek dan prasyarat", "Objek bebas hak tanggungan atau beban",
               _value(data, "hak_tanggungan"), no="rujuk_profesional",
               no_detail="Hak tanggungan atau beban terindikasi; perlu pemeriksaan profesional.",
               unknown_detail="Status hak tanggungan atau beban belum diketahui."),
        _check("RJ19", "Objek dan prasyarat", "BPHTB sudah dihitung atau dibayar",
               _value(data, "bphtb"), unknown_rule="RJ20",
               no_detail="BPHTB belum dihitung atau dibayar."),
        _check("RJ19", "Objek dan prasyarat", "PPh pengalihan sudah dihitung atau dibayar",
               _value(data, "pph"), unknown_rule="RJ20",
               no_detail="PPh pengalihan belum dihitung atau dibayar."),
        _check("RJ21", "Risiko dan pengecualian", "Sengketa objek", _value(data, "sengketa"),
               yes="rujuk_profesional", no="lulus",
               unknown_rule="RJ22",
               yes_detail="Sengketa objek terindikasi; hentikan keputusan otomatis."),
        _check("RJ23", "Risiko dan pengecualian", "Objek berasal dari warisan", diwariskan,
               no="lulus",
               yes_detail="Periksa penyelesaian hak seluruh pihak yang berkepentingan.",
               no_detail="Objek tidak ditandai sebagai objek warisan.",
               unknown_detail="Belum diketahui apakah objek berasal dari warisan."),
        _check("RJ28", "Tinjauan profesional", "Ketersediaan PPAT", _value(data, "ppat"),
               no="perlu_verifikasi",
               no_detail="Kewenangan atau keterlibatan PPAT belum dipastikan."),
        _check("RJ28", "Tinjauan profesional", "Objek dalam wilayah kerja PPAT",
               _value(data, "ppat_wilayah"), no="rujuk_profesional",
               no_detail="Objek berada di luar wilayah kerja PPAT.",
               unknown_detail="Wilayah kerja PPAT belum dipastikan."),
        _check("RJ28", "Tinjauan profesional", "PPAT bebas benturan kepentingan",
               _value(data, "ppat_benturan"), no="rujuk_profesional",
               no_detail="Benturan kepentingan PPAT terindikasi.",
               unknown_detail="Benturan kepentingan PPAT belum dipastikan."),
    ]
    if diwariskan == YA:
        checks.append(_check(
            "RJ24", "Risiko dan pengecualian", "Penyelesaian hak waris",
            _value(data, "warisan_selesai"), no="rujuk_profesional",
            unknown_rule="RJ25",
            no_detail="Hak waris atas objek belum dinyatakan selesai.",
        ))
    perlu_setuju = _value(data, "persetujuan_diperlukan")
    checks.append(_check(
        "RJ26", "Pihak dan kewenangan", "Kebutuhan persetujuan pasangan",
        perlu_setuju, no="lulus",
        unknown_rule="RJ26",
        yes_detail="Konfirmasi persetujuan pasangan diperlukan; periksa bukti persetujuannya.",
        no_detail="Persetujuan pasangan ditandai tidak diperlukan; alasan tetap harus diperiksa.",
        unknown_detail="Belum diketahui apakah persetujuan pasangan diperlukan.",
    ))
    if perlu_setuju == YA:
        checks.append(_check(
            "RJ27", "Pihak dan kewenangan", "Persetujuan pasangan",
            _value(data, "pasangan_setuju"), no="rujuk_profesional",
            unknown_rule="RJ29",
            yes_detail="Persetujuan yang dinyatakan perlu tersedia.",
            no_detail="Persetujuan yang dinyatakan perlu belum tersedia.",
        ))
    return _finish("Akta Jual Beli", checks, can_draft=True)


def assess_kuasa(data: dict[str, Any]) -> dict[str, Any]:
    pengalihan = _value(data, "pengalihan")
    substitusi = _value(data, "substitusi")
    checks = [
        _check("RK09", "Pihak dan kewenangan", "Identitas pemberi kuasa", _value(data, "identitas_pemberi"),
               unknown_rule="RK10",
               no_detail="Identitas pemberi kuasa belum lengkap."),
        _check("RK11", "Pihak dan kewenangan", "Identitas penerima kuasa", _value(data, "identitas_penerima"),
               unknown_rule="RK12",
               no_detail="Identitas penerima kuasa belum lengkap."),
        _check("RK13", "Ruang lingkup", "Tujuan kuasa",
               YA if data.get("tujuan") in {"Dokumen", "Waris", "AJB"} else UNKNOWN,
               yes_detail=f"Tujuan kuasa dicatat: {data.get('tujuan', 'belum diketahui')}.",
               unknown_detail="Tujuan kuasa belum ditentukan.", unknown_rule="RK14"),
        _check("RK15", "Ruang lingkup", "Batas tindakan yang dikuasakan", _value(data, "lingkup"),
               unknown_rule="RK16",
               no_detail="Tindakan dan batas kuasa belum ditentukan."),
        _check("RK17", "Bukti dan dokumen", "Objek kuasa dapat diidentifikasi", _value(data, "objek_jelas"),
               unknown_rule="RK18",
               no_detail="Objek atau dokumen yang ditangani belum dapat diidentifikasi."),
        _check("RK21", "Ruang lingkup", "Masa berlaku dinyatakan", _value(data, "masa_berlaku"),
               unknown_rule="RK22",
               no_detail="Masa berlaku belum dinyatakan."),
        _check("RK19", "Risiko dan pengecualian", "Kuasa mencakup pengalihan hak", pengalihan,
               yes="rujuk_profesional", no="lulus",
               unknown_rule="RK20",
               yes_detail="Lingkup pengalihan hak perlu diperiksa profesional sebelum draf digunakan."),
        _check("RK23", "Risiko dan pengecualian", "Kuasa substitusi", substitusi,
               yes="perlu_verifikasi", no="lulus",
               yes_detail="Substitusi dinyatakan ada; batas dan kewenangannya perlu diperiksa."),
    ]
    return _finish(
        "Surat Kuasa", checks,
        can_draft=(pengalihan == TIDAK and substitusi == TIDAK),
        notes=["Keluaran tetap berupa draf dan tidak membuktikan kewenangan hukum."],
    )


def assess_lintas(data: dict[str, Any]) -> dict[str, Any]:
    selected = list(dict.fromkeys(data.get("layanan", [])))
    relation = str(data.get("hubungan", UNKNOWN))
    checks = [
        _check("RO28", "Ruang lingkup", "Layanan yang dipilih",
               YA if len(selected) >= 2 else TIDAK,
               no="perlu_verifikasi",
               yes_detail="Layanan yang akan disusun berurutan: " + " → ".join(selected) + ".",
               no_detail="Pilih setidaknya dua layanan yang benar-benar terkait."),
        _check("RO18", "Ruang lingkup", "Hubungan antar layanan",
               YA if relation != UNKNOWN else UNKNOWN,
               yes_detail=f"Hubungan perkara dicatat: {relation}.",
               unknown_detail="Tentukan apakah layanan saling bergantung atau merupakan perkara terpisah."),
        _check("RO14", "Bukti dan dokumen", "Keluaran tahap sebelumnya tersedia",
               _value(data, "keluaran_sebelumnya"),
               unknown_rule="RO15",
               no_detail="Dokumen atau keluaran dari tahap sebelumnya belum tersedia."),
        _check("RO16", "Risiko dan pengecualian", "Satu berkas atau beberapa berkas",
               _value(data, "satu_perkara"),
               no="perlu_verifikasi",
               unknown_rule="RO17",
               no_detail="Layanan berada pada perkara terpisah; jangan gabungkan hasil tanpa mengaitkan bukti.",
               unknown_detail="Belum diketahui apakah layanan merujuk pada perkara yang sama."),
    ]
    ordered = selected
    notes = []
    if relation == "waris_ke_balik_nama":
        ordered = [x for x in ["Pewarisan", "Balik Nama"] if x in selected]
        notes.append("Urutan ini adalah ketergantungan kerja yang diajukan pengguna, bukan putusan hukum.")
    elif relation == "jual_beli_ke_pendaftaran":
        ordered = [x for x in ["Akta Jual Beli", "Balik Nama"] if x in selected]
        notes.append("Periksa dokumen dan syarat transaksi secara mandiri sebelum pendaftaran.")
    elif relation == "tidak_terkait":
        notes.append("Jaga hasil tiap layanan tetap terpisah; jangan gabungkan fakta lintas perkara.")
    elif relation == "kuasa_pendukung":
        ordered = [x for x in selected if x != "Surat Kuasa"] + (
            ["Surat Kuasa"] if "Surat Kuasa" in selected else []
        )
        notes.append("Surat kuasa diperlakukan sebagai dokumen pendukung, bukan prasyarat universal.")
    else:
        checks.append({
            "aturan": "RO18", "tahap": "Risiko dan pengecualian",
            "nama": "Ketergantungan belum dipetakan", "hasil": "perlu_verifikasi",
            "detail": "Jangan menetapkan urutan layanan sebelum hubungan faktualnya diketahui.",
        })
    return _finish("Lintas Layanan", checks, notes=notes) | {"urutan_usulan": ordered}


def clean_data(task: str, data: dict[str, Any] | None = None) -> dict[str, Any]:
    """Data simulasi ketika semua fakta yang menghambat dapat dipenuhi."""
    base = dict(data or {})
    if task == "ajb":
        base.update({
            "pihak": YA, "penjual_pemilik": YA, "sertifikat": YA,
            "objek_cocok": YA, "pajak": YA, "sengketa": TIDAK,
            "objek_warisan": YA, "warisan_selesai": YA,
            "persetujuan_diperlukan": YA, "pasangan_setuju": YA, "ppat": YA,
            "hak_tanggungan": YA, "bphtb": YA, "pph": YA,
            "ppat_wilayah": YA, "ppat_benturan": YA,
        })
    elif task == "balik_nama":
        base.update({
            "alasan": base.get("alasan") if base.get("alasan") not in (None, "", UNKNOWN) else "Jual beli",
            "identitas": YA, "dokumen_dasar": YA, "sertifikat": YA,
            "objek_cocok": YA, "pajak": YA, "blokir": TIDAK,
            "sengketa": TIDAK, "warisan_selesai": YA,
        })
    elif task == "kuasa":
        base.update({
            "identitas_pemberi": YA, "identitas_penerima": YA,
            "tujuan": base.get("tujuan") if base.get("tujuan") in {"Dokumen", "Waris", "AJB"} else "Dokumen",
            "lingkup": YA, "objek_jelas": YA, "masa_berlaku": YA,
            "pengalihan": TIDAK, "substitusi": TIDAK,
        })
    elif task == "lintas":
        selected = list(base.get("layanan") or [])
        if len(selected) < 2:
            selected = ["Pewarisan", "Balik Nama"]
        base.update({
            "layanan": selected,
            "hubungan": base.get("hubungan") if base.get("hubungan") not in (None, "", UNKNOWN) else "tidak_terkait",
            "keluaran_sebelumnya": YA, "satu_perkara": YA,
        })
    return base


def assess(task: str, data: dict[str, Any]) -> dict[str, Any]:
    if task == "balik_nama":
        return assess_balik_nama(data)
    if task == "ajb":
        return assess_ajb(data)
    if task == "kuasa":
        return assess_kuasa(data)
    if task == "lintas":
        return assess_lintas(data)
    raise ValueError(f"Task tidak didukung: {task}")

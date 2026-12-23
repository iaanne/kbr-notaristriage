"""Form labels and demo defaults for the web interface."""

from functools import lru_cache
from typing import Literal

from case_facts import EXTRA_FIELDS, TRI, UNKNOWN
from data_kasus import TTL, semua_kasus
from dari_ontology import baca_perkara
from konten import TASKS, TASK_PROTOCOL
from ontology_model import NS, graph

TaskId = Literal["waris", "balik_nama", "ajb", "kuasa"]
TASK_BY_ID = {task["id"]: task for task in TASKS}
MAX_MONEY = 9_007_199_254_740_991

PATERNAL_SIBLINGS = {
    "saudara_perempuan_seayah": "Saudara perempuan seayah",
    "saudara_laki_laki_seayah": "Saudara laki-laki seayah",
}

HEIRS = (
    ("suami", "Suami", 1), ("istri", "Istri", 4), ("ibu", "Ibu", 1),
    ("ayah", "Ayah", 1), ("anak_laki_laki", "Anak laki-laki", 20),
    ("anak_perempuan", "Anak perempuan", 20), ("saudara_seibu", "Saudara seibu", 20),
    ("saudara_perempuan_kandung", "Saudara perempuan kandung", 20),
    ("saudara_laki_laki_kandung", "Saudara laki-laki kandung", 20),
    *((key, label, 20) for key, label in PATERNAL_SIBLINGS.items()),
    ("ahli_waris_pengganti", "Ahli waris pengganti", 20),
)

MONEY = (
    ("harta_kotor", "Harta kotor"), ("biaya_jenazah", "Biaya jenazah"),
    ("hutang", "Utang pewaris"), ("wasiat", "Nilai wasiat"),
)

REASONS = (UNKNOWN, "Jual beli", "Waris", "Hibah", "Tukar menukar", "Lelang", "Pemecahan", "Penggabungan")


def options(key, label, choices=TRI):
    return {"key": key, "label": label, "options": choices}


def integer(key, label, maximum, **extra):
    return {"key": key, "label": label, "max": maximum, **extra}


FORM_GROUPS = {
    "waris": (
        ("Harta dan wasiat", [
            *[integer(key, label, MAX_MONEY, unit="Rp") for key, label in MONEY],
            options("semua_ahli_waris_setuju_wasiat", "Semua ahli waris setuju dengan wasiat?"),
            options("wasiat_untuk_ahli_waris", "Penerima wasiat termasuk ahli waris?"),
        ]),
        ("Jumlah calon ahli waris", [
            integer(key, label, maximum, parent="ahli_waris") for key, label, maximum in HEIRS
        ]),
        ("Kelengkapan fakta", [
            options("ada_sengketa", "Ada sengketa?"),
            options("fakta_lengkap", "Fakta perkara sudah lengkap?"),
        ]),
    ),
    "balik_nama": (
        ("Peralihan hak dan dokumen", [
            options("alasan", "Alasan peralihan", REASONS),
            options("identitas", "Identitas pihak lengkap?"),
            options("dokumen_dasar", "Dokumen dasar peralihan tersedia?"),
            options("sertifikat", "Sertifikat tersedia?"),
            options("objek_cocok", "Data objek sesuai?"),
        ]),
        ("Pajak dan status objek", [
            options("pajak", "Kewajiban pajak sudah dipenuhi?"),
            options("blokir", "Objek diblokir atau disita?"),
            options("sengketa", "Ada sengketa?"),
            options("warisan_selesai", "Hak waris sudah diselesaikan?"),
        ]),
    ),
    "ajb": (
        ("Pihak, objek, dan pajak", [
            options("pihak", "Identitas dan data pihak lengkap?"),
            options("penjual_pemilik", "Penjual tercatat sebagai pemilik?"),
            options("sertifikat", "Sertifikat atau bukti hak tersedia?"),
            options("objek_cocok", "Data objek sesuai?"),
            options("pajak", "Kewajiban pajak sudah dipenuhi?"),
            options("bphtb", "Pemenuhan BPHTB sudah diperiksa jika terutang?"),
            options("pph", "Pemenuhan PPh pengalihan sudah diperiksa jika terutang?"),
        ]),
        ("Status objek, persetujuan, dan PPAT", [
            options("blokir", "Objek diblokir atau disita?"),
            options("sengketa", "Objek dalam sengketa?"),
            options("objek_warisan", "Objek berasal dari warisan?"),
            options("warisan_selesai", "Hak waris atas objek sudah diselesaikan?"),
            options("persetujuan_diperlukan", "Persetujuan pasangan diperlukan?"),
            options("pasangan_setuju", "Persetujuan pasangan tersedia?"),
            options("ppat", "Kewenangan atau keterlibatan PPAT sudah dipastikan?"),
            options("hak_tanggungan", "Objek bebas hak tanggungan atau beban?"),
            options("ppat_wilayah", "Objek dalam wilayah kerja PPAT?"),
            options("ppat_benturan", "PPAT bebas benturan kepentingan?"),
        ]),
    ),
    "kuasa": (
        ("Pemberi, penerima, dan tujuan", [
            options("identitas_pemberi", "Identitas pemberi kuasa lengkap?"),
            options("identitas_penerima", "Identitas penerima kuasa lengkap?"),
            options("tujuan", "Tujuan kuasa", (UNKNOWN, "Dokumen", "Waris", "AJB")),
            options("lingkup", "Tindakan dan batas kuasa dinyatakan?"),
        ]),
        ("Objek, masa berlaku, dan lingkup", [
            options("objek_jelas", "Objek atau dokumen dapat diidentifikasi?"),
            options("masa_berlaku", "Masa berlaku dinyatakan?"),
            options("pengalihan", "Lingkup mencakup pengalihan hak?"),
            options("substitusi", "Kuasa substitusi diberikan?"),
        ]),
    ),
}

DEMO_DEFAULTS = {
    "perkara_balikNama_1": {"alasan": "Jual beli", "sertifikat": "Ya"},
    "perkara_AJB_1": {
        "pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya", "sengketa": "Tidak",
        "objek_warisan": "Ya", "warisan_selesai": "Ya", "persetujuan_diperlukan": "Ya",
        "pasangan_setuju": "Ya", "ppat": "Ya",
    },
    "perkara_kuasa_1": {"lingkup": "Ya", "pengalihan": "Ya", "substitusi": "Tidak", "tujuan": "AJB"},
}


def groups(task):
    return (*FORM_GROUPS[task], ("Fakta hukum dan bukti tambahan", [
        options(key, label, choices) for key, label, choices in EXTRA_FIELDS[task]
    ]))


def demo_facts(task, case_id):
    if task != "waris":
        return DEMO_DEFAULTS[case_id]
    case = baca_perkara(str(TTL), case_id)
    for key in PATERNAL_SIBLINGS:
        case["ahli_waris"].setdefault(key, 0)
    for key in ("ada_sengketa", "fakta_lengkap", "semua_ahli_waris_setuju_wasiat", "wasiat_untuk_ahli_waris"):
        value = case[key]
        case[key] = {True: "Ya", False: "Tidak", "ya": "Ya", "tidak": "Tidak"}.get(value, UNKNOWN)
    g = graph()
    individual = NS[case_id]
    properties = {"harta_kotor": "hartaKotor", "biaya_jenazah": "biayaJenazah",
                  "hutang": "hutangPewaris", "wasiat": "nilaiWasiat"}
    for key, prop in properties.items():
        amount = g.value(individual, NS[prop])
        if amount is not None:
            case[key] = int(amount.toPython())
        elif key == "wasiat" and (individual, NS.nilaiAdaWasiat, NS.nilai_tidak) in g:
            case[key] = 0
        else:
            del case[key]
    for key, prop in {"dokumen_lengkap": "nilaiDokumenLengkap",
                      "harta_bersama_dipisah": "nilaiHartaBersamaDipisah",
                      "calon_lain": "nilaiCalonDiLuarCakupan",
                      "wasiat_jelas": "nilaiWasiatJelas"}.items():
        case[key] = {NS.nilai_ya: "Ya", NS.nilai_tidak: "Tidak"}.get(
            g.value(individual, NS[prop]), UNKNOWN,
        )
    case["rezim"] = "KHI" if case["rezim"] == "KHI" else UNKNOWN
    return case


@lru_cache(maxsize=1)
def catalog():
    cases = semua_kasus()
    return [{
        **task,
        "protocol": TASK_PROTOCOL.get(task["id"]),
        "groups": [{"title": title, "fields": fields} for title, fields in groups(task["id"])],
        "cases": [{"id": f'baru_{task["id"]}', "title": "Kasus baru", "description": "", "facts": {}}] + [
            {"id": case_id, "title": cases[case_id]["judul"], "description": cases[case_id]["deskripsi"],
             "facts": demo_facts(task["id"], case_id)}
            for case_id in task["contoh"]
        ],
    } for task in TASKS]


def validate_facts(task, facts):
    """Validate the form without filling unknown numeric facts with zero."""
    clean = {}
    for _, fields in groups(task):
        for field in fields:
            key = field["key"]
            parent = field.get("parent")
            source = facts.get(parent, {}) if parent else facts
            if not isinstance(source, dict):
                raise ValueError("Jumlah calon ahli waris harus diisi dengan angka.")
            if "options" in field:
                value = source.get(key, UNKNOWN)
                valid = value in field["options"]
            else:
                # Forms from before the sibling fields were split omit these keys.
                value = source.get(key, 0 if key in PATERNAL_SIBLINGS else None)
                if not parent and value in ("", None):
                    continue
                valid = type(value) is int and 0 <= value <= field["max"]
            if not valid:
                raise ValueError(f'Periksa isian “{field["label"]}”.')
            target = clean.setdefault(parent, {}) if parent else clean
            target[key] = value
    return clean

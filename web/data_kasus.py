"""Menyiapkan data kasus untuk UI dari Turtle, pembagi, dan snapshot penalaran."""
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path

import rdflib
from rdflib.namespace import OWL, RDF, RDFS

ROOT = Path(__file__).resolve().parents[1]
TTL = ROOT / "ontology" / "legalisasi-dokumen.ttl"
SNAPSHOT = Path(__file__).resolve().parent / "reasoning_demo.json"
NS = rdflib.Namespace("https://example.org/kbr/legalisasi-dokumen#")

sys.path.insert(0, str(ROOT / "demo"))
import dari_ontology  # noqa: E402
import pembagi  # noqa: E402

TITLES = {
    "perkara_waris_1": "Waris 1: istri, ibu, ayah, satu anak laki-laki, satu anak perempuan",
    "perkara_waris_2": "Waris 2: suami, ibu, ayah, dua anak perempuan (aul)",
    "perkara_waris_3": "Waris 3: ibu dan ahli waris pengganti (fakta belum lengkap)",
    "perkara_balikNama_1": "Balik nama karena jual beli",
    "perkara_AJB_1": "Akta Jual Beli oleh PPAT",
    "perkara_kuasa_1": "Surat kuasa untuk pengalihan hak",
}

DESKRIPSI = {
    "perkara_waris_1": "Pewaris meninggalkan istri, ibu, ayah, seorang anak laki-laki, dan seorang anak perempuan. Harta kotor Rp600 juta, biaya jenazah Rp5 juta, utang Rp10 juta.",
    "perkara_waris_2": "Pewaris meninggalkan suami, ibu, ayah, dan dua anak perempuan. Bagian tetap berjumlah 30/24, sehingga berlaku aul.",
    "perkara_waris_3": "Pewaris meninggalkan ibu dan seorang ahli waris pengganti. Fakta harta dan data ahli waris belum lengkap, jadi perhitungan ditahan.",
    "perkara_balikNama_1": "Balik nama karena jual beli. Sertifikat tersedia, tetapi status pajak belum diketahui.",
    "perkara_AJB_1": "Pembuatan AJB oleh PPAT. Pihak sudah lengkap, sertifikat ada, tetapi status pajak belum diketahui.",
    "perkara_kuasa_1": "Surat kuasa dengan lingkup pengalihan hak. Perlu pemeriksaan notaris atau PPAT.",
}

LAYANAN = {
    "layanan_waris": "Pewarisan",
    "layanan_balikNama": "Balik nama hak atas tanah",
    "layanan_AJB": "Akta Jual Beli oleh PPAT",
    "layanan_suratKuasa": "Surat kuasa notariil",
}

REZIM = {
    "rezim_KHI": "KHI",
    "rezim_BW": "KUHPerdata",
    "rezim_adat": "Hukum adat",
}

NILAI = {
    "nilai_ya": "Ya",
    "nilai_tidak": "Tidak",
    "nilai_belumDiketahui": "Belum diketahui",
}

STATUS = {
    "status_perluVerifikasi": "Perlu verifikasi",
    "status_dokumenBelumLengkap": "Dokumen belum lengkap",
    "status_siapDiperiksaProfesional": "Siap diperiksa profesional",
    "status_rujukProfesional": "Rujuk profesional",
    "status_tidakDiketahui": "Tidak diketahui",
    "status_aul": "Aul",
    "status_radd": "Radd",
    "status_pas": "Pas",
    "status_sisaAshabah": "Sisa untuk ashabah",
}

DOKUMEN = {
    "dok_aktaKematian": "Akta kematian",
    "dok_KK": "Kartu keluarga",
    "dok_SKW": "Surat keterangan waris",
    "dok_sertifikat": "Sertifikat tanah",
    "dok_buktiPajak": "Bukti pajak",
    "dok_AJB": "Akta Jual Beli",
    "dok_aktaHibah": "Akta hibah",
    "dok_risalahLelang": "Risalah lelang",
    "dok_aktaPemecahan": "Akta pemecahan",
    "dok_aktaPenggabungan": "Akta penggabungan",
    "dok_aktaTukarMenukar": "Akta tukar menukar",
    "dok_identitas": "Identitas",
    "dok_identitasAhliWaris": "Identitas ahli waris",
    "dok_dataObjek": "Data objek",
}

ALASAN = {
    "peralihan_jualBeli": "Jual beli",
    "peralihan_waris": "Waris",
    "peralihan_hibah": "Hibah",
    "peralihan_tukarMenukar": "Tukar menukar",
    "peralihan_lelang": "Lelang",
    "peralihan_pemecahan": "Pemecahan",
    "peralihan_penggabungan": "Penggabungan",
    "peralihan_belumDiketahui": "Belum diketahui",
}

TUJUAN = {
    "tujuan_dokumen": "Pengurusan dokumen",
    "tujuan_waris": "Pengurusan waris",
    "tujuan_AJB": "Pengurusan AJB",
}

DOK_STATUS = {
    "dokumen_ada": "Ada",
    "dokumen_tidakAda": "Tidak ada",
    "dokumen_belumDiketahui": "Belum diketahui",
}

DATA_FACTS = [
    "jumlahAnakLakiLaki",
    "jumlahAnakPerempuan",
    "jumlahSaudaraSeibu",
    "jumlahSaudaraPerempuan",
    "hartaKotor",
    "biayaJenazah",
    "hutangPewaris",
    "nilaiWasiat",
]


def _lokal(node) -> str:
    if node is None:
        return ""
    return str(node).split("#")[-1]


def _label(g, node) -> str:
    if node is None:
        return ""
    lbl = g.value(node, RDFS.label)
    if lbl is not None:
        return str(lbl)
    return _lokal(node).replace("_", " ")


def _muat() -> rdflib.Graph:
    g = rdflib.Graph()
    g.parse(TTL, format="turtle")
    return g


@lru_cache(maxsize=1)
def _snapshot() -> dict:
    return json.loads(SNAPSHOT.read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def semua_kasus() -> dict[str, dict]:
    g = _muat()
    snap = _snapshot()
    hasil = {}
    for kid, meta in snap.items():
        subj = NS[kid]
        layanan = _lokal(g.value(subj, NS.memintaLayanan))
        rezim = _lokal(g.value(subj, NS.memakaiRezim))

        fakta = []
        for prop in g.subjects(RDF.type, OWL.ObjectProperty):
            if g.value(prop, RDFS.range) != NS.NilaiFakta:
                continue
            val = g.value(subj, prop)
            if val is None:
                continue
            fakta.append({
                "fakta": _label(g, prop),
                "nilai": NILAI.get(_lokal(val), _label(g, val)),
            })
        for name in DATA_FACTS:
            val = g.value(subj, NS[name])
            if val is None:
                continue
            fakta.append({
                "fakta": _label(g, NS[name]),
                "nilai": f"{val.toPython():,}".replace(",", ".") if isinstance(val.toPython(), (int, float)) else str(val),
            })
        fakta.sort(key=lambda x: x["fakta"])

        dokumen = []
        for d in g.objects(subj, NS.memilikiDokumen):
            st = g.value(d, NS.statusDokumen)
            dokumen.append({
                "dokumen": DOKUMEN.get(_lokal(d), _label(g, d)),
                "status": DOK_STATUS.get(_lokal(st), _label(g, st)),
            })
        dokumen.sort(key=lambda x: x["dokumen"])

        aturan = []
        for rid in meta.get("aturan", []):
            r = NS[rid]
            aturan.append({
                "kode": str(g.value(r, NS.kodeAturan) or rid.replace("aturan_", "")),
                "label": _label(g, r).split(" - ", 1)[-1],
                "sumber": str(g.value(r, NS.sumberPasal) or ""),
                "validasi": str(g.value(r, NS.statusValidasi) or ""),
            })

        waris = None
        if layanan == "layanan_waris":
            waris = pembagi.hitung(dari_ontology.baca_perkara(str(TTL), kid))

        alasan = _lokal(g.value(subj, NS.alasanPeralihan))
        tujuan = _lokal(g.value(subj, NS.tujuanKuasa))

        hasil[kid] = {
            "id": kid,
            "judul": TITLES.get(kid, kid),
            "alasan": ALASAN.get(alasan, alasan.replace("_", " ")),
            "tujuan": TUJUAN.get(tujuan, tujuan.replace("_", " ")),
            "deskripsi": DESKRIPSI.get(kid, ""),
            "layanan": LAYANAN.get(layanan, layanan),
            "rezim": REZIM.get(rezim, rezim),
            "status": [STATUS.get(s, s) for s in meta.get("status", [])],
            "hitung": STATUS.get(meta.get("hitung"), "") if meta.get("hitung") else "",
            "fakta": fakta,
            "dokumen": dokumen,
            "aturan": aturan,
            "waris": waris,
        }
    return hasil

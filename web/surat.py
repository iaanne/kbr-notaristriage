"""Generator draf surat dari data kasus. Semua keluaran adalah draf."""
from __future__ import annotations

from io import BytesIO
from typing import Any


def _fakta(kasus: dict, label: str, default: str = "-") -> str:
    for f in kasus.get("fakta", []):
        if f["fakta"] == label:
            return str(f["nilai"])
    return default


def _dokumen(kasus: dict) -> list[str]:
    return [f'{d["dokumen"]} ({d["status"]})' for d in kasus.get("dokumen", [])]


def _rp(x) -> str:
    return "Rp " + f"{float(x):,.0f}".replace(",", ".")


def _kop() -> str:
    return (
        "Draf untuk diperiksa notaris / PPAT\n"
        "Bukan akta final\n"
        "Dokumen ini dihasilkan dari knowledge base dan belum mempunyai kekuatan hukum.\n"
    )


def surat_kuasa(kasus: dict) -> str:
    tujuan = kasus.get("tujuan") or _fakta(kasus, "tujuan kuasa", "pengurusan dokumen")
    tujuan_kalimat = tujuan[:1].lower() + tujuan[1:]
    pengalihan = kasus.get("pengalihan", _fakta(kasus, "lingkup pengalihan hak", "Tidak"))
    substitusi = kasus.get("substitusi", _fakta(kasus, "substitusi kuasa", "Tidak"))
    baris_pengalihan = (
        "Mengurus, menandatangani, dan melakukan tindakan yang diperlukan untuk pengalihan hak, "
        "sepanjang tidak bertentangan dengan ketentuan hukum dan wajib ditinjau notaris atau PPAT."
        if pengalihan == "Ya"
        else "Mengurus dokumen dan tindakan administratif yang diperlukan, tanpa kewenangan mengalihkan hak."
    )
    hak_substitusi = "dengan hak substitusi" if substitusi == "Ya" else "tanpa hak substitusi"
    return f"""{_kop()}
Surat Kuasa

Nomor: [NOMOR AKTA / NOMOR DRAF]

Yang bertanda tangan di bawah ini:
Nama            : [NAMA PEMBERI KUASA]
NIK             : [NIK PEMBERI KUASA]
Alamat          : [ALAMAT PEMBERI KUASA]

Dalam hal ini bertindak untuk dan atas nama diri sendiri, selanjutnya disebut PEMBERI KUASA.

Dengan ini memilih tempat tinggal hukum di [ALAMAT DOMISILI HUKUM] dan menerangkan memberi kuasa kepada:
Nama            : [NAMA PENERIMA KUASA]
NIK             : [NIK PENERIMA KUASA]
Alamat          : [ALAMAT PENERIMA KUASA]

Selanjutnya disebut PENERIMA KUASA.

PENERIMA KUASA diberi kewenangan untuk dan atas nama PEMBERI KUASA:
1. Mengurus kepentingan PEMBERI KUASA dalam rangka {tujuan_kalimat}.
2. {baris_pengalihan}
3. Menghadap pihak yang berwenang, menyerahkan dan menerima dokumen, serta menandatangani surat atau formulir yang diperlukan sepanjang berkaitan dengan lingkup kuasa ini.
4. Melakukan tindakan lain yang secara wajar diperlukan untuk menyelesaikan urusan tersebut, dengan tetap memperhatikan batas kewenangan dalam surat kuasa ini.

Kuasa ini diberikan {hak_substitusi}.

Kuasa ini berlaku sejak [TANGGAL MULAI] sampai [TANGGAL BERAKHIR] atau sampai urusan selesai.

PEMBERI KUASA menyatakan bahwa pemberian kuasa ini dilakukan secara sadar, tanpa paksaan, dan untuk kepentingan yang sah.

Dibuat di [KOTA], pada tanggal [TANGGAL].

Pemberi kuasa                         Penerima kuasa

[NAMA PEMBERI KUASA]                  [NAMA PENERIMA KUASA]


Catatan untuk pemeriksa:
- Kuasa untuk mengalihkan hak memerlukan kuasa khusus dan pemeriksaan notaris atau PPAT.
- Draf ini belum memuat data identitas nyata.
- Isi, batas kewenangan, dan jangka waktu wajib ditinjau sebelum ditandatangani.
"""


def surat_keterangan_waris(kasus: dict, hasil: dict | None) -> str:
    if not hasil or hasil.get("status") not in {"pas", "aul", "radd"}:
        return f"""{_kop()}
Surat Keterangan Waris (Draf)

Perhitungan belum dapat dibuat karena:
{chr(10).join("- " + a for a in (hasil or {}).get("alasan", ["Data waris belum lengkap."]))}

Lengkapi data ahli waris, harta, utang, dan dokumen terlebih dahulu.
"""
    t = hasil["tirkah"]
    baris = []
    for b in hasil["bagian"]:
        baris.append(
            f"- [NAMA AHLI WARIS] — {b['ahli'].replace('_', ' ').title()} — {b['bagian']} — {b['dasar']}"
        )
    return f"""{_kop()}
Surat Keterangan Waris (Draf)

Yang bertanda tangan di bawah ini:
Nama            : [NAMA PEMOHON]
NIK             : [NIK PEMOHON]
Alamat          : [ALAMAT PEMOHON]

Menerangkan bahwa:
Nama pewaris    : [NAMA PEWARIS]
NIK             : [NIK PEWARIS]
Tanggal meninggal: [TANGGAL MENINGGAL]
Alamat          : [ALAMAT PEWARIS]

Telah meninggal dunia dan meninggalkan ahli waris sebagai berikut:
{chr(10).join(baris)}

Perhitungan harta warisan:
Harta kotor     : {_rp(t['harta_kotor'])}
Biaya jenazah   : {_rp(t['biaya_jenazah'])}
Utang           : {_rp(t['hutang'])}
Tirkah          : {_rp(t['tirkah'])}
Batas wasiat    : {_rp(t['batas_wasiat'])}
Wasiat berlaku  : {_rp(t['wasiat_berlaku'])}
Tirkah bersih   : {_rp(t['tirkah_bersih'])}

Status perhitungan: {hasil['status']}
Asal masalah      : {hasil['asal_masalah']}
Penyebut akhir    : {hasil.get('penyebut_akhir', '-')}

Surat keterangan ini dibuat untuk keperluan [TUJUAN SURAT] dan bukan merupakan penetapan pengadilan.

Dibuat di [KOTA], pada tanggal [TANGGAL].

Yang menerangkan,

[NAMA DAN JABATAN]


Catatan untuk pemeriksa:
- Surat keterangan waris harus diterbitkan oleh pejabat yang berwenang.
- Draf ini belum memuat data identitas nyata.
- Bagian waris wajib diverifikasi terhadap dokumen dan keadaan keluarga.
"""


def surat_balik_nama(kasus: dict) -> str:
    alasan = kasus.get("alasan") or _fakta(kasus, "alasan peralihan", "Jual beli")
    dok = "\n".join(f"- {d}" for d in _dokumen(kasus)) or "- [DOKUMEN BELUM TERCATAT]"
    return f"""{_kop()}
Surat Permohonan Balik Nama Hak Atas Tanah

Kepada:
Kantor Pertanahan [KABUPATEN/KOTA]
di [ALAMAT KANTOR]

Yang bertanda tangan di bawah ini:
Nama            : [NAMA PEMOHON]
NIK             : [NIK PEMOHON]
Alamat          : [ALAMAT PEMOHON]

Dengan ini mengajukan permohonan balik nama hak atas tanah dengan data sebagai berikut:
Nomor sertifikat: [NOMOR SERTIFIKAT]
Jenis hak       : [JENIS HAK]
Luas            : [LUAS] m2
Lokasi          : [LOKASI TANAH]
Alasan peralihan: {alasan}

Dokumen yang dilampirkan:
{dok}

Pemohon menyatakan bahwa data yang disampaikan benar dan bersedia memenuhi pemeriksaan serta kekurangan dokumen yang diminta oleh Kantor Pertanahan.

Dibuat di [KOTA], pada tanggal [TANGGAL].

Pemohon,

[NAMA PEMOHON]


Catatan untuk pemeriksa:
- Draf ini belum memuat data objek dan identitas nyata.
- Kelengkapan dokumen dan status pajak wajib diperiksa sebelum diajukan.
- Jika ada sengketa, blokir, atau sita, permohonan ditahan dan dirujuk ke profesional.
"""


def surat_ajb(data: dict) -> str:
    def nilai(key: str) -> str:
        return str(data.get(key, "Belum diketahui"))

    return f"""{_kop()}
Akta Jual Beli (Draf)

Nomor: [NOMOR AKTA / NOMOR DRAF]

Pada hari ini, [HARI], tanggal [TANGGAL], bertempat di [KOTA], di hadapan
[NAMA PPAT], PPAT di [WILAYAH KERJA], telah disiapkan draf Akta Jual Beli
antara:

PENJUAL
Nama            : [NAMA PENJUAL]
NIK             : [NIK PENJUAL]
Alamat          : [ALAMAT PENJUAL]

PEMBELI
Nama            : [NAMA PEMBELI]
NIK             : [NIK PEMBELI]
Alamat          : [ALAMAT PEMBELI]

Objek jual beli:
Jenis hak       : [HAK / SHM / SHGB / LAINNYA]
Nomor sertifikat: [NOMOR SERTIFIKAT]
Luas            : [LUAS TANAH]
Alamat objek    : [ALAMAT OBJEK]

Harga jual beli : [HARGA JUAL BELI]
Cara pembayaran : [TUNAI / TRANSFER / LAINNYA]

Pernyataan dan pemeriksaan awal:
1. Identitas dan data pihak: {nilai("pihak")}.
2. Penjual tercatat sebagai pemilik: {nilai("penjual_pemilik")}.
3. Sertifikat atau bukti hak tersedia: {nilai("sertifikat")}.
4. Data objek sesuai: {nilai("objek_cocok")}.
5. Status kewajiban pajak: {nilai("pajak")}.
6. BPHTB: {nilai("bphtb")}.
7. PPh pengalihan: {nilai("pph")}.
8. Objek dalam sengketa: {nilai("sengketa")}.
9. Objek berasal dari warisan: {nilai("objek_warisan")}.
10. Hak waris sudah diselesaikan: {nilai("warisan_selesai")}.
11. Persetujuan pasangan diperlukan: {nilai("persetujuan_diperlukan")}.
12. Persetujuan pasangan tersedia: {nilai("pasangan_setuju")}.
13. Objek bebas hak tanggungan atau beban: {nilai("hak_tanggungan")}.
14. Kewenangan atau keterlibatan PPAT: {nilai("ppat")}.
15. Objek dalam wilayah kerja PPAT: {nilai("ppat_wilayah")}.
16. PPAT bebas benturan kepentingan: {nilai("ppat_benturan")}.

Ketentuan:
1. Penjual menyatakan berhak dan berwenang menjual objek tersebut.
2. Pembeli menyatakan telah memeriksa objek dan menerima keadaannya.
3. Para pihak menyatakan tidak ada paksaan dalam membuat akta ini.
4. Pajak dan biaya yang timbul menjadi beban para pihak sesuai kesepakatan.
5. Draf ini belum merupakan akta final dan belum mempunyai kekuatan hukum.

Dibuat di [KOTA], pada tanggal [TANGGAL].

Penjual                              Pembeli

[NAMA PENJUAL]                       [NAMA PEMBELI]


PPAT

[NAMA PPAT]
"""


def docx_bytes(teks: str, judul: str = "Draf Surat") -> bytes:
    from docx import Document
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    doc = Document()
    from docx.shared import Pt
    normal = doc.styles['Normal']
    normal.font.name = 'Times New Roman'
    normal.font.size = Pt(12)
    for style_name in ('Title', 'Heading 1', 'Heading 2'):
        try:
            doc.styles[style_name].font.name = 'Times New Roman'
        except KeyError:
            pass
    doc.add_heading(judul, level=0)
    for line in teks.splitlines():
        if not line.strip():
            doc.add_paragraph("")
            continue
        if line.isupper() and len(line) < 60:
            p = doc.add_paragraph()
            run = p.add_run(line)
            run.bold = True
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        else:
            doc.add_paragraph(line)
    buf = BytesIO()
    doc.save(buf)
    return buf.getvalue()

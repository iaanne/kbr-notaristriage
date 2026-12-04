# NOTEXPERT · Mother of Law

Knowledge base dan sistem pakar untuk legalisasi dokumen: pewarisan, balik nama
hak atas tanah, Akta Jual Beli oleh PPAT, dan surat kuasa notariil.

Web memakai palet 60% parchment #F0E7D5, 30% hijau hukum #1F4D36, dan
10% emas #B08A46: navbar parchment dengan garis tipis, latar parchment
dengan sentuhan emas, aksen hijau, serta hero Themis/Lady Justice duotone
hijau dan tipografi Times New Roman.

## Fitur

- Ontology OWL 2 DL SROIQ(D) dengan 200 aturan SWRL dan 10 modul LKIF-Core.
- Pembagi waris KHI dengan pecahan eksak: tirkah, wasiat, aul, radd, asul masalah.
- Tiga rezim ditampilkan eksplisit. KHI dihitung; BW dan adat ditandai rujuk profesional.
- Task non-waris memakai enam gerbang pemeriksaan, hitungan fakta, simulasi
  perbaikan, jejak alasan dengan sumber aturan, dan penahanan otomatis untuk data
  tidak lengkap atau risiko yang perlu profesional.
- Pemeriksaan AJB mencakup hak tanggungan, BPHTB, PPh, wilayah kerja PPAT, dan
  benturan kepentingan PPAT. Laporan kesiapan selalu tampil, sedangkan draf AJB
  hanya dibuka jika enam gerbang lulus.
- Panel perbandingan membandingkan evaluator Python dengan snapshot Pellet 2.2.0
  untuk kasus demo AJB.
- UI dua mode: KLIEN untuk layanan, PAKAR untuk audit aturan dan ontology.
- Generator draf surat kuasa, surat keterangan waris, permohonan balik nama, dan
  Akta Jual Beli setelah pemeriksaan AJB lulus.
- Eksplorasi ontology, tabel aturan SWRL, rumus, competency question, dan glosarium.

## Jalankan

```bash
streamlit run web/app.py --server.port 8502
```

Buka `http://127.0.0.1:8502`.

Jalankan semua uji:

```bash
python3 -m pytest -q
```

Form interaktif memakai alur pemeriksaan Python dan kalkulator waris. Aturan SWRL
dimodelkan untuk audit, tetapi belum dijalankan langsung pada setiap kiriman form.
Semua aturan masih draf dan belum divalidasi ahli hukum.

## Struktur

```text
ontology/legalisasi-dokumen.ttl   T-Box, R-Box, A-Box dalam satu Turtle
ontology/external/lkif/           10 modul LKIF-Core
ontology/catalog-v001.xml         katalog impor LKIF untuk Protege
demo/pembagi.py                   mesin pecahan dan pembagian waris
demo/dari_ontology.py             pembaca fakta Turtle untuk pembagi
demo/uji-inference-mini.ttl       uji penalaran cepat 30 aturan, 1 kasus
web/app.py                        UI Streamlit
web/data_kasus.py                 data kasus untuk UI
web/ontology_model.py             pembaca metrik dan aturan
web/task_reasoning.py             alur pemeriksaan bertahap non-waris
web/konten.py                     task, CQ, protokol, rumus, glosarium
web/surat.py                      template surat dan ekspor docx
web/assets/themis-legal-green-tall.jpg  panel Themis vertikal, duotone hijau
tests/                            30 tes pembagi, alur task, dan struktur aturan
```

## Batasan

- Pembagi v0.1 menghitung keluarga inti KHI: pasangan, ibu, ayah, dan anak.
- Ahli waris lain, termasuk saudara, cucu, kakek/nenek, dan pengganti, ditahan
  dengan status perlu verifikasi sampai aturannya diuji.
- Seluruh 200 aturan berstatus draf dan perlu validasi ahli hukum. Pemeriksaan
  otomatis memvalidasi struktur, bukan kebenaran hukum materiil.
- Dari 200 kode aturan, 29 pasangan memiliki badan logika yang sama. Sebanyak
  24 pasangan juga memiliki kesimpulan identik. Jumlah 200 adalah jumlah kode,
  bukan jumlah aturan yang sepenuhnya unik. Aturan kembar masih perlu dipangkas
  atau diganti dengan pemeriksaan yang benar-benar berbeda.
- Evaluator form tidak mengeksekusi SWRL atau Pellet secara langsung. Label kode
  dalam jejak adalah rujukan aturan terkait, bukan bukti inferensi Pellet.
- `web/reasoning_demo.json` adalah snapshot terpisah yang dihasilkan dengan
  Pellet 2.2.0 atas ABox demo. Panel perbandingan Pellet memakai snapshot ini,
  bukan eksekusi live atas data form.
- Simulasi perbaikan hanya menunjukkan apa yang terjadi jika fakta penghambat
  dipenuhi. Simulasi tidak mengubah fakta form dan tidak membuka draf AJB.
- Surat yang dihasilkan adalah draf untuk diperiksa notaris atau PPAT.

## Kredit gambar

Foto patung Lady Justice (Themis/Justitia) di Civil Court, Melbourne, oleh
DP Singh Bhullar, CC BY-SA 4.0, Wikimedia Commons. Diolah menjadi duotone
hijau hukum dan halftone. Kredit wajib dipertahankan.

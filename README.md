# NOTEXPERT · Mother of Law

Knowledge base dan sistem pakar untuk legalisasi dokumen: pewarisan, balik nama
hak atas tanah, Akta Jual Beli oleh PPAT, dan surat kuasa notariil.

Web memakai palet 60% parchment #F0E7D5, 30% hijau hukum #1F4D36, dan
10% emas #B08A46: navbar parchment dengan garis tipis, latar parchment
dengan sentuhan emas, aksen hijau, serta hero Themis/Lady Justice duotone
hijau dan tipografi Times New Roman.

## Fitur

- Ontology OWL 2 DL SROIQ(D) dengan 213 aturan SWRL dan 10 modul LKIF-Core.
- Pembagi waris KHI dengan pecahan eksak: tirkah, wasiat, aul, radd, asul masalah.
- Tiga rezim ditampilkan eksplisit. KHI dihitung; BW dan adat ditandai rujuk profesional.
- Task non-waris memakai enam gerbang pemeriksaan, hitungan fakta, simulasi
  perbaikan, jejak alasan dengan sumber aturan, dan penahanan otomatis untuk data
  tidak lengkap atau risiko yang perlu profesional.
- Aturan SWRL AJB mencakup hak tanggungan, BPHTB, PPh, wilayah kerja PPAT, dan
  benturan kepentingan. Demo A-Box AJB dapat dijalankan langsung dengan Pellet
  dari Protégé.
- Form AJB mengirim fakta ke Pellet 2.2.0 yang dibundel dengan Protégé 5.2.0;
  hasil status dan aturan yang tampil berasal dari inferensi langsung.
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

Pemeriksaan form non-waris memakai Pellet secara langsung dengan modul SWRL
berdasarkan layanan. Kalkulator waris memakai pembagian pecahan eksak. Semua
aturan masih draf dan belum divalidasi ahli hukum.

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
web/task_reasoning.py             normalisasi nilai untuk simulasi perbaikan
web/pellet_runtime.py             adapter fakta form ke Pellet
web/java/PelletFormServer.java    runtime persisten Pellet dari Protégé 5.2.0
web/konten.py                     task, CQ, protokol, rumus, glosarium
web/surat.py                      template surat dan ekspor docx
web/assets/themis-legal-green-tall.jpg  panel Themis vertikal, duotone hijau
tests/                            tes pembagi, task, struktur ontology, dan Pellet
```

## Batasan

- Pembagi v0.1 menghitung keluarga inti KHI: pasangan, ibu, ayah, dan anak.
- Ahli waris lain, termasuk saudara, cucu, kakek/nenek, dan pengganti, ditahan
  dengan status perlu verifikasi sampai aturannya diuji.
- Seluruh 213 aturan berstatus draf dan perlu validasi ahli hukum. Pemeriksaan
  otomatis memvalidasi struktur, bukan kebenaran hukum materiil.
- Audit menemukan 29 pasangan aturan dengan badan logika sama; 24 pasangan juga
  memiliki kesimpulan status yang sama, tetapi setiap head tetap memiliki
  `terpicuAturan` berbeda sebagai jejak audit. Aturan tersebut dipertahankan
  agar identitas dan sumber aturan tetap dapat ditelusuri. Penambahan RK24
  menambahkan aturan kesiapan kuasa eksplisit yang sebelumnya belum tersedia.
- Graph utama memuat 11.947 triple dan 213 aturan SWRL. Kenaikan dari versi
  sebelumnya berasal dari aturan kesiapan surat kuasa RK24.
- Runtime menggunakan modul rule SWRL terkait layanan, bukan seluruh 213 rule
  sekaligus. Jumlah triple ontology tetap mencakup serialisasi RDF list dan
  metadata aturan; hitungan besar tidak berarti semua triple adalah konsep
  domain baru.
- Form AJB menjalankan aturan SWRL dengan Pellet 2.2.0 langsung pada ABox form.
  Runtime memerlukan instalasi lokal Protégé 5.2.0 di `~/Applications`, Java
  bawaan Protégé, `javac`, Maven untuk dependency Java yang belum ada, serta
  mengunduh dependency pertama kali ke cache pengguna.
- Balik nama, surat kuasa, dan lintas layanan mengirim fakta form ke modul SWRL
  terkait melalui runtime Pellet. Status siap hanya ditampilkan bila ontology
  benar-benar menginferensikannya; aturan yang belum memiliki aturan kesiapan
  eksplisit tetap berstatus perlu verifikasi.
- `web/reasoning_demo.json` tetap merupakan snapshot demo dan bukan sumber hasil
  form AJB.
- Untuk menjalankan aturan AJB langsung, buka `ontology/legalisasi-dokumen.ttl`
  di Protégé, pilih Pellet 2.2.0, lalu jalankan reasoner. Individu
  `perkara_AJB_1`, `perkara_AJB_lengkap_demo`, dan `perkara_AJB_beban_demo`
  memperlihatkan data belum lengkap, prasyarat lengkap, serta risiko beban.
- Simulasi perbaikan hanya menunjukkan apa yang terjadi jika fakta penghambat
  dipenuhi. Simulasi tidak mengubah fakta form dan tidak membuka draf AJB.
- Surat yang dihasilkan adalah draf untuk diperiksa notaris atau PPAT.

## Kredit gambar

Foto patung Lady Justice (Themis/Justitia) di Civil Court, Melbourne, oleh
DP Singh Bhullar, CC BY-SA 4.0, Wikimedia Commons. Diolah menjadi duotone
hijau hukum dan halftone. Kredit wajib dipertahankan.

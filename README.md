# NOTEXPERT · Mother of Law

Knowledge base dan sistem pakar untuk legalisasi dokumen: pewarisan, balik nama
hak atas tanah, Akta Jual Beli oleh PPAT, dan surat kuasa notariil.

Beranda React memakai palet Emerald Aurora dan permukaan kaca. Formulir, hasil penalaran, dan Generator Surat memakai latar statis yang selaras. Panduan antarmuka dan pemasangan Windows ada di [dokumentasi web](web/README.md).

## Empat task

- **Pewarisan KHI** menyaring cakupan keluarga inti, sengketa, bukti, fakta
  keluarga yang bertentangan, dan pemisahan harta bersama. Pellet dapat
  menyimpulkan bagian awal tertentu, tirkah, serta nominal wasiat yang dapat
  diperhitungkan melalui SWRL. Kalkulator pecahan akhir tetap terpisah;
  penafsiran ayah tanpa anak dan radd pasangan memerlukan telaah.
- **Balik nama** menentukan bukti yang relevan menurut dasar peralihan serta
  memeriksa asal warisan, kecocokan sertifikat, kelayakan pemohon, beban,
  sengketa, dan blokir atau sita.
- **AJB** menilai fakta pihak, objek, kelayakan pembeli, harta bersama dan
  persetujuan, pajak, beban, blokir atau sita, sengketa, dan ruang kerja PPAT.
- **Surat kuasa** menilai mandat umum atau khusus, kesesuaian tindakan,
  kewenangan, keberlakuan, pengalihan, substitusi, dan benturan kepentingan.

Web memiliki satu tampilan. Keempat form menampilkan status, kode SWRL yang
terpicu, penjelasan, dokumen yang diturunkan, serta sumber dan tindakan
korektif jika tersedia. Status siap berarti siap untuk ditinjau profesional.

## Status teknis

Proyek siap untuk demonstrasi akademik dalam cakupan kasus yang telah diuji.
Ontologi memiliki 13.713 triple, 237 aturan SWRL executable, 261 kode audit,
124 kelas lokal, 117 object property, dan 36 datatype property. Ekspresivitas
yang dilaporkan OWLAPI adalah SROIQ(D); profil OWL 2 DL dan konsistensi lulus.
Integrasi Pellet lokal lulus **34 tes kasus SWRL**, termasuk aturan saudara;
regresi penuh perlu dijalankan ulang setelah perubahan ini.

Runtime penalaran memerlukan Protégé **5.2.0** dengan library Pellet **2.2.0**;
tab demonstrasi mencakup **SWRLTab** dan **SPARQL Query 2.0.1**. Web memerlukan
Python 3, FastAPI, Node.js untuk build antarmuka, Java/Javac, serta instalasi Protégé 5.2.0 yang dapat
diakses secara lokal. Versi dependensi Python yang dipakai untuk suite akhir
dicatat di `requirements.txt`. Alur pemasangan runtime Java dirinci di
`web/README.md`.

Status akademik tersebut tidak menyatakan validasi hukum profesional. Semua
261 kode audit masih berstatus draf, seluruh 17 competency question tercatat
sebagian, dan penelaahan hukum pada paket khusus masih belum dilakukan.
Perkara di luar keluarga inti KHI serta isu radd pasangan, KHI 177, kelayakan
subjek hak, bukti pengecualian pertanahan, dan kuasa lanjutan perlu dirujuk.

## Jalankan

Jalankan antarmuka React dan server Python dari folder proyek. Untuk
Windows, ikuti [penyiapan Prot?g? dan Pellet](web/README.md) terlebih dahulu.

```powershell
python -m pip install -r requirements-web.txt
npm.cmd --prefix web/client ci
npm.cmd --prefix web/client run build
python -m uvicorn api:app --app-dir web --host 127.0.0.1 --port 8503
```

Buka `http://127.0.0.1:8503`, pilih layanan dan **Kasus baru** atau kasus contoh.
Isi fakta yang diketahui dan klik **Jalankan penalaran**. Buka jejak SWRL untuk
melihat kondisi dan dasar aturan yang memicu kesimpulan.

Untuk demonstrasi langsung, buka `ontology/legalisasi-dokumen.ttl` di Protégé
5.2.0 dengan Pellet 2.2.0. Lihat [panduan SPARQL](sparql/README.md) dan
[peta CQ](ONTOLOGY_ENGINEERING.md) untuk memilih kasus dan query.

```bash
python3 -m pytest -q
```

## Struktur

```text
ontology/legalisasi-dokumen.ttl   T-Box, R-Box, A-Box dalam satu Turtle
ontology/external/lkif/           10 modul LKIF-Core
ontology/catalog-v001.xml         katalog impor LKIF untuk Protege
demo/pembagi.py                   mesin pecahan dan pembagian waris
demo/dari_ontology.py             pembaca fakta Turtle untuk pembagi
demo/uji-inference-mini.ttl       uji penalaran cepat 30 aturan, 1 kasus
web/client/                       UI React dan TypeScript
web/api.py                        API web dan integrasi formulir
web/data_kasus.py                 data kasus untuk UI
web/ontology_model.py             pembaca metrik dan aturan
web/case_facts.py                 label dan nilai fakta dari form
web/task_reasoning.py             evaluator lama untuk regresi pembanding
web/pellet_runtime.py             adapter fakta form ke Pellet
web/java/PelletFormServer.java    server Java persisten memakai library Protégé/Pellet
web/konten.py                     task, CQ, protokol, rumus, glosarium
web/surat.py                      template surat dan ekspor docx
web/assets/themis-legal-green-tall.jpg  panel Themis vertikal, duotone hijau
tests/                            tes pembagi, alur task, struktur aturan, dan inferensi Pellet
```

## Batasan

- Ketentuan hukum, penerapannya pada kasus, dan draf dokumen masih memerlukan
  pemeriksaan praktisi. Dasar peralihan yang kompleks, kelayakan subjek untuk
  jenis hak, dan pengecualian kuasa memerlukan bukti dan penilaian tambahan.
- Kalkulator mencakup pasangan, ibu, ayah, dan anak. Kasus pengganti,
  saudara, penghalang yang dilaporkan, atau rezim lain dirujuk atau ditahan.
- Pellet menjalankan TBox/RBox seluruh impor dan semua SWRL. ABox form
  tetap terisolasi dari contoh; mode referensi graf penuh tersedia untuk regresi.
- Runtime web menggunakan Java/Javac dan instalasi Protégé 5.2.0 lokal.
  Draf di Generator Surat perlu diperiksa dan dilengkapi sebelum digunakan.

## Kredit gambar

Foto patung Lady Justice (Themis/Justitia) di Civil Court, Melbourne, oleh
DP Singh Bhullar, CC BY-SA 4.0, Wikimedia Commons. Diolah menjadi duotone
hijau hukum dan halftone. Kredit wajib dipertahankan.

Hasil audit terakhir, batas kemampuan dan matriks materi kuliah ada di
[LAPORAN_SEMANTIK_LANJUTAN.md](LAPORAN_SEMANTIK_LANJUTAN.md).


## Audit independen dan persiapan rilis

Lihat [paket validasi profesional](PAKET_VALIDASI_PROFESIONAL.md) untuk antrian
keputusan semantik, cakupan kasus kompleks dan formulir penelaah. Jalankan:

```bash
python demo/audit_release.py
```

Keluaran di `bukti-validasi/audit-independen/` memuat input/hasil aktual Pellet,
hash ontology, inventaris semua kode dan saksi kasus pada katalog tambahan.
Observasi radd pasangan tidak dihitung sebagai tes penerimaan yang lulus.
Generator memeriksa ulang fakta perkara yang sudah dikirim melalui Pellet;
perkara tertahan tidak dialihkan ke unduhan template demo yang sama.

Hasil fase terbaru ada di [laporan penutupan teknis](LAPORAN_PENUTUPAN_TEKNIS.md).
Contoh radd pasangan menampilkan alasan RA05 dan menahan pecahan akhir serta
draf. Bukti GUI, log, audit baru dan hasil browser ada di
`bukti-validasi/penutupan-teknis/`. Inventaris audit independen sebelumnya
tetap tersedia sebagai bukti baseline.

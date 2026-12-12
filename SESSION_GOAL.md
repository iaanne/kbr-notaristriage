# NOTEXPERT: checkpoint sesi

## Tujuan dan batas tetap

Empat task utama: **Pewarisan KHI, Balik Nama, AJB, Surat Kuasa**.
Ontology-first: fakta OWL/RDF → Java/Pellet 2.2.0 → SWRL → query/penjelasan web.
Protégé 5.2.0, SWRLTab, SPARQL Query 2.0.1 dan impor LKIF tetap digunakan.
Tidak ada task Lintas Layanan dan tidak memasang ulang Protégé 5.6.9. Pada saat
checkpoint teknis ditulis, perubahan belum di-commit atau dipush.
Hitungan akhir pecahan waris tetap kalkulator terpisah sesuai arsitektur awal;
itu tidak diklaim sebagai inferensi OWL atau validasi hukum menyeluruh.

## Kondisi awal yang diverifikasi

- Checkpoint sebelumnya: 224 SWRL, 248 kode, 12.269 triple, 123 kelas lokal,
  117 object property, 36 datatype property, 154 individu non-audit.
- Run awal 67 tes benar-benar lulus. Seluruh perubahan lokal sebelumnya
  dipertahankan. Snapshot ontology awal disimpan di direktori kerja agen.
- Riwayat lebih awal: 189 SWRL/213 kode sebelum pengayaan sesi terdahulu.
  Angka tersebut bukan target akhir yang dipaksakan.

## Perubahan dan bukti selesai

- [x] Audit seluruh aturan/kode dengan inventaris sumber dan kondisi.
- [x] RT02 mengurangi nominal wasiat hasil inferensi. RT01 menurunkan batas
  dari tirkah. RT17–22 menutup jalur nominal nol, persetujuan, nominal dalam
  batas, nominal melampaui tirkah, serta persetujuan/penerima belum diketahui.
- [x] Nominal form diteruskan sebagai xsd:decimal ke Pellet. Perbedaan literal
  nol 0/0.0/0.00 ditangani dengan swrlb:equal. Kesiapan RS08/RS24 membutuhkan
  nominal bersih nonnegatif yang terinferensi.
- [x] RH02/RH03 menahan hijab cucu sampai jalur pengganti diperiksa. RW04
  menahan asumsi sisa ayah tanpa anak. RA05 menandai telaah radd pasangan.
- [x] Tambahkan syarat rezim KHI pada 24 aturan materiil RH/RA/RT yang tadinya
  dapat memicu lintas rezim. BW, adat dan rezim belum diketahui diuji negatif.
- [x] Semua SWRL dan TBox/RBox closure impor masuk runtime; prefiks label
  bukan batas semantik. ABox form tetap terisolasi. Mode referensi graf penuh
  diperiksa pada empat task, kondisi siap/penghambat/unknown/perbaikan.
- [x] 130 kode lama mendapat tindakan pemeriksaan spesifik di RDF. Seluruh
  kode penghambat kini mempunyai tindakan; saran proyek bukan norma baru.
- [x] Domain/range fakta dan metadata diperjelas. JenisMandat memberi tipe
  pada pilihan mandat. CQ-W03 ditautkan ke kasus nominal dan query 15.
- [x] Regresi akhir **93 passed**, 1 warning plugin pytest, 161 detik.
  Kompilasi Python dan git diff --check lulus; tes lama tidak dihapus.
- [x] OWLAPI: closure=11, rules=230, OWL2DL=true, DL=SROIQ(D), consistent=true.
  Seluruh 15 query dijalankan lewat mesin plugin, asserted/materialized.
- [x] Empat form kosong dikirim lewat browser pada server yang dimulai ulang;
  masing-masing menampilkan Perlu verifikasi dengan RS09/RB32/RJ48/RK34.
  Form waris aktual menampilkan 390 juta, lalu 285 juta setelah persetujuan
  diubah, sesuai nominal Pellet. Perubahan fakta tidak menyisakan nilai lama.
- [x] Protégé 5.2 memuat impor lokal dan menampilkan SROIQ(D). Klasifikasi
  selesai dengan Reasoner active. Sesudah salinan terbaru dimuat ulang,
  sinkronisasi selesai dan status kembali Reasoner active. Query nominal
  dijalankan langsung dengan Execute; dua kasus menghasilkan 390/285 juta.
- [x] Sembilan materi kuliah dan proposal dipetakan ke bukti serta gap.

## Ukuran akhir berkas utama

13.190 triple; 124 kelas lokal; 117 object property; 36 datatype property;
161 individu non-audit; **230 SWRL / 254 kode audit**; 10 impor langsung.
Enam aturan baru menutup dependensi wasiat, bukan mengejar kuota. Satu kelas
mengetik mandat, tujuh individu menambah dua kasus nominal dan satu CQ.
Angka GUI yang memasukkan impor dan audit berbeda dari metrik lokal ini.

## Bukti dan cara melanjutkan

- `LAPORAN_SEMANTIK_LANJUTAN.md`: laporan akhir, kedalaman task, CQ, sumber,
  keputusan semantik, matriks kuliah, keterbatasan dan cek praktisi.
- `bukti-validasi/audit-swrl.md`: semua 254 kode, sumber, kondisi, tindakan.
- `bukti-validasi/regresi-final.txt`, `pellet-sparql-final.log`: hasil mesin.
- `bukti-validasi/inferred-demo.ttl` + `catalog-v001.xml`: salinan bukti
  dengan inferensi; bukan pengganti ontology utama.
- `bukti-validasi/sparql-wasiat-protege.png`, `web-waris-pellet.png`:
  query dan nominal web aktual. Klasifikasi seluruh impor dapat perlu
  beberapa menit; inferensi satu perkara di web lebih kecil cakupannya.
- Web lokal berjalan di http://127.0.0.1:8502. Worker dimulai ulang setelah
  perubahan akhir agar tidak memakai ontology/metadata yang lama.

## Yang tetap belum dapat dinyatakan selesai

- Validasi praktisi atas hukum materiil, draf, pengecualian subjek hak,
  pengganti, KHI 177, radd pasangan, dan kuasa lanjutan belum dilakukan.
- Seluruh 17 CQ masih berstatus sebagian; lima CQ punya individu RDF.
  Formula akhir pecahan/aul/radd tidak seluruhnya dihasilkan Pellet.
- Semua 254 kode punya sumber tertulis berstatus draf; 39 punya URL.
  Pasal spesifik dan pengecualian kode lama belum seluruhnya terverifikasi.
- Audit struktural dan kasus uji tidak membuktikan seluruh kemungkinan
  ABox, ekuivalensi semua aritmetika, atau keterjangkauan seluruh aturan.
- Proposal awal menyasar awam dan NLP; arahan terbaru menyasar expert empat
  task. Pemenuhan proposal bukan 100%; AP-RDF khusus/UFO/LexID penuh tidak ada.

**Langkah berikut yang benar:** telaah hukum berbasis daftar cek laporan,
mulai dari KHI 177/radd pasangan dan prasyarat jenis hak. Hanya perluas norma
atau rumus setelah sumber dan keputusan penelaah cukup, disertai CQ serta tes
positif-negatif. Jangan mengulang konsolidasi, membuat task kelima, atau
menganggap angka aturan sebagai sasaran.


## Milestone audit independen berikutnya

- Baseline dijalankan ulang: **93 passed**, 121,43 detik, satu warning plugin
  pytest; lihat `bukti-validasi/regresi-audit-independen-awal.txt`.
- Audit jalur draf menemukan bypass pada tiga task non-AJB: generator langsung
  mengunduh contoh meskipun formulir perkara yang sama tertahan. Tiga tes baru
  mereproduksi kegagalan sebelum patch (`reproduksi-gerbang-draf.txt`). Generator
  kini memeriksa ulang fakta terakhir melalui Pellet sebelum menawarkan draf.
  Regresi perbaikan dan audit cakupan lanjutan telah diselesaikan.
- Ontologi, kalkulator, dan seluruh perubahan sebelumnya dipertahankan.


### Milestone: audit kasus gabungan dan keterlacakan

- Perbaikan bypass generator telah lolos tiga reproduksi regresi. Generator
  memakai status Pellet, tidak menambah keputusan hukum Python.
- `demo/kasus-audit-independen.json` menyimpan 16 input sintetik lengkap:
  15 ekspektasi teknis terpenuhi; satu observasi khusus radd pasangan **bukan**
  tes penerimaan yang lulus. Seluruh hasil aktual disimpan oleh
  `python demo/audit_release.py` di `bukti-validasi/audit-independen/`.
- Katalog ini menyaksikan 48 kode pada 44 aturan executable. Kode lain tidak
  disaksikan katalog ini, bukan dinyatakan tidak terjangkau. Inventaris CSV
  memuat semua 254 kode beserta premis, konsekuen, sumber, tindakan dan kasus.
- SOL-01: form suami + satu anak perempuan menghasilkan siap melalui RS24,
  tanpa RA05. Total pembilang/penyebut dan ashabah belum dialirkan ke aturan
  RA. Penafsiran radd dan integrasi gerbang pecahan perlu keputusan semantik;
  tidak dilakukan penggantian rumus atau inferensi Python.
- SEMA 2/1994 di JDIH MA dan catatan perubahan PP 18/2021 di JDIH BPK ditelusuri
  sebagai bahan review. Ini bukan validasi praktisi, bukan pengesahan 254 norma.
- Regresi penuh diperluas selesai: **113 passed**, 159,65 detik, satu warning
  plugin pytest. Metrik ontology tetap 230/254.


### Milestone akhir: kesiapan rilis dan paket penelaah

- **113 tes lulus**, mencakup 93 tes baseline, 15 kasus gabungan tambahan dan
  lima tes generator. Bukti `bukti-validasi/regresi-audit-independen-final.txt`.
- Kompilasi Python dan `git diff --check` bersih. Library lokal yang diperlukan
  tetap tersedia; GUI Protégé/profil/SPARQL tidak diklaim diuji ulang sesi ini.
- `LAPORAN_AUDIT_INDEPENDEN.md` memisahkan perbaikan DRAFT-01 dari observasi
  SOL-01. `PAKET_VALIDASI_PROFESIONAL.md` memuat SOL-01–04 dan formulir review
  yang belum diisi, bukan validasi rekaan atau hasil kiriman ke praktisi.
- Diagnostik RDF berpasangan memberi fakta sintetis total 3/4/tanpa ashabah:
  RA04/RA05/RA06 terpicu dan prioritas status menjadi perlu verifikasi, walau
  status siap juga terinferensi. Ini membuktikan dependensi teknis, bukan
  menghitung/menetapkan norma di Python.
- **Rilis profesional HOLD**; demo terbatas tetap mengikuti batas terdokumentasi.
  Seluruh 17 CQ tetap sebagian. Tidak ada commit/push, perubahan ontology,
  penggantian reasoner, task kelima, atau pelemahan tes lama.

**Next actionable:** gunakan paket untuk keputusan SOL-01 tentang aliran fakta
radd/gerbang draf, lalu KHI 177 dan kelayakan subjek per jenis hak. Perlu
keputusan semantik serta sumber/penelaah yang cukup sebelum perubahan norma.
Kode tanpa URL/saksi di inventaris adalah antrian review, bukan bukti norma
salah/tidak terjangkau. Catatan keputusan dan persetujuan disimpan terpisah dari
inventaris yang dapat dibuat ulang.


Berkas penyerahan audit: `LAPORAN_AUDIT_INDEPENDEN.md`,
`PAKET_VALIDASI_PROFESIONAL.md`, inventaris dan manifest review di
`bukti-validasi/audit-independen/`, serta bundel `bukti-validasi/paket-audit-independen.zip`.
Bundel adalah bahan pemeriksaan kode/bukti, bukan aplikasi yang telah dirilis
atau persetujuan penggunaan profesional. Tidak memuat binary instalasi Protégé.


## Penutupan teknis yang dimulai dari baseline 113 tes

- Bukti baseline ada di manifest audit sebelumnya. Ontologi awal 13.190
  triple, 230 SWRL, 254 kode. Cakupan empat task dipertahankan.
- SOL-01, integrasi radd pasangan. Setelah penapisan pertama, kalkulator
  pecahan yang sudah ada memasok total bagian tetap eksak. Pellet menentukan
  ashabah dalam cakupan keluarga inti dan mengklasifikasikan total; RA05
  menahan pecahan akhir dan draf saat pasangan hadir. Nominal draf berasal
  dari hasil Pellet. Penetapan siapa menerima sisa masih agenda praktisi.
- RA07–RA10 menutup tiga jalur ashabah serta konflik eksplisit; RA01–RA04
  memerlukan total yang valid dan RA06 memerlukan fakta tanpa pasangan.
- Generator mengevaluasi fakta terakhir untuk semua jenis surat. Perkara
  yang belum diperiksa, termasuk contoh, memerlukan pengiriman form.
  Dokumen menggunakan fakta yang baru diperiksa, bukan salinan sesi lama.
- SOL-02–04 tetap dalam lingkup penapisan. SEMA 2/1994, Buku II 2013, Pasal
  111 pada aturan ATR/BPN dan KUHPerdata diperiksa. Metadata RB03 kini
  menjelaskan bukti ahli waris sebagai kategori dengan beberapa alternatif.
- Pengujian terarah pertama **60 lulus**. OWLAPI/Pellet pada ontologi baru
  melaporkan closure 11, 234 aturan, OWL 2 DL lulus, SROIQ(D), konsisten.
  GUI sudah memuat berkas utama; validasi SPARQL dan suite akhir berjalan.


### Milestone GUI dan integrasi web

- Protégé 5.2.0 memuat berkas utama dan menyelesaikan klasifikasi Pellet.
  SROIQ(D), impor LKIF lokal, SWRLTab dan status Reasoner active terekam.
  DL Query pada ontology utama menampilkan enam individu dari empat task.
- Dua query dijalankan langsung pada salinan materialisasi di tab SPARQL.
  RA05 muncul untuk duda 3/4 dan janda 5/8. Query lintas kategori bukti
  menampilkan RA05, RB02, RJ50 dan RK29, tanpa menambah task.
- Browser 8503 membuktikan perpindahan kasus radd ke ashabah setelah fakta
  anak laki-laki dikoreksi. Generator menampilkan nominal Rp12 juta dari
  hasil terbaru. Tiga form lain ditahan ketika fakta dikosongkan.
- Empat tes generator terarah lulus setelah perbaikan navigasi dengan
  callback dan perbaikan penggunaan mandat terbaru pada contoh kuasa.
- Audit baru menyimpan 258 kode dan membandingkan penapisan awal dengan
  hasil RA05 setelah total aritmetika diberikan. Suite penuh akhir selesai.


### Checkpoint penutupan

- **133 tes lulus** dalam 284,81 detik dengan satu warning deprekasi plugin
  pytest. Regresi menambah 16 kasus radd dan empat skenario generator.
  Kompilasi Python serta `git diff --check` bersih. Seluruh tes lama
  dipertahankan, dengan angka struktural mengikuti aturan yang ditambahkan.
- Metrik berkas utama **13.542 triple, 124 kelas, 117 properti objek,
  36 properti data, 163 individu non-audit, 234 aturan executable dan
  258 kode audit**. Empat aturan baru mengisi dependensi ashabah dan konflik.
  Dua individu contoh menyaksikan RA05. SHA-256
  `8da130da4c049909394423b254ab632a806a6f3f4416668d82e28ed3056e95f7`.
- OWLAPI dan Pellet mencatat closure 11, profil OWL 2 DL lulus,
  konsistensi lulus, SROIQ(D). Protégé menampilkan SWRLTab dan status
  Reasoner active. Query 16 memberi 0 baris sebelum materialisasi dan
  2 sesudahnya. Dua query dijalankan langsung di GUI, ditambah DL Query
  pada ontology utama untuk contoh empat task.
- Draf waris saat radd pasangan ditahan oleh RA05. Kasasi MA 104 K/Ag/2019
  atas perkara PA Gresik dicatat bersama KHI 193 dan Buku II dalam paket
  praktisi. Penerima sisa, KHI 177, silsilah pengganti, subjek hak dan
  dampak kuasa terhadap pihak ketiga tetap membutuhkan penelaahan.
- Perubahan inti ada di ontology, pembagi, bridge Pellet, UI/generator,
  verifier, query 16, audit dan tes terkait. Bukti dan Git status tersimpan
  di `bukti-validasi/penutupan-teknis/`. Laporan akhir dan paket penelaah
  menjelaskan dasar, cakupan dan cara memeriksa. Perubahan masih lokal
  pada checkpoint ini.

**Tahap berikutnya** adalah penelaahan hukum per kesimpulan dalam paket.
Demo akademik dapat memakai bukti kasus teruji. Penggunaan profesional
tertahan. Pengembangan teknis tambahan menunggu temuan atau perubahan
cakupan yang konkret.

## Milestone publikasi GitHub

Instruksi berikutnya secara eksplisit mengizinkan commit dan push ke remote
proyek yang sudah terkonfigurasi. Sebelum publikasi, branch `main` berada di
`0585504` dan sejajar dengan `origin/main`; tidak ada file staged. Remote
terverifikasi sebagai `https://github.com/iaanne/kbr-notaristriage.git`.
README kini mencatat baseline metrik, hasil tes, stack runtime, kesiapan demo
akademik, dan kebutuhan validasi profesional. `requirements.txt` mematok versi
Streamlit, RDFLib, python-docx, dan pytest yang digunakan di environment akhir.
Pengulangan suite penuh sebelum commit mencatat **133 passed, 1 warning dalam
241,08 detik**. `git diff --check` bersih dan pemindaian pola kredensial tidak
menemukan rahasia. Perubahan teknis, dokumentasi, query dan bukti diterbitkan
ke branch `main` melalui commit `cfbc0045cb62854ce1379efad99221fb65607457`.
Remote terverifikasi menunjuk ke hash yang sama. Empat berkas lokal yang tidak
masuk commit adalah log Pellet perantara, salinan materialisasi Turtle yang
duplikat, dan log regresi sebelum perbaikan navigasi.

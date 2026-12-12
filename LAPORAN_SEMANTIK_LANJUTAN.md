# NOTEXPERT: audit semantik lanjutan dan batas kesiapan

Tanggal pemeriksaan: 12 Desember 2026, WIB. Laporan ini melanjutkan
[LAPORAN_VALIDASI.md](LAPORAN_VALIDASI.md), bukan mengganti riwayat hasil sebelumnya.
Perubahan lokal dipertahankan; tidak ada commit atau push.

## 1. Kondisi awal yang diperiksa sendiri

AGENTS.md, SESSION_GOAL.md, ONTOLOGY_ENGINEERING.md, laporan terdahulu, Git diff,
proposal revisi, sembilan materi kuliah, jalur form–Java–Pellet, ontology,
query dan tes diperiksa. Run awal benar-benar menghasilkan 67 tes lulus.
Berkas utama memuat 12.269 triple, 123 kelas lokal, 117 object property,
36 datatype property, 154 individu non-audit, 224 SWRL dan 248 kode audit.
Sepuluh impor langsung menunjuk modul LKIF lokal. Empat task tetap
Pewarisan, Balik Nama, AJB dan Surat Kuasa.

Hasil GUI sesi lama tidak diperlakukan sebagai bukti bahwa aturan baru telah
berjalan. Pengujian mesin dan interaksi dilakukan ulang pada bagian yang berubah.
Snapshot awal sesi disimpan di direktori kerja agen untuk pembandingan lokal.

**Perbedaan terhadap proposal:** proposal revisi menempatkan masyarakat awam
sebagai pengguna dan mengusulkan input NLP serta rantai peristiwa–norma–kewenangan.
Arahan terbaru pengguna memilih satu tampilan expert dan empat task terstruktur.
Itulah cakupan implementasi saat ini. NLP bebas, integrasi LexID penuh, UFO,
seluruh layanan notaris, dan rantai norma terstruktur lengkap belum diimplementasi.
Kesesuaian terhadap proposal berarti sebagian, bukan seluruhnya.

## 2. Koreksi semantik yang selesai

| Masalah terverifikasi | Koreksi | Bukti yang memeriksa akibatnya |
|---|---|---|
| RT02 mengurangi nilai wasiat mentah, walaupun RT03 dapat membatasi nominal | RT02 membaca `nilaiWasiatBerlaku`. RT01 menurunkan batas dari tirkah. RT17–19 menutup jalur nominal nol, persetujuan, dan nominal dalam batas. RT20 menahan wasiat melebihi tirkah; RT21–22 membedakan informasi persetujuan/penerima yang belum diketahui. | Tes nominal dan perubahan persetujuan; query 15; kasus `uji_waris_wasiat_*` |
| Nominal form tidak masuk ke Pellet | Adapter meneruskan empat nominal sebagai `xsd:decimal`, termasuk fakta persetujuan dan penerima. Python tidak menentukan pengurangan baru. | Tes form nilai 390 juta dan RT03; perubahan ke persetujuan belum diketahui memicu RT21 |
| Nilai nol berbeda bentuk literal tidak memicu RT17 pada graf penuh | Mengikat nominal ke variabel lalu memakai `swrlb:equal`, bukan mencocokkan literal nol secara langsung | Regresi `0`, `0.0`, `0.00`; verifikasi graf penuh |
| Kesiapan waris dapat terbit tanpa nominal bersih yang diketahui | RS08/RS24 mensyaratkan tirkah bersih nonnegatif dari inferensi | Uji open-world: nominal hilang tidak menurunkan kesiapan |
| RH02/RH03 otomatis menyimpulkan cucu terhijab hanya karena ada anak | Diganti menjadi perlu verifikasi silsilah/pengganti, tanpa menghasilkan relasi hijab otomatis | Positif anak+cucu dan negatif tanpa cucu; tidak membuat rumus pengganti baru |
| RW04 memberikan bagian sisa ayah tanpa anak sebagai konsekuensi umum | RW04 meminta verifikasi penerapan KHI 177; rumus kalkulator tidak diubah diam-diam | Kasus ayah tanpa anak tertahan melalui Pellet |
| Klaim pasangan tidak menerima radd terlalu mutlak | RA05 menjadi verifikasi pendekatan, dengan status perlu verifikasi pada kondisi radd+pasangan. UI menyebut pengecualian pasangan sebagai asumsi kalkulator | Audit aturan dan keterangan UI; penafsiran akhir tetap agenda ahli |
| Prefiks label dipakai sebagai batas semantik, sementara impor LKIF tidak disalin ke runtime | Semua SWRL dan TBox/RBox seluruh closure impor dimuat; label tetap metadata audit. Fakta kasus dipisahkan dari ABox contoh. Tipe serta aksioma identitas konstanta aturan dipertahankan. | Empat task, masing-masing kondisi siap, penghambat, tidak diketahui dan diperbaiki, dibandingkan dengan mode graf penuh |
| Banyak peringatan hanya memberi arahan umum | 130 kode lama diberi tindakan pemeriksaan spesifik dalam RDF | Audit seluruh kode dan tes bahwa setiap aturan berstatus penghambat memiliki tepat satu tindakan |
| Fakta tambahan dan metadata hanya dideklarasikan tanpa tipe nilai | Domain/range properti fakta, CQ dan tindakan dilengkapi. Kelas `JenisMandat` memberi tipe pada pilihan mandat | Profil, konsistensi dan regresi |

Contoh nominal yang diverifikasi: harta 600 juta, biaya 5 juta, utang 10 juta,
wasiat diminta 300 juta. Tirkah 585 juta. Tanpa persetujuan seluruh ahli waris
untuk penerima non-ahli-waris yang bukti wasiatnya telah diperiksa, nominal
perhitungan 195 juta dan bersih 390 juta. Setelah fakta persetujuan diubah ke
Ya, bersih 285 juta. Ini contoh sintetik untuk menilai dependensi aturan,
bukan penetapan keabsahan wasiat atau pembuktian perkara nyata.

Aturan hijab RH, aul/radd RA, serta RT04–08 kini juga mensyaratkan
rezim KHI. Sebelumnya kondisi itu belum ada pada 24 aturan, sehingga
aturan materiil KHI dapat ikut memicu ketika rezim BW/adat dipilih.
Regresi menguji BW, adat dan rezim belum diketahui dengan fakta pemicu
yang sama dan memastikan konsekuensi materiil KHI tidak muncul.

## 3. Ukuran sebelum dan sesudah, beserta alasannya

| Ukuran berkas utama, tanpa menambahkan isi impor | Awal sesi | Sesudah |
|---|---:|---:|
| Triple | 12.269 | 13.190 |
| Kelas lokal bernama | 123 | 124 |
| Object property | 117 | 117 |
| Datatype property | 36 | 36 |
| Individu non-audit | 154 | 161 |
| SWRL executable | 224 | 230 |
| Kode audit | 248 | 254 |
| Impor langsung | 10 | 10 |

Enam aturan ditambahkan untuk dependensi wasiat yang nyata, bukan target jumlah.
Satu kelas mendefinisikan tipe mandat. Tujuh individu baru adalah dua kasus
nominal beserta individu ahli/bagiannya dan satu CQ nominal. Tambahan triple
lain terutama atom aturan, tindakan, domain/range dan keterlacakan CQ.
Angka pada panel Protégé yang memasukkan impor serta kode audit berbeda
secara wajar dari metrik lokal ini. SROIQ(D) tidak dipaksakan melalui aksioma baru.

## 4. Audit SWRL menyeluruh

[Inventaris dan hasil audit](bukti-validasi/audit-swrl.md) memuat semua 254 kode,
premis, kesimpulan, sumber, tautan yang tersedia dan tindakan. Reproduksi:

```bash
python demo/audit_semantik.py > bukti-validasi/audit-swrl.md
```

Audit memeriksa 230 aturan, termasuk aturan yang ditambahkan pada sesi terdahulu.
Tidak ditemukan variabel head yang tidak terdapat di body, atom berulang,
atau satu head yang sekaligus menyatakan siap dan penghambat. Tidak ditemukan
aturan kembar setelah penggantian nama variabel, urutan atom, dan pengabaian
atom audit; perbandingan ini juga membaca argumen built-in dan tipe literal.

Tiga kandidat redundansi tetap disimpan: RO06 terhadap RO22, RS17 terhadap
RS07/RS15, dan RJ27 terhadap RJ07. Aturan lebih sempit ini tidak menambah
kesimpulan status baru di luar aturan lebih umum, tetapi mempunyai kode audit
kontekstual. Tidak dihapus sekadar untuk menurunkan angka.

Pemeriksaan ini **bukan** pembuktian ekuivalensi formula aritmetika yang berbeda,
keterjangkauan semua aturan, atau bebas interaksi pada semua kombinasi fakta.
Aturan waris lanjutan membutuhkan ABox terperinci yang tidak seluruhnya dapat
dimasukkan lewat form. Itu batas jalur input, bukan otomatis aturan tidak sah.
Konflik numerik wasiat dan klaim hijab yang ditemukan benar-benar diperbaiki.

Dengan open-world assumption, ketiadaan fakta bukan jawaban Tidak. Input
Belum diketahui tetap individu tersendiri; kesiapan membutuhkan fakta positif.
Beberapa status dapat bersamaan pada graf monotonic. UI memakai prioritas
rujukan, belum lengkap, verifikasi, siap; prioritas itu kebijakan penyajian,
bukan penyangkalan atas kesimpulan OWL. Setiap penilaian ulang membuat ABox baru
agar temuan lama tidak tertinggal setelah fakta berubah.

## 5. Kedalaman empat task

| Task | Penyelesaian yang didukung dalam lingkup teruji | Alternatif/perbaikan yang dijelaskan | Batas tegas |
|---|---|---|---|
| Pewarisan | Penapisan rezim KHI, keluarga inti, data pasangan, sengketa, calon lain, pemisahan harta, bagian awal terpilih dan nominal wasiat/tirkah melalui SWRL | Lengkapi bukti/silsilah, rekonsiliasi kewajiban, periksa persetujuan wasiat, rujuk jalur pengganti atau penafsiran ayah | Bukan penetapan ahli waris individual lengkap. Rumus final pecahan, aul/radd tetap kalkulator terpisah. Tafsir radd pasangan, seluruh kasus ayah dan pengganti belum ditutup oleh validasi ahli. |
| Balik Nama | Dasar jual beli, waris, hibah, tukar-menukar dan lelang menentukan bukti. Blokir/sita, sengketa, ketidakcocokan data, kelayakan dan beban memengaruhi status. | Periksa akta PPAT atau pengecualian, risalah lelang, bukti kematian/ahli waris; klarifikasi data ke Kantor Pertanahan dan jalankan ulang setelah diperbaiki | Tidak mengecek database resmi/keaslian atau menghitung pajak. Pemecahan/penggabungan dirujuk sebagai prosedur berbeda. |
| AJB | Prasyarat pihak, pemegang hak, kelayakan pembeli, objek, persetujuan, pajak, beban dan kewenangan PPAT. Konflik harta bersama diperiksa. Draf tertahan jika penghambat muncul. | Periksa bukti kewenangan/kuasa, dasar persetujuan atau pengecualian, bukti pajak, status beban, dan PPAT yang tepat | Siap ditinjau berarti kesiapan awal, bukan izin final menandatangani. Jenis hak dan pengecualian profesional belum ditentukan otomatis. |
| Surat Kuasa | Mandat umum/khusus, tindakan pengurusan atau tanda tangan AJB, kecocokan lingkup, keberlakuan dan benturan yang dilaporkan | Perjelas tindakan/objek, periksa mandat tegas atau ubah mandat, cek pencabutan/berakhir, periksa substitusi bersama notaris/PPAT | Belum menilai teks klausul bebas, akibat pencabutan pada tiap pihak ketiga, kapasitas wali atau semua kuasa lanjutan. |

Keempat task mengenali fakta relevan, kondisi siap/penghambat, penjelasan
premis, tindakan, kebutuhan dokumen dan rujukan dalam cakupan masing-masing.
Alternatif yang disajikan adalah opsi pemeriksaan atau prosedur yang didukung,
bukan jaminan bahwa memilih opsi itu menyelesaikan semua masalah hukum.
Lintas Layanan tidak dikembalikan sebagai task kelima.

## 6. Keterlacakan competency question

Katalog UI berisi 17 CQ, semuanya tetap berstatus sebagian. Lima CQ kini
mempunyai individu RDF eksplisit. Inventaris seluruh kode melengkapi peta ini.

| CQ | Sumber dan entitas/aksioma | SWRL → Pellet → SPARQL → web | Bukti tes atau gap |
|---|---|---|---|
| W01/W04/W06 | KHI 173–185; keluarga, bagian, hijab | RW/RH; bagian awal, kondisi tertahan; 09/07; jejak web | RW01 dan koreksi RH02/RH03/RW04 diuji. Silsilah/hijab individual menyeluruh belum lengkap |
| W02 | KHI 192–193; status perhitungan | RA; 09/07; simulasi pecahan terpisah | Tes kalkulator aul/radd lama dipertahankan. Form tidak mengirim total pembilang/penyebut ke RA; bukan inferensi Pellet penuh untuk CQ ini |
| W03 | KHI 175, 194–196, 201; nominal, persetujuan, penerima | RT01–03/17–22; nominal efektif; **15**; panel nominal Pellet | Batas sepertiga, persetujuan, informasi hilang, saldo negatif, bentuk literal, dan form diuji |
| W05/W07 | Kebijakan penapisan; PerkaraWaris dan PerkaraDalamCakupanHitungKHI | RS/RO; status/cakupan; 06/07/09; penahanan kalkulator | Lengkap, sengketa, konflik pasangan, luar cakupan dan nominal hilang |
| B01/B02/B03/B04 | PP 24/1997 37/41/42/45, kebijakan pemeriksaan; dasar peralihan | RB; dokumen/status; 10/06/07; bukti dan tindakan | Jual beli/hibah/lelang, waris tertunda/selesai, pemecahan, ketidakcocokan, perbaikan fakta |
| J01/J02/J03 | PP 24/1997 39; UU 1/1974 35–36; prasyarat dan konflik | RJ; siap/rujuk/konflik; 11/13/07; draf dan jejak | Siap, blokir, kecakapan belum diketahui, kelayakan, konflik/persetujuan dan pembatalan akses draf |
| K01/K02/K03 | KUHPerdata 1795–1797/1813–1818; mandat, tindakan dan keberlakuan | RK; status/konflik; 12/13/07; lingkup dan tindakan | Siap, kuasa berakhir/tidak diketahui, umum untuk pengalihan, AJB di luar lingkup, benturan dan koreksi |

Aksioma OWL tidak selalu berupa equivalence class: domain/range, class
assertion dan object/data assertion dapat menjadi bagian yang relevan.
Tidak setiap sumber hukum lama sudah menjadi individu pasal terstruktur;
metadata sumber string bukan pengganti pemodelan norma lengkap.

## 7. Sumber hukum dan tingkat kepastian

- [Naskah KHI pada BPHN](https://bphn.go.id/data/documents/perkawinan.pdf),
  [pembahasan resmi PA Batang tentang KHI 195/201](https://pa-batang.go.id/kajian-rabu-sore/),
  dan [penjelasan Badilag tentang pengganti KHI 185](https://badilag.mahkamahagung.go.id/artikel/ahli-waris-pengganti-pengganti-ahli-waris-dan-hakim-peradilan-agama-oleh-drs-h-asmu-i-m-h-7-11)
  mendukung pembatasan nominal dan perlunya memeriksa jalur pengganti.
  Pengambilan langsung PDF BPHN mendapat HTTP 403; kutipan indeks penelusuran
  dan publikasi pengadilan dipakai, sehingga tidak diklaim telah membaca
  keseluruhan PDF BPHN secara langsung.
- [PP 24/1997](https://peraturan.bpk.go.id/Details/56273/pp-no-24-tahun-1997)
  dan [PP 18/2021](https://peraturan.bpk.go.id/Details/161848/pp-no-18-tahun-2021)
  ditelusuri ulang. Pencabutan Pasal 45(1)(e) tidak dibalik menjadi larangan
  otomatis baru. Rujukan sengketa tetap kebijakan pemeriksaan proyek.
- [UU 1/1974](https://peraturan.bpk.go.id/Details/47406/uu-no-1-tahun-1974)
  menjadi rujukan harta bersama, dengan pengecualian/perjanjian perkawinan
  tetap memerlukan bukti dan peninjauan.
- [KUHPerdata pada JDIH MA](https://jdih.mahkamahagung.go.id/legal-product/kitab-undang-undang-hukum-perdata/download/dokumen#page=324)
  mendukung pembedaan mandat dan batas tindakan. Naskah historis tidak
  diterjemahkan otomatis menjadi semua ketentuan operasional masa kini.

Seluruh 254 kode memiliki sumber tertulis dan status draf; **39 kode memiliki
URL sumber**, sehingga kelengkapan sitasi spesifik seluruh norma belum tercapai.
Sumber umum seperti “PP 24/1997” harus tetap dilengkapi pasal dan pengecualian
oleh penelaah. Tindakan baru adalah saran pemeriksaan yang diberi konteks
proyek; tersimpannya tindakan di RDF tidak menjadikannya norma undang-undang.
Tidak ada klaim validasi notaris, PPAT, pengadilan atau praktisi yang tidak terjadi.

## 8. Keputusan yang ditutup dan yang tetap terbuka

1. **Profil dan SWRL:** terjawab. OWLAPI menyatakan profil OWL 2 DL lulus dan
   skema SROIQ(D). Itu berbeda dari klaim seluruh SWRL berada dalam OWL 2 DL
   murni atau selalu decidable. [SWRL adalah W3C Member Submission](https://www.w3.org/submissions/SWRL/),
   dan gabungan aturan bebas tidak mewarisi jaminan decidability OWL DL.
2. **Pemilihan prefiks/impor runtime:** dikoreksi, bukan hanya ditunda.
   Kesetaraan diuji pada kasus yang disebut, bukan diklaim untuk semua ABox.
3. **Nominal wasiat dan dependensi tirkah:** dikoreksi dan diuji, termasuk
   efek perubahan fakta serta bentuk desimal pada Pellet 2.2.0.
4. **Cucu dan ayah tanpa anak:** klaim terlalu luas ditahan melalui aturan.
   Bagian final tidak ditebak. Penafsiran materiil masih terbuka.
5. **Tindakan korektif:** setiap aturan penghambat kini mempunyai panduan.
   Rujukan pasal spesifik seluruh kode lama tetap belum lengkap.
6. **Radd pasangan, penerima pengganti, subjek per jenis hak, kuasa lanjutan:**
   tidak diputuskan tanpa dasar yang memadai. Implementasi aman mempertahankan
   lingkup sempit dan peringatan. Perlu penelaah hukum untuk memperluasnya.

## 9. Verifikasi teknis dan interaksi

Bukti mesin: [log Pellet/SPARQL](bukti-validasi/pellet-sparql-final.log).
`closure=11`, `rules=230`, `OWL2DL=true`, `DL=SROIQ(D)`, `consistent=true`.
Seluruh 15 query dieksekusi dengan mesin plugin SPARQL Query 2.0.1 dari
instalasi Protégé, sebelum dan sesudah materialisasi. Query 15 menampilkan
nominal mentah dan hasil deduksi; query 08 tetap tidak menampilkan header
impor pada penerjemah RDF plugin. Impor diverifikasi melalui OWLAPI/GUI.

Bukti tes: [regresi utama](bukti-validasi/regresi-final.txt) dan
`tests/test_semantic_refinement.py`, `tests/test_web_forms.py` serta
`tests/test_ontology_rules.py`. Tes lama tetap dipertahankan. Inventaris
angka diperbarui secara eksplisit karena enam aturan baru yang dibutuhkan,
bukan menghapus assertion atau melemahkan syarat hasil.

Form diuji melalui widget Streamlit, termasuk draf AJB dibuka kemudian ditahan,
waris sebelum/sesudah sengketa, hibah, kuasa berakhir, dan nominal wasiat.
Browser aktual juga mengirim empat form kosong ke web 8502 dan mengonfirmasi
Perlu verifikasi dengan RS09, RB32, RJ48, RK34. HTTP 200 sendiri tidak dipakai
sebagai bukti berhasilnya inferensi. Tidak ada kasus nyata yang dikirim.

Kalkulator `demo/pembagi.py` dan pembanding Python lama `web/task_reasoning.py`
tidak dijadikan mesin pengganti OWL/SWRL. File legacy tidak diimpor alur web
aktif. Tes legacy tetap ada, tetapi bukan bukti bahwa Pellet menyelesaikan CQ.
Hitungan pecahan akhir masih punya batas terpisah yang harus dibaca bersama
penapisan ontologi.

Run regresi final menghasilkan **93 passed** dalam 161 detik; satu warning
berasal dari plugin pytest lingkungan. Tes kompilasi Python dan diff whitespace
juga lulus. Empat form kosong diperiksa ulang sesudah server dimulai ulang.
Form waris selanjutnya diisi dan benar-benar menampilkan 390 juta dari Pellet
melalui browser, bukan hanya melalui AppTest. Mengubah persetujuan ke Ya dan
mengirim ulang mengubah hasil ke 285 juta melalui RT18.

GUI Protégé 5.2.0 memuat seluruh impor lokal, memperlihatkan SROIQ(D), dan
klasifikasi akhirnya selesai dengan status Reasoner active. Klasifikasi penuh
membutuhkan beberapa menit; ini berbeda dari inferensi satu perkara di web.
Screenshot [status reasoner](bukti-validasi/protege-reasoner-active.png) merekam
tahap sebelum salinan diperbarui dengan guard rezim terakhir. Salinan kemudian
dimuat ulang dan query nominal benar-benar dijalankan dengan tombol Execute.
[Hasil query langsung](bukti-validasi/sparql-wasiat-protege.png) memperlihatkan
390 juta dan 285 juta pada dua kasus. SPARQL membaca nilai yang dimaterialisasi
Pellet; tombol Execute sendiri bukan bukti bahwa reasoner menjalankan SWRL.
Sinkronisasi sesudah pembatasan rezim terakhir juga selesai, dan status GUI
kembali **Reasoner active**. Query dijalankan ulang pada salinan tersebut.

[Bukti web aktual](bukti-validasi/web-waris-pellet.png) dan
[catatan interaksi](bukti-validasi/interaksi-browser.md) tersedia.

## 10. Matriks sembilan materi kuliah

Nomor halaman adalah halaman fisik PDF, bukan klaim penilaian dosen.

| Materi | Konsep yang benar-benar diperiksa | Implementasi/bukti | Status dan batas |
|---|---|---|---|
| 2. SWTech, hlm 17–20, 30–39 | Triple, RDF/RDFS, domain/range | Turtle, properti dan query 01–04 | Diterapkan; bukan implementasi seluruh lapisan Web Semantik |
| 2. AP-RDF, hlm 3–6 | Atribut relasi dan informasi tambahan | Metadata aturan dan model PeranDalamPerkara memberi konteks | RDF standar dipakai; format AP-RDF khusus dalam slide **tidak** diimplementasi |
| 3. SWTech–Ontology, hlm 17, 25, 36–39 | Tipe, disjointness, pembatasan properti | 3 daftar disjoint lokal, restrictions, profil OWLAPI | Diterapkan sesuai kebutuhan, bukan menambahkan semua konstruk |
| 3. Protégé, hlm 2–16 | Editor, sifat relasi dan pemeriksaan | Protégé 5.2.0, LKIF dan panel ekspresivitas | Lingkungan dipertahankan; 5.6.9 tidak dipasang ulang |
| 4. Ontology Engineering, hlm 3–4, 8, 11, 16, 22 | Kebutuhan, akuisisi, CQ, domain/range, QA | Cakupan, 17 CQ, audit, kasus, siklus perubahan | Expert judgment hukum belum selesai; proposal tidak sepenuhnya dipenuhi |
| 5. Knowledge Base, hlm 7, 12–13 | ABox/TBox, nominal, inverse, qualified cardinality | 12 restrictions lokal, 6 hasValue, 1 maxQualifiedCardinality, 1 property chain | Ada fungsi pemodelan nyata; bukan bukti kelengkapan hukum |
| 6. SPARQL, hlm 2–4, 11–19 | Query terhadap graf RDF | 15 query plugin, asserted vs materialized | Diterapkan; tidak menganggap query asserted membuktikan SWRL terpicu |
| 7. Reasoning, hlm 2–3, 8–9 | Konsistensi, membership dan konsekuensi implisit | Pellet, profil, jenis perkara dan koreksi fakta | Diterapkan pada kasus teruji; bukan enumerasi seluruh kemungkinan |
| 8. SWRL, hlm 4–7, 12–13 | Body/head, konsekuensi implisit dan built-ins | Aturan terikat, subtract/divide/equal, audit dan regresi | Diterapkan; hasil legal memerlukan sumber/validasi di luar reasoner |

## 11. Batas penerimaan dan kesiapan demonstrasi

Siap untuk demonstrasi akademik empat task dalam **cakupan eksplisit** dan
kasus yang diuji. Belum merupakan sistem yang dapat menyelesaikan semua perkara
nyata secara mandiri. Inferensi teknis yang konsisten tidak sama dengan hukum
materiil yang sudah divalidasi.

Cek praktisi sebelum memperluas penggunaan:

- Ahli waris KHI: penetapan penerima, bukti penghalang/putusan, KHI 177,
  pengganti KHI 185, radd pasangan, wasiat dan formalitas persetujuan.
- PPAT/Kantor Pertanahan: jenis hak dan subjek, pengecualian bukti, pajak,
  akibat beban/blokir/sita, wilayah kerja dan langkah koreksi berkas.
- Notaris/PPAT: mandat aktual, kapasitas/wali, substitusi, berakhirnya kuasa,
  kepentingan pihak ketiga dan rumusan draf.
- Untuk setiap koreksi: simpan sumber/versi, keputusan validator, contoh
  positif-negatif, perubahan SWRL, hasil Pellet/query dan akibat di web.

Tidak ada norma baru yang ditambahkan hanya demi kompleksitas, tidak ada
Lintas Layanan sebagai task kelima, dan tidak ada commit/push.


## 12. Berkas yang berubah dan status Git

Perubahan sesi ini berpusat pada ontology utama, adapter/Java Pellet,
metadata/form, regresi semantik, query 15, audit dan laporan. Daftar berikut
juga mencakup perubahan lokal dari sesi sebelumnya yang sengaja dipertahankan.
Tidak semuanya dibuat dalam kelanjutan ini.

```text
 M README.md
 M ontology/external/lkif/action.ttl
 M ontology/external/lkif/expression.ttl
 M ontology/external/lkif/legal-action.ttl
 M ontology/external/lkif/legal-role.ttl
 M ontology/external/lkif/lkif-top.ttl
 M ontology/external/lkif/mereology.ttl
 M ontology/external/lkif/process.ttl
 M ontology/external/lkif/relative-places.ttl
 M ontology/external/lkif/role.ttl
 M ontology/external/lkif/time.ttl
 M ontology/legalisasi-dokumen.ttl
 M tests/test_ontology_rules.py
 M tests/test_pellet_runtime.py
 M tests/test_task_reasoning.py
 M web/README.md
 M web/app.py
 M web/java/PelletFormServer.java
 M web/konten.py
 M web/ontology_model.py
 M web/pellet_runtime.py
 M web/task_reasoning.py
?? LAPORAN_SEMANTIK_LANJUTAN.md
?? LAPORAN_VALIDASI.md
?? ONTOLOGY_ENGINEERING.md
?? SESSION_GOAL.md
?? bukti-validasi/
?? demo/VerifikasiProtege.java
?? demo/audit_semantik.py
?? demo/verifikasi-protege.sh
?? sparql/
?? tests/test_semantic_refinement.py
?? tests/test_web_forms.py
?? web/case_facts.py
```

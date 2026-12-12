# NOTEXPERT · Penutupan teknis

**Demo akademik siap dalam cakupan yang diuji. Rilis profesional tertahan**
sampai penelaah yang berwenang menilai kesimpulan, pengecualian dan draf dalam
[Paket Validasi Profesional](PAKET_VALIDASI_PROFESIONAL.md).

## Titik awal dan perubahan

Manifest lama mencatat **113 tes lulus**. Hash log dan hash ontologi di bundel
checkpoint diperiksa ulang dan cocok dengan manifest. Audit sumber, laporan
lama, daftar kode, kasus uji, materi kuliah tentang rekayasa ontologi, SWRL,
reasoning dan SPARQL serta Git diff dipakai untuk menentukan cakupan.
Pewarisan, Balik Nama, AJB dan Surat Kuasa tetap menjadi empat task utama.

**Akar masalah radd.** Penapisan RS24 dapat mendapati fakta awal lengkap,
tetapi form sebelumnya tidak memberi total bagian tetap ke RA04. Fakta
ashabah juga belum disimpulkan pada jalur form. RA05 dapat bekerja ketika
premis itu dinyatakan, seperti pada diagnostik ABox lama. Kalkulator kemudian
menghasilkan pecahan dengan pendekatan tertentu tanpa penghambat RA05.
Masalah teknis berada pada dependensi premis dan gerbang draf. Masalah
hukum yang terpisah adalah siapa yang mendapat sisa ketika pasangan hadir.

**Jalur terbaru.** Setelah skrining KHI yang sudah ada, kalkulator pecahan
memasok pembilang dan penyebut total bagian tetap sebelum aul atau distribusi
sisa. Pellet membangun inferensi baru dengan fakta awal yang sama. RA07 dan
RA08 mengidentifikasi penerima sisa yang dimodelkan, RA09 memakai fakta
negatif eksplisit dalam lingkup KHI yang telah diperiksa, dan RA10 memblokir
konflik ashabah. RA01–RA04 mensyaratkan total valid. RA06 memberi ringkasan
untuk fakta eksplisit tanpa pasangan. RA05 menghasilkan penghambat untuk
kasus radd dengan pasangan. Web menunjukkan klasifikasi dan alasan, menahan
pecahan akhir dan draf, serta mengizinkan alur lanjut setelah fakta yang sah
menghilangkan penghambat. Bagian awal dan pecahan akhir dalam lingkup
didukung menggunakan kalkulator eksak yang ada. Draf mengambil nominal
tirkah, wasiat dan saldo langsung dari hasil Pellet.

**Gerbang draf.** Generator mengevaluasi fakta terakhir yang dikirim untuk
semua jenis surat. Kasus contoh juga perlu melewati form. Draf lama atau
status sesi AJB lama tidak memberi akses ketika fakta terbaru tertahan.
Draf kuasa menggunakan batas pengalihan dan substitusi dari pengiriman
terakhir walaupun metadata contoh menyebut mandat lain. Tombol modul memakai
callback untuk perpindahan ke generator. Uji awal menangkap masalah state
AppTest pada perpindahan itu. Empat regresi generator terarah lulus setelah
perbaikan, termasuk perubahan status waris dan pembacaan ulang fakta AJB.

## Telaah semantik dan batas keputusan

| Keputusan | Hasil pemeriksaan teknis dan batas domain |
|---|---|
| Radd pasangan | RA04 berlaku pada total di bawah satu dan fakta negatif ashabah; premis yang hilang tidak dianggap negatif. RA10 menahan fakta positif dan negatif yang bersamaan. RA05 mengungguli kesiapan awal melalui prioritas status web. Posisi pasangan dalam pembagian sisa tidak ditetapkan otomatis. |
| Ayah tanpa anak dan hubungan keluarga kompleks | RW04 tetap menahan ayah tanpa anak, RS19/RS20 membedakan calon lain dari status yang belum diketahui, RH02/RH03 menahan kesimpulan tentang cucu. KHI 177, pengganti Pasal 185, penghalang dan urutan kematian tetap agenda penelaah. |
| Subjek hak dan bukti peralihan | RB36/RB37 dan RJ45/RJ46 menerima penilaian yang dinyatakan pengguna. Jenis hak dan pengecualiannya tetap memerlukan verifikasi profesional. RB03 menyebut bukti kedudukan ahli waris beserta alternatif resmi. IRI dokumen lama tetap dipakai agar referensi kasus dan query tetap berlaku. |
| Kuasa lanjutan | RK23, RK29–RK36 menilai substitusi, keberlakuan, mandat, konflik dan ketidakpastian sesuai fakta yang dimasukkan. Pengaruh pencabutan dan pemberitahuan terhadap pihak ketiga perlu telaah materiil. Draf administratif memakai fakta yang baru dinilai. |

Pasal 193 KHI mengaitkan radd dengan sisa setelah bagian tetap dan ketiadaan
ashabah. Pedoman Buku II edisi 2013 mengecualikan janda dan duda. PA Gresik
memasukkan suami dalam satu perkara, lalu MA pada tingkat kasasi mengubah
bagiannya dalam perkara yang sama menurut analisis berkas putusan yang diakses.
Paket telaah mencatat perbedaan bobot sumber dan dua ilustrasi aritmetika bagi
praktisi. Sistem menahan pembagian pasangan sampai fakta dan pendekatan
diperiksa. [Kutipan Pasal 193 di Perpustakaan MA](https://perpustakaan.bsdk.mahkamahagung.go.id/index.php?bid=3080&fid=3919&p=fstream-pdf#page=12),
[Buku II edisi 2013](https://pa-bengkayang.go.id/images/file_pdf/pedoman/administrasi/1_Buku_II_edisi_Rev_2013_Pedoman_Tugas_dan_Adm_2.pdf),
[analisis perkara hingga kasasi](https://repository.uinjkt.ac.id/dspace/handle/123456789/74096?mode=simple).

SEMA 2/1994 menjelaskan konfigurasi tertentu mengenai ayah tanpa anak.
Kelayakan subjek hak dan pengecualian bukti tetap dibedakan dari alternatif
bukti ahli waris pada Pasal 111. Untuk kuasa, naskah yang dirujuk membedakan
cakupan mandat, berakhirnya kuasa dan akibat tertentu terhadap pihak ketiga.
[SEMA 2/1994](https://jdih.mahkamahagung.go.id/legal-product/sema-no-02-tahun-1994/download/dokumen),
[Permen ATR/BPN 16/2021 Pasal 111](https://jdih.atrbpn.go.id/peraturan/download/1022/Permen%20ATR%20KBPN%20Nomor%2016%20Tahun%202021.pdf#page=26),
[KUHPerdata, JDIH MA](https://jdih.mahkamahagung.go.id/legal-product/kitab-undang-undang-hukum-perdata/download/dokumen#page=327).

## Metrik dan pengujian

| Ukuran berkas utama | Awal | Akhir |
|---|---:|---:|
| Triple RDF | 13.190 | 13.542 |
| Kelas lokal | 124 | 124 |
| Properti objek / data | 117 / 36 | 117 / 36 |
| Individu selain kode audit | 161 | 163 |
| Aturan SWRL executable | 230 | 234 |
| Kode audit | 254 | 258 |
| Impor langsung / closure termasuk ontologi utama | 10 / 11 | 10 / 11 |
| Ekspresivitas | SROIQ(D) | SROIQ(D) |

Empat tambahan adalah aturan RA07–RA10 beserta metadata auditnya. Dua
individu baru adalah contoh radd yang dapat ditanya di Protégé. Tambahan
triple meliputi contoh, struktur atom dan guard numerik. Inventaris baru
memuat semua 258 kode dan 41 tautan sumber. Semua tetap berstatus draf.
Audit lama masih dapat ditelusuri sebagai baseline.

Tes terarah radd mencakup duda, janda, pasangan saja, kasus tanpa pasangan,
ashabah dari putra dan ayah, aul, total nol dengan ashabah, konflik, fakta
belum diketahui, calon di luar cakupan dan rezim BW. Tes memeriksa pecahan
yang diturunkan dari perhitungan independen serta konservasi tirkah dengan
pecahan eksak. Gabungan harta Rp1.500, biaya Rp50, utang Rp100 dan wasiat
yang ditapis menghasilkan saldo Rp900. RA05 hilang setelah fakta ahli waris
dikoreksi pada kasus yang sama. Aturan materiil masih menunggu validasi praktisi.

Regresi akhir mencatat **133 tes lulus** dalam 284,81 detik. Terdapat satu
peringatan deprekasi dari plugin pytest AnyIO. Seluruh assertion lama
dipertahankan. Angka inventaris pada tes struktur disesuaikan untuk empat
aturan yang ditambahkan dengan alasan di atas. Kompilasi Python dan
`git diff --check` lulus. [Log suite akhir](bukti-validasi/penutupan-teknis/regresi-final.txt).

## Empat task pada cakupan demo

| Task | Bukti kemampuan | Batas yang relevan |
|---|---|---|
| Pewarisan | Saring fakta KHI, hitung nominal dengan Pellet, klasifikasikan pas/aul/ashabah/radd, tampilkan penghambat dan perbaikan. Uji perubahan susunan ahli waris hingga draf terbuka. | Pecahan akhir simulasi keluarga inti. Tahan pasangan pada radd, pengganti dan konfigurasi ayah tanpa anak untuk telaah. |
| Balik Nama | Bukti menurut peralihan, termasuk lelang dan tukar menukar, cek asal warisan, identitas, blokir, beban, kecocokan hak dan opsi bukti ahli waris. | Berdasarkan berkas yang dilaporkan. Kelayakan subjek dan penerapan alternatif per kasus perlu penelaah. |
| AJB | Fakta pihak, pajak, objek, harta bersama, persetujuan, sengketa, kecakapan dan PPAT. Konflik dan blokir menahan draf, termasuk melalui generator. | Dokumen asli, kewenangan dan pengecualian pajak tetap perlu pemeriksaan PPAT. |
| Surat Kuasa | Cek tujuan, lingkup, kewenangan, pengalihan, substitusi, kuasa berakhir dan konflik. Draf menggunakan fakta terbaru setelah penapisan. | Akibat kepada pihak ketiga dan klausul rinci masih perlu pemeriksaan notaris/PPAT. |

Seluruh 17 CQ masih sebagian. Tindakan korektif, bukti alternatif yang
didukung, alasan dan rujukan ditampilkan pada kasus yang relevan. OWL 2 DL
menjelaskan profil skema. Pellet menguji konsekuensi atas fakta yang
diberikan. Kebenaran hukum dan keterjangkauan seluruh aturan tetap bergantung
pada penelaahan kasus tambahan.

## Bukti Protégé dan web

- [Protégé 5.2.0 dengan Reasoner active](bukti-validasi/penutupan-teknis/protege-reasoner-active.png)
  memperlihatkan ekspresivitas serta impor lokal. [SWRLTab](bukti-validasi/penutupan-teknis/protege-swrl-tab.png)
  menampilkan aturan RA01–RA10.
- [DL Query](bukti-validasi/penutupan-teknis/protege-dl-empat-task.png) pada
  berkas utama menunjukkan hasil aktual untuk empat task. OWLAPI/Pellet
  mengonfirmasi closure 11, konsisten dan lulus profil OWL 2 DL. Verifier
  juga menegaskan tipe AJB konflik, kebutuhan AJB pada balik nama dan
  properti hasil nominal waris. [Log Java](bukti-validasi/penutupan-teknis/pellet-sparql-final.log).
- [SPARQL langsung di Protégé](bukti-validasi/penutupan-teknis/protege-sparql-empat-task.png)
  menggunakan salinan dengan inferensi yang ditulis Pellet. Dua query
  menampilkan RA05 serta hasil representatif empat task. Mesin plugin
  menjalankan seluruh 16 query pada graf eksplisit dan materialisasi.
- [Uji browser](bukti-validasi/penutupan-teknis/interaksi.md) mengubah kondisi
  radd menjadi ashabah dan membuka draf Rp12 juta. Balik Nama, AJB dan
  Surat Kuasa diperiksa pula melalui form kosong. AppTest menguji kondisi
  yang lebih lengkap dan perbaikan fakta.

## Berkas dan status Git

Perubahan tahap ini mencakup ontologi utama, kalkulator pecahan, adapter
Python dan Java, web dan generator, verifier Java, query 16, audit yang
dapat diulang, regresi struktur dan UI, tes radd, dokumen dan bukti.
Perbandingan dengan bundel baseline mengonfirmasi file modul LKIF utama
dan tes regression lama yang tidak relevan tetap seperti checkpoint
awal. Detail status ada di `bukti-validasi/penutupan-teknis/git-status.txt`.
Worktree masih memuat perubahan lokal tahap sebelumnya serta tahap ini.
Tidak ada commit atau push. [Checkpoint](SESSION_GOAL.md).

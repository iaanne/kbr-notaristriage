# NOTEXPERT · Laporan pengembangan dan validasi

> Laporan checkpoint sesi sebelumnya. Untuk hasil terbaru, lihat [audit semantik lanjutan](LAPORAN_SEMANTIK_LANJUTAN.md).

Web memuat empat task dalam satu tampilan. Fakta yang dikirim pengguna menjadi
ABox kasus. Pellet memakai skema dan aturan OWL/SWRL untuk menentukan kelas,
status dan jejak aturan. Web menyajikan hasil beserta kebutuhan dokumen dan
tindakan korektif. Hitungan akhir nominal dan pecahan waris memakai
kalkulator deterministik setelah lolos penapisan Pellet.

## Kedalaman empat task

| Task | Sebelum | Kemampuan dan hasil yang diuji | Celah yang masih terbuka |
|---|---|---|---|
| Pewarisan | Kalkulator keluarga inti dan aturan ABox yang terpisah dari form | Form kini menguji sengketa, data pasangan bertentangan, calon di luar cakupan, rezim, bukti, dan pemisahan harta bersama lewat Pellet. RS24 mengidentifikasi ruang hitung KHI. RW01 menurunkan bagian awal anak perempuan tunggal 12/24 dalam kasus uji. RS04 menahan kalkulator ketika sengketa dilaporkan. | Penetapan silsilah, penghalang individual, ahli waris pengganti, ahli waris kompleks, harta bersama yang belum dipisahkan, serta hukum waris di luar KHI perlu telaah. Pelaporan aul, radd, nominal, dan pecahan akhir berasal dari kalkulator. |
| Balik Nama | Pemeriksaan syarat umum dan rute dasar | Membedakan bukti jual beli, hibah, tukar menukar, lelang, dan waris. Mengecek kesesuaian bukti dengan daftar tanah, kelayakan, beban, dan konflik asal warisan. RB30 menahan kasus waris tertunda. RB35 mengizinkan tinjauan setelah fakta penyelesaian dan bukti terpenuhi. Pemecahan/penggabungan diarahkan ke pemeriksaan prosedur. | Kelayakan menurut jenis hak masih dilaporkan pemeriksa. Tidak ada pencocokan otomatis ke daftar Kantor Pertanahan, pemeriksaan keaslian dokumen, atau daftar bukti lengkap untuk setiap pengecualian. |
| AJB | Kelengkapan pihak, objek, pajak dan syarat PPAT | Memeriksa kewenangan, kecakapan, kelayakan pembeli, blokir/sita, status harta bersama dan persetujuan. RJ50 menyimpulkan konflik apabila harta bersama dilaporkan tetapi kebutuhan persetujuan dijawab tidak. RJ49 menahan draf ketika persetujuan yang relevan belum tersedia. UI membuka dan kembali menutup unduhan AJB ketika status kasus berubah. | Kelayakan jenis hak, opsi penyelesaian beban, kondisi pajak khusus, perjanjian perkawinan, kewenangan wakil, dan yurisdiksi PPAT memerlukan dokumen dan interpretasi praktisi. |
| Surat Kuasa | Kelengkapan, tujuan dan lingkup umum | Menilai jenis mandat, tindakan aktual, kewenangan pemberi, keberlakuan, pengalihan dan benturan. RK29 merujuk kuasa yang tidak lagi berlaku. RK31 menandai pemberian mandat umum untuk pengalihan. RK33 mengidentifikasi laporan penandatanganan AJB di luar lingkup kuasa. | Sebab berakhir, akibat pencabutan terhadap pihak ketiga, kecakapan/wali, ikatan substitusi, dan kecocokan rumusan klausul spesifik memerlukan fakta lebih detail dan pemeriksaan notaris atau PPAT. |

Alternatif yang ditampilkan mengikuti fakta kasus. Di balik nama bukti peralihan
berubah menurut dasarnya; di kuasa temuannya membedakan pengurusan administratif
dari tindakan mengalihkan hak. Simulasi web hanya melengkapi sejumlah fakta
yang belum diketahui. Ketika ada sengketa, blokir, atau kuasa tidak berlaku,
simulasi mempertahankan fakta penghambat itu.

## Ukuran dan audit ontologi

| Ukuran pada berkas utama | Awal sesi | Hasil |
|---|---:|---:|
| Triple RDF | 11.985 | 12.269 |
| Kelas bernama lokal | 118 | 123 |
| Properti objek | 96 | 117 |
| Properti data | 33 | 36 |
| Individu selain kode audit | 133 | 154 |
| Aturan SWRL | 189 | 224 |
| Kode audit | 213 | 248 |
| Impor langsung | 10 | 10 |
| Pelanggaran profil OWL 2 DL menurut OWLAPI | 289 | 0 |

Enam aturan yang hanya melayani modul Lintas Layanan dihapus. Dua puluh dua
kode RO untuk kebijakan yang masih berlaku dipertahankan sebagai pemeriksaan
umum, termasuk bukti belum diketahui, rujukan sengketa dan batas rezim
waris. Hubungan waris dengan peralihan tanah dan kaitan surat kuasa dengan
AJB tetap digunakan. Kriteria kesiapan menggabungkan status, bukti dan
pemeriksaan konflik tanpa mengasumsikan fakta yang kosong.

T-Box memuat klasifikasi perkara dan dokumen. A-Box memuat delapan kasus
regresi tambahan dengan fakta eksplisit. SWRL mendapat perbaikan daftar RDF
dan beberapa prasyarat logis, antara lain kondisi Pasal 181 pada aturan
saudara seibu dan pengikatan status dokumen waris ke dokumen yang tepat.
Aksioma LKIF tetap digunakan, dengan deklarasi anotasi lisensi di tiap modul.
Pemeriksaan bentuk persis tanpa atom built-in tidak menemukan aturan yang
masih kembar setelah audit code dikeluarkan dari kepala aturan. Ekuivalensi
seluruh pasangan aturan dengan built-in dan seluruh kombinasi fakta belum
dibuktikan.

## Bukti inferensi dan regresi

- OWLAPI pada Protégé 5.2.0 melaporkan **SROIQ(D)** dan **OWL 2 DL sesuai
  profil**, dengan kesebelas ontologi terbuka dalam lingkup impor, termasuk
  ontologi utama. Pellet 2.2.0 menyatakan ontologi penuh konsisten.
- Pada ontologi penuh, Pellet benar-benar menurunkan tipe
  `PerkaraDalamCakupanHitungKHI` untuk `uji_waris_siap`,
  `PerkaraDenganFaktaBertentangan` untuk `uji_ajb_harta_bertentangan`,
  kebutuhan `dok_AJB` untuk `uji_balik_nama_jual_beli`, dan nilai
  pembilang/penyebut untuk contoh waris. Tipe baru dan nilai bagian tersebut
  tidak ditulis sebagai fakta pada individu demonstrasi.
- Delapan kasus sintetik, dua per task, diperiksa pada graf penuh dan melalui
  jalur form web. Himpunan status, aturan terpicu, dan kebutuhan dokumen
  sama pada kedelapan kasus.
- **67 tes lulus**, termasuk 28 skenario Pellet parametrik dan 8 interaksi
  form Streamlit. Tes form mencakup navigasi empat task, pengiriman penalaran,
  perubahan fakta, akses unduhan AJB, dan pemisahan hitungan waris.
- Rujukan CQ inti tersimpan di ontologi. Query 05 menemukan 28 hubungan
  CQ–aturan–kasus. Query pada graf eksplisit mengembalikan 0 jejak yang
  terpicu untuk 07. Pada salinan dengan hasil Pellet yang disimpan, 07
  mengembalikan 23 jejak, 09 mengembalikan dua baris bagian awal waris,
  dan 13 menemukan satu kasus konflik.
- Semua 14 berkas query dijalankan melalui mesin SPARQL Query 2.0.1.
  Query 08 mengembalikan 0 karena penerjemah graf plugin tersebut tidak
  memuat header impor. Impor diverifikasi secara terpisah lewat OWLAPI dan
  ditampilkan di **Active Ontology → Ontology imports**.
- Tab SPARQL lama gagal dengan `NoSuchMethodError` pada RDF Library 2.0.2.
  RDF Library diperbarui ke 2.0.3 dan plugin SPARQL Query dipertahankan
  di 2.0.1. [Laporan upstream](https://github.com/protegeproject/rdf-library/issues/4).

Reproduksi pemeriksaan mesin dengan `bash demo/verifikasi-protege.sh`.
Untuk UI, gunakan petunjuk [SPARQL](sparql/README.md) dan
[peta CQ](ONTOLOGY_ENGINEERING.md).

## Demonstrasi GUI yang benar-benar diperiksa

Protégé 5.2.0 menampilkan ekspresivitas SROIQ(D). Menu Reasoner menunjukkan
Pellet terpilih dan status aktif setelah proses klasifikasi selesai. Pada
salinan `inferred.ttl` yang dibuat dari hasil Pellet, query hubungan perkara
dengan kode aturan dijalankan melalui tombol **Execute** di tab SPARQL Query
2.0.1. Tabel menampilkan RJ50 untuk `uji_ajb_harta_bertentangan`, RJ42 dan
RJ52 untuk `uji_ajb_siap`, serta RB02 dan RB34 untuk kasus jual beli.

Bukti gambar disimpan di [hasil query Protégé](bukti-validasi/sparql-protege-5.2.png).
[Log pemeriksaan mesin](bukti-validasi/pellet-sparql.log) merekam inferensi,
profil, konsistensi, serta hasil query sebelum dan sesudah materialisasi.

## Akuisisi dan validasi hukum

Proposal revisi dan sembilan materi kuliah dipakai untuk meninjau cakupan
task, struktur ontologi, CQ, LKIF, reasoning, dan query. Fokus saat ini
mengikuti arahan proyek terbaru untuk empat task. Semua 248 kode mempunyai
metadata rancangan. Sebanyak 33 kode memiliki tautan sumber. Tautan sumber
berarti naskah atau rujukan dapat ditelusuri, dan penilaian bahwa semua
premis mencerminkan hukum serta prosedur yang berlaku masih diperlukan.

| Kelompok | Dasar yang diperiksa | Hal yang perlu divalidasi |
|---|---|---|
| Waris | [Inpres 1/1991](https://peraturan.bpk.go.id/Details/293351/inpres-no-1-tahun-1991-penyebarluasan-kompilasi-hukum-islam), [pembahasan Badilag tentang Pasal 181 dan 185](https://badilag.mahkamahagung.go.id/artikel/hukum-kewarisan-islam-menurut-kompilasi-hukum-islam-oleh-drshdjafar-abdul-muchithshmhi-104) | Pastikan tafsir bagian ayah/ibu, radd pasangan, batas dan persetujuan wasiat, harta bersama, serta kapan kondisi pengganti dan penghalang diterapkan. |
| Balik nama | [PP 24/1997 Pasal 37, 41–42, 45 dan 48–50](https://peraturan.bpk.go.id/Details/56273/pp-no-24-tahun-1997), [PP 18/2021](https://peraturan.bpk.go.id/Details/161848/pp-no-18-tahun-2021) | Verifikasi masing-masing bukti dan pengecualian. PP 18/2021 mencabut Pasal 45 ayat (1) huruf e. Rujukan atas sengketa dalam proyek adalah kebijakan pemeriksaan yang perlu telaah, bukan penggunaan kembali pasal yang dicabut. |
| AJB | [PP 24/1997 Pasal 39](https://peraturan.bpk.go.id/Download/45772/PP%20No.%2024%20Th%201997.pdf#page=22), [UU 1/1974 Pasal 35–36](https://peraturan.bpk.go.id/Download/36382/UU%20Nomor%201%20Tahun%201974.pdf#page=14), [PP 37/1998 Pasal 23](https://peraturan.bpk.go.id/Download/44501/PP%20No.%2037%20Tahun%201998.pdf#page=14) | Konfirmasi syarat subjek per jenis hak, dokumen kewenangan, bukti pajak, harta bersama dan kesesuaian aturan wilayah kerja dengan aturan pelaksanaan. |
| Kuasa | [KUHPerdata Pasal 1792–1797 dan 1813–1818](https://jdih.mahkamahagung.go.id/legal-product/kitab-undang-undang-hukum-perdata/download/dokumen#page=324) | Periksa kuasa umum/khusus, batas mandat dan substitusi, sebab berakhir, serta akibat pada pihak ketiga. Verifikasi beserta PP 24/1997 Pasal 39 untuk peralihan hak. |

## Kesiapan dan cek praktisi

**Siap untuk demonstrasi pengambilan keputusan awal pada kasus teruji.**
Penggunaan untuk keputusan kasus nyata menunggu validasi ahli.

1. Minta ahli waris KHI mengecek tiap hasil bagian, termasuk keluarga
   campuran, pengganti, sengketa, utang, wasiat, dan harta bersama.
2. Minta PPAT dan pemeriksa Kantor Pertanahan mengecek bukti tiap jalur
   peralihan serta syarat kepemilikan, pajak, beban, kuasa, dan persetujuan.
3. Minta notaris/PPAT menguji pembatasan mandat, pengakhiran, laporan
   konflik, dan contoh draf terhadap peristiwa yang dimaksud.
4. Catat versi sumber, bukti pengujian, perbedaan tafsir, dan putusan
   validator sebelum mengubah status aturan dari draf.

## Agenda telaah GPT-6.2 Sol

- Konfirmasi batas klaim “OWL 2 DL” bersama SWRL. Profil OWLAPI lulus dan
  ekspresivitas skema SROIQ(D) terukur, tetapi keduanya tidak membuktikan
  keterputusan semua variasi SWRL atau kebenaran hukum.
- Audit pemilihan aturan per prefiks dan TBox/RBox lokal pada runtime web
  terhadap seluruh impor LKIF untuk kasus di luar delapan sampel kesetaraan.
- Putuskan pengembangan bagian waris lanjutan dan cakupan subjek hak atas
  tanah setelah validasi sumber hukum. Jumlah 224 aturan merupakan hasil
  perubahan cakupan yang diuji, bukan sasaran ukuran akhir.
- Lengkapi rujukan pasal dan tindakan korektif spesifik pada kode lama.
  Metadata hukum untuk seluruh kode masih berstatus draf.

Daftar ini memerlukan telaah, dan belum memuat persetujuan model atau ahli hukum.

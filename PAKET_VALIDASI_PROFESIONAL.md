# NOTEXPERT: paket telaah profesional dan keputusan semantik

Status: **disiapkan, belum ditelaah atau disetujui praktisi**. Tidak ada dokumen
atau data yang dikirim kepada pihak luar. Contoh dalam paket ini sintetik.
Paket mengikuti checkpoint empat task dan ontology SHA-256
`8da130da4c049909394423b254ab632a806a6f3f4416668d82e28ed3056e95f7`.

## Cara memakai paket

1. Buka `bukti-validasi/penutupan-teknis/audit/inventaris-review.csv`: seluruh kode,
   premis, kesimpulan, sumber tertulis, URL yang memang tersimpan, dan tindakan.
2. Baca fakta lengkap dan hasil Pellet pada `hasil-kasus.json` di folder yang
   sama. Ekspektasi teknis merupakan tes implementasi, bukan pendapat hukum.
3. Prioritaskan masalah di bawah. Catat naskah, pasal/ayat, tanggal akses,
   aturan perubahan, pengecualian, dan bukti yang dibutuhkan untuk tiap premis.
4. Isi formulir keputusan di akhir dokumen pada salinan terpisah. Jangan
   mengubah kolom sumber menjadi “terverifikasi” hanya karena URL tersedia.
5. Sesudah keputusan cukup: ubah aksioma/SWRL bila diperlukan, tambah kasus
   positif, negatif dan unknown; jalankan Pellet, query, serta form terkait.
   Ubah status RDF hanya sesudah bukti persetujuannya benar-benar tersedia.

Inventaris hasil generator dapat dibuat ulang; keputusan reviewer harus disimpan
terpisah agar tidak tertimpa. Semua 258 kode masih berstatus `draf`.

## Antrian keputusan untuk GPT-6.2 Sol dan penelaah domain

### SOL-01 — integrasi selesai, penerima sisa perlu telaah

Sebelumnya RA04 memerlukan pembilang, penyebut dan fakta ashabah yang tidak
disediakan form. RS24 menyatakan kesiapan awal dan simulator bisa meneruskan
pembagian lama. Kini pemeriksaan pertama menapis rezim, fakta keluarga,
sengketa, dokumen dan nominal. Kalkulator pecahan memasukkan total bagian
tetap sebelum penyesuaian sebagai masukan aritmetika. RA07–RA09 menurunkan
fakta ashabah yang didukung dalam lingkup inti dan RA10 menahan data yang
bertentangan. Pellet mengklasifikasikan pas, aul, sisa ashabah atau radd.
RA05 menahan pecahan akhir dan draf jika kesimpulannya radd dengan pasangan.

**Dasar rujukan dan bobotnya**

- Pasal 176, 179 dan 180 KHI dipakai untuk bagian tetap anak perempuan dan
  pasangan dalam contoh. Pasal 192 membahas aul. Pasal 193 mengaitkan radd
  dengan total bagian tetap di bawah satu dan ketiadaan ashabah, lalu
  menyebut pembagian sisa secara proporsional. Rumusan yang diperiksa tidak
  menyebut pengecualian pasangan secara eksplisit. [Naskah Inpres pada JDIH BPK](https://peraturan.bpk.go.id/Details/293351/inpres-no-1-tahun-1991-penyebarluasan-kompilasi-hukum-islam),
  [kutipan Pasal 193 di Perpustakaan MA](https://perpustakaan.bsdk.mahkamahagung.go.id/index.php?bid=3080&fid=3919&p=fstream-pdf#page=12).
- Buku II Peradilan Agama edisi revisi 2013, hlm. tercetak 176 angka 8(h),
  memuat pengecualian janda dan duda. Ini pedoman peradilan. Konfirmasi
  edisi yang berlaku dan lingkupnya untuk perkara yang diperiksa.
  [PDF pedoman yang dipublikasikan PA Bengkayang](https://pa-bengkayang.go.id/images/file_pdf/pedoman/administrasi/1_Buku_II_edisi_Rev_2013_Pedoman_Tugas_dan_Adm_2.pdf).
- Salinan putusan PA Gresik 0169/Pdt.G/2017/PA.Gs dalam lampiran repositori
  UIN menampilkan pendekatan yang memberi tambahan kepada suami. Pada
  perkara yang sama, kajian tersebut mencatat bahwa kasasi MA 104 K/Ag/2019
  akhirnya menetapkan bagian suami 1/4 dan anak perempuan 3/4. Kajian
  PA Sampang dan Tanjung memberi contoh lain praktik memasukkan pasangan.
  Penelaah perlu menilai bobot kasasi, edisi pedoman dan kesamaan faktanya.
  [Salinan pertimbangan PA Gresik](https://repository.uinjkt.ac.id/dspace/bitstream/123456789/74096/1/ROISUL%20UMAM%20ARRASYIDI%20-%20FSH.pdf#page=185),
  [rekonstruksi tingkat kasasi](https://repository.uinjkt.ac.id/dspace/bitstream/123456789/74096/1/ROISUL%20UMAM%20ARRASYIDI%20-%20FSH.pdf#page=104),
  [kajian PA Sampang dan Tanjung](https://garuda.kemdiktisaintek.go.id/documents/detail/4341093).

| Fakta sintetik | Hasil yang diuji | Ilustrasi opsi bagi penelaah |
|---|---|---|
| Duda dan satu anak perempuan | Total 3/4, RA04/RA05, bagian akhir dan draf tertahan | Bila pasangan ikut, 1/3 dan 2/3. Bila dikecualikan dari sisa, 1/4 dan 3/4. |
| Janda, ibu dan satu anak perempuan | Total 19/24, RA04/RA05, tertahan | Bila ikut, 3/19, 4/19, 12/19. Bila dikecualikan dari sisa, 1/8, 7/32, 21/32. |
| Janda saja | Total 1/4, RA05, tertahan | Tentukan dulu penerima alternatif dan akibat jika pasangan tidak menerima radd. |
| Ibu dan satu anak perempuan | Total 2/3, RA04/RA06; simulasi 1/4 dan 3/4 | Kasus kontrol tanpa pasangan, perlu konfirmasi tidak ada calon lain. |
| Istri, anak laki-laki dan anak perempuan | RA03/RA07; ada penerima sisa, RA05 absen | Pembagian simulasi 1/8, 7/12, 7/24. |
| Suami, dua anak perempuan dan kedua orang tua | Total 5/4, RA02; RA05 absen | Contoh aul dengan total akhir satu. |
| Silsilah belum pasti, konflik pasangan, pengganti atau rezim BW | Penapisan awal menahan stage pecahan | Lengkapi bukti dan tentukan rezim/kelayakan sebelum menghitung. |

Angka pada kolom opsi adalah ilustrasi aritmetika atas dua pendekatan yang
ditelaah. Sistem web tidak memberi angka pembagian tersebut pada kasus pasangan
yang tertahan. Tanyakan kepada validator tentang dasar yang dipakai, status
perkawinan, bukti seluruh calon, kemungkinan ashabah lain, dan perlakuan sisa
bila pasangan menjadi satu-satunya calon. Bukti mesin ada di
`bukti-validasi/penutupan-teknis/pellet-sparql-final.log` dan
`audit/reproduksi-radd-rdf.json` dalam folder bukti yang sama.

### SOL-02: ayah tanpa anak dan hubungan dengan KHI 177

- `W-ayah-tanpa-anak` tertahan melalui RW04. Guard ini tetap dipertahankan;
  kalkulator lama belum diperluas atau dianggap tervalidasi.
- Sumber primer tambahan yang dibuka pada 12 Desember 2026:
  [SEMA 2/1994, JDIH MA](https://jdih.mahkamahagung.go.id/legal-product/sema-no-02-tahun-1994/download/dokumen).
  Isinya memberi konteks konfigurasi suami dan ibu untuk penjelasan bagian
  ayah tanpa anak. Ini tidak dipakai untuk menggeneralisasi semua konfigurasi.
- Teks PDF yang disajikan JDIH memuat perbedaan angka 117/177 dalam judul/isi.
  Perbedaan dicatat, tidak diperbaiki diam-diam menjadi kutipan resmi baru.
- Penelaah perlu membandingkan konfigurasi ayah saja, ayah + ibu + suami,
  ayah + ibu + istri, serta ayah + anak perempuan. Tetapkan aturan dan contoh
  yang disetujui sebelum mengubah guard atau rumus.

### SOL-03: subjek hak dan bukti pengecualian pertanahan

- RB36/RB37 serta RJ45/RJ46 menerima hasil pemeriksaan kelayakan sebagai
  fakta tri-state. Sistem belum menurunkannya sendiri dari jenis hak,
  kewarganegaraan, badan hukum, atau pengecualian yang lebih terinci.
- Validator: PPAT/pemeriksa pertanahan. Petakan jenis hak dan subjek yang
  didukung beserta bukti; ketidakjelasan harus tetap menahan kesiapan.
- Rujukan awal yang sudah ada: PP 24/1997 Pasal 37, 39, 41, 42, 45 dan
  PP 18/2021. Halaman
  [JDIH BPK PP 18/2021](https://peraturan.bpk.go.id/Details/161848/pp-no-18-tahun-2021)
  dibuka ulang; catatan resminya menyebut pencabutan Pasal 45(1)(e) PP 24/1997.
  Rujukan sengketa proyek tidak boleh diklaim sebagai penerapan pasal yang
  telah dicabut. Ini bukan pemeriksaan seluruh perubahan peraturan terbaru.
- RB03 kini menyebut kategori bukti kedudukan ahli waris dan alternatif.
  Rujukan langsungnya adalah [Permen ATR/BPN 16/2021, Pasal 111 ayat (1)](https://jdih.atrbpn.go.id/peraturan/download/1022/Permen%20ATR%20KBPN%20Nomor%2016%20Tahun%202021.pdf#page=26).
  Validasi bukti spesifik, bentuk kuasa pemohon dan pendaftaran bersama
  masih bergantung pada berkas dan aturan pelaksana yang berlaku.

### SOL-04: cakupan mandat, substitusi, dan berakhirnya kuasa

- Katalog menguji substitusi aktif (RK23) serta gabungan kuasa berakhir,
  lingkup kurang dan benturan (RK29/RK15/RK35). Ketiganya tetap menahan draf.
- Kewenangan pemberi, kesesuaian tindakan, dan keberlakuan masih hasil
  pemeriksaan yang dimasukkan pengguna, bukan autentikasi dokumen oleh sistem.
- Validator: notaris/PPAT. Cocokkan KUHPerdata 1792–1797 dan 1813–1818 dengan
  tindakan spesifik, pencabutan, pemberitahuan, substitusi dan pihak ketiga.
  Konfirmasi fakta yang diperlukan untuk menilai akibat terhadap pihak ketiga. [KUHPerdata, JDIH MA](https://jdih.mahkamahagung.go.id/legal-product/kitab-undang-undang-hukum-perdata/download/dokumen#page=327).
- Tinjau template, terutama klausul tindakan tambahan dan jangka waktu.
  Jangan menyetujui satu contoh seolah mencakup semua jenis kuasa.

## Cakupan pengetahuan yang perlu diperluas setelah keputusan domain

| Task | Yang sudah punya bukti teknis | Kasus prioritas untuk penelaah |
|---|---|---|
| Pewarisan | Nominal wasiat, saldo nol, keluarga inti dengan beberapa istri dan anak, ayah tanpa anak ditahan, pengganti+sengketa dirujuk | Silsilah pengganti, urutan kematian, penghalang individual/putusan, radd pasangan, anak angkat/wasiat wajibah, ahli waris hilang |
| Balik Nama | Jalur lelang/tukar menukar, bukti menurut alasan, waris tertunda+blokir+identitas kurang, penggabungan tertahan | Hak belum terdaftar, bukti alternatif/pengecualian, peralihan bersama beberapa ahli waris, subjek per jenis hak, pengecualian pajak |
| AJB | Penghambat gabungan, asal waris tertunda, harta bersama dan persetujuan, draf dicabut setelah koreksi fakta | Perjanjian perkawinan, wali/wakil, kuasa pendukung, wilayah kerja PPAT, penyelesaian beban dan pengecualian pajak |
| Surat Kuasa | Substitusi, kewenangan, benturan, kuasa berakhir, gerbang generator | Batas mandat nyata, peristiwa berakhir, akibat pada pihak ketiga, kuasa terkait tanah dan rumusan klausul |

Seluruh 17 competency question tetap berstatus sebagian. Kasus prioritas
bukan fitur yang diklaim sudah didukung. Tidak ada task kelima.

## Formulir keputusan penelaah (belum diisi)

- Identitas dan kompetensi penelaah: **belum tersedia**.
- Tanggal, versi ontology dan kode yang diperiksa: **belum tersedia**.
- Sumber resmi, pasal/ayat, versi/perubahan dan tanggal akses: **belum tersedia**.
- Fakta, bukti, pengecualian, serta wilayah penerapan: **belum tersedia**.
- Hasil hukum yang diharapkan, alasan dan batas kesimpulan: **belum tersedia**.
- Perbedaan dari output aktual dan rekomendasi perubahan: **belum tersedia**.
- Keputusan: **belum ditelaah** (setuju dalam cakupan / revisi / di luar cakupan).
- Bukti persetujuan tertulis dan tes ulang: **belum tersedia**.

## Gerbang penerimaan

Demo akademik mencakup kasus teruji dan jalur rujukan radd pasangan.

Rilis untuk penggunaan profesional berstatus **tertahan** sampai telaah hukum SOL-01–04 dan
sumber/pengecualian dalam cakupan rilis telah diselesaikan, setiap norma yang
dipakai disetujui penelaah yang kompeten, serta hasilnya dilengkapi tes
positif-negatif-unknown dan bukti regresi. Persetujuan satu kode tidak
mengesahkan seluruh ontology. Paket ini belum dikirim dan bukan persetujuan.

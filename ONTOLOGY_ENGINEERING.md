# Rekayasa Ontologi NOTEXPERT

Dokumen ini mencatat keputusan rekayasa ontology dan batas implementasi agar
model dapat ditinjau, diuji, dan dikembangkan secara bertahap. Ontologi utama
adalah `ontology/legalisasi-dokumen.ttl`; kelas dan properti dapat dilihat di
Protégé. Query demonstrasi ada di `sparql/`.

## 1. Kebutuhan dan cakupan

**Domain:** penyiapan dan pemeriksaan awal dokumen untuk pewarisan, balik nama
hak atas tanah, AJB oleh PPAT, dan surat kuasa.

**Pengguna:** pemohon yang menyiapkan berkas, pakar yang mengaudit aturan, serta
notaris/PPAT yang memeriksa hasil. Sistem memberi dukungan informasi, bukan
keputusan hukum atau pengganti pemeriksaan profesional.

**Pertanyaan yang harus dijawab:** apa fakta dan dokumen yang tercatat, aturan
apa yang terpicu, status awal berkas, bagian waris yang dihitung dalam cakupan
KHI, serta apa yang masih perlu dilengkapi atau dirujuk.

**Di luar cakupan saat ini:** penetapan keabsahan akta, pemeriksaan sertifikat
ke sistem pemerintah, nasihat hukum final, dan seluruh variasi ahli waris atau
rezim waris di luar yang didukung kalkulator.

## 2. Competency questions dan status cakupan

Katalog UI ada di `web/konten.py` (`CQS`). Empat CQ inti juga
dimodelkan di ontologi dengan kelas `PertanyaanKompetensi`, relasi
`mengujiAturan`, `diujiPada`, dan nama query yang bisa diperiksa. Status `sebagian` berarti baru ada dukungan untuk
sebagian input, aturan, atau rentang kasus; itu bukan klaim cakupan penuh.

| Kelompok | Pertanyaan | Cakupan kini |
|---|---|---|
| Waris | Siapa ahli waris dan berapa bagian masing-masing? | Sebagian; keluarga inti KHI dihitung |
| Waris | Apakah terjadi aul, radd, atau pas? | Sebagian; algoritme kalkulator |
| Waris | Berapa tirkah bersih setelah biaya, utang, dan wasiat? | Sebagian; kalkulator Python |
| Waris | Siapa terhalang dan mengapa? | Sebagian; belum semua ahli waris |
| Waris | Apakah fakta/dokumen cukup dan apa dasar pasalnya? | Sebagian; status ditahan bila tidak cukup |
| Balik nama | Dokumen apa diperlukan menurut alasan peralihan? | Sebagian; Pellet dan perbedaan dasar peralihan |
| Balik nama | Adakah penghalang sengketa, sita, blokir, atau waris? | Sebagian; Pellet pada input form |
| AJB | Apakah pihak/objek memenuhi prasyarat awal? | Sebagian; Pellet dan aturan draf |
| AJB | Apa yang masih tertunda sebelum PPAT? | Sebagian; temuan aturan terpicu |
| Kuasa | Data wajib apa yang kurang dan apakah perlu rujukan? | Sebagian; Pellet dan aturan draf |

### Pemetaan kasus demonstrasi

| CQ | Aksioma dan fakta | Aturan serta keluaran yang diharapkan | Query |
|---|---|---|---|
| CQ-W07 | `PerkaraWaris`, `AhliWarisAnakPerempuan`, `memakaiRezim`, `menerimaBagian`, `nilaiHartaBersamaDipisah` | `uji_waris_siap` diklasifikasikan sebagai `PerkaraDalamCakupanHitungKHI` melalui RS24. RW01 mengisi bagian awal 12/24. Pada `uji_waris_sengketa`, RS04 menghasilkan rujukan sehingga web menahan hasil kalkulator. | 06, 07, 09 |
| CQ-B04 | `PerkaraBalikNama`, `alasanPeralihan`, `nilaiObjekWarisan`, `nilaiWarisanSelesai`, `membutuhkanDokumen` | `uji_balik_nama_jual_beli` memerlukan `dok_AJB` melalui RB02. RB34 menandainya siap ditinjau. RB03 dan RB30 pada `uji_balik_nama_waris_tertahan` meminta bukti ahli waris dan merujuk. | 07, 10 |
| CQ-J03 | `PerkaraAJB`, `nilaiHartaBersama`, `nilaiPersetujuanDiperlukan`, `nilaiPasanganSetuju` | RJ42 menghasilkan siap tinjau pada `uji_ajb_siap`. RJ50 mengklasifikasikan `uji_ajb_harta_bertentangan` sebagai `PerkaraDenganFaktaBertentangan` dan meminta verifikasi. | 07, 11, 13 |
| CQ-K03 | `PerkaraSuratKuasa`, `jenisMandat`, `tujuanMandat`, `nilaiKuasaMasihBerlaku` | RK24 mengizinkan penyiapan draf pengurusan pada `uji_kuasa_siap`. RK29 merujuk `uji_kuasa_berakhir` dan menjelaskan pemeriksaan berakhirnya kuasa. RK31 dan RK33 mencakup mandat umum dan tindakan yang tidak sesuai. | 07, 12 |

Query 05 menguji bahwa relasi CQ menuju individu kasus dan metadata aturan
tersimpan. Status, tipe, dan bagian aktual dibaca dari Pellet atau dari salinan
graf yang berisi hasil inferensi.

## 3. Glosarium dan kamus istilah

| Istilah | Makna dalam model |
|---|---|
| Perkara | Satu permohonan/berkas yang diperiksa |
| LayananDokumen | Layanan yang diminta, misalnya waris atau AJB |
| Orang | Orang yang terlibat dalam perkara |
| PeranDalamPerkara | Kapasitas orang, misalnya pewaris atau pihak transaksi |
| Dokumen | Bukti atau keluaran yang terkait perkara |
| NilaiFakta | Nilai tri-state `nilai_ya`, `nilai_tidak`, atau `nilai_belumDiketahui` |
| Aturan | Metadata aturan SWRL, termasuk kode, sumber, dan status validasi |
| Status perkara | Hasil pemeriksaan awal seperti perlu verifikasi atau rujuk profesional |
| AhliWaris | Orang yang berpotensi menerima bagian menurut rezim waris |
| Tirkah | Harta peninggalan yang menjadi dasar hitungan waris |
| LKIF-Core | Ontologi rujukan untuk konsep hukum, peran, tindakan, proses, dan dokumen |

Istilah sumber disimpan sebagai label/comment atau metadata aturan. Semua aturan
masih berstatus draf; kesesuaian istilah dan sumber hukum perlu tinjauan ahli.

## 4. Kelas, relasi, dan nilai

**Kelas utama:** `Perkara`, `PerkaraWaris`, `PerkaraBalikNama`, `PerkaraAJB`,
`PerkaraSuratKuasa`, `Orang`, `PeranDalamPerkara`, `Dokumen`, `AhliWaris`,
`Aturan`, `NilaiFakta`, dan kelas status.

**Object properties utama:** `memintaLayanan`, `memilikiDokumen`,
`memilikiAhliWaris`, `memilikiStatus`, `terpicuAturan`, `menghasilkanKeluaran`,
`menyangkutObjek`, serta properti fakta per layanan seperti
`nilaiPihakLengkap` dan `nilaiBPHTBLengkap`.

**Datatype properties utama:** pembilang/penyebut bagian, jumlah ahli waris,
kode aturan, sumber pasal, dan status validasi.

Semua deklarasi konkret ada pada T-Box; gunakan query SPARQL properti untuk
melihat domain/range yang terserialisasi.

## 5. Asumsi dan batasan pemodelan

- Status fakta menggunakan tiga nilai eksplisit agar informasi kosong tidak
  dianggap `Tidak`.
- A-Box contoh berada dalam satu berkas Turtle untuk demonstrasi offline.
- Web membuat ABox terisolasi untuk setiap pengiriman. Java menyalin
  TBox/RBox lokal dan SWRL yang relevan dari ontologi utama, lalu memanggil
  Pellet. Tidak ada LLM dalam alur inferensi.
- Waris mengirim tipe peran keluarga, jumlah anak, dan fakta kelayakan awal.
  Pellet dapat menurunkan bagian awal terpilih. Perhitungan akhir pecahan,
  tirkah, wasiat, aul dan radd menggunakan Python. Aplikasi membuka kalkulator
  sesudah status siap ditinjau dihasilkan oleh ontologi.
- Beberapa status OWL dapat berlaku bersamaan ketika beberapa aturan memicu.
  Untuk tindakan di web, urutan prioritas adalah rujukan, dokumen belum
  lengkap, perlu verifikasi, lalu siap tinjau. Jika tidak ada status logis,
  aplikasi menampilkan keadaan belum bisa menentukan kesiapan.
- LKIF-Core diimpor untuk pemetaan konsep umum. Import lokal dikelola oleh
  `ontology/catalog-v001.xml`.
- OWL/SWRL dan kalkulator tidak membuktikan validitas hukum materiil.

## 6. Jaminan kualitas

Regresi memeriksa deklarasi atom, cakupan kode audit, fakta yang sengaja
dibiarkan tidak diketahui, konflik, bukti alternatif, kasus yang dapat
diperbaiki, pengamanan draf AJB, dan alur form. Delapan kasus `uji_*`
memuat fakta ilustratif untuk demonstrasi tanpa data nyata.

Profil OWL 2 DL dan konsistensi diperiksa bersama sepuluh impor LKIF. Sisa
simpul daftar RDF yang tidak terhubung ke aturan telah dibuang. Setiap modul
LKIF mendeklarasikan properti anotasi lisensinya tanpa perubahan norma atau
aksioma domain. Lihat [laporan bukti](LAPORAN_VALIDASI.md) untuk cakupan,
angka, dan pemeriksaan yang masih memerlukan peninjauan manusia.

## 7. Siklus perubahan

```text
Kebutuhan → CQ → istilah/kelas/properti → aturan + A-Box contoh
    → reasoner dan query → tes kualitas → review domain → rilis
```

Setiap perubahan aturan sebaiknya membawa: perubahan Turtle, satu contoh yang
memicu, satu contoh yang tidak memicu/berisiko, pembaruan CQ, dan hasil tes.

## 8. Koreksi lanjutan dan batas pembuktian

Lihat [laporan lanjutan](LAPORAN_SEMANTIK_LANJUTAN.md) dan
[audit seluruh aturan](bukti-validasi/audit-swrl.md). Runtime sekarang memuat
TBox/RBox closure impor dan seluruh SWRL, dengan ABox form terisolasi.
Semua aturan materiil RH/RA dan pemeriksaan wasiat KHI disyaratkan memakai
rezim KHI. Metadata prefiks tidak menjadi batas semantik runtime.

Nominal form sekarang diteruskan sebagai xsd:decimal. RT01 menurunkan tirkah
dan batas wasiat; RT02 mengurangi nominal hasil inferensi, bukan nilai mentah.
RT17–22 melengkapi dependensi nominal dan informasi belum diketahui. Nilai
bersih nonnegatif menjadi syarat RS08/RS24. Kalkulator pecahan akhir tetap
terpisah, dengan asumsi radd pasangan yang disebut eksplisit.

RH02/RH03 tidak lagi menghapus hak cucu hanya karena ada anak. RW04 meminta
verifikasi bagian ayah tanpa anak. Ketidakpastian ini tidak diselesaikan dengan
mengganti formula tanpa dasar hukum. Tindakan pemeriksaan untuk seluruh aturan
penghambat disimpan dalam RDF; arahan pemeriksaan proyek dibedakan dari norma.

Profil OWLAPI dan ekspresivitas menjelaskan skema OWL. Keduanya tidak menjadikan
seluruh SWRL sebagai OWL DL murni atau menjamin decidability aturan bebas.
Konstanta yang berbeda nama juga tidak otomatis differentFrom menurut OWL.

CQ-W03 kini mempunyai individu RDF dan query 15. Peta CQ sebelumnya tetap
berlaku untuk bagian yang diuji; seluruh 17 CQ belum dinyatakan selesai.


## 9. Audit independen dan kesiapan rilis

[Laporan independen](LAPORAN_AUDIT_INDEPENDEN.md) memisahkan saksi kasus teknis,
observasi gap semantik, dan validasi hukum. [Paket penelaah](PAKET_VALIDASI_PROFESIONAL.md)
memuat keputusan radd pasangan, KHI 177, kelayakan jenis hak, dan mandat yang
belum ditutup. Katalog tambahan tidak mengubah status seluruh CQ menjadi penuh.
Generator langsung kini memakai gerbang status Pellet untuk fakta terakhir
perkara yang sudah dikirim. Ontologi utama tidak diubah pada audit ini.

## 10. Pemeriksaan radd di jalur form

Fakta form → Pellet untuk penapisan dan nominal → total pecahan tetap eksak
dari kalkulator → Pellet untuk pemeriksaan ashabah dan RA → simulasi pecahan
hanya saat hasil selaras dan perkara siap. Kedua permintaan Pellet membangun
ABox terpisah dari fakta yang sama. Di tahap kedua, hanya pembilang dan
penyebut yang ditambahkan. RA07–RA09 memakai kelas cakupan, rezim KHI, jumlah
anak yang eksplisit dan fakta ayah yang relevan. RA10 menandai konflik ashabah.
RA05 mengalahkan status siap awal melalui prioritas status presentasi.
Tanpa fakta ashabah untuk total di bawah satu, RA03/RA04 belum terpicu.
RA06 memerlukan fakta eksplisit tanpa pasangan. Query 16 menghubungkan
kasus contoh dengan RA05, status dan total yang menjadi premisnya.

Draf membaca nominal dari Pellet serta pecahan eksak yang lolos
pemeriksaan. Generator menilai ulang data terakhir yang dikirim untuk kasus
yang dipilih. Contoh yang belum dikirim perlu melewati form seperti kasus baru.

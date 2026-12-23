# Web NOTEXPERT

Antarmuka menggunakan React dan TypeScript. FastAPI menerima fakta perkara,
meneruskannya ke adaptor Pellet, lalu mengirimkan kembali hasil penalaran dan
kode audit. Perhitungan pecahan waris dan templat surat menggunakan modul proyek
yang sama. Tidak diperlukan akun atau database. Jalankan satu proses FastAPI
karena fakta dan status analisis disimpan sementara dalam sesi proses tersebut.

## Desain antarmuka

Beranda memakai Space Grotesk dan Plus Jakarta Sans dari Fontsource. Satu latar
tetap menghubungkan semua bagian melalui transisi aurora dan pita kaca SVG.
Timbangan di hero memakai ilustrasi WebP transparan yang bergerak dalam
komposisi 2.5D. Diagram arsitektur memperlihatkan alur formulir React, FastAPI,
penalaran Pellet dengan OWL dan SWRL, hasil triase, dan pemeriksaan ulang sebelum
pembuatan draf. Tombol di hero dapat menjeda gerakan dekoratif saat idle.

GSAP ScrollTrigger mengikuti gulir bawaan browser dan menggerakkan galeri
horizontal di desktop. Motion memberi umpan balik tombol dan transisi rute.
Layar kecil dan pengaturan kurangi gerakan menampilkan layanan dalam urutan
vertikal. Di desktop, Tab menampilkan adegan layanan yang mendapat fokus.
Ilustrasi layanan juga tampil di kepala halaman layanan. Area kerja dan
Generator Surat memakai latar statis.

## Jalankan di Windows

Dari folder proyek, dengan Python 3.11+, Node.js 22.12 atau lebih baru, dan JDK 21 di
PATH, jalankan PowerShell:

```powershell
python -m pip install -r requirements-web.txt
npm.cmd --prefix web/client ci
npm.cmd --prefix web/client run build
python -m uvicorn api:app --app-dir web --host 127.0.0.1 --port 8503
```

Buka http://127.0.0.1:8503. Untuk pengembangan antarmuka, biarkan FastAPI berjalan
dan jalankan `npm.cmd --prefix web/client run dev` dari terminal kedua. Vite akan
meneruskan permintaan API ke port 8503.

## Siapkan Pellet di Windows

1. Ekstrak [Protégé 5.2.0](https://github.com/protegeproject/protege-distribution/releases/tag/v5.2.0)
   ke `C:\Aplikasi\Protege-5.2.0`. Folder dalamnya harus memiliki `bundles`
   dan `plugins`. Untuk lokasi lain, atur variabel lingkungan `NOTEXPERT_PROTEGE`
   ke folder yang memiliki kedua subfolder tersebut.
2. Masukkan [plugin Pellet 2.2.0](https://github.com/stardog-union/pellet/blob/master/protege/plugin/update.properties)
   ke folder `plugins` dengan nama `com.clarkparsia.protege.plugin.pellet-2.2.0.jar`.
3. Pasang dua pustaka Java berikut. Jika memilih folder lain, atur `NOTEXPERT_JARS`
   ke folder yang berisi kedua JAR ini.

```powershell
$notexpertJars = Join-Path $env:LOCALAPPDATA 'NotExpert/jars'
New-Item -ItemType Directory -Force -Path $notexpertJars | Out-Null
curl.exe -fL https://repo.maven.apache.org/maven2/org/tukaani/xz/1.9/xz-1.9.jar -o "$notexpertJars/xz-1.9.jar"
curl.exe -fL https://repo.maven.apache.org/maven2/net/sf/trove4j/trove4j/3.0.3/trove4j-3.0.3.jar -o "$notexpertJars/trove4j-3.0.3.jar"
```

Penyiapan Pellet di Linux masih mengikuti lokasi distribusi Protégé 5.2.0 di
`$HOME/Applications/Protege-5.2.0-linux/Protege-5.2.0` dan membutuhkan JDK serta
Maven di PATH. Server FastAPI dapat dijalankan dengan perintah yang sama.

## Alur perkara

1. Pilih **Pewarisan**, **Balik Nama**, **Akta Jual Beli**, atau **Surat Kuasa**.
2. Pilih **Kasus baru** atau contoh sintetis. Gunakan **Belum diketahui** untuk
   fakta yang belum dapat dipastikan. Nominal waris yang belum diketahui dapat
   dikosongkan. Jumlah calon ahli waris perlu diisi, termasuk nol bila dipastikan.
3. Pilih **Jalankan penalaran**. Panel hasil menunjukkan status, penghambat,
   dokumen, instansi, rekomendasi, dan jejak SWRL beserta sumber yang tersedia.
   Untuk layanan selain waris, simulasi kelengkapan memakai salinan fakta.
4. Buka **Generator Surat**. Pratinjau dan unduhan menjalankan pemeriksaan
   ulang di server berdasarkan hasil analisis terbaru untuk perkara tersebut.
   Mengubah isian perkara membatalkan hasil dan menghilangkan draf lama.
5. Tinjau setiap draf akademik bersama profesional sebelum digunakan.

Baca [rekayasa ontologi](../ONTOLOGY_ENGINEERING.md), [panduan SPARQL](../sparql/README.md)
dan [paket penelaah](../PAKET_VALIDASI_PROFESIONAL.md) untuk cakupan dan bukti
proyek.

## Uji regresi

```powershell
python -m pip install pytest httpx
python -m pytest -q -rs
```

Uji API menjalankan Pellet langsung saat dependensinya tersedia. Sebagian
modul uji lama mencari instalasi dengan jalur Linux dan akan dilewati pada
instalasi Windows biasa. Uji antarmuka lama memakai Streamlit secara terpisah.

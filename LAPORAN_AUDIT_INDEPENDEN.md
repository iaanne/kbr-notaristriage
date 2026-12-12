# NOTEXPERT: Independent Semantic Audit, Knowledge Coverage, Release Readiness

Audit lanjutan 12 Desember 2026 WIB. Melanjutkan laporan sebelumnya dan
mempertahankan seluruh perubahan lokal. Tidak ada commit, push, atau pengiriman
ke praktisi. Empat task tetap Pewarisan, Balik Nama, AJB, dan Surat Kuasa.

## Baseline yang diperiksa ulang

Dibaca: AGENTS.md, SESSION_GOAL.md, ONTOLOGY_ENGINEERING.md, dua laporan
validasi terdahulu, audit seluruh SWRL, sumber/runtime/form/draf/tes, Git status
serta diff. Perubahan lama termasuk penghapusan task kelima tidak dipulihkan.

Run baru `python -m pytest -q` sebelum patch: **93 passed**, satu warning plugin
pytest, 121,43 detik. Bukti `bukti-validasi/regresi-audit-independen-awal.txt`.
Python lingkungan dipakai karena proyek tidak mempunyai `.venv/bin/python`.

SHA-256 ontology sebelum/sesudah audit ini:
`81c4c10993a85bacd62fe744e4f66799d6cee74dd425e5540bf80605c2516f38`.
Metrik tetap 13.190 triple, 124 kelas, 117 object property, 36 data property,
161 individu non-audit, **230 aturan executable dan 254 kode audit**.
Tidak ada perubahan norma, Turtle, atau kalkulator pada kelanjutan ini.

## Temuan dan perbaikan yang dibuat

### DRAFT-01: generator langsung melewati gerbang perkara

Sebelum patch, tiga form contoh yang baru dikirim dan belum memenuhi kesiapan
(waris, balik nama, kuasa) tetap memperoleh dua tombol unduhan ketika dibuka
melalui Generator Surat. Jalur generator menggunakan template demo saat draf
modul tidak tersedia. Ini berbeda dari tombol draf modul yang sudah digerbang.

Tiga tes baru gagal sebelum patch tepat pada assertion bahwa unduhan seharusnya
tidak ada; bukti `bukti-validasi/reproduksi-gerbang-draf.txt`. Generator kini
mengambil fakta terakhir perkara yang sama dan menjalankan assessment Pellet.
Status penghambat menahan tampilan/unduhan, termasuk bila draf lama masih ada.
Untuk waris yang siap tetapi belum mempunyai simulasi draf, pengguna diarahkan
melalui modul. Template contoh yang belum pernah dikirim tetap diberi label
contoh. Perbaikan ini tidak memutuskan norma hukum di Python.

Tiga reproduksi lulus setelah patch (`perbaikan-gerbang-draf.txt`). Dua tes
lain memeriksa jalur draf baru yang siap lalu tertahan setelah fakta berubah;
keduanya termasuk regresi penuh akhir. Tes lama tidak dihapus atau dilonggarkan.

### SOL-01: gap radd pasangan dikonfirmasi, belum diputuskan

Katalog `W-radd-pasangan-form` menghasilkan status siap melalui RS08/RS18/RS24,
tanpa RA05. Ini observasi, **bukan** ekspektasi hukum yang dinyatakan lulus.
Form belum memberi total pembilang/penyebut dan nilai ashabah pada RA04.
Keterangan asumsi kalkulator tidak sama dengan penghambat yang terinferensi.

Diagnostik berpasangan pada `reproduksi-radd-rdf.json` memasukkan fakta RDF
sintetik tambahan 3/4 dan tidak ada ashabah. RA04/RA05/RA06 kemudian terpicu dan
status utama menjadi perlu verifikasi. Fakta tambahan sengaja diberikan untuk
menguji dependensi, bukan dihitung atau dibenarkan secara hukum oleh Python.

Keputusan integrasi dan penerapan KHI 193 disiapkan untuk GPT-6.2 Sol/penelaah
hukum. Tidak ada klaim reviewer tersebut telah memeriksa atau menyetujuinya.
Jangan rilis sebagai penyelesaian pecahan waris penuh sebelum gap ini ditutup.

## Knowledge coverage dan keterlacakan

`demo/kasus-audit-independen.json` memuat 16 input sintetik lengkap: 15 skenario
dengan ekspektasi implementasi dan satu observasi SOL-01. Skenario menambah
bukti kasus keluarga inti gabungan, wasiat dengan persetujuan, saldo nol,
pengganti+sengketa, lelang/tukar menukar, penggabungan, penghambat berlapis AJB,
substitusi, kewenangan dan kuasa berakhir. Seluruh 15 ekspektasi dipenuhi pada
run audit. Ini tidak menetapkan kebenaran hukum dari ekspektasi tersebut.

`python demo/audit_release.py` menulis:

- `hasil-kasus.json`: fakta masukan, hasil aktual Pellet, hash ontology/katalog.
- `inventaris-review.csv`: seluruh 254 kode, premis, konsekuen, sumber,
  tindakan dan saksi kasus pada katalog ini; tidak berisi persetujuan rekaan.
- `ringkasan.json`: ekspektasi gagal/observasi, kode belum disaksikan, dan URL.

Katalog tambahan menyaksikan **48 kode pada 44 aturan executable**. Ini hanya
cakupan katalog tambahan, bukan gabungan seluruh suite atau seluruh ABox.
Kode tanpa saksi bukan otomatis tidak terjangkau. Jumlah kode lebih besar dari
aturan karena aturan gabungan tetap mengeluarkan beberapa kode audit.

Semua 254 kode mempunyai sumber teks dan status draf; 39 mempunyai URL
tersimpan, 215 tidak. Kebijakan pemeriksaan proyek harus dibedakan dari norma
materiil; kekurangan URL bukan bukti suatu aturan salah dan adanya URL bukan
bukti ia benar. Audit struktural baru (`audit-independen/audit-swrl.md`) tidak
menemukan duplikasi kanonik, variabel head lepas, atau head status konflik.
Tiga kandidat redundansi lama tetap dicatat, tidak dihapus demi metrik.

Seluruh 17 CQ tetap sebagian. Tidak ada status CQ dinaikkan hanya berdasarkan
jumlah tes. Cakupan pengganti, penghalang individual, jenis hak/subjek,
pengecualian bukti, kuasa dan akibat terhadap pihak ketiga tetap agenda domain.

## Bahan primer tambahan untuk penelaah

[SEMA 2/1994 di JDIH MA](https://jdih.mahkamahagung.go.id/legal-product/sema-no-02-tahun-1994/download/dokumen)
dibuka sebagai PDF. Penjelasan mengenai ayah tanpa anak memiliki konteks suami
dan ibu; hal itu belum dijadikan rumus umum baru. Perbedaan angka 117/177 dalam
teks yang disajikan dicatat dalam paket, tidak disembunyikan.

[Halaman JDIH BPK PP 18/2021](https://peraturan.bpk.go.id/Details/161848/pp-no-18-tahun-2021)
dibuka ulang untuk catatan pencabutan Pasal 45(1)(e) PP 24/1997. Ini mendukung
pemisahan rujukan sengketa proyek dari norma pasal tersebut, bukan pemeriksaan
komprehensif keberlakuan semua peraturan pada tanggal audit.

[Paket validasi profesional](PAKET_VALIDASI_PROFESIONAL.md) memuat empat antrian
keputusan SOL-01–04, kebutuhan bukti, pasangan kasus, kompetensi validator,
formulir keputusan dan kriteria penerimaan. Paket siap ditinjau, belum disetujui.

## Kesiapan rilis dan batas bukti

- Demo akademik: tersedia dalam cakupan dan kasus teruji; sebutkan batas
  simulasi pecahan serta SOL-01 bila mendemokan radd pasangan.
- Penggunaan profesional: **HOLD**. Belum ada persetujuan ahli hukum atas norma,
  pengecualian dan draf; keputusan SOL-01–04 belum ditutup.
- Protégé 5.2.0, plugin Pellet 2.2.0, SWRLTab, SPARQL Query 2.0.1 tetap ada;
  kelanjutan ini tidak menginstal atau mengganti komponennya.
- Uji UI kelanjutan ini memakai widget Streamlit AppTest dengan Pellet aktual.
  Tidak ada klaim membuka ulang GUI Protégé atau browser aktual pada sesi ini.
- Bukti profil OWL 2 DL, SROIQ(D), konsistensi dan 15 query plugin tetap hasil
  sesi sebelumnya pada ontology dengan hash yang sama; tidak diklaim run baru.
- Riwayat Git masih lokal dan mengandung perubahan lama. Perubahan sesi ini
  terbatas pada gerbang generator, tes tambahan, katalog/audit dan dokumentasi.


## Hasil regresi akhir

`python -m pytest -q`: **113 passed**, satu warning plugin pytest, 159,65 detik.
Rinciannya 93 baseline + 15 kasus gabungan + 5 tes generator. Log lengkap ada di
`bukti-validasi/regresi-audit-independen-final.txt`. Kompilasi Python dan
`git diff --check` lulus. Audit katalog dan diagnostik RDF dapat dibuat ulang
melalui `python demo/audit_release.py`; inventaris tidak menimpa keputusan
reviewer. Status kesiapan profesional tetap HOLD, terpisah dari hasil tes.

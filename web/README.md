# Web NOTEXPERT

Jalankan dari folder proyek.

```bash
python3 -m streamlit run web/app.py --server.port 8502
```

1. Buka `http://127.0.0.1:8502` dan pilih **Pewarisan**, **Balik Nama**,
   **Akta Jual Beli**, atau **Surat Kuasa**.
2. Gunakan **Kasus baru** untuk memulai dari fakta kosong atau pilih contoh.
3. Jawab pertanyaan sesuai bukti yang sudah diperiksa. Gunakan **Belum
   diketahui** ketika fakta belum dapat dipastikan.
4. Pilih **Jalankan penalaran**. Hasil menunjukkan status, dasar SWRL,
   dokumen yang diperlukan, kemungkinan konflik, dan tindakan korektif.
5. Bila tersedia, gunakan draf untuk tinjauan profesional. Contoh dokumen di
   Generator Surat diberi label sebagai contoh. Perubahan fakta AJB dalam
   kasus yang sama memicu penilaian ulang sebelum draf dapat diunduh.

Simulasi non-waris hanya melengkapi beberapa fakta yang belum diketahui untuk
menguji satu kemungkinan. Perbaikan fakta aktual tetap dimasukkan dan dikirim
ulang dari formulir. Waris menampilkan hitungan nominal dan pecahan secara
terpisah setelah pemeriksaan Pellet. Lihat
[rekayasa ontologi](../ONTOLOGY_ENGINEERING.md) untuk jalur inferensi dan batasnya.

Nominal waris juga masuk ke Pellet. Panel **Nominal yang diturunkan Pellet**
memisahkan tirkah dan wasiat hasil SWRL dari simulasi pecahan akhir. Bila ada
wasiat, isi, penerima dan bukti formal perlu dinyatakan sudah diperiksa.


Generator Surat memeriksa ulang fakta terakhir perkara yang sudah dikirim.
Status penghambat dari Pellet menahan unduhan walaupun draf lama masih ada di
sesi. Perkara demo yang belum pernah dikirim tetap diberi label contoh.
Lihat [paket penelaah](../PAKET_VALIDASI_PROFESIONAL.md) untuk batas semantik
serta keputusan hukum yang masih tertunda, termasuk radd pasangan.

Pada alur terbaru, Generator Surat juga meminta penalaran atas perkara contoh
sebelum menyediakan unduhan. Untuk waris, nominal draf berasal dari Pellet.
Pellet mengklasifikasikan kasus radd dengan pasangan lewat RA05 dan menahan
tabel bagian akhir serta draf. Keterangan hukum dan contoh pembanding tersedia
di paket penelaah.

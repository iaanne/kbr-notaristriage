# NOTEXPERT · Mother of Law

UI editorial berbasis task, bukan chatbot. Palet 60% parchment #F0E7D5, 30% hijau hukum #1F4D36, dan 10% emas #B08A46: navbar parchment dengan garis tipis, latar parchment dengan sentuhan emas, aksen hijau, hero Themis duotone hijau, dan satu jenis huruf, Times New Roman. Tidak ada input percakapan bebas. Pengguna
memilih task, memuat kasus contoh, mengisi data, lalu melihat hasil penalaran.

## Jalankan

Dari folder proyek `Projek/legalisasi-dokumen`:

```bash
streamlit run web/app.py --server.port 8502
```

Buka `http://127.0.0.1:8502`.

## Dua mode

- **Klien**: melihat layanan, formulir, hasil, dokumen, langkah berikutnya, dan
  draf surat. Kode aturan, tabel audit, ontologi, dan referensi teknis
  disembunyikan.
- **Pakar**: melihat semua yang dilihat klien, ditambah aturan yang terpicu,
  sumber pasal, tabel aturan modul, eksplorasi ontologi, KB & formalisme,
  aturan SWRL, rumus, CQ, dan glosarium.

Semua form non-waris menjalankan Pellet langsung atas fakta form. Pakar melihat
aturan terpicu dan Klien melihat temuan serta langkah berikutnya.

## Pemeriksaan dan batas eksekusi

- Terdapat 213 aturan SWRL. Semua masih berstatus draf dan belum divalidasi ahli hukum.
- AJB dinilai oleh Pellet 2.2.0 memakai SWRL yang sama dengan ontology Protégé.
- Balik nama, surat kuasa, dan lintas layanan juga dikirim ke modul SWRL masing-masing.
- Hasil menampilkan jumlah gerbang yang lulus, jumlah fakta yang diperiksa, serta
  rincian lulus, belum lengkap, perlu verifikasi, dan rujuk profesional.
- Tombol **Simulasi perbaikan** mengisi fakta penghambat dengan nilai yang
  diharapkan. Hasilnya diberi label simulasi, bukan hasil atas fakta saat ini.
- Pemeriksaan AJB mencakup pihak, kewenangan penjual, sertifikat, kecocokan objek,
  pajak, BPHTB, PPh, sengketa, warisan, persetujuan pasangan, hak tanggungan,
  wilayah kerja PPAT, dan benturan kepentingan PPAT.
- Ontologi punya aturan SWRL langsung untuk pemeriksaan AJB. Runtime form
  menggunakan modul aturan RJ dari ontology dan Pellet 2.2.0 yang dibundel dengan
  Protégé 5.2.0. Hasil form bukan snapshot.
- Laporan kesiapan AJB selalu ditampilkan. Draf AJB hanya dibuka jika semua enam
  gerbang lulus dan status menjadi siap ditinjau profesional.
- Setiap temuan menampilkan kode, judul, sumber, status aturan, serta anteseden
  dan konsekuen SWRL yang benar-benar terpicu oleh reasoner.
- Pembagian waris dihitung oleh `demo/pembagi.py` menggunakan pecahan rasional.
- Fakta form semua layanan non-waris dikirim ke Pellet. Status siap hanya muncul
  jika ada konsekuen kesiapan eksplisit pada ontology.
- Nilai `Belum diketahui` tidak disamakan dengan `Tidak`. Risiko dan data kosong
  menahan kesimpulan otomatis.
- Status siap hanya berarti siap ditinjau profesional. Status tersebut bukan
  konfirmasi legalitas, validitas akta, atau jaminan pendaftaran.

## Generator surat

Menu **Generator Surat** di bagian **PRAXIS · GRAMMATA**:

- Surat Kuasa.
- Surat Keterangan Waris.
- Surat Permohonan Balik Nama.
- Akta Jual Beli, hanya muncul setelah pemeriksaan AJB melewati enam gerbang.

Keluaran berupa pratinjau, unduhan `.txt`, dan unduhan `.docx`. Semua surat
adalah draf untuk diperiksa notaris atau PPAT, bukan akta final.

## Aset

- `assets/themis-legal-green-tall.jpg`: foto patung Lady Justice (Themis/Justitia), Civil Court Melbourne, oleh DP Singh Bhullar, CC BY-SA 4.0, Wikimedia Commons. Diolah menjadi duotone hijau hukum dan halftone. Kredit wajib dipertahankan.

## Berkas

- `app.py`: tema, navigasi, halaman, form, hasil.
- `data_kasus.py`: membaca Turtle dan menyusun fakta, dokumen, aturan.
- `ontology_model.py`: metrik, elemen ontologi, dan tabel aturan SWRL.
- `task_reasoning.py`: normalisasi nilai fakta untuk simulasi perbaikan; bukan
  evaluator hasil form.
- `konten.py`: task, CQ, rumus, glosarium, referensi.
- `surat.py`: template surat dan ekspor `.docx`.
- `reasoning_demo.json`: snapshot lama untuk contoh demo; tidak dipakai sebagai
  hasil pemeriksaan AJB interaktif.

Snapshot bukan hasil form interaktif. Form non-waris diproses melalui Pellet;
pembagian waris dihitung oleh `demo/pembagi.py`.

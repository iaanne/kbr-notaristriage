# NOTEXPERT · Mother of Law

UI editorial berbasis task, bukan chatbot. Tema gelap maroon dengan hero Athena, tipografi Oswald, dan aksen merah. Tidak ada input percakapan bebas. Pengguna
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

Keduanya memakai mesin dan data yang sama. Bedanya akses dan cara penyajian,
bukan hasil penalaran.

## Generator surat

Menu **Generator Surat** di bagian **PRAXIS · GRAMMATA**:

- Surat Kuasa.
- Surat Keterangan Waris.
- Surat Permohonan Balik Nama.

Keluaran berupa pratinjau, unduhan `.txt`, dan unduhan `.docx`. Semua surat
adalah draf untuk diperiksa notaris atau PPAT, bukan akta final.

## Aset

- `assets/athena-hero.jpg`: foto patung Athena Giustiniani, Wrest Park, domain publik, Wikimedia Commons. Diolah menjadi duotone maroon dan halftone.

## Berkas

- `app.py`: tema, navigasi, halaman, form, hasil.
- `data_kasus.py`: membaca Turtle dan menyusun fakta, dokumen, aturan.
- `ontology_model.py`: metrik, elemen ontologi, dan tabel aturan SWRL.
- `konten.py`: task, CQ, rumus, glosarium, referensi.
- `surat.py`: template surat dan ekspor `.docx`.
- `reasoning_demo.json`: snapshot aturan dan status untuk enam kasus demo.

Snapshot dibuat dari Pellet 2.2.0. Perhitungan waris dihitung ulang oleh
`demo/pembagi.py`, bukan dari snapshot.

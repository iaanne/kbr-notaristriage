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

Keduanya memakai evaluator form yang sama. Pakar melihat identitas aturan
rujukan, sedangkan Klien melihat temuan dan langkah berikutnya.

## Pemeriksaan dan batas eksekusi

- Terdapat 200 aturan SWRL. Semua masih berstatus draf dan belum divalidasi ahli hukum.
- Form non-waris dinilai oleh `task_reasoning.py` melalui enam gerbang pemeriksaan.
- Pembagian waris dihitung oleh `demo/pembagi.py` menggunakan pecahan rasional.
- Form tidak mengirim fakta ke mesin eksekusi SWRL atau Pellet. Kode aturan yang
  tampil adalah rujukan konsep dalam ontology, bukan log inferensi langsung.
- Nilai `Belum diketahui` tidak disamakan dengan `Tidak`. Risiko dan data kosong
  menahan kesimpulan otomatis.
- Status siap hanya berarti siap ditinjau profesional. Status tersebut bukan
  konfirmasi legalitas, validitas akta, atau jaminan pendaftaran.

## Generator surat

Menu **Generator Surat** di bagian **PRAXIS · GRAMMATA**:

- Surat Kuasa.
- Surat Keterangan Waris.
- Surat Permohonan Balik Nama.

Keluaran berupa pratinjau, unduhan `.txt`, dan unduhan `.docx`. Semua surat
adalah draf untuk diperiksa notaris atau PPAT, bukan akta final.

## Aset

- `assets/themis-legal-green-tall.jpg`: foto patung Lady Justice (Themis/Justitia), Civil Court Melbourne, oleh DP Singh Bhullar, CC BY-SA 4.0, Wikimedia Commons. Diolah menjadi duotone hijau hukum dan halftone. Kredit wajib dipertahankan.

## Berkas

- `app.py`: tema, navigasi, halaman, form, hasil.
- `data_kasus.py`: membaca Turtle dan menyusun fakta, dokumen, aturan.
- `ontology_model.py`: metrik, elemen ontologi, dan tabel aturan SWRL.
- `task_reasoning.py`: gerbang pemeriksaan dinamis untuk task non-waris.
- `konten.py`: task, CQ, rumus, glosarium, referensi.
- `surat.py`: template surat dan ekspor `.docx`.
- `reasoning_demo.json`: snapshot aturan dan status untuk enam kasus demo,
  dihasilkan dengan Pellet 2.2.0.

Snapshot bukan hasil form interaktif. Pemeriksaan waris dihitung ulang oleh
`demo/pembagi.py`; pemeriksaan task lainnya dihitung oleh `task_reasoning.py`.

# NOTEXPERT · Mother of Law

Knowledge base dan sistem pakar untuk legalisasi dokumen: pewarisan, balik nama
hak atas tanah, Akta Jual Beli oleh PPAT, dan surat kuasa notariil.

Web memakai tema editorial gelap maroon dengan aksen cream dan gold, hero Athena
Giustiniani, serta tipografi Oswald, Mona Sans, dan IBM Plex Mono.

## Fitur

- Ontology OWL 2 DL SROIQ(D) dengan 100 aturan SWRL dan 10 modul LKIF-Core.
- Pembagi waris KHI dengan pecahan eksak: tirkah, wasiat, aul, radd, asul masalah.
- Tiga rezim ditampilkan eksplisit. KHI dihitung; BW dan adat ditandai rujuk profesional.
- UI dua mode: KLIEN untuk layanan, PAKAR untuk audit aturan dan ontology.
- Generator draf surat kuasa, surat keterangan waris, dan permohonan balik nama.
- Eksplorasi ontology, tabel aturan SWRL, rumus, competency question, dan glosarium.

## Jalankan

```bash
streamlit run web/app.py --server.port 8502
```

Buka `http://127.0.0.1:8502`.

Uji pembagi:

```bash
python3 -m unittest discover -s tests -v
```

## Struktur

```text
ontology/legalisasi-dokumen.ttl   T-Box, R-Box, A-Box dalam satu Turtle
ontology/external/lkif/           10 modul LKIF-Core
ontology/catalog-v001.xml         katalog impor LKIF untuk Protege
demo/pembagi.py                   mesin pecahan dan pembagian waris
demo/dari_ontology.py             pembaca fakta Turtle untuk pembagi
demo/uji-inference-mini.ttl       uji penalaran cepat 30 aturan, 1 kasus
web/app.py                        UI Streamlit
web/data_kasus.py                 data kasus untuk UI
web/ontology_model.py             pembaca metrik dan aturan
web/konten.py                     task, CQ, protokol, rumus, glosarium
web/surat.py                      template surat dan ekspor docx
web/assets/athena-hero.jpg        hero Athena, duotone maroon
tests/test_pembagi.py             11 tes pembagi waris
```

## Batasan

- Pembagi v0.1 menghitung keluarga inti KHI: pasangan, ibu, ayah, dan anak.
- Ahli waris lain, termasuk saudara, cucu, kakek/nenek, dan pengganti, ditahan
  dengan status perlu verifikasi sampai aturannya diuji.
- Semua aturan berstatus draf dan perlu validasi ahli hukum.
- Surat yang dihasilkan adalah draf untuk diperiksa notaris atau PPAT.

## Kredit gambar

Foto patung Athena Giustiniani, Wrest Park, Bedfordshire, domain publik,
Wikimedia Commons. Diolah menjadi duotone maroon dan halftone.

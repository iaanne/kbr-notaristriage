# SPARQL di Protégé 5.2.0

Buka `ontology/legalisasi-dokumen.ttl`. Impor LKIF lokal menggunakan
`ontology/catalog-v001.xml`. Jalankan Pellet 2.2.0 dari menu **Reasoner**.
Untuk SPARQL, buka tab **SPARQL Query**, tempel isi satu berkas `.rq`, lalu
jalankan query.

Plugin **SPARQL Query 2.0.1** memerlukan **OWLAPI RDF Library 2.0.3** pada
instalasi ini. Versi RDF Library 2.0.2 dapat membuat tab tampil kosong karena
perubahan antarmuka OWLAPI. Lihat [masalah kompatibilitas resmi](https://github.com/protegeproject/rdf-library/issues/4)
dan [rilis RDF Library 2.0.3](https://github.com/protegeproject/rdf-library/releases/tag/rdf-library-2.0.3).

## Memilih query

| Query | Hasil yang ditelusuri |
|---|---|
| `01`–`04` | Kelas, hierarki, serta properti objek dan data |
| `05_competency_questions.rq` | Empat CQ inti, aturan terkait, dan kasus uji |
| `06_case_status.rq` | Kasus dari empat task dan status tersedia |
| `07_triggered_rules.rq` | Kode aturan yang benar-benar terhubung ke perkara, sumber dan tindakan |
| `08_imports.rq` | Triple deklarasi impor pada graf RDF yang menyimpan header ontologi |
| `09_waris_bagian.rq` | Bagian awal atau jenis bagian waris pada ABox |
| `10_balik_nama_bukti.rq` | Bukti yang dibutuhkan menurut dasar peralihan |
| `11_ajb_penghambat.rq` | Harta bersama, persetujuan, status dan kode pemeriksaan |
| `12_kuasa_mandat.rq` | Jenis mandat, tindakan dan keberlakuan kuasa |
| `13_konflik_fakta.rq` | Perkara dengan fakta bertentangan dan tindakan korektif |
| `14_rule_catalog.rq` | Katalog kode audit, sumber dan status validasi |
| `15_waris_tirkah.rq` | Nominal wasiat mentah, nominal yang diperhitungkan, batas dan tirkah bersih dari Pellet |

**Fakta eksplisit dan hasil inferensi.** Mulai dengan `05` untuk melihat
peta CQ dan `11` untuk melihat fakta yang dicatat. Plugin standar membaca
aksioma yang ada di graf. Untuk menanyakan hasil Pellet, muat salinan ontologi
yang berisi aksioma hasil inferensi atau ekspor aksioma hasil inferensi dari
Protégé ke salinan terpisah. Jalankan `07`, `09`, dan `13` pada salinan
tersebut. Bagian waris awal dalam query `09` masih memerlukan pemeriksaan
status perkara dan hitungan akhir. Untuk melihat impor yang sebenarnya di
Protégé, gunakan **Active Ontology → Ontology imports**. Plugin bisa
melewatkan header `owl:imports` sehingga query `08` mengembalikan nol baris.

Salinan demonstrasi terbaru berada di `bukti-validasi/inferred-demo.ttl`.
Katalog impor di folder tersebut menunjuk modul lokal agar dapat dibuka offline.
Gunakan query 15 untuk membandingkan dua contoh wasiat dengan persetujuan berbeda.

`16_waris_radd_pasangan.rq` menunjukkan dua contoh radd pasangan dengan
RA05. Hasil kosong pada graf eksplisit. Pada salinan
`bukti-validasi/penutupan-teknis/inferred-final.ttl` hasilnya dua baris,
duda 3/4 dan janda 5/8 untuk **total bagian tetap sebelum penyesuaian**.
Query menunjukkan penghambat draf, bersama klasifikasi radd dari Pellet.

# Validasi interaktif NOTEXPERT

Ontologi utama menggunakan hash SHA-256
`8da130da4c049909394423b254ab632a806a6f3f4416668d82e28ed3056e95f7`.

## Protégé 5.2.0

1. Peluncur Protégé yang sudah ada membuka berkas utama. Active Ontology
   menampilkan SROIQ(D), impor LKIF lokal, dan tab SWRL serta SPARQL.
2. Menu Reasoner memilih Pellet. Start reasoner membuka dialog klasifikasi
   dan selesai dengan status **Reasoner active**. Bukti
   [Active Ontology](protege-reasoner-active.png).
3. [SWRLTab](protege-swrl-tab.png) menampilkan RA01–RA10 pada berkas utama.
   Pemeriksaan inferensi menggunakan Pellet yang aktif di GUI.
4. DL Query pada **berkas utama**, dengan opsi Instances, mengeksekusi
   `PerkaraDenganFaktaBertentangan or (terpicuAturan value aturan_RA05) or (terpicuAturan value aturan_RB02) or (terpicuAturan value aturan_RK29)`.
   Enam individu tampil, termasuk contoh AJB konflik, balik nama jual beli,
   kuasa berakhir, serta dua contoh radd pasangan.
   [Hasil DL Query](protege-dl-empat-task.png).
5. SPARQL Query 2.0.1 membuka [graf hasil Pellet](inferred-final.ttl).
   Eksekusi melalui tombol Execute memberi dua baris RA05 untuk duda 3/4
   dan janda 5/8. Query empat task menampilkan RJ50, RB02, RK29 dan RA05.
   Kedua status waris terlihat sesuai sifat inferensi OWL. Web mengambil
   prioritas perlu verifikasi. [Hasil dua query](protege-sparql-empat-task.png).
6. Pemeriksaan eksplisit profil dan konsistensi memakai OWLAPI dan Pellet
   versi instalasi yang sama. Closure berisi 11 ontologi dan profil OWL 2 DL
   lulus. Mesin SPARQL plugin menjalankan 16 query pada graf eksplisit dan
   graf materialisasi. Query 16 menghasilkan 0 kemudian 2 baris.
   [Log verifier Java](pellet-sparql-final.log).

## Browser dan Streamlit

- Server validasi memakai localhost 8503. Duda, satu anak perempuan, fakta
  KHI lengkap, harta Rp12 juta dan tanpa deduksi. Web menampilkan total
  3/4, RA05, perlu verifikasi dan tanpa tombol draf. [Bukti](web-radd-ditahan.png).
- Penambahan satu anak laki-laki dan pengiriman ulang memunculkan RA03
  tanpa RA05. Tombol draf membuka Generator Surat dan draf/unduhan tersedia
  dengan tirkah bersih Rp12 juta.
- Form kosong Balik Nama, AJB, dan Surat Kuasa disubmit di browser. Ketiganya
  menampilkan perlu verifikasi dengan RB32, RJ48, dan RK34 tanpa unduhan.
- Regresi AppTest melengkapi interaksi browser dengan fakta positif,
  perubahan fakta, penghambat gabungan dan beberapa jalur generator.

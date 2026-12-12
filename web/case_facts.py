"""Vocabulary shared by form widgets and the Pellet fact adapter."""
UNKNOWN = "Belum diketahui"
TRI = (UNKNOWN, "Ya", "Tidak")

EXTRA_FIELDS = {
    "waris": (
        ("rezim", "Rezim hukum yang akan diperiksa", (UNKNOWN, "KHI", "KUHPerdata", "Adat")),
        ("dokumen_lengkap", "Bukti kematian dan keluarga sudah diperiksa", TRI),
        ("harta_bersama_dipisah", "Harta kotor hanya bagian pewaris setelah pemisahan harta bersama (jika ada)", TRI),
        ("calon_lain", "Ada calon ahli waris lain atau penghalang yang perlu diperiksa", TRI),
        ("wasiat_jelas", "Jika ada wasiat: isi, penerima, kepemilikan objek, dan bukti formal sudah diperiksa", TRI),
    ),
    "balik_nama": (
        ("objek_warisan", "Objek berasal dari warisan", TRI),
        ("pemohon_layak", "Kelayakan pemohon untuk jenis hak sudah dipastikan", TRI),
        ("bukti_hak_cocok", "Bukti hak cocok dengan daftar Kantor Pertanahan", TRI),
        ("bebas_beban", "Bidang telah dipastikan bebas dari beban yang tercatat", TRI),
    ),
    "ajb": (
        ("harta_bersama", "Objek merupakan harta bersama", TRI),
        ("pihak_cakap", "Kecakapan pihak serta kewenangan wakil (jika ada) sudah dipastikan", TRI),
        ("pembeli_layak", "Kelayakan pembeli untuk menerima jenis hak sudah dipastikan", TRI),
    ),
    "kuasa": (
        ("jenis_mandat", "Jenis mandat", (UNKNOWN, "Umum", "Khusus")),
        ("tindakan_diminta", "Tindakan yang akan dilakukan", (UNKNOWN, "Pengurusan", "Tanda tangan AJB")),
        ("benturan_wakil", "Ada benturan kepentingan wakil", TRI),
        ("pemberi_berwenang", "Pemberi berwenang atas objek atau urusan", TRI),
        ("tindakan_sesuai", "Tindakan yang diminta tercakup dalam mandat", TRI),
        ("kuasa_aktif", "Kuasa masih berlaku pada tanggal tindakan setelah cek pencabutan dan sebab berakhir", TRI),
    ),
}


def corrected_preview(task, facts):
    """Complete unknown evidence in a hypothetical copy; retain adverse facts."""
    expected = {
        "balik_nama": {"identitas": "Ya", "dokumen_dasar": "Ya", "sertifikat": "Ya",
                       "objek_cocok": "Ya", "pajak": "Ya", "blokir": "Tidak",
                       "sengketa": "Tidak", "pemohon_layak": "Ya", "bukti_hak_cocok": "Ya",
                       "bebas_beban": "Ya"},
        "ajb": {"pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
                "objek_cocok": "Ya", "pajak": "Ya", "blokir": "Tidak", "sengketa": "Tidak",
                "ppat": "Ya", "hak_tanggungan": "Ya", "bphtb": "Ya", "pph": "Ya",
                "ppat_wilayah": "Ya", "ppat_benturan": "Ya", "pihak_cakap": "Ya",
                "pembeli_layak": "Ya"},
        "kuasa": {"identitas_pemberi": "Ya", "identitas_penerima": "Ya", "lingkup": "Ya",
                  "objek_jelas": "Ya", "masa_berlaku": "Ya", "pemberi_berwenang": "Ya",
                  "tindakan_sesuai": "Ya", "kuasa_aktif": "Ya"},
    }
    return facts | {k: v for k, v in expected[task].items() if facts.get(k, UNKNOWN) == UNKNOWN}

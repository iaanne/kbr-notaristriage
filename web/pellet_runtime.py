"""Live Pellet bridge for form facts. Java/Pellet performs all rule evaluation."""
from __future__ import annotations

import atexit
import subprocess
import sys
import zipfile
import os
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from fractions import Fraction
from threading import Lock
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://example.org/kbr/legalisasi-dokumen#"
_PROTEGE_CANDIDATES = (
    Path(r"C:\Aplikasi\Protege-5.2.0\Protege-5.2.0"),
    Path.home() / "Applications/Protege-5.2.0-linux/Protege-5.2.0",
)
PROTEGE = next((path for path in _PROTEGE_CANDIDATES if path.is_dir()), _PROTEGE_CANDIDATES[0])
HELPER = ROOT / "web/java/PelletFormServer.java"
sys.path.insert(0, str(ROOT / "demo"))
import pembagi

FACT_PROPERTIES = {
    "pihak": "nilaiPihakLengkap", "penjual_pemilik": "nilaiPenjualPemilik",
    "sertifikat": "nilaiSertifikatAda", "objek_cocok": "nilaiDataObjekCocok",
    "pajak": "nilaiPajakLengkap", "sengketa": "nilaiObjekSengketa",
    "objek_warisan": "nilaiObjekWarisan", "warisan_selesai": "nilaiWarisanSelesai",
    "persetujuan_diperlukan": "nilaiPersetujuanDiperlukan",
    "pasangan_setuju": "nilaiPasanganSetuju", "ppat": "nilaiPPATDipastikan",
    "harta_bersama": "nilaiHartaBersama",
    "hak_tanggungan": "nilaiHakTanggunganBebas", "bphtb": "nilaiBPHTBLengkap",
    "pph": "nilaiPPhLengkap", "ppat_wilayah": "nilaiPPATWilayah",
    "ppat_benturan": "nilaiPPATBebasBenturan", "blokir": "nilaiBlokirSita",
}

TASKS = {
    "waris": ("RW,RH,RT,RA,RS", "PerkaraWaris", {
        "rezim": "memakaiRezim", "fakta_lengkap": "nilaiFaktaLengkap",
        "ada_sengketa": "nilaiAdaSengketa", "dokumen_lengkap": "nilaiDokumenLengkap",
        "harta_bersama_dipisah": "nilaiHartaBersamaDipisah", "calon_lain": "nilaiCalonDiLuarCakupan",
        "wasiat_jelas": "nilaiWasiatJelas",
        "semua_ahli_waris_setuju_wasiat": "nilaiPersetujuanSemuaAhliWaris",
        "wasiat_untuk_ahli_waris": "wasiatUntukAhliWaris",
    }),
    "ajb": ("RJ", "PerkaraAJB", FACT_PROPERTIES | {
        "pihak_cakap": "nilaiKecakapanPihak", "pembeli_layak": "nilaiKelayakanPembeli",
    }),
    "balik_nama": ("RB", "PerkaraBalikNama", {
        "alasan":"alasanPeralihan",
        "identitas":"nilaiIdentitasLengkap", "dokumen_dasar":"nilaiDokumenDasarAda",
        "sertifikat":"nilaiSertifikatAda", "objek_cocok":"nilaiDataObjekCocok",
        "pajak":"nilaiPajakLengkap", "blokir":"nilaiBlokirSita",
        "sengketa":"nilaiAdaSengketa", "objek_warisan":"nilaiObjekWarisan",
        "warisan_selesai":"nilaiWarisanSelesai", "pemohon_layak": "nilaiKelayakanPemohon",
        "bukti_hak_cocok": "nilaiBuktiHakCocok", "bebas_beban": "nilaiBebanBebas",
    }),
    "kuasa": ("RK", "PerkaraSuratKuasa", {
        "identitas_pemberi":"nilaiIdentitasPemberiLengkap",
        "identitas_penerima":"nilaiIdentitasPenerimaLengkap",
        "tujuan":"nilaiTujuanKuasaJelas", "lingkup":"nilaiLingkupKuasa",
        "objek_jelas":"nilaiObjekKuasaJelas", "masa_berlaku":"nilaiMasaBerlakuJelas",
        "pengalihan":"lingkupPengalihanHak", "substitusi":"nilaiSubstitusiKuasa",
        "benturan_wakil": "nilaiBenturanWakil",
        "jenis_mandat": "jenisMandat", "tindakan_diminta": "tujuanMandat",
        "pemberi_berwenang": "nilaiKewenanganPemberi",
        "tindakan_sesuai": "nilaiWakilSesuaiMandat", "kuasa_aktif": "nilaiKuasaMasihBerlaku",
    }),

}


@lru_cache(maxsize=1)
def _process():
    java_candidates = (PROTEGE / "jre/bin/java", PROTEGE / "java8/jdk8u514-b01-jre/bin/java.exe")
    java = next((path for path in java_candidates if path.exists()), java_candidates[0])
    plugin = PROTEGE / "plugins/com.clarkparsia.protege.plugin.pellet-2.2.0.jar"
    if not java.exists() or not plugin.exists():
        raise RuntimeError("Protégé 5.2.0 dengan Pellet 2.2.0 tidak ditemukan")
    libs = Path.home() / ".cache/notexpert/pellet22/pellet22/lib"
    if not (libs / "pellet-core.jar").exists():
        libs.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(plugin) as archive:
            for member in archive.namelist():
                if member.startswith("lib/") and member.endswith(".jar"):
                    archive.extract(member, libs.parent / "pellet22")
    for artifact, jar in (
        ("org.tukaani:xz:1.9", Path.home() / ".m2/repository/org/tukaani/xz/1.9/xz-1.9.jar"),
        ("net.sf.trove4j:trove4j:3.0.3", Path.home() / ".m2/repository/net/sf/trove4j/trove4j/3.0.3/trove4j-3.0.3.jar"),
    ):
        if not jar.exists():
            subprocess.run(["mvn", "-q", "dependency:get", f"-Dartifact={artifact}"], check=True)
    source = ROOT / "web/java/PelletFormServer.java"
    javac = "javac"
    classes = Path.home() / ".cache/notexpert/classes"
    classes.mkdir(parents=True, exist_ok=True)
    classpath = os.pathsep.join((f"{PROTEGE}/bundles/*", f"{PROTEGE}/plugins/*", f"{libs}/*",
        str(Path.home() / ".m2/repository/org/tukaani/xz/1.9/xz-1.9.jar"),
        str(Path.home() / ".m2/repository/net/sf/trove4j/trove4j/3.0.3/trove4j-3.0.3.jar")))
    subprocess.run([javac, "-source", "8", "-target", "8", "-d", str(classes),
                    "-cp", classpath, str(source)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    cp = classpath
    log_config = Path.home() / ".cache/notexpert/pellet-logback.xml"
    log_config.parent.mkdir(parents=True, exist_ok=True)
    log_config.write_text("""<configuration><appender name=\"CONSOLE\" class=\"ch.qos.logback.core.ConsoleAppender\"><target>System.err</target><encoder><pattern>%level %msg%n</pattern></encoder></appender><root level=\"ERROR\"><appender-ref ref=\"CONSOLE\"/></root></configuration>""")
    proc = subprocess.Popen(
        [str(java), f"-Dlogback.configurationFile={log_config}", "-cp", os.pathsep.join((str(classes), cp)), "PelletFormServer",
         str(ROOT / "ontology/legalisasi-dokumen.ttl")],
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
        text=True, bufsize=1,
    )
    atexit.register(proc.terminate)
    ready = proc.stdout.readline().strip()
    if ready != "READY":
        proc.terminate()
        raise RuntimeError(f"Pellet gagal mulai: {ready}")
    return proc


ENUMS = {
    "alasan": {"jual beli": "peralihan_jualBeli", "waris": "peralihan_waris",
               "hibah": "peralihan_hibah", "tukar menukar": "peralihan_tukarMenukar",
               "lelang": "peralihan_lelang", "pemecahan": "peralihan_pemecahan",
               "penggabungan": "peralihan_penggabungan"},
    "rezim": {"khi": "rezim_KHI", "kuhperdata": "rezim_BW", "adat": "rezim_adat"},
    "jenis_mandat": {"umum": "mandat_umum", "khusus": "mandat_khusus"},
    "tindakan_diminta": {"pengurusan": "tujuan_pengurusan", "tanda tangan ajb": "tujuan_tandaTanganAJB"},
    "tujuan": {"dokumen": "nilai_ya", "waris": "nilai_ya", "ajb": "nilai_ya"},
}
UNKNOWN_ENUM = {"alasan": "peralihan_belumDiketahui", "jenis_mandat": "mandat_belumDiketahui"}
TRUTH = {"ya": "nilai_ya", "tidak": "nilai_tidak", "true": "nilai_ya", "false": "nilai_tidak"}
REQUEST_LOCK = Lock()

STATUS = {
    "status_rujukProfesional": ("Rujuk profesional", "rujuk_profesional"),
    "status_dokumenBelumLengkap": ("Dokumen belum lengkap", "belum_lengkap"),
    "status_perluVerifikasi": ("Perlu verifikasi", "perlu_verifikasi"),
    "status_siapDiperiksaProfesional": ("Siap ditinjau profesional", "lulus"),
}


def form_facts(task: str, data: dict) -> dict[str, str]:
    """Encode user facts. All classification and decision rules live in OWL."""
    _, _, properties = TASKS[task]
    fields = {}
    for key, prop in properties.items():
        value = str(data.get(key, "")).strip().lower()
        enum = ENUMS.get(key, TRUTH).get(value, UNKNOWN_ENUM.get(key, "nilai_belumDiketahui"))
        if key == "rezim":
            fields["nilaiRezimDipilih"] = "nilai_ya" if value in ENUMS[key] else "nilai_belumDiketahui"
            if value not in ENUMS[key]:
                continue
        if key == "jenis_mandat" and value in ENUMS[key]:
            fields["nilaiJenisMandatDiketahui"] = "nilai_ya"
        if key == "tujuan" and value in ENUMS[key]:
            fields["tujuanKuasa"] = {"dokumen": "tujuan_dokumen", "waris": "tujuan_waris", "ajb": "tujuan_AJB"}[value]
        if key == "tindakan_diminta":
            fields["nilaiTindakanDiketahui"] = "nilai_ya" if value in ENUMS[key] else "nilai_belumDiketahui"
            if value not in ENUMS[key]:
                continue
        fields[prop] = enum
    if task == "waris":
        # Encode supplied amounts, never calculate a legal deduction here.
        for key, prop in {"harta_kotor": "hartaKotor", "biaya_jenazah": "biayaJenazah",
                          "hutang": "hutangPewaris", "wasiat": "nilaiWasiat"}.items():
            if key not in data:
                continue
            try:
                amount = Decimal(str(data[key]))
            except InvalidOperation:
                raise ValueError(f"Nilai {key} harus berupa angka") from None
            if not amount.is_finite():
                raise ValueError(f"Nilai {key} harus berhingga")
            fields[f"decimal:{prop}"] = format(amount, "f")
        if data.get("wasiat") is not None and Decimal(str(data["wasiat"])) == 0:
            fields["nilaiWasiatJelas"] = "nilai_ya"
            fields["nilaiAdaWasiat"] = "nilai_tidak"
        elif "wasiat" in data:
            fields["nilaiAdaWasiat"] = "nilai_ya"
        heirs = data.get("ahli_waris", {})
        roles = {
            "suami": ("AhliWarisDuda", "nilaiAdaDuda"),
            "istri": ("AhliWarisJanda", "nilaiAdaJanda"),
            "ayah": ("AhliWarisAyah", "nilaiAdaAyah"),
            "ibu": ("AhliWarisIbu", "nilaiAdaIbu"),
            "anak_laki_laki": ("AhliWarisAnakLakiLaki", None),
            "anak_perempuan": ("AhliWarisAnakPerempuan", None),
        }
        yes_no = lambda value: "nilai_ya" if value else "nilai_tidak"
        for key, (role, prop) in roles.items():
            present = heirs.get(key, 0) > 0
            if prop:
                fields[prop] = yes_no(present)
            if present:
                fields[f"heir:{key}"] = f"{key}:{role}"
        sibling_roles = {
            "saudara_seibu": "AhliWarisSaudaraSeibu",
            "saudara_perempuan_kandung": "AhliWarisSaudaraKandung",
            "saudara_laki_laki_kandung": "AhliWarisSaudaraKandung",
            "saudara_perempuan_seayah": "AhliWarisSaudaraSeayah",
            "saudara_laki_laki_seayah": "AhliWarisSaudaraSeayah",
        }
        for key, role in sibling_roles.items():
            if heirs.get(key, 0) > 0:
                fields[f"heir:{key}"] = f"{key}:{role}"
        fields["nilaiAdaSuami"] = fields["nilaiAdaDuda"]
        fields["nilaiAdaIstri"] = fields["nilaiAdaJanda"]
        fields["nilaiAdaPasangan"] = yes_no(bool(heirs.get("suami") or heirs.get("istri")))
        fields["nilaiAdaAnak"] = yes_no(bool(heirs.get("anak_laki_laki") or heirs.get("anak_perempuan")))
        fields["int:jumlahAnakLakiLaki"] = str(heirs.get("anak_laki_laki", 0))
        fields["int:jumlahAnakPerempuan"] = str(heirs.get("anak_perempuan", 0))
        fields["int:jumlahSaudaraSeibu"] = str(heirs.get("saudara_seibu", 0))
        fields["int:jumlahSaudaraPerempuan"] = str(heirs.get("saudara_perempuan_kandung", 0) + heirs.get("saudara_perempuan_seayah", 0))
        fields["int:jumlahSaudaraLakiLaki"] = str(heirs.get("saudara_laki_laki_kandung", 0) + heirs.get("saudara_laki_laki_seayah", 0))
        fields["nilaiAdaSaudaraKandung"] = yes_no(bool(heirs.get("saudara_perempuan_kandung", 0) or heirs.get("saudara_laki_laki_kandung", 0)))
        fields["nilaiAdaSaudaraSeayah"] = yes_no(bool(heirs.get("saudara_perempuan_seayah", 0) or heirs.get("saudara_laki_laki_seayah", 0)))
        # Sibling groups are counted in the KHI share simulation. Other
        # relatives remain an explicit out-of-scope blocker.
        sibling_keys = {"saudara_seibu", "saudara_perempuan_kandung", "saudara_laki_laki_kandung",
                        "saudara_perempuan_seayah", "saudara_laki_laki_seayah"}
        if (any(heirs.get(key, 0) > 0 for key in sibling_keys)
                and str(data.get("calon_lain", "")).strip().lower() in {"tidak", "no", "false"}):
            fields["nilaiCalonDiLuarCakupan"] = "nilai_tidak"
        if any(heirs[key] > 0 for key in heirs.keys() - roles.keys() - sibling_keys):
            fields["nilaiCalonDiLuarCakupan"] = "nilai_ya"
        fields["nilaiAdaSaudaraSeibu"] = yes_no(heirs.get("saudara_seibu", 0) > 0)
        fields["nilaiAdaSaudaraPerempuan"] = yes_no(bool(heirs.get("saudara_perempuan_kandung", 0) or heirs.get("saudara_perempuan_seayah", 0)))
        fields["nilaiAdaSaudaraLakiLaki"] = yes_no(bool(heirs.get("saudara_laki_laki_kandung", 0) or heirs.get("saudara_laki_laki_seayah", 0)))
        fields["nilaiAdaCalonInti"] = yes_no(any(heirs.get(k, 0) > 0 for k in roles) or any(heirs.get(k, 0) > 0 for k in sibling_keys))
    return fields


def infer_task(task: str, data: dict, *, reference: bool = False) -> dict:
    facts = form_facts(task, data)
    screened = _infer_fields(task, facts, reference=reference)
    if task != "waris" or screened["status"] != "status_siapDiperiksaProfesional":
        return screened

    # Use the legacy calculator's exact fixed-share total as an input, before
    # any residue or aul adjustment. Pellet determines ashabah and classifies it.
    fixed = pembagi.bagian_tetap(data.get("ahli_waris", {}))
    if fixed["status"] != "ok":
        return screened | {"pemeriksaan_pecahan": fixed["alasan"]}
    total = fixed["total"]
    result = _infer_fields(task, facts | {
        "int:jumlahPembilang": str(total.numerator),
        "int:jumlahPenyebut": str(total.denominator),
    }, reference=reference)
    return result | {"total_bagian_tetap": str(total)}


def _infer_fields(task: str, facts: dict[str, str], *, reference: bool = False) -> dict:
    """RDF-level entry for semantic regression, including facts absent from UI."""
    prefixes, class_name, _ = TASKS[task]
    fields = ";".join(f"{key}={value}" for key, value in facts.items())
    with REQUEST_LOCK:
        proc = _process()
        try:
            proc.stdin.write(f"{class_name},{prefixes}{',REFERENCE' if reference else ''}\t{fields}\n")
            proc.stdin.flush()
            response = proc.stdout.readline().strip()
        except (BrokenPipeError, OSError):
            _process.cache_clear()
            raise RuntimeError("Pellet terputus. Jalankan pemeriksaan kembali.") from None
        if not response:
            _process.cache_clear()
            raise RuntimeError("Pellet berhenti tanpa hasil inferensi")
    if response.startswith("ERROR|"):
        raise RuntimeError(response.partition("|")[2])

    status_values, rules, docs, classes, numbers, outputs, reviewers, calculations = (
        list(filter(None, field.split(","))) for field in response.split("|"))
    numeric = {}
    for item in numbers:
        prop, value = item.split("=", 1)
        numeric.setdefault(prop, []).append(value)
    status = next((key for key in STATUS if key in status_values), "status_perluVerifikasi")
    return {"status": status, "status_terinferensi": status_values,
            "aturan": rules, "dokumen": docs, "kelas": classes,
            "nilai_terinferensi": numeric, "keluaran": outputs, "instansi": reviewers,
            "status_perhitungan": calculations}


def infer_ajb(data: dict) -> dict:
    return infer_task("ajb", data)


def assess_task(task: str, data: dict, rule_by_code: dict) -> dict:
    """Translate inferred assertions into a report for professional review."""
    inferred = infer_task(task, data)
    status_id = inferred["status"]
    calculation_problems = inferred.get("pemeriksaan_pecahan", [])
    inheritance = None
    if task == "waris" and status_id == "status_siapDiperiksaProfesional":
        # Fail closed on missing or ambiguous evidence. The reasoner, not the
        # UI, selects the scenario and decides whether a draft can proceed.
        values = inferred["nilai_terinferensi"]
        money = {"tirkah": "tirkah", "batas_wasiat": "batasWasiat",
                 "wasiat_berlaku": "nilaiWasiatBerlaku", "tirkah_bersih": "tirkahBersih"}
        nominal = {key: {Decimal(v) for v in values.get(prop, [])} for key, prop in money.items()}
        if len(inferred["status_perhitungan"]) == 1 and all(len(v) == 1 for v in nominal.values()):
            fractions = pembagi.hitung_bagian(data["ahli_waris"])
            expected_calculation = {
                "status_pas": "pas", "status_sisaAshabah": "pas",
                "status_aul": "aul", "status_radd": "radd",
            }.get(inferred["status_perhitungan"][0])
            if expected_calculation == fractions["status"]:
                net = next(iter(nominal["tirkah_bersih"]))
                source_rows = fractions.get("bagian", [])
                target_total = int(net.quantize(Decimal("1"), rounding=ROUND_HALF_UP))
                exact = [Fraction(net) * Fraction(row["pembilang"], row["penyebut"])
                         for row in source_rows]
                amounts = [value.numerator // value.denominator for value in exact]
                remaining = target_total - sum(amounts)
                order = sorted(range(len(source_rows)), key=lambda i: (exact[i] - amounts[i], -i), reverse=True)
                for i in order[:max(0, remaining)]:
                    amounts[i] += 1
                rows = [row | {"nominal": str(amount)}
                        for row, amount in zip(source_rows, amounts)]
                inheritance = fractions | {"bagian": rows, "tirkah": {
                    **{key: Decimal(str(data[key])) for key in ("harta_kotor", "biaya_jenazah", "hutang")},
                    **{key: next(iter(value)) for key, value in nominal.items()},
                }}
        if inheritance is None:
            status_id = "status_perluVerifikasi"
            calculation_problems = calculation_problems or [
                "Hasil pemeriksaan pecahan atau nominal belum tunggal dan selaras. Draf ditahan."]
    status, _ = STATUS[status_id]
    ready = status_id == "status_siapDiperiksaProfesional"
    checks = []
    for code in inferred["aturan"]:
        rule = rule_by_code.get(code, {})
        conclusion = rule.get("konsekuen", "")
        result = next((label for key, (_, label) in STATUS.items() if key in conclusion), "informasi")
        checks.append({
            "aturan": code, "nama": rule.get("judul", code), "hasil": result,
            "tautan_sumber": rule.get("tautan_sumber", ""),
            "detail": rule.get("tindakan") or (
                "Cocokkan fakta pemicu dan dokumen pendukung dengan sumber yang tercantum."
                if result in {"perlu_verifikasi", "belum_lengkap", "rujuk_profesional"}
                else "Periksa kesimpulan yang diturunkan dari fakta kasus."),
        })
    blockers = [x for x in checks if x["hasil"] in {"perlu_verifikasi", "belum_lengkap", "rujuk_profesional"}]
    report = [f'{x["nama"]}. {x["detail"]}' for x in blockers] + calculation_problems
    if not ready and not report:
        report.append("Fakta yang tersedia belum memenuhi kondisi kesiapan pada basis pengetahuan.")
    reviewer = {"ajb": "PPAT", "balik_nama": "Kantor Pertanahan atau PPAT",
                "kuasa": "notaris atau PPAT sesuai tujuan kuasa", "waris": "ahli hukum waris KHI"}[task]
    from ontology_model import graph, NS, _label
    g = graph()
    return {
        "task": task, "status": status, "status_terinferensi": inferred["status_terinferensi"],
        "kelas": [_label(g, NS[name]) for name in inferred["kelas"]],
        "dokumen": [_label(g, NS[name]) for name in inferred["dokumen"]],
        "nilai_terinferensi": inferred["nilai_terinferensi"],
        "status_perhitungan": inferred["status_perhitungan"],
        "total_bagian_tetap": inferred.get("total_bagian_tetap"),
        "simulasi_waris": inheritance,
        "keluaran": [_label(g, NS[name]) for name in inferred["keluaran"]],
        "instansi": [_label(g, NS[name]) for name in inferred["instansi"]],
        "laporan_kesiapan": report, "jejak": checks,
        "catatan": ["Aturan SWRL berstatus draf. Hasil kasus memerlukan tinjauan profesional."],
        "langkah_berikutnya": f"Ajukan fakta dan bukti untuk ditinjau oleh {reviewer}." if ready else
                              f"Tindak lanjuti temuan yang terpicu bersama {reviewer}, lalu jalankan ulang Pellet.",
        "boleh_buat_draf": ready,
    }


def assess_ajb(data: dict, rule_by_code: dict) -> dict:
    return assess_task("ajb", data, rule_by_code)

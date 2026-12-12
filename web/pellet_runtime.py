"""Live Pellet bridge for form facts. Java/Pellet performs all rule evaluation."""
from __future__ import annotations

import atexit
import subprocess
import zipfile
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://example.org/kbr/legalisasi-dokumen#"
PROTEGE = Path.home() / "Applications/Protege-5.2.0-linux/Protege-5.2.0"
HELPER = ROOT / "web/java/PelletFormServer.java"

FACT_PROPERTIES = {
    "pihak": "nilaiPihakLengkap", "penjual_pemilik": "nilaiPenjualPemilik",
    "sertifikat": "nilaiSertifikatAda", "objek_cocok": "nilaiDataObjekCocok",
    "pajak": "nilaiPajakLengkap", "sengketa": "nilaiObjekSengketa",
    "objek_warisan": "nilaiObjekWarisan", "warisan_selesai": "nilaiWarisanSelesai",
    "persetujuan_diperlukan": "nilaiPersetujuanDiperlukan",
    "pasangan_setuju": "nilaiPasanganSetuju", "ppat": "nilaiPPATDipastikan",
    "hak_tanggungan": "nilaiHakTanggunganBebas", "bphtb": "nilaiBPHTBLengkap",
    "pph": "nilaiPPhLengkap", "ppat_wilayah": "nilaiPPATWilayah",
    "ppat_benturan": "nilaiPPATBebasBenturan", "blokir": "nilaiBlokirSita",
}

TASKS = {
    "ajb": ("RJ", "PerkaraAJB", FACT_PROPERTIES),
    "balik_nama": ("RB", "PerkaraBalikNama", {
        "alasan":"alasanPeralihan",
        "identitas":"nilaiIdentitasLengkap", "dokumen_dasar":"nilaiDokumenDasarAda",
        "sertifikat":"nilaiSertifikatAda", "objek_cocok":"nilaiDataObjekCocok",
        "pajak":"nilaiPajakLengkap", "blokir":"nilaiBlokirSita",
        "sengketa":"nilaiAdaSengketa", "objek_warisan":"nilaiObjekWarisan",
        "warisan_selesai":"nilaiWarisanSelesai",
    }),
    "kuasa": ("RK", "PerkaraSuratKuasa", {
        "identitas_pemberi":"nilaiIdentitasPemberiLengkap",
        "identitas_penerima":"nilaiIdentitasPenerimaLengkap",
        "tujuan":"nilaiTujuanKuasaJelas", "lingkup":"nilaiLingkupKuasa",
        "objek_jelas":"nilaiObjekKuasaJelas", "masa_berlaku":"nilaiMasaBerlakuJelas",
        "pengalihan":"lingkupPengalihanHak", "substitusi":"nilaiSubstitusiKuasa",
    }),
    "lintas": ("RO", "Perkara", {
        "layanan":"memintaLayanan",
        "keluaran_sebelumnya":"nilaiKeluaranSebelumnyaTersedia",
        "satu_perkara":"nilaiPerkaraSama", "hubungan":"nilaiHubunganLayananDiketahui",
        "layanan_cukup":"nilaiLayananCukupDipilih",
    }),
}


@lru_cache(maxsize=1)
def _process():
    java = PROTEGE / "jre/bin/java"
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
    classpath = f"{PROTEGE}/bundles/*:{PROTEGE}/plugins/*:{libs}/*:{Path.home()}/.m2/repository/org/tukaani/xz/1.9/xz-1.9.jar:{Path.home()}/.m2/repository/net/sf/trove4j/trove4j/3.0.3/trove4j-3.0.3.jar"
    subprocess.run([javac, "-source", "8", "-target", "8", "-d", str(classes),
                    "-cp", classpath, str(source)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, text=True)
    cp = f"{PROTEGE}/bundles/*:{PROTEGE}/plugins/*:{libs}/*:{Path.home()}/.m2/repository/org/tukaani/xz/1.9/xz-1.9.jar:{Path.home()}/.m2/repository/net/sf/trove4j/trove4j/3.0.3/trove4j-3.0.3.jar"
    log_config = Path.home() / ".cache/notexpert/pellet-logback.xml"
    log_config.parent.mkdir(parents=True, exist_ok=True)
    log_config.write_text("""<configuration><appender name=\"CONSOLE\" class=\"ch.qos.logback.core.ConsoleAppender\"><target>System.err</target><encoder><pattern>%level %msg%n</pattern></encoder></appender><root level=\"ERROR\"><appender-ref ref=\"CONSOLE\"/></root></configuration>""")
    proc = subprocess.Popen(
        [str(java), f"-Dlogback.configurationFile={log_config}", "-cp", f"{classes}:{cp}", "PelletFormServer",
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


def infer_task(task: str, data: dict) -> dict:
    prefix, class_name, properties = TASKS[task]
    fields = []
    for key, prop in properties.items():
        if key == "alasan":
            value = str(data.get(key, "belum diketahui")).strip().lower()
            slug = {"jual beli":"jualBeli", "jual beli ":"jualBeli", "waris":"waris",
                    "hibah":"hibah", "tukar menukar":"tukarMenukar", "lelang":"lelang",
                    "pemecahan":"pemecahan", "penggabungan":"penggabungan",
                    "belum diketahui":"belumDiketahui"}.get(value, "belumDiketahui")
            fields.append(f"alasanPeralihan=peralihan_{slug}")
            continue
        if key == "layanan":
            values = {"Pewarisan":"layanan_waris", "Balik Nama":"layanan_balikNama",
                      "Akta Jual Beli":"layanan_AJB", "Surat Kuasa":"layanan_suratKuasa"}
            fields.append("memintaLayanan=" + ",".join(values[v] for v in data.get(key, []) if v in values))
            continue
        if key == "layanan_cukup":
            enum = "nilai_ya" if len(data.get("layanan", [])) >= 2 else "nilai_tidak"
            fields.append(f"{prop}={enum}")
            continue
        if key == "hubungan":
            enum = "nilai_ya" if data.get(key) not in (None, "", "belum diketahui") else "nilai_belumDiketahui"
            fields.append(f"{prop}={enum}")
            continue
        if key == "tujuan":
            enum = "nilai_ya" if data.get(key) in {"Dokumen", "Waris", "AJB"} else "nilai_belumDiketahui"
            fields.append(f"{prop}={enum}")
            continue
        value = str(data.get(key, "Belum diketahui")).strip().lower()
        enum = {"ya": "nilai_ya", "tidak": "nilai_tidak"}.get(value, "nilai_belumDiketahui")
        fields.append(f"{prop}={enum}")
    proc = _process()
    proc.stdin.write(f"{prefix},{class_name}\t" + ";".join(fields) + "\n")
    proc.stdin.flush()
    response = proc.stdout.readline().strip()
    if not response:
        raise RuntimeError("Runtime Pellet berhenti tanpa mengembalikan hasil inferensi")
    if response.startswith("ERROR"):
        raise RuntimeError(response)
    return {"status": response.split("|", 1)[0],
            "aturan": [x for x in response.split("|", 1)[1].split(",") if x]
            if "|" in response else []}


def infer_ajb(data: dict) -> dict:
    return infer_task("ajb", data)


def assess_task(task: str, data: dict, rule_by_code: dict) -> dict:
    """Presentation adapter for Pellet's inferred status and fired-rule facts."""
    inferred = infer_task(task, data)
    status_id = inferred["status"]
    status = {
        "status_siapDiperiksaProfesional": "Siap ditinjau profesional",
        "status_rujukProfesional": "Rujuk profesional",
        "status_dokumenBelumLengkap": "Dokumen belum lengkap",
        "status_perluVerifikasi": "Perlu verifikasi",
    }.get(status_id, "Perlu verifikasi")
    ready = status_id == "status_siapDiperiksaProfesional"
    blocker_result = ("rujuk_profesional" if status_id == "status_rujukProfesional"
                      else "belum_lengkap" if status_id == "status_dokumenBelumLengkap"
                      else "perlu_verifikasi")
    checks = []
    for code in inferred["aturan"]:
        rule = rule_by_code.get(code, {})
        # One triggered rule can add a harmless warning/output while another
        # establishes readiness. Prefer its actual status conclusion.
        conclusion = rule.get("konsekuen", "")
        result = ("lulus" if "status_siapDiperiksaProfesional" in conclusion
                  else "rujuk_profesional" if "status_rujukProfesional" in conclusion
                  else "belum_lengkap" if "status_dokumenBelumLengkap" in conclusion
                  else "perlu_verifikasi" if "status_perluVerifikasi" in conclusion
                  else blocker_result)
        checks.append({
            "aturan": code, "tahap": "Pemeriksaan SWRL",
            "nama": rule.get("judul", code),
            "hasil": result,
            "detail": "Aturan ini terinferensi oleh Pellet dari fakta form.",
        })
    if not checks:
        checks.append({"aturan": "—", "tahap": "Pemeriksaan SWRL", "nama": "Tidak ada aturan terpicu",
                       "hasil": "perlu_verifikasi", "detail": "Pellet tidak menghasilkan aturan kesiapan; perlu verifikasi."})
    stage_names = {"ajb": ("Ruang lingkup", "Pihak dan kewenangan", "Bukti dan dokumen", "Objek dan prasyarat", "Risiko dan pengecualian", "Tinjauan profesional"),
                   "balik_nama": ("Ruang lingkup", "Pihak dan kewenangan", "Bukti dan dokumen", "Objek dan prasyarat", "Risiko dan pengecualian", "Tinjauan profesional"),
                   "kuasa": ("Ruang lingkup", "Pihak dan kewenangan", "Bukti dan dokumen", "Objek dan prasyarat", "Risiko dan pengecualian", "Tinjauan profesional"),
                   "lintas": ("Ruang lingkup", "Bukti dan dokumen", "Risiko dan pengecualian", "Tinjauan profesional")}[task]
    count = len(checks)
    blockers = [item for item in checks if item["hasil"] != "lulus"]
    stages = [{"nama": label, "status": "Menunggu tinjauan profesional" if ready else status}
              for label in stage_names]
    return {
        "task": task, "status": status, "gerbang_lulus": len(stages) if ready else 0,
        "jumlah_level": len(stages), "jumlah_fakta": count,
        "fakta_lulus": sum(x["hasil"] == "lulus" for x in checks),
        "fakta_belum_lengkap": sum(x["hasil"] == "belum_lengkap" for x in checks),
        "fakta_perlu_verifikasi": sum(x["hasil"] == "perlu_verifikasi" for x in checks),
        "fakta_rujuk": sum(x["hasil"] == "rujuk_profesional" for x in checks),
        "tahap_berikutnya": "Tinjauan profesional" if ready else "Pemeriksaan SWRL",
        "tahap": stages, "laporan_kesiapan": [] if ready else [
            f'{x["nama"]}: {x["detail"]}' for x in blockers],
        "jejak": checks, "catatan": ["Status diturunkan dari fakta hasil inferensi Pellet.",
                                      "Semua aturan masih draf dan hasil tetap perlu tinjauan PPAT/notaris."],
        "langkah_berikutnya": "Minta pemeriksaan PPAT/notaris sebelum menyiapkan dokumen." if ready else
                              "Periksa aturan yang terpicu dan lengkapi fakta, lalu jalankan ulang Pellet.",
        "boleh_buat_draf": ready,
    }


def assess_ajb(data: dict, rule_by_code: dict) -> dict:
    return assess_task("ajb", data, rule_by_code)

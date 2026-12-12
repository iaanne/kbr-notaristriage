"""Start the existing Pellet form server with Windows Java and classpaths."""

import atexit
from functools import lru_cache
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PROTEGE = Path(os.environ.get("NOTEXPERT_PROTEGE", "C:/Aplikasi/Protege-5.2.0/Protege-5.2.0"))
JARS = Path(os.environ.get("NOTEXPERT_JARS", Path(os.environ["LOCALAPPDATA"]) / "NotExpert/jars"))
PLUGIN_NAME = "com.clarkparsia.protege.plugin.pellet-2.2.0.jar"


@lru_cache(maxsize=1)
def process():
    java, javac = shutil.which("java"), shutil.which("javac")
    plugin = PROTEGE / "plugins" / PLUGIN_NAME
    if not java or not javac:
        raise RuntimeError("JDK belum tersedia. Pastikan java dan javac ada di PATH.")
    if not plugin.is_file():
        raise RuntimeError("Pellet 2.2.0 belum ditemukan di folder plugins Protégé 5.2.0.")
    extra = [JARS / jar for jar in ("xz-1.9.jar", "trove4j-3.0.3.jar")]
    if not all(jar.is_file() for jar in extra):
        raise RuntimeError("Pustaka Java untuk Pellet belum lengkap. Ikuti cara penyiapan di web/README.md.")

    workspace = TemporaryDirectory(prefix="notexpert-pellet-")
    path = Path(workspace.name)
    lib = path / "lib"
    lib.mkdir()
    with ZipFile(plugin) as archive:
        for member in archive.namelist():
            if member.startswith("lib/") and member.endswith(".jar"):
                (lib / Path(member).name).write_bytes(archive.read(member))

    classpath = os.pathsep.join(map(str, [
        PROTEGE / "bundles/*", PROTEGE / "plugins/*", lib / "*", *extra,
    ]))
    log_config = path / "logback.xml"
    log_config.write_text(
        '<configuration><root level="OFF"/></configuration>', encoding="utf-8",
    )
    error_log = path / "pellet-stderr.log"
    try:
        subprocess.run(
            [javac, "-encoding", "UTF-8", "--release", "8", "-d", str(path),
             "-cp", classpath, str(ROOT / "web/java/PelletFormServer.java")],
            check=True, capture_output=True, text=True, encoding="utf-8", timeout=60,
        )
        with error_log.open("wb") as errors:
            proc = subprocess.Popen(
                [java, "--add-opens=java.base/java.lang=ALL-UNNAMED",
                 f"-Dlogback.configurationFile={log_config}",
                 "-cp", os.pathsep.join((str(path), classpath)), "PelletFormServer",
                 str(ROOT / "ontology/legalisasi-dokumen.ttl")],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors,
                text=True, encoding="utf-8", bufsize=1,
            )
        if proc.stdout.readline().strip() != "READY":
            proc.terminate()
            raise RuntimeError(error_log.read_text(encoding="utf-8", errors="replace")[-4000:])
    except Exception:
        workspace.cleanup()
        raise

    def close():
        proc.terminate()
        proc.wait(timeout=10)
        workspace.cleanup()

    atexit.register(close)
    return proc

#!/usr/bin/env bash
# Cek otomatis dengan library yang sama dengan Protégé 5.2.0.
# Opsional: berikan path berkas baru untuk menyimpan ontologi + inferensi uji.
set -euo pipefail
project="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
protege="${NOTEXPERT_PROTEGE_DIR:-$HOME/Applications/Protege-5.2.0-linux/Protege-5.2.0}"
pellet="$protege/plugins/com.clarkparsia.protege.plugin.pellet-2.2.0.jar"
rdf="$protege/plugins/rdf-library-2.0.3.jar"
sparql="$protege/plugins/sparql-query-plugin-2.0.1.jar"
for dependency in "$pellet" "$rdf" "$sparql"; do
    if [[ ! -f "$dependency" ]]; then
        printf 'Dependensi tidak ditemukan: %s\n' "$dependency" >&2
        exit 1
    fi
done
tmp="$(mktemp -d)"
trap 'find "$tmp" -depth -delete' EXIT
unzip -q "$pellet" 'lib/*.jar' -d "$tmp"
unzip -q "$rdf" 'sesame-queryparser-*.jar' -d "$tmp"
# Keep only this invocation's extracted library files and build output scoped
# to the private temp directory, rather than touching Protégé's plugins.
cp="$rdf:$sparql:$pellet:$protege/bundles/*:$tmp/lib/*:$tmp/*"
for dependency in "$HOME/.m2/repository/org/tukaani/xz/1.9/xz-1.9.jar" \
                  "$HOME/.m2/repository/net/sf/trove4j/trove4j/3.0.3/trove4j-3.0.3.jar"; do
    if [[ -f "$dependency" ]]; then cp="$cp:$dependency"; fi
done
args=("$project/ontology/legalisasi-dokumen.ttl" "$project/sparql")
if [[ $# -gt 0 ]]; then
    if [[ -e "$1" ]]; then
        printf 'Pilih jalur keluaran baru. Berkas ini sudah ada: %s\n' "$1" >&2
        exit 1
    fi
    args+=("$1")
fi
cat >"$tmp/logback.xml" <<'LOG'
<configuration><appender name="stderr" class="ch.qos.logback.core.ConsoleAppender">
<target>System.err</target><encoder><pattern>%level %msg%n</pattern></encoder>
</appender><root level="WARN"><appender-ref ref="stderr"/></root></configuration>
LOG
javac -source 8 -target 8 -cp "$cp" -d "$tmp" "$project/demo/VerifikasiProtege.java"
"$protege/jre/bin/java" -Dlogback.configurationFile="$tmp/logback.xml" -cp "$tmp:$cp" VerifikasiProtege "${args[@]}"

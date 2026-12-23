"""HTTP interface for NOTEXPERT. All decisions come from the existing Pellet bridge."""

import logging
import os
from collections import OrderedDict
from decimal import Decimal
from fractions import Fraction
from functools import lru_cache
from pathlib import Path
from secrets import token_urlsafe
import subprocess
from threading import RLock

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.encoders import jsonable_encoder
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import ontology_model as ontology
import pellet_runtime
import surat
from case_facts import corrected_preview
from data_kasus import semua_kasus
from konten import CQS, GLOSARIUM, REFERENSI, RUMUS
from ui_forms import TASK_BY_ID, TaskId, catalog, validate_facts

if os.name == "nt":
    from windows_pellet import process as windows_process

    # Replace process startup only. Keep request encoding, inference and gates in the shared bridge.
    pellet_runtime._process = windows_process

app = FastAPI(title="NOTEXPERT")
logger = logging.getLogger(__name__)
COOKIE = "notexpert_session"
sessions = OrderedDict()
session_lock = RLock()

DRAFT_TITLES = {
    "waris": "Draf Surat Keterangan Waris",
    "kuasa": "Draf Surat Kuasa",
    "balik_nama": "Draf Surat Permohonan Balik Nama",
    "ajb": "Draf Akta Jual Beli",
}


class CaseRequest(BaseModel):
    task: TaskId
    case_id: str = Field(max_length=80)


class AnalysisRequest(CaseRequest):
    facts: dict = Field(max_length=40)


class LatestRequest(CaseRequest):
    revision: str = Field(max_length=64)


@lru_cache(maxsize=1)
def rules_by_code():
    return {rule["kode"]: rule for rule in ontology.rules()}


def get_case(query):
    task = TASK_BY_ID[query.task]
    if query.case_id not in [f"baru_{query.task}", *task["contoh"]]:
        raise HTTPException(404, "Perkara tidak ditemukan dalam layanan ini.")
    return (query.task, query.case_id)


def get_session(request):
    token = request.cookies.get(COOKIE)
    if token in sessions:
        sessions.move_to_end(token)
        return sessions[token]
    return None


def get_latest(query, request):
    key = get_case(query)
    state = get_session(request)
    entry = state.get(key) if state else None
    if entry is None or entry["revision"] != query.revision:
        raise HTTPException(409, "Jalankan penalaran untuk fakta perkara terbaru terlebih dahulu.")
    return entry


def assess(task, facts):
    try:
        report = pellet_runtime.assess_task(task, facts, rules_by_code())
    except (RuntimeError, OSError, subprocess.SubprocessError):
        logger.exception("Pellet could not return a result")
        raise HTTPException(
            503, "Penalaran Pellet belum tersedia. Periksa penyiapan Protégé 5.2.0 dan Pellet 2.2.0, lalu coba lagi.",
        ) from None
    for entry in report["jejak"]:
        rule = rules_by_code().get(entry["aturan"])
        if rule:
            entry.update({key: rule[key] for key in ("sumber", "status", "anteseden", "konsekuen")})
    return report


def jsonify(value):
    return jsonable_encoder(value, custom_encoder={Decimal: str, Fraction: str})


@app.get("/api/services")
def services():
    return catalog()


@app.get("/api/knowledge")
def knowledge():
    return {"metrics": ontology.metrics(), "questions": CQS, "glossary": GLOSARIUM,
            "sources": REFERENSI, "formulas": RUMUS}


@app.get("/api/rules")
def rules():
    return [{key: value for key, value in rule.items() if not key.startswith("_")}
            for rule in rules_by_code().values()]


@app.get("/api/ontology")
def ontology_elements():
    return ontology.elements()


@app.post("/api/analyze")
def analyze(query: AnalysisRequest, request: Request, response: Response):
    key = get_case(query)
    try:
        facts = validate_facts(query.task, query.facts)
    except ValueError as error:
        raise HTTPException(422, str(error)) from None

    with session_lock:
        state = get_session(request)
        if state is None:
            token = token_urlsafe(24)
            state = {}
            sessions[token] = state
            if len(sessions) > 128:
                sessions.popitem(last=False)
            response.set_cookie(COOKIE, token, httponly=True, samesite="strict",
                                secure=request.url.scheme == "https")
        state.pop(key, None)
        report = assess(query.task, facts)
        entry = {"revision": token_urlsafe(18), "facts": facts}
        state[key] = entry
        return {"revision": entry["revision"], "report": jsonify(report)}


@app.post("/api/invalidate", status_code=204)
def invalidate(query: LatestRequest, request: Request):
    key = get_case(query)
    with session_lock:
        state = get_session(request)
        if state and state.get(key, {}).get("revision") == query.revision:
            del state[key]
    return Response(status_code=204)


@app.post("/api/simulate")
def simulate(query: LatestRequest, request: Request):
    if query.task == "waris":
        raise HTTPException(422, "Simulasi kelengkapan tersedia untuk layanan selain pewarisan.")
    with session_lock:
        entry = get_latest(query, request)
        return jsonify(assess(query.task, corrected_preview(query.task, entry["facts"])))


def build_draft(query, facts, report):
    case = dict(semua_kasus().get(query.case_id, {"judul": "Kasus baru"}))
    title = DRAFT_TITLES[query.task]
    if query.task in {"kuasa", "balik_nama"}:
        case.update(facts)
        case["dokumen"] = [{"dokumen": doc, "status": "periksa lampiran"} for doc in report["dokumen"]]
    if query.task == "kuasa":
        text = surat.surat_kuasa(case)
    elif query.task == "balik_nama":
        text = surat.surat_balik_nama(case)
    elif query.task == "ajb":
        text = surat.surat_ajb(facts)
    else:
        text = surat.surat_keterangan_waris(case, report["simulasi_waris"])
    return {"title": title, "case": case["judul"], "text": text}


@app.post("/api/draft")
def draft(query: LatestRequest, request: Request, format: str = "preview"):
    with session_lock:
        entry = get_latest(query, request)
        report = assess(query.task, entry["facts"])
        if not report["boleh_buat_draf"]:
            raise HTTPException(409, {"message": "Draf ditahan berdasarkan pemeriksaan terbaru.", "report": jsonify(report)})
        result = build_draft(query, entry["facts"], report)
        if format == "preview":
            return result
        if format not in {"txt", "docx"}:
            raise HTTPException(400, "Pilih format TXT atau DOCX.")
        mime = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        content = result["text"] if format == "txt" else surat.docx_bytes(result["text"], result["title"])
        return Response(
            content, media_type="text/plain" if format == "txt" else mime,
            headers={"Content-Disposition": f'attachment; filename="draf-{query.case_id}.{format}"',
                     "Cache-Control": "no-store"},
        )


DIST = Path(__file__).resolve().parent / "client/dist"
if DIST.is_dir():
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")

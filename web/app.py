"""LexExpert: UI knowledge base legalisasi dokumen, bukan chatbot."""
from __future__ import annotations

import base64
import html
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "demo"))

from data_kasus import semua_kasus  # noqa: E402
from konten import CQS, GLOSARIUM, REFERENSI, RUMUS, TASKS, TASK_PROTOCOL  # noqa: E402
import dari_ontology  # noqa: E402
import ontology_model as om  # noqa: E402
import pembagi  # noqa: E402
import surat  # noqa: E402

TTL = ROOT / "ontology" / "legalisasi-dokumen.ttl"


def hero_image():
    for ext, mime in [("jpg", "image/jpeg"), ("jpeg", "image/jpeg"),
                      ("png", "image/png"), ("webp", "image/webp")]:
        p = ROOT / "web" / "assets" / f"athena-hero.{ext}"
        if p.exists():
            return base64.b64encode(p.read_bytes()).decode(), mime
    return "", ""
KASUS = semua_kasus()
METRIK = om.metrics()
COUNTS = om.task_counts()
RULES = om.rules()
ELEMENTS = om.elements()

DOMAIN_TASK = {
    "Pewarisan": "waris",
    "Balik nama": "balik_nama",
    "AJB": "ajb",
    "Surat kuasa": "kuasa",
    "Lintas layanan": "lintas",
}

st.set_page_config(
    page_title="NOTEXPERT · Mother of Law",
    page_icon="§",
    layout="wide",
    initial_sidebar_state="expanded",
)

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Mona+Sans:wght@400;500;600;700&family=Oswald:wght@300;400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');

:root {
  --bg: #170c0e;
  --panel: #211114;
  --panel2: #2a171a;
  --ink: #f4eae5;
  --muted: #b39c96;
  --line: #3a2024;
  --line2: #5a2c32;
  --gold: #c9a25e;
  --cream: #f2e6d2;
  --cream-soft: #e8d5b5;
  --aegean: #d23a3a;
  --aegean-soft: #2a1013;
  --terracotta: #d08a4a;
  --terracotta-soft: #2a1b12;
  --olive: #c9a25e;
  --olive-soft: #2a2114;
  --wine: #e34b4b;
  --wine-soft: #2a1214;
  --maroon: #5a1018;
  --display: 'Oswald', 'Arial Narrow', Impact, sans-serif;
  --mono: 'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  --body: 'Mona Sans', 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
}
.stApp {
  background:
    radial-gradient(circle at 82% 2%, rgba(201,162,94,.18), transparent 30%),
    radial-gradient(circle at 12% 0%, rgba(242,230,210,.06), transparent 26%),
    radial-gradient(circle at 14% 0%, rgba(210,58,58,.12), transparent 32%),
    repeating-linear-gradient(0deg, rgba(241,230,224,.018) 0 1px, transparent 1px 6px),
    var(--bg);
  color: var(--ink);
}
.stApp::before { content: ""; position: fixed; inset: 0; border: 4px solid #4a2025; pointer-events: none; z-index: 9998; }
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"] { display: none !important; }
.block-container { max-width: 1280px; padding: 0 1.6rem 4rem 1.6rem; }
html, body, [class*="css"], .stMarkdown, p, div, span, label, button, input { font-family: var(--body); }
h1, h2, h3, .display, .page-title, .hero-title, .task-title, .stat-value,
.praxis-title, .module-title, .kanon-title { font-family: var(--display); font-weight: 500; letter-spacing: -.01em; }

/* top nav */
.st-key-topnav { position: sticky; top: 0; z-index: 100; background: rgba(23,12,14,.94);
  backdrop-filter: blur(6px); border-bottom: 1px solid var(--line2); padding: 8px 0 0 0; margin-bottom: 8px; }
.st-key-topnav .stButton > button { background: transparent; border: none; box-shadow: none;
  color: var(--ink); font-family: var(--mono); font-size: 9px; letter-spacing: .1em;
  text-transform: uppercase; padding: 4px 6px; min-height: 26px; border-radius: 0; }
.st-key-topnav .stButton > button:hover { color: var(--aegean); background: transparent; }
.st-key-topnav .stButton > button[kind="primary"] { color: var(--aegean); background: transparent;
  border-bottom: 2px solid var(--aegean); }
.st-key-topnav [data-testid="stPopover"] button { background: transparent; border: none; box-shadow: none;
  color: var(--ink); font-family: var(--mono); font-size: 9px; letter-spacing: .1em;
  text-transform: uppercase; padding: 4px 6px; min-height: 26px; }
.st-key-topnav [data-testid="stPopover"] button:hover { color: var(--aegean); }
.st-key-navrow { border-top: 1px solid var(--line); padding-top: 4px; margin-top: 4px; }
.st-key-modetoggle .stButton > button { font-size: 8px; border: 1px solid var(--line2); padding: 2px 6px; min-height: 22px; }
.st-key-modetoggle .stButton > button[kind="primary"] { background: var(--aegean); color: #fff; border-color: var(--aegean); }
.nav-left { font-family: var(--mono); font-size: 8.5px; line-height: 1.5; letter-spacing: .12em;
  text-transform: uppercase; color: var(--muted); padding-top: 4px; }
.nav-left b { color: var(--ink); font-weight: 600; }
.brand-center { display: flex; justify-content: center; align-items: center; gap: 9px; padding-top: 2px; }
.brand-owl { width: 32px; height: 32px; border: 1px solid var(--gold); display: flex; align-items: center; justify-content: center; }
.brand-word { font-family: var(--display); font-size: 19px; line-height: 1; letter-spacing: .07em; color: var(--ink); }
.brand-sub { font-family: var(--mono); font-size: 6.5px; letter-spacing: .18em; color: var(--muted); margin-top: 2px; }

/* editorial type */
.kicker, .section-label { font-family: var(--mono); font-size: 8.5px; letter-spacing: .14em;
  text-transform: uppercase; color: var(--gold); font-weight: 600; }
.kicker { margin-bottom: 8px; }
.section-label { border-top: 1px solid var(--gold); padding-top: 7px; margin: 0 0 12px 0; }
.page-title { font-family: var(--display); font-size: clamp(48px, 8vw, 96px); line-height: .92;
  text-transform: uppercase; letter-spacing: -.02em; color: var(--ink); margin: 0 0 12px 0; }
.lede, .page-desc { color: var(--muted); font-size: 14px; line-height: 1.6; max-width: 780px; }
.red-rule { height: 2px; background: var(--aegean); margin: 20px 0 24px 0; }
.hr { height: 1px; background: var(--line); margin: 18px 0 16px 0; }
.ornament, .meander { display: none; }

/* hero banner */
.hero-banner { position: relative; display: flex; flex-direction: column; justify-content: space-between;
  min-height: 560px; border: 1px solid var(--line2); background-color: var(--maroon);
  background-size: cover; background-position: center 30%; overflow: hidden; margin-top: 10px; }
.hero-shade { position: absolute; inset: 0;
  background: linear-gradient(180deg, rgba(23,12,14,.25) 0%, rgba(23,12,14,.55) 42%, rgba(23,12,14,.96) 100%); }
.hero-banner::after { content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: radial-gradient(rgba(0,0,0,.42) 1px, transparent 1px);
  background-size: 3px 3px; mix-blend-mode: multiply; opacity: .55; }
.hero-top { position: relative; z-index: 2; display: flex; justify-content: space-between; gap: 20px;
  padding: 14px 18px; font-family: var(--mono); font-size: 8px; letter-spacing: .12em;
  text-transform: uppercase; color: var(--ink); border-bottom: 1px solid rgba(201,162,94,.45); }
.hero-copy { position: relative; z-index: 2; padding: 0 22px 18px 22px; margin-top: auto; }
.hero-brand { font-family: var(--mono); font-size: 10px; letter-spacing: .22em; color: var(--gold);
  text-transform: uppercase; margin-bottom: 8px; }
.hero-title { font-family: var(--display); font-weight: 600; font-size: clamp(58px, 10vw, 132px); line-height: .81;
  letter-spacing: -.02em; text-transform: uppercase; color: var(--ink); margin: 0; }
.hero-title .red { color: var(--cream); }
.hero-sub { max-width: 640px; color: var(--muted); font-size: 13px; line-height: 1.55; margin-top: 12px; }
.hero-bottom { position: relative; z-index: 2; display: flex; justify-content: space-between; gap: 20px;
  padding: 12px 18px 13px; font-family: var(--mono); font-size: 7.5px; letter-spacing: .1em;
  color: var(--muted); text-transform: uppercase; border-top: 1px solid rgba(201,162,94,.35); }
.hero-owl { position: absolute; right: 3%; top: 10%; width: 38%; opacity: .18; z-index: 1; }
.hero-owl svg { width: 100%; height: auto; }
.hero-scales { position: absolute; left: 3%; top: 12%; width: 24%; opacity: .32; z-index: 1; }
.hero-scales svg { width: 100%; height: auto; }
.hero-cta { margin-top: 12px; }

.marquee { background: var(--gold); color: var(--maroon); overflow: hidden; border-top: 1px solid var(--gold);
  border-bottom: 1px solid var(--gold); margin: 14px 0 0 0; }
.marquee-track { display: flex; width: max-content; animation: marquee 26s linear infinite;
  font-family: var(--mono); font-size: 8.5px; letter-spacing: .16em; text-transform: uppercase; padding: 8px 0; }
.marquee-track span { padding: 0 20px; white-space: nowrap; }
.marquee-track span::after { content: "/"; color: var(--maroon); padding-left: 20px; }
@keyframes marquee { from { transform: translateX(0); } to { transform: translateX(-50%); } }

/* sections */
.section-head { display: flex; align-items: flex-end; justify-content: space-between;
  border-top: 1px solid var(--line2); padding-top: 9px; margin: 42px 0 18px 0; }
.section-head h2 { font-family: var(--display); font-size: 38px; text-transform: uppercase; margin: 0; line-height: .95; }
.section-head .meta { font-family: var(--mono); font-size: 8.5px; color: var(--muted); letter-spacing: .08em; }

/* cards and tasks */
.card, .card-soft, .task-card, .kanon, .praxis-card { border-radius: 0; }
.card { background: var(--panel); border: 1px solid var(--line2); padding: 18px 20px; }
.card-soft { background: var(--panel2); border: 1px solid var(--line); padding: 15px 17px; }
.task-card { background: var(--panel); border: 1px solid var(--line2); border-top: 2px solid var(--gold); padding: 20px 20px 16px 20px;
  min-height: 220px; margin-bottom: 10px; transition: background .15s, border-color .15s; }
.task-card:hover { background: #2a1418; border-color: var(--gold); }
.task-num { font-family: var(--mono); font-size: 10px; color: var(--gold); letter-spacing: .08em; }
.task-title { font-family: var(--display); font-size: 28px; text-transform: uppercase; line-height: 1;
  color: var(--ink); margin: 10px 0 8px 0; }
.task-desc { color: var(--muted); font-size: 12px; line-height: 1.55; min-height: 58px; }
.task-meta { font-family: var(--mono); color: var(--muted); font-size: 8px; letter-spacing: .05em;
  text-transform: uppercase; border-top: 1px solid var(--line); margin-top: 12px; padding-top: 8px; }
.praxis-card { background: var(--panel); border: 1px solid var(--line2); padding: 20px; min-height: 170px; }
.praxis-title { font-family: var(--display); font-size: 24px; text-transform: uppercase; margin: 8px 0 6px 0; }
.praxis-card .small { min-height: 44px; }

/* stats band */
.stat-band { display: grid; grid-template-columns: repeat(4, 1fr); background: #120809; color: var(--ink);
  border: 1px solid var(--gold); }
.stat-cell { padding: 20px 20px 18px 20px; border-right: 1px solid var(--line); }
.stat-cell:last-child { border-right: none; }
.stat-value { font-family: var(--display); font-size: 52px; line-height: .9; color: var(--cream); }
.stat-value.red { color: var(--gold); }
.stat-label { font-family: var(--mono); font-size: 8px; letter-spacing: .14em; color: var(--muted); margin-top: 8px; text-transform: uppercase; }

/* module */
.module-title { font-family: var(--display); font-size: 22px; text-transform: uppercase; color: var(--ink); margin: 0 0 4px 0; }
.module-desc { color: var(--muted); font-size: 12.5px; line-height: 1.55; margin: 0; }
.module-meta { text-align: right; color: var(--muted); font-size: 10.5px; line-height: 1.5; }
.module-meta b { color: var(--ink); font-weight: 600; }
.tabula { font-family: var(--mono); font-size: 9px; letter-spacing: .14em; color: var(--aegean); font-weight: 600; margin: 6px 0 4px 0; text-transform: uppercase; }

/* chips */
.chip { display: inline-block; padding: 3px 7px; border-radius: 0; font-family: var(--mono);
  font-size: 8px; font-weight: 600; letter-spacing: .03em; margin: 2px 4px 2px 0;
  border: 1px solid var(--line2); text-transform: uppercase; }
.chip-ok { background: var(--panel2); color: var(--gold); border-color: var(--line2); }
.chip-warn { background: var(--aegean-soft); color: var(--aegean); border-color: var(--aegean); }
.chip-bad { background: var(--aegean); color: #fff; border-color: var(--aegean); }
.chip-neutral { background: var(--panel2); color: var(--muted); border-color: var(--line); }
.chip-line { background: transparent; border: 1px solid var(--line2); color: var(--muted); }

/* metrics, tables, rules */
.metric-value { font-family: var(--display); font-size: 30px; color: var(--ink); line-height: 1; }
.metric-label { font-family: var(--mono); font-size: 8px; letter-spacing: .12em; color: var(--muted);
  font-weight: 600; margin-top: 8px; text-transform: uppercase; }
.tbl { width: 100%; border-collapse: collapse; font-size: 12.5px; }
.tbl th { text-align: left; font-family: var(--mono); font-size: 8px; letter-spacing: .1em;
  text-transform: uppercase; color: var(--gold); font-weight: 600; padding: 8px 9px;
  border-bottom: 1px solid var(--gold); }
.tbl td { padding: 9px; border-bottom: 1px solid var(--line); vertical-align: top; line-height: 1.45; }
.tbl tr:last-child td { border-bottom: none; }
.rule-card { background: var(--panel); border: 1px solid var(--line); border-left: 2px solid var(--aegean);
  padding: 12px 14px; margin-bottom: 8px; }
.rule-code { font-family: var(--mono); font-size: 8.5px; font-weight: 600; color: var(--gold);
  background: var(--gold-soft); padding: 2px 5px; }
.rule-title { font-size: 12.5px; font-weight: 600; color: var(--ink); margin-left: 8px; }
.rule-src { color: var(--muted); font-size: 10.5px; margin-top: 4px; }
.rule-atom { font-family: var(--mono); font-size: 9.5px; color: #d8c8c2; background: #1b0e11;
  border: 1px solid var(--line); padding: 7px 8px; margin-top: 6px; line-height: 1.55; overflow-wrap: anywhere; }

.empty { border: 1px dashed var(--line2); padding: 26px 18px; text-align: center; color: var(--muted);
  font-family: var(--mono); font-size: 9.5px; line-height: 1.7; background: var(--panel); text-transform: uppercase; }
.note { background: var(--gold-soft); border-left: 2px solid var(--gold); padding: 10px 12px; color: #e8d3a8; font-size: 11.5px; line-height: 1.55; }
.warn { background: var(--aegean-soft); border: 1px solid var(--aegean); padding: 10px 12px; color: #f0b0a8; font-size: 11.5px; line-height: 1.55; }
.bad { background: #240c10; border: 1px solid var(--aegean); padding: 10px 12px; color: #f0b0a8; font-size: 11.5px; line-height: 1.55; }
.ok { background: var(--olive-soft); border: 1px solid #4a3d24; padding: 10px 12px; color: #e8d3a8; font-size: 11.5px; line-height: 1.55; }
.small { color: var(--muted); font-size: 10.5px; line-height: 1.5; }
.tiny { font-family: var(--mono); color: var(--muted); font-size: 8px; letter-spacing: .1em; font-weight: 600; text-transform: uppercase; }

/* paper preview */
.papyrus-wrap { position: relative; border: 1px solid var(--line2); background: #fff; }
.papyrus { background: #fbf4e6; padding: 30px 32px; white-space: pre-wrap; font-family: Georgia, 'Times New Roman', serif;
  font-size: 12.5px; line-height: 1.8; color: #1a0c0c; }
.stamp { position: absolute; top: 14px; right: 14px; border: 2px solid #8f0010; color: #8f0010;
  font-family: var(--mono); font-size: 10px; font-weight: 700; letter-spacing: .18em; padding: 3px 8px;
  transform: rotate(-8deg); background: rgba(255,255,255,.8); z-index: 2; }

/* controls */
.stButton > button { background: var(--panel); color: var(--cream); border: 1px solid var(--gold);
  border-radius: 0; font-family: var(--mono); font-size: 9px; letter-spacing: .06em; text-transform: uppercase; }
.stButton > button:hover { background: var(--aegean); color: #fff; border-color: var(--aegean); }
.stButton > button[kind="primary"] { background: var(--cream); color: var(--maroon); border: 1px solid var(--gold); }
.stButton > button[kind="primary"]:hover { background: var(--gold); color: var(--maroon); }
.stDownloadButton > button { background: var(--panel); color: var(--cream); border: 1px solid var(--gold);
  border-radius: 0; font-family: var(--mono); font-size: 9px; text-transform: uppercase; }
.stDownloadButton > button:hover { background: var(--gold); color: var(--maroon); }
[data-testid="stWidgetLabel"] label, .stSelectbox label, .stNumberInput label, .stTextInput label {
  color: var(--muted) !important; font-family: var(--mono); font-size: 8px; letter-spacing: .08em; text-transform: uppercase;
}
div[data-baseweb="select"] > div { background: #1b0e11; border: 1px solid var(--line2); border-radius: 0; color: var(--ink); }
div[data-baseweb="input"] > div { background: #1b0e11; border: 1px solid var(--line2); border-radius: 0; }
.stTextInput input, .stNumberInput input { background: #1b0e11; color: var(--ink); }
div[data-baseweb="select"] * { color: var(--ink); }
div[data-baseweb="popover"] * { color: var(--ink); }
div[data-baseweb="popover"] ul { background: #14090b; border: 1px solid var(--line2); }
div[data-baseweb="popover"] li:hover { background: var(--aegean-soft); }
input::placeholder { color: #7d6965; }
button[data-testid="stNumberInputStepDown"], button[data-testid="stNumberInputStepUp"] {
  color: var(--ink); background: #1b0e11; border-color: var(--line);
}
summary { color: var(--ink); }
[data-testid="stForm"] { border: none; padding: 0; }
[data-testid="stExpander"] details { background: var(--panel); border: 1px solid var(--line2); }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { color: inherit; }

/* protocol */
.protocol-card { border: 1px solid var(--line2); border-top: 1px solid var(--gold); background: var(--panel); padding: 14px 15px; min-height: 160px; }
.protocol-title { font-family: var(--mono); font-size: 8px; letter-spacing: .13em; color: var(--gold); text-transform: uppercase; }
.protocol-list { margin: 8px 0 0 15px; padding: 0; color: var(--muted); font-size: 11px; line-height: 1.65; }
.protocol-list li { margin-bottom: 3px; }
.bar { height: 6px; background: #2a171a; border: 1px solid var(--line2); margin: 7px 0 4px 0; }
.bar > i { display: block; height: 100%; background: var(--aegean); }
.status-line { font-family: var(--mono); font-size: 8.5px; letter-spacing: .06em; color: var(--muted); text-transform: uppercase; }

/* footer */
.footer { border-top: 1px solid var(--gold); margin-top: 44px; padding-top: 14px;
  display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap;
  font-family: var(--mono); font-size: 8px; letter-spacing: .08em; color: var(--muted); text-transform: uppercase; }
"""

st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------- util
def esc(x) -> str:
    return html.escape(str(x))


def chip(text: str, kind: str = "neutral") -> str:
    cls = {"ok": "chip-ok", "warn": "chip-warn", "bad": "chip-bad", "line": "chip-line"}.get(kind, "chip-neutral")
    return f'<span class="chip {cls}">{esc(text)}</span>'


def status_kind(s: str) -> str:
    if s in {"Pas", "Siap diperiksa profesional", "teruji"}:
        return "ok"
    if s in {"Aul", "Radd", "Perlu verifikasi", "Dokumen belum lengkap", "sebagian", "draf"}:
        return "warn"
    if s in {"Rujuk profesional"}:
        return "bad"
    return "neutral"


def rupiah(x) -> str:
    try:
        return "Rp " + f"{float(x):,.0f}".replace(",", ".")
    except (TypeError, ValueError):
        return "-"


NAMA_AHLI = {
    "suami": "Suami", "istri": "Istri", "ibu": "Ibu", "ayah": "Ayah",
    "anak_laki_laki": "Anak laki-laki", "anak_perempuan": "Anak perempuan",
}


def nama_ahli(k: str) -> str:
    base, _, idx = k.rpartition("_")
    if base in NAMA_AHLI:
        return NAMA_AHLI[base] + (f" {idx}" if idx.isdigit() else "")
    if k in NAMA_AHLI:
        return NAMA_AHLI[k]
    return k.replace("_", " ").title()


def roman(n: int) -> str:
    return ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"][n - 1]


def task_by_id(tid: str) -> dict:
    return next(t for t in TASKS if t["id"] == tid)


def task_count(task: dict) -> int:
    return sum(COUNTS.get(domain, 0) for domain in {
        d for d, t in DOMAIN_TASK.items() if t == task["id"]
    })


def page_header(title: str, kicker: str = "", desc: str = ""):
    st.markdown(f'<div class="section-label">{esc(kicker or "ATHENA / MOTHER OF LAW")}</div>',
                unsafe_allow_html=True)
    st.markdown(f'<h1 class="page-title">{esc(title).upper()}</h1>', unsafe_allow_html=True)
    if desc:
        st.markdown(f'<p class="lede">{esc(desc)}</p>', unsafe_allow_html=True)
    st.markdown('<div class="red-rule"></div>', unsafe_allow_html=True)


def metric_grid(items):
    cols = st.columns(len(items))
    for col, (value, label) in zip(cols, items):
        with col:
            st.markdown(
                f'<div class="card" style="padding:16px 18px"><div class="metric-value">{value}</div>'
                f'<div class="metric-label">{esc(label)}</div></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------- nav
if "page" not in st.session_state:
    st.session_state.page = "beranda"
if "mode" not in st.session_state:
    st.session_state.mode = "pakar"


def goto(page: str):
    st.session_state.page = page
    st.rerun()


def top_nav():
    with st.container(key="topnav"):
        c1, c2, c3 = st.columns([1.1, 1.5, 1.1])
        with c1:
            st.markdown(
                '<div class="nav-left"><b>ATHENA</b><br>NOTEXPERT / 001</div>',
                unsafe_allow_html=True)
        with c2:
            st.markdown(
                '<div class="brand-center">'
                '<div class="brand-owl">'
                '<svg width="22" height="22" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">'
                '<path d="M24 8v30M14 42h20M8 15h32" stroke="#f4eae5" stroke-width="1.6" stroke-linecap="round"/>'
                '<path d="M8 15l-5 11h10L8 15zM40 15l-5 11h10l-5-11z" stroke="#d23a3a" stroke-width="1.4"/>'
                '<path d="M3 26c3 4 10 4 13 0M32 26c3 4 10 4 13 0" stroke="#f4eae5" stroke-width="1"/>'
                '<circle cx="24" cy="8" r="2" fill="#d23a3a"/>'
                '</svg></div>'
                '<div><div class="brand-word">NOTEXPERT</div>'
                '<div class="brand-sub">MOTHER OF LAW / KB</div></div>'
                '</div>', unsafe_allow_html=True)
        with c3:
            with st.container(key="modetoggle"):
                m1, m2 = st.columns(2)
                with m1:
                    if st.button("KLIEN", use_container_width=True,
                                 type="primary" if st.session_state.mode == "klien" else "secondary"):
                        st.session_state.mode = "klien"
                        st.session_state.page = "beranda"
                        st.rerun()
                with m2:
                    if st.button("PAKAR", use_container_width=True,
                                 type="primary" if st.session_state.mode == "pakar" else "secondary"):
                        st.session_state.mode = "pakar"
                        st.session_state.page = "beranda"
                        st.rerun()

        with st.container(key="navrow"):
            n = st.columns([1, 1, 1, 1, 1, 1, 1])
            with n[0]:
                if st.button("BERANDA", key="nav_beranda", use_container_width=True,
                             type="primary" if st.session_state.page == "beranda" else "secondary"):
                    goto("beranda")
            with n[1]:
                with st.popover("MODUL"):
                    for t in TASKS:
                        if st.session_state.mode == "klien" and t["id"] == "lintas":
                            continue
                        if st.button(t["nama"], key=f"navmod_{t['id']}", use_container_width=True):
                            goto(f"modul:{t['id']}")
            with n[2]:
                if st.session_state.mode == "pakar":
                    if st.button("ONTOLOGI", key="nav_ontologi", use_container_width=True,
                                 type="primary" if st.session_state.page == "ontologi" else "secondary"):
                        goto("ontologi")
            with n[3]:
                if st.session_state.mode == "pakar":
                    if st.button("ATURAN", key="nav_aturan", use_container_width=True,
                                 type="primary" if st.session_state.page == "aturan" else "secondary"):
                        goto("aturan")
            with n[4]:
                if st.session_state.mode == "pakar":
                    if st.button("CQ", key="nav_cq", use_container_width=True,
                                 type="primary" if st.session_state.page == "cq" else "secondary"):
                        goto("cq")
            with n[5]:
                if st.button("SURAT", key="nav_surat", use_container_width=True,
                             type="primary" if st.session_state.page == "surat" else "secondary"):
                    goto("surat")
            with n[6]:
                if st.session_state.mode == "pakar":
                    with st.popover("REFERENSI"):
                        for label, page in [("KB & formalisme", "kb"), ("Rumus & ambang", "rumus"),
                                            ("Glosarium", "glosarium")]:
                            if st.button(label, key=f"navref_{page}", use_container_width=True):
                                goto(page)


top_nav()


# ---------------------------------------------------------------- beranda
def page_beranda():
    b64, mime = hero_image()
    bg = f' style="background-image:url(data:{mime};base64,{b64})"' if b64 else ""
    scales = (
        '<div class="hero-scales">'
        '<svg viewBox="0 0 200 200" fill="none" xmlns="http://www.w3.org/2000/svg">'
        '<path d="M100 16v150M55 176h90M35 50h130" stroke="#f1e6e0" stroke-width="1.1"/>'
        '<path d="M35 50l-17 38h34L35 50zM165 50l-17 38h34l-17-38z" stroke="#d23a3a" stroke-width="1.1"/>'
        '<path d="M18 88c8 7 26 7 34 0M148 88c8 7 26 7 34 0" stroke="#f1e6e0" stroke-width="1"/>'
        '<circle cx="100" cy="16" r="3" fill="#d23a3a"/>'
        '</svg></div>'
    )
    st.markdown(
        f'<div class="hero-banner"{bg}>'
        f'<div class="hero-shade"></div>{scales}'
        f'<div class="hero-top"><span>NOTEXPERT / 001</span><span>ATHENA / MOTHER OF LAW</span>'
        f'<span>ATHENS 37.9838 N / 23.7275 E</span></div>'
        f'<div class="hero-copy">'
        f'<div class="hero-brand">NOTEXPERT / MOTHER OF LAW</div>'
        f'<h1 class="hero-title">THE LAW\'S<br><span class="red">OWN EXPERT</span></h1>'
        f'<p class="hero-sub">Not a chatbot. An expert system for legal document work. '
        f'Penalaran terbuka, aturan dapat diaudit, dan setiap keluaran dapat diperiksa sampai sumber hukumnya.</p>'
        f'</div>'
        f'<div class="hero-bottom"><span>100 RULES / SROIQ(D)</span>'
        f'<span>PELLET 2.2.0 / 10 LKIF MODULES</span>'
        f'<span>IMAGE: ATHENA GIUSTINIANI / PUBLIC DOMAIN</span></div>'
        f'</div>', unsafe_allow_html=True)

    st.markdown('<div class="hero-cta"></div>', unsafe_allow_html=True)
    b1, b2, b3 = st.columns([1.1, 1, 1])
    with b1:
        if st.button("MULAI DARI PEWARISAN", key="hero_waris", use_container_width=True, type="primary"):
            goto("modul:waris")
    with b2:
        if st.button("ONTOLOGI", key="hero_ontologi", use_container_width=True):
            goto("ontologi")
    with b3:
        if st.button("GENERATOR SURAT", key="hero_surat", use_container_width=True):
            goto("surat")

    marquee = "NOTEXPERT / NOMOS / DIKE / ISONOMIA / ATHENA / "
    st.markdown(
        f'<div class="marquee"><div class="marquee-track">'
        f'<span>{marquee}</span><span>{marquee}</span>'
        f'</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-head"><h2>Task</h2><div class="meta">05 TASK / 15 CQ</div></div>',
                unsafe_allow_html=True)
    cols = st.columns(2)
    for i, t in enumerate(TASKS):
        n = task_count(t)
        cq = len([c for c in CQS if c["task"] == t["id"]])
        with cols[i % 2]:
            st.markdown(
                f'<div class="task-card">'
                f'<div style="display:flex;justify-content:space-between;align-items:flex-start">'
                f'<div class="task-num">{i + 1:02d} / {esc(t["kode"])}</div>'
                f'<div class="tiny">{n} ATURAN</div></div>'
                f'<div class="task-title">{esc(t["nama"])}</div>'
                f'<div class="task-desc">{esc(t["deskripsi"])}</div>'
                f'<div class=\"task-meta\">{n} aturan &nbsp;·&nbsp; {cq} CQ &nbsp;·&nbsp; '
                f'{len(TASK_PROTOCOL.get(t["id"], {"langkah": []})["langkah"])} langkah &nbsp;·&nbsp; draf</div>'
                f'</div>', unsafe_allow_html=True)
            if st.button("BUKA TASK", key=f"buka_{t['id']}", use_container_width=True):
                goto(f"modul:{t['id']}")

    st.markdown('<div class="section-head"><h2>Knowledge base</h2><div class="meta">ISI ONTOLOGY</div></div>',
                unsafe_allow_html=True)
    st.markdown(
        f'<div class="stat-band">'
        f'<div class="stat-cell"><div class="stat-value red">{METRIK["elements"]}</div><div class="stat-label">Elemen</div></div>'
        f'<div class="stat-cell"><div class="stat-value">{METRIK["classes"]}</div><div class="stat-label">Class</div></div>'
        f'<div class="stat-cell"><div class="stat-value">{METRIK["properties"]}</div><div class="stat-label">Properti</div></div>'
        f'<div class="stat-cell"><div class="stat-value">{METRIK["rules"]}</div><div class="stat-label">Aturan SWRL</div></div>'
        f'</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="small" style="margin-top:8px">{METRIK["triples"]:,} triple · '
        f'{METRIK["individuals"]} individu ABox · {METRIK["imports"]} modul LKIF · {len(CQS)} CQ</div>'.replace(",", "."),
        unsafe_allow_html=True)

    st.markdown('<div class="section-head"><h2>Praxis</h2><div class="meta">KELUARAN & AUDIT</div></div>',
                unsafe_allow_html=True)
    p1, p2, p3 = st.columns(3)
    with p1:
        st.markdown('<div class="praxis-card"><div class="kicker">GRAMMATA</div>'
                    '<div class="praxis-title">Generator Surat</div>'
                    '<div class="small">Draf surat kuasa, keterangan waris, dan permohonan balik nama.</div></div>',
                    unsafe_allow_html=True)
        if st.button("BUKA GENERATOR", use_container_width=True):
            goto("surat")
    with p2:
        st.markdown('<div class="praxis-card"><div class="kicker">AUDIT</div>'
                    '<div class="praxis-title">Aturan SWRL</div>'
                    '<div class="small">100 aturan dengan anteseden, konsekuen, sumber, dan status.</div></div>',
                    unsafe_allow_html=True)
        if st.button("BUKA ATURAN", use_container_width=True):
            goto("aturan")
    with p3:
        st.markdown('<div class="praxis-card"><div class="kicker">CQ</div>'
                    '<div class="praxis-title">Competency Question</div>'
                    '<div class="small">Pertanyaan uji per task, input minimum, output, dan aturan.</div></div>',
                    unsafe_allow_html=True)
        if st.button("BUKA CQ", use_container_width=True):
            goto("cq")

    st.markdown('<div class="section-head"><h2>Principles</h2><div class="meta">NOMOS / DIKE / ISONOMIA</div></div>',
                unsafe_allow_html=True)
    st.markdown(
        '<div class="card-soft" style="padding:28px 30px">'
        '<div class="praxis-title" style="font-size:42px;line-height:.95">ATHENA / NOMOS / DIKE / ISONOMIA</div>'
        '<p class="lede" style="margin-top:12px">Hukum, keadilan, dan kesetaraan di depan hukum. '
        'Athena, mother of law, menjadi jangkar simbolik: pengetahuan tidak berhenti pada jawaban, '
        'tetapi pada keputusan yang dapat dipertanggungjawabkan.</p>'
        '</div>', unsafe_allow_html=True)

    st.markdown(
        '<div class="footer"><span>NOTEXPERT / MOTHER OF LAW</span>'
        '<span>100 RULES / SROIQ(D) / LKIF-CORE</span><span>v0.1.0</span></div>',
        unsafe_allow_html=True)


# ---------------------------------------------------------------- module
DEFAULTS = {
    "perkara_balikNama_1": {
        "alasan": "Jual beli", "sertifikat": "Ada", "pajak": "Belum diketahui",
        "blokir": "Tidak", "sengketa": "Tidak",
    },
    "perkara_AJB_1": {
        "pihak": "Ya", "sertifikat": "Ada", "pajak": "Belum diketahui",
        "sengketa": "Tidak", "pemilik": "Ya", "pasangan": "Ya", "ppat": "Ya", "warisan": "Ya",
    },
    "perkara_kuasa_1": {
        "penerima": "Ya", "lingkup": "Ya", "pengalihan": "Ya",
        "substitusi": "Tidak", "tujuan": "AJB",
    },
}


def form_waris(case_id: str):
    raw = dari_ontology.baca_perkara(str(TTL), case_id)
    aw = raw["ahli_waris"]
    with st.form(f"form_waris_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            harta = st.number_input("Harta kotor", min_value=0.0, value=float(raw["harta_kotor"]),
                                    step=1_000_000.0, format="%.0f")
            biaya = st.number_input("Biaya jenazah", min_value=0.0, value=float(raw["biaya_jenazah"]),
                                    step=1_000_000.0, format="%.0f")
            utang = st.number_input("Utang pewaris", min_value=0.0, value=float(raw["hutang"]),
                                    step=1_000_000.0, format="%.0f")
            wasiat = st.number_input("Nilai wasiat", min_value=0.0, value=float(raw["wasiat"]),
                                     step=1_000_000.0, format="%.0f")
            setuju = st.selectbox("Semua ahli waris setuju wasiat", ["Tidak", "Ya"],
                                  index=1 if raw["semua_ahli_waris_setuju_wasiat"] else 0)
        with c2:
            suami = st.number_input("Suami", 0, 1, int(aw["suami"]))
            istri = st.number_input("Istri", 0, 4, int(aw["istri"]))
            ibu = st.number_input("Ibu", 0, 1, int(aw["ibu"]))
            ayah = st.number_input("Ayah", 0, 1, int(aw["ayah"]))
            anak_lk = st.number_input("Anak laki-laki", 0, 20, int(aw["anak_laki_laki"]))
            anak_pr = st.number_input("Anak perempuan", 0, 20, int(aw["anak_perempuan"]))
        st.markdown('<div class="tiny" style="margin-top:10px">AHLI WARIS LAIN</div>', unsafe_allow_html=True)
        c3, c4 = st.columns(2)
        with c3:
            saudara_seibu = st.number_input("Saudara seibu", 0, 20, int(aw.get("saudara_seibu", 0)))
            saudara_pr = st.number_input("Saudara perempuan kandung/seayah", 0, 20,
                                         int(aw.get("saudara_perempuan_kandung", 0)))
            saudara_lk = st.number_input("Saudara laki-laki kandung/seayah", 0, 20,
                                         int(aw.get("saudara_laki_laki_kandung", 0)))
        with c4:
            pengganti = st.number_input("Ahli waris pengganti", 0, 20,
                                        int(aw.get("ahli_waris_pengganti", 0)))
            sengketa = st.selectbox("Sengketa", ["Tidak", "Ya"],
                                    index=1 if raw.get("ada_sengketa") else 0)
            fakta_lengkap = st.selectbox("Fakta lengkap", ["Ya", "Tidak"],
                                         index=0 if raw.get("fakta_lengkap") else 1)
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    if submitted:
        return {
            "rezim": "KHI",
            "harta_kotor": harta,
            "biaya_jenazah": biaya,
            "hutang": utang,
            "wasiat": wasiat,
            "semua_ahli_waris_setuju_wasiat": setuju == "Ya",
            "fakta_lengkap": fakta_lengkap == "Ya",
            "ada_sengketa": sengketa == "Ya",
            "ahli_waris": {
                "suami": suami, "istri": istri, "ibu": ibu, "ayah": ayah,
                "anak_laki_laki": anak_lk, "anak_perempuan": anak_pr,
                "saudara_seibu": saudara_seibu,
                "saudara_perempuan_kandung": saudara_pr,
                "saudara_laki_laki_kandung": saudara_lk,
                "ahli_waris_pengganti": pengganti,
            },
        }
    return None


def form_balik_nama(case_id: str):
    d = DEFAULTS["perkara_balikNama_1"]
    with st.form(f"form_balik_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            st.selectbox("Alasan peralihan", ["Jual beli", "Waris", "Hibah", "Tukar menukar", "Lelang", "Pemecahan", "Penggabungan", "Belum diketahui"], index=0)
            st.selectbox("Sertifikat", ["Ada", "Tidak ada", "Belum diketahui"], index=0)
            st.selectbox("Status pajak", ["Lengkap", "Belum lengkap", "Belum diketahui"], index=2)
        with c2:
            st.selectbox("Blokir atau sita", ["Tidak", "Ya", "Belum diketahui"], index=0)
            st.selectbox("Sengketa", ["Tidak", "Ya", "Belum diketahui"], index=0)
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    return submitted


def form_ajb(case_id: str):
    with st.form(f"form_ajb_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            st.selectbox("Pihak lengkap", ["Ya", "Tidak", "Belum diketahui"], index=0)
            st.selectbox("Sertifikat", ["Ada", "Tidak ada", "Belum diketahui"], index=0)
            st.selectbox("Status pajak", ["Lengkap", "Belum lengkap", "Belum diketahui"], index=2)
            st.selectbox("Objek sengketa", ["Tidak", "Ya", "Belum diketahui"], index=0)
        with c2:
            st.selectbox("Penjual pemilik", ["Ya", "Tidak", "Belum diketahui"], index=0)
            st.selectbox("Pasangan setuju", ["Ya", "Tidak", "Belum diketahui"], index=0)
            st.selectbox("Akta oleh PPAT", ["Ya", "Tidak", "Belum diketahui"], index=0)
            st.selectbox("Objek warisan sudah dibagi", ["Ya", "Tidak", "Belum diketahui"], index=0)
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    return submitted


def form_kuasa(case_id: str):
    with st.form(f"form_kuasa_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            st.selectbox("Penerima kuasa", ["Ada", "Tidak ada", "Belum diketahui"], index=0)
            st.selectbox("Lingkup kuasa", ["Ada", "Tidak ada", "Belum diketahui"], index=0)
            st.selectbox("Tujuan kuasa", ["Dokumen", "Waris", "AJB"], index=2)
        with c2:
            st.selectbox("Lingkup pengalihan hak", ["Ya", "Tidak", "Belum diketahui"], index=0)
            st.selectbox("Substitusi kuasa", ["Tidak", "Ya", "Belum diketahui"], index=0)
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    return submitted


def hasil_waris(h: dict, plain: bool = False):
    if h.get("status") in {"perlu_verifikasi", "rujuk_profesional"}:
        cls = "bad" if h["status"] == "rujuk_profesional" else "warn"
        alasan = "".join(f"<li>{esc(a)}</li>" for a in h.get("alasan", []))
        st.markdown(f'<div class="{cls}"><b>Perhitungan ditahan: {esc(h["status"].replace("_", " "))}</b>'
                    f'<ul style="margin:6px 0 0 16px">{alasan}</ul></div>', unsafe_allow_html=True)
        return
    t = h["tirkah"]
    if plain:
        pesan = {
            "pas": "Bagian sudah sesuai. Tidak ada aul atau radd.",
            "aul": "Bagian tetap melebihi satu. Penyebut dinaikkan agar total tetap 100%.",
            "radd": "Ada sisa harta. Sisa dibagi kepada ahli waris selain pasangan.",
        }.get(h["status"], "")
        if pesan:
            st.markdown(f'<div class="ok" style="margin-bottom:8px">{esc(pesan)}</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="card" style="padding:12px 14px;margin-bottom:8px">'
        f'<div class="tiny">TIRKAH</div><div style="font-size:18px;font-weight:700">{rupiah(t["tirkah"])}</div>'
        f'<div class="small">Wasiat berlaku {rupiah(t["wasiat_berlaku"])} · bersih {rupiah(t["tirkah_bersih"])}</div></div>',
        unsafe_allow_html=True)
    if not plain:
        st.markdown(
            f'<div class="card" style="padding:12px 14px;margin-bottom:8px">'
            f'<div class="tiny">ASAL MASALAH</div><div style="font-size:18px;font-weight:700">{h["asal_masalah"]}</div>'
            f'<div class="small">total {esc(h["total_sebelum_normalisasi"])} · penyebut akhir {h.get("penyebut_akhir", "-")}</div></div>',
            unsafe_allow_html=True)
    rows = "".join(
        f'<tr><td><b>{esc(nama_ahli(b["ahli"]))}</b></td><td>{esc(b["bagian"])}</td>'
        f'<td class="small">{esc(b["dasar"])}</td></tr>'
        for b in h["bagian"])
    st.markdown(
        f'<table class="tbl"><thead><tr><th>Ahli</th><th>Bagian</th><th>Dasar</th></tr></thead>'
        f'<tbody>{rows}</tbody></table>', unsafe_allow_html=True)
    if h["status"] == "aul":
        st.markdown(f'<div class="warn" style="margin-top:8px">Aul: {esc(h["total_sebelum_normalisasi"])}. '
                    'Penyebut dinaikkan dan bagian dibagi proporsional.</div>', unsafe_allow_html=True)
    elif h["status"] == "radd":
        st.markdown('<div class="note" style="margin-top:8px">Radd: sisa dibagi proporsional selain pasangan.</div>',
                    unsafe_allow_html=True)


def hasil_snapshot(case_id: str, show_rules: bool = True):
    k = KASUS[case_id]
    st.markdown("".join(chip(s, status_kind(s)) for s in k["status"]), unsafe_allow_html=True)
    if k["hitung"]:
        st.markdown(chip("Hitung: " + k["hitung"], status_kind(k["hitung"])), unsafe_allow_html=True)
    st.markdown(f'<div class="small" style="margin:8px 0 4px 0">Dokumen</div>', unsafe_allow_html=True)
    for d in k["dokumen"]:
        kind = "ok" if d["status"] == "Ada" else ("warn" if d["status"] == "Belum diketahui" else "bad")
        st.markdown(f'<div style="font-size:12px;margin:3px 0">{esc(d["dokumen"])} {chip(d["status"], kind)}</div>',
                    unsafe_allow_html=True)
    if not show_rules:
        return
    st.markdown(f'<div class="small" style="margin:8px 0 4px 0">Aturan terpicu</div>', unsafe_allow_html=True)
    for a in k["aturan"][:8]:
        st.markdown(f'<div style="font-size:11px;margin:2px 0"><span class="rule-code">{esc(a["kode"])}</span> '
                    f'{esc(a["label"])}</div>', unsafe_allow_html=True)
    if len(k["aturan"]) > 8:
        st.markdown(f'<div class="small">+ {len(k["aturan"]) - 8} aturan lain</div>', unsafe_allow_html=True)


def page_modul(tid: str):
    t = task_by_id(tid)
    n = task_count(t)
    mode = st.session_state.mode
    if tid == "lintas" and mode == "klien":
        st.markdown('<div class="note">Modul lintas layanan hanya tersedia di mode pakar.</div>',
                    unsafe_allow_html=True)
        return
    kicker = "LAYANAN · KLIEN" if mode == "klien" else f"MODUL · {n} ATURAN"
    page_header(t["nama"], kicker, t["deskripsi"])
    if mode == "pakar":
        st.markdown(f'<div class="small">0 terverifikasi · {n} aturan modul · status aturan draf</div>',
                    unsafe_allow_html=True)
    else:
        st.markdown('<div class="small">Isi data, lalu jalankan pemeriksaan. '
                    'Hasil ditampilkan dalam bahasa layanan, bukan kode aturan.</div>',
                    unsafe_allow_html=True)
    st.markdown('<div class="hr"></div>', unsafe_allow_html=True)

    prot = TASK_PROTOCOL.get(tid)
    if prot:
        st.markdown('<div class="section-label">00 / PROTOKOL TASK</div>', unsafe_allow_html=True)
        st.markdown(f'<p class="small" style="margin-bottom:10px;font-size:12px">{esc(prot["tujuan"])}</p>',
                    unsafe_allow_html=True)
        pc1, pc2, pc3 = st.columns([1, 1.25, 1])
        with pc1:
            items = "".join(f"<li>{esc(x)}</li>" for x in prot["input"])
            st.markdown(f'<div class="protocol-card"><div class="protocol-title">INPUT</div>'
                        f'<ul class="protocol-list">{items}</ul></div>', unsafe_allow_html=True)
        with pc2:
            items = "".join(f"<li>{esc(x)}</li>" for x in prot["langkah"])
            st.markdown(f'<div class="protocol-card"><div class="protocol-title">LANGKAH</div>'
                        f'<ol class="protocol-list">{items}</ol></div>', unsafe_allow_html=True)
        with pc3:
            items = "".join(f"<li>{esc(x)}</li>" for x in prot["output"])
            cqs = ""
            if mode == "pakar":
                cqs = "".join(chip(c["id"], "line") for c in CQS if c["task"] == tid)
            st.markdown(f'<div class="protocol-card"><div class="protocol-title">OUTPUT</div>'
                        f'<ul class="protocol-list">{items}</ul>'
                        f'<div style="margin-top:10px">{cqs}</div></div>', unsafe_allow_html=True)

    if tid == "lintas":
        st.markdown('<h3>Kasus lintas layanan</h3>', unsafe_allow_html=True)
        rows = "".join(
            f'<tr><td>{esc(KASUS[c]["judul"])}</td><td>{esc(", ".join(KASUS[c]["status"]))}</td>'
            f'<td>{len(KASUS[c]["aturan"])}</td></tr>'
            for c in t["contoh"])
        st.markdown(f'<div class="card"><table class="tbl"><thead><tr><th>Kasus</th><th>Status</th><th>Aturan</th>'
                    f'</tr></thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)
        st.markdown('<h3 style="margin-top:18px">Aturan lintas layanan</h3>', unsafe_allow_html=True)
        for r in [x for x in RULES if x["domain"] == "Lintas layanan"]:
            st.markdown(f'<div class="rule-card"><span class="rule-code">{esc(r["kode"])}</span>'
                        f'<span class="rule-title">{esc(r["judul"])}</span>'
                        f'<div class="rule-src">{esc(r["sumber"])}</div></div>', unsafe_allow_html=True)
        return

    labels = {c: KASUS[c]["judul"] for c in t["contoh"]}
    pilihan = st.selectbox("Muat kasus contoh (ABox)", ["— pilih kasus —"] + list(labels.values()),
                           key=f"case_{tid}")
    case_id = {v: k for k, v in labels.items()}.get(pilihan)
    if not case_id:
        st.markdown('<div class="empty">Pilih kasus contoh atau isi data observasi di bawah.</div>',
                    unsafe_allow_html=True)
        return

    st.markdown('<div class="section-label">01 / DATA OBSERVASI</div>', unsafe_allow_html=True)
    left, right = st.columns([1.55, 1])
    state_key = f"hasil_{tid}_{case_id}"
    submitted = False
    hasil_h = None
    data = None
    with left:
        if tid == "waris":
            baru = form_waris(case_id)
            if baru is not None:
                st.session_state[state_key] = baru
            data = st.session_state.get(state_key)
            submitted = data is not None
        elif tid == "balik_nama":
            if form_balik_nama(case_id):
                st.session_state[state_key] = True
            submitted = bool(st.session_state.get(state_key))
        elif tid == "ajb":
            if form_ajb(case_id):
                st.session_state[state_key] = True
            submitted = bool(st.session_state.get(state_key))
        elif tid == "kuasa":
            if form_kuasa(case_id):
                st.session_state[state_key] = True
            submitted = bool(st.session_state.get(state_key))

    with right:
        st.markdown('<div class="section-label">02 / HASIL</div>', unsafe_allow_html=True)
        if not submitted:
            st.markdown('<div class="empty">Isi data di kiri, lalu jalankan pemeriksaan. '
                        'Hanya aturan yang syaratnya terpenuhi yang akan muncul.</div>',
                        unsafe_allow_html=True)
        elif tid == "waris":
            hasil_h = pembagi.hitung(data)
            hasil_waris(hasil_h, plain=(mode == "klien"))
        else:
            if mode == "pakar":
                st.markdown('<div class="small" style="margin-bottom:6px">Snapshot Pellet untuk kasus demo.</div>',
                            unsafe_allow_html=True)
            hasil_snapshot(case_id, show_rules=(mode == "pakar"))

        docs = KASUS[case_id]["dokumen"]
        siap = sum(1 for d in docs if d["status"] == "Ada")
        pct = int(round(100 * siap / len(docs))) if docs else 0
        st.markdown('<div class="small" style="margin-top:14px">KESIAPAN BERKAS</div>', unsafe_allow_html=True)
        st.markdown(f'<div class="bar"><i style="width:{pct}%"></i></div>', unsafe_allow_html=True)
        st.markdown(f'<div class="status-line">{siap}/{len(docs)} DOKUMEN ADA / {pct}%</div>',
                    unsafe_allow_html=True)
        kurang = [d for d in docs if d["status"] != "Ada"]
        if kurang:
            st.markdown('<div class="small" style="margin-top:6px">Belum lengkap:</div>', unsafe_allow_html=True)
            for d in kurang:
                st.markdown(chip(d["dokumen"] + " / " + d["status"],
                                 "warn" if d["status"] == "Belum diketahui" else "bad"),
                            unsafe_allow_html=True)
        if "Rujuk profesional" in KASUS[case_id]["status"]:
            st.markdown('<div class="warn" style="margin-top:8px">Ada indikasi sengketa atau penghalang. '
                        'Berkas perlu ditinjau profesional sebelum dilanjutkan.</div>', unsafe_allow_html=True)

        if mode == "klien" and submitted:
            st.markdown('<div class="ornament"><span></span><i></i><span></span></div>', unsafe_allow_html=True)
            if tid == "waris" and hasil_h:
                if hasil_h.get("status") in {"pas", "aul", "radd"}:
                    langkah = ("Bagian sudah dihitung. Bawa tabel bagian dan dokumen pendukung "
                               "ke notaris, PPAT, atau Kantor Pertanahan.")
                elif hasil_h.get("status") == "rujuk_profesional":
                    langkah = "Perkara perlu ditangani profesional. Konsultasikan ke notaris, PPAT, atau Pengadilan Agama."
                else:
                    langkah = "Lengkapi data atau dokumen yang kurang, lalu jalankan pemeriksaan lagi."
            else:
                st_list = KASUS[case_id]["status"]
                if "Rujuk profesional" in st_list:
                    langkah = "Perkara perlu ditangani profesional. Konsultasikan ke notaris atau PPAT."
                elif "Dokumen belum lengkap" in st_list or "Perlu verifikasi" in st_list:
                    langkah = "Lengkapi dokumen dan data yang kurang, lalu jalankan pemeriksaan lagi."
                elif "Siap diperiksa profesional" in st_list:
                    langkah = "Berkas siap diperiksa. Bawa ke notaris, PPAT, atau Kantor Pertanahan."
                else:
                    langkah = "Lengkapi data, lalu jalankan pemeriksaan."
            st.markdown(f'<div class="card-soft"><div class="kicker">LANGKAH BERIKUTNYA</div>'
                        f'<div class="small" style="font-size:12px;color:#4d4a44">{esc(langkah)}</div></div>',
                        unsafe_allow_html=True)
            surat_map = {
                "waris": ("Surat Keterangan Waris", "Buat draf surat keterangan waris"),
                "kuasa": ("Surat Kuasa", "Buat draf surat kuasa"),
                "balik_nama": ("Surat Permohonan Balik Nama", "Buat draf permohonan balik nama"),
            }
            if tid in surat_map:
                jenis, label = surat_map[tid]
                if st.button(label, type="primary", use_container_width=True):
                    st.session_state["surat_jenis"] = jenis
                    st.session_state["surat_case"] = case_id
                    goto("surat")
            else:
                st.markdown('<div class="small" style="margin-top:8px">Draf AJB belum tersedia.</div>',
                            unsafe_allow_html=True)

    if mode == "pakar":
        st.markdown('<div class="hr"></div>', unsafe_allow_html=True)
        st.markdown(f'<h3>Aturan modul ini <span class="small">({n})</span></h3>', unsafe_allow_html=True)
        domain = next(d for d, x in DOMAIN_TASK.items() if x == tid)
        rules = [r for r in RULES if r["domain"] == domain]
        rows = "".join(
            f'<tr><td><span class="rule-code">{esc(r["kode"])}</span></td><td>{esc(r["judul"])}</td>'
            f'<td class="small">{esc(r["sumber"])}</td><td>{chip(r["status"], "warn")}</td></tr>'
            for r in rules[:12])
        st.markdown(f'<div class="card"><table class="tbl"><thead><tr><th>ID</th><th>Judul</th><th>Sumber</th>'
                    f'<th>Status</th></tr></thead><tbody>{rows}</tbody></table></div>', unsafe_allow_html=True)
        if len(rules) > 12:
            with st.expander(f"Lihat {len(rules) - 12} aturan lain"):
                for r in rules[12:]:
                    st.markdown(f'<div class="rule-card"><span class="rule-code">{esc(r["kode"])}</span>'
                                f'<span class="rule-title">{esc(r["judul"])}</span>'
                                f'<div class="rule-src">{esc(r["sumber"])}</div></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- ontologi
def page_ontologi():
    page_header("Eksplorasi ontologi", "KNOWLEDGE BASE",
                f"Telusuri {len(ELEMENTS)} elemen: class, object property, data property, dan individu ABox. "
                "Klik satu elemen untuk melihat detail dan aturan yang memakainya.")
    c1, c2 = st.columns([1, 2])
    with c1:
        jenis = st.selectbox("Jenis", ["Class", "Object property", "Data property", "Individual"])
    with c2:
        q = st.text_input("Cari elemen", "", placeholder="Cari nama atau komentar...")
    subset = [e for e in ELEMENTS if e["jenis"] == jenis and
              (not q or q.lower() in (e["nama"] + " " + e["lokal"] + " " + e["komentar"]).lower())]
    st.markdown(f'<div class="small" style="text-align:right">{len(subset)} elemen</div>', unsafe_allow_html=True)
    if not subset:
        st.markdown('<div class="empty">Tidak ada elemen yang cocok.</div>', unsafe_allow_html=True)
        return
    pilihan = st.selectbox("Elemen", [f'{e["id"]} · {e["nama"]}' for e in subset])
    e = subset[[f'{x["id"]} · {x["nama"]}' for x in subset].index(pilihan)]
    used = "".join(chip(c, "line") for c in e["dipakai"]) if e["dipakai"] else '<span class="small">Tidak langsung dipakai aturan.</span>'
    lkif = f'<div class="small">LKIF: {esc(e["lkif"])}</div>' if e["lkif"] else ""
    st.markdown(
        f"""
        <div class="card">
          <div class="kicker">{esc(e["jenis"].upper())}</div>
          <div class="page-title" style="font-size:30px;margin-bottom:4px">{esc(e["nama"])}</div>
          <div class="small">{esc(e["id"])} · {esc(e["lokal"])}</div>
          <div class="hr"></div>
          <div class="tiny">CATATAN</div>
          <p class="small" style="font-size:13px;color:#4d4a44">{esc(e["komentar"] or "Belum ada komentar.")}</p>
          {lkif}
          <div class="tiny" style="margin-top:12px">DIPAKAI OLEH ATURAN</div>
          <div style="margin-top:5px">{used}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------- kb
def page_kb():
    page_header("Knowledge base & formalisme", "LAMPIRAN TEKNIS",
                "Ontologi dibangun sebagai OWL 2 DL (SROIQ) + SWRL. T-Box memuat skema, R-Box memuat 100 aturan, "
                "A-Box memuat 6 perkara demo, dan LKIF-Core dipakai sebagai jangkar makna.")
    metric_grid([
        (f'{METRIK["triples"]:,}'.replace(",", "."), "TRIPLE RDF"),
        (METRIK["classes"], "CLASS"),
        (METRIK["individuals"], "INDIVIDU"),
        (METRIK["rules"], "SWRL IMP"),
    ])
    st.markdown('<div class="hr"></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<h3>Reasoner OWL-only</h3>', unsafe_allow_html=True)
        st.markdown(
            """
            <div class="card"><table class="tbl">
            <tr><td class="tiny">ENGINE</td><td>Pellet 2.2.0 (OWL API 3.5)</td></tr>
            <tr><td class="tiny">DL</td><td>SROIQ(D)</td></tr>
            <tr><td class="tiny">ATURAN</td><td>100 SWRL, body/head lengkap</td></tr>
            <tr><td class="tiny">KONSISTEN</td><td>Ya</td></tr>
            <tr><td class="tiny">IMPOR LKIF</td><td>10 modul</td></tr>
            <tr><td class="tiny">PROFIL</td><td>0 pelanggaran ontology utama</td></tr>
            </table></div>
            """,
            unsafe_allow_html=True)
        st.markdown('<div class="note" style="margin-top:10px">Precompute penuh atas 100 aturan dan A-Box besar '
                    'memerlukan waktu lebih dari dua menit. Untuk demo, status dan aturan terpicu direkam dari '
                    'Pellet, lalu ditampilkan di UI.</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<h3>Instance terinferensi</h3>', unsafe_allow_html=True)
        rows = "".join(
            f'<tr><td>{esc(KASUS[c]["judul"])}</td><td>{esc(", ".join(KASUS[c]["status"]))}</td>'
            f'<td>{esc(KASUS[c]["hitung"] or "-")}</td><td>{len(KASUS[c]["aturan"])}</td></tr>'
            for c in KASUS)
        st.markdown(f'<div class="card"><table class="tbl"><thead><tr><th>Kasus</th><th>Status</th>'
                    f'<th>Hitung</th><th>Aturan</th></tr></thead><tbody>{rows}</tbody></table></div>',
                    unsafe_allow_html=True)


# ---------------------------------------------------------------- aturan
def page_aturan():
    page_header("Aturan SWRL", "AUDIT",
                "Seluruh 100 aturan, lengkap dengan anteseden, konsekuen, sumber, dan status validasi. "
                "Semua aturan masih berstatus draf sampai divalidasi ahli hukum.")
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        q = st.text_input("Cari rule, gejala, atau output...", "")
    with c2:
        domain = st.selectbox("Domain", ["Semua domain"] + sorted({r["domain"] for r in RULES}))
    with c3:
        status = st.selectbox("Status", ["Semua status", "draf", "terverifikasi"])
    subset = [r for r in RULES
              if (domain == "Semua domain" or r["domain"] == domain)
              and (status == "Semua status" or r["status"] == status)
              and (not q or q.lower() in (r["kode"] + " " + r["judul"] + " " + r["anteseden"] + " " + r["konsekuen"]).lower())]
    st.markdown(f'<div class="small" style="text-align:right">{len(subset)} dari {len(RULES)}</div>',
                unsafe_allow_html=True)
    rows_html = "".join(
        f'<tr><td><span class="rule-code">{esc(r["kode"])}</span></td>'
        f'<td>{esc(r["domain"])}</td><td>{esc(r["judul"])}</td>'
        f'<td class="small">{esc(r["anteseden"][:180])}</td>'
        f'<td class="small">{esc(r["konsekuen"][:180])}</td>'
        f'<td class="small">{esc(r["sumber"])}</td><td>{chip(r["status"], "warn")}</td></tr>'
        for r in subset)
    st.markdown(
        f'<div class="card" style="max-height:560px;overflow:auto"><table class="tbl">'
        f'<thead><tr><th>ID</th><th>Domain</th><th>Judul</th><th>Anteseden</th>'
        f'<th>Konsekuen</th><th>Sumber</th><th>Status</th></tr></thead>'
        f'<tbody>{rows_html}</tbody></table></div>', unsafe_allow_html=True)
    if subset:
        pilih = st.selectbox("Detail aturan", [f'{r["kode"]} · {r["judul"]}' for r in subset])
        r = subset[[f'{x["kode"]} · {x["judul"]}' for x in subset].index(pilih)]
        st.markdown(
            f'<div class="card"><div class="kicker">{esc(r["kode"])} · {esc(r["domain"])}</div>'
            f'<div class="module-title" style="font-size:22px">{esc(r["judul"])}</div>'
            f'<div class="rule-atom"><b>Anteseden</b><br>{esc(r["anteseden"])}</div>'
            f'<div class="rule-atom"><b>Konsekuen</b><br>{esc(r["konsekuen"])}</div>'
            f'<div class="rule-src" style="margin-top:8px">Sumber: {esc(r["sumber"])} · Status: {esc(r["status"])}</div>'
            f'</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- rumus
def page_rumus():
    page_header("Rumus & ambang", "REFERENSI",
                "Hitungan dan batas angka yang dipakai aturan, ditampilkan apa adanya dari basis aturan. "
                "Rumus aul dan radd mengikuti KHI 192 dan 193.")
    q = st.text_input("Cari rumus, ambang, atau domain...", "")
    subset = [r for r in RUMUS if not q or q.lower() in (r["kode"] + " " + r["judul"] + " " + r["rumus"] + " " + r["domain"]).lower()]
    st.markdown(f'<div class="small" style="text-align:right">{len(subset)} dari {len(RUMUS)}</div>',
                unsafe_allow_html=True)
    cols = st.columns(2)
    for i, r in enumerate(subset):
        with cols[i % 2]:
            st.markdown(
                f'<div class="card" style="margin-bottom:10px">'
                f'<div class="tiny">{esc(r["kode"])} · {esc(r["domain"])}</div>'
                f'<div class="module-title" style="font-size:20px">{esc(r["judul"])}</div>'
                f'<div class="rule-atom">{esc(r["rumus"])}</div>'
                f'<div class="rule-src">Sumber: {esc(r["sumber"])} · {chip(r["status"], "warn")}</div>'
                f'</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- cq
def page_cq():
    page_header("Competency question", "AUDIT",
                "Task adalah kemampuan yang harus diselesaikan. CQ adalah pertanyaan uji yang membuktikan task itu. "
                "Satu task boleh memiliki beberapa CQ, dan setiap CQ ditautkan ke aturan.")
    st.markdown('<div class="ok"><b>Cara membaca:</b> task = pekerjaan besar (mis. menghitung waris). '
                'CQ = pertanyaan spesifik yang harus terjawab (mis. apakah terjadi aul?). '
                'Satu task dapat memiliki beberapa CQ.</div>', unsafe_allow_html=True)
    st.markdown('<h3 style="margin-top:18px">Ringkasan task</h3>', unsafe_allow_html=True)
    cols = st.columns(5)
    for col, t in zip(cols, TASKS):
        n = len([c for c in CQS if c["task"] == t["id"]])
        with col:
            st.markdown(f'<div class="card-soft"><div class="kicker">{esc(t["kode"])}</div>'
                        f'<div class="module-title" style="font-size:17px">{esc(t["nama"])}</div>'
                        f'<div class="small">{n} CQ · {task_count(t)} aturan</div></div>', unsafe_allow_html=True)
    c1, c2 = st.columns([2, 1])
    with c1:
        q = st.text_input("Cari CQ...", "")
    with c2:
        pilih = st.selectbox("Task", ["Semua task"] + [t["nama"] for t in TASKS])
    subset = [c for c in CQS
              if (pilih == "Semua task" or task_by_id(c["task"])["nama"] == pilih)
              and (not q or q.lower() in (c["id"] + " " + c["teks"] + " " + c["output"] + " " + c["aturan"]).lower())]
    st.markdown(f'<div class="small" style="text-align:right">{len(subset)} dari {len(CQS)}</div>',
                unsafe_allow_html=True)
    rows_html = "".join(
        f'<tr><td><span class="rule-code">{esc(c["id"])}</span></td>'
        f'<td>{esc(task_by_id(c["task"])["nama"])}</td><td>{esc(c["teks"])}</td>'
        f'<td class="small">{esc(c["input"])}</td><td class="small">{esc(c["output"])}</td>'
        f'<td class="small">{esc(c["aturan"])}</td><td>{chip(c["status"], status_kind(c["status"]))}</td></tr>'
        for c in subset)
    st.markdown(
        f'<div class="card" style="max-height:520px;overflow:auto"><table class="tbl">'
        f'<thead><tr><th>ID</th><th>Task</th><th>Pertanyaan</th><th>Input minimum</th>'
        f'<th>Output</th><th>Rule</th><th>Status</th></tr></thead>'
        f'<tbody>{rows_html}</tbody></table></div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- glosarium
def page_glosarium():
    page_header("Glosarium & referensi", "REFERENSI",
                "Istilah teknis dan sumber hukum yang dipakai ontology.")
    c1, c2 = st.columns([1.25, 1])
    with c1:
        st.markdown('<h3>Glosarium</h3>', unsafe_allow_html=True)
        for term, desc in GLOSARIUM:
            st.markdown(f'<div class="card" style="margin-bottom:7px;padding:11px 13px">'
                        f'<b style="font-size:13px">{esc(term)}</b>'
                        f'<div class="small" style="margin-top:3px">{esc(desc)}</div></div>',
                        unsafe_allow_html=True)
    with c2:
        st.markdown('<h3>Referensi</h3>', unsafe_allow_html=True)
        for kode, judul, catatan in REFERENSI:
            st.markdown(f'<div class="card" style="margin-bottom:7px;padding:11px 13px">'
                        f'<div class="tiny">{esc(kode)}</div><b style="font-size:13px">{esc(judul)}</b>'
                        f'<div class="small" style="margin-top:3px">{esc(catatan)}</div></div>',
                        unsafe_allow_html=True)


# ---------------------------------------------------------------- surat
def page_surat():
    page_header("Generator Surat", "PRAXIS · GRAMMATA",
                "Hasilkan draf surat dari data kasus. Semua keluaran adalah draf untuk diperiksa "
                "notaris atau PPAT, bukan akta final.")
    opsi_jenis = ["Surat Kuasa", "Surat Keterangan Waris", "Surat Permohonan Balik Nama"]
    default_jenis = st.session_state.get("surat_jenis", opsi_jenis[0])
    if default_jenis not in opsi_jenis:
        default_jenis = opsi_jenis[0]
    c1, c2 = st.columns([1, 1])
    with c1:
        jenis = st.selectbox("Jenis surat", opsi_jenis, index=opsi_jenis.index(default_jenis))
    with c2:
        if jenis == "Surat Kuasa":
            case_ids = ["perkara_kuasa_1"]
        elif jenis == "Surat Keterangan Waris":
            case_ids = ["perkara_waris_1", "perkara_waris_2", "perkara_waris_3"]
        else:
            case_ids = ["perkara_balikNama_1"]
        label_ke_id = {KASUS[c]["judul"]: c for c in case_ids}
        opsi_label = list(label_ke_id.keys())
        default_case = st.session_state.get("surat_case")
        default_label = KASUS[default_case]["judul"] if default_case in case_ids else opsi_label[0]
        idx = opsi_label.index(default_label) if default_label in opsi_label else 0
        label = st.selectbox("Kasus", opsi_label, index=idx)
        pilihan = label_ke_id[label]

    kasus = KASUS[pilihan]
    if jenis == "Surat Kuasa":
        teks = surat.surat_kuasa(kasus)
        judul = "Draf Surat Kuasa"
    elif jenis == "Surat Keterangan Waris":
        teks = surat.surat_keterangan_waris(kasus, kasus.get("waris"))
        judul = "Draf Surat Keterangan Waris"
    else:
        teks = surat.surat_balik_nama(kasus)
        judul = "Draf Surat Permohonan Balik Nama"

    st.markdown('<div class="ornament"><span></span><i></i><span></span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="tiny">PRATINJAU · {esc(jenis.upper())} · {esc(kasus["judul"])}</div>',
                unsafe_allow_html=True)
    st.markdown(
        f'<div class="papyrus-wrap"><div class="stamp">DRAF</div>'
        f'<div class="papyrus">{html.escape(teks)}</div></div>',
        unsafe_allow_html=True)
    d1, d2, d3 = st.columns([1, 1, 2])
    with d1:
        st.download_button("Unduh .txt", teks, file_name=f"draf-{pilihan}.txt", mime="text/plain",
                           use_container_width=True)
    with d2:
        st.download_button("Unduh .docx", surat.docx_bytes(teks, judul),
                           file_name=f"draf-{pilihan}.docx",
                           mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                           use_container_width=True)
    with d3:
        st.markdown('<div class="small" style="padding-top:8px">Draf ini belum memuat identitas nyata. '
                    'Isi, batas kewenangan, dan jangka waktu wajib ditinjau sebelum ditandatangani.</div>',
                    unsafe_allow_html=True)


# ---------------------------------------------------------------- route
page = st.session_state.page
if st.session_state.mode == "klien" and page == "beranda":
    page_header("Layanan", "MODE KLIEN",
                "Pilih layanan yang ingin diselesaikan. Mode klien menyembunyikan audit aturan; "
                "mode PAKAR menampilkan seluruh penalaran.")
    cols = st.columns(2)
    for i, t in enumerate([x for x in TASKS if x["id"] != "lintas"]):
        with cols[i % 2]:
            st.markdown(f'<div class="card" style="margin-bottom:10px"><div class="kicker">{esc(t["kode"])}</div>'
                        f'<div class="module-title">{esc(t["nama"])}</div>'
                        f'<p class="module-desc">{esc(t["deskripsi"])}</p></div>', unsafe_allow_html=True)
            if st.button("Pilih layanan", key=f"klien_{t['id']}", type="primary"):
                goto(f"modul:{t['id']}")
elif page == "beranda":
    page_beranda()
elif page.startswith("modul:"):
    page_modul(page.split(":", 1)[1])
elif page == "ontologi":
    page_ontologi()
elif page == "kb":
    page_kb()
elif page == "aturan":
    page_aturan()
elif page == "rumus":
    page_rumus()
elif page == "cq":
    page_cq()
elif page == "surat":
    page_surat()
elif page == "glosarium":
    page_glosarium()
else:
    page_beranda()

"""NotExpert: UI knowledge base legalisasi dokumen, bukan chatbot."""
from __future__ import annotations

import base64
import html
import json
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
import task_reasoning  # noqa: E402
import pellet_runtime  # noqa: E402

TTL = ROOT / "ontology" / "legalisasi-dokumen.ttl"


def asset_b64(name: str) -> str:
    p = ROOT / "web" / "assets" / name
    if p.exists():
        return base64.b64encode(p.read_bytes()).decode()
    return ""
KASUS = semua_kasus()
METRIK = om.metrics()
COUNTS = om.task_counts()
Rules = om.rules()
RULE_BY_CODE = {r["kode"]: r for r in Rules}
ELEMENTS = om.elements()
SNAPSHOT = Path(__file__).with_name("reasoning_demo.json")
STATUS_LABEL = {
    "status_siapDiperiksaProfesional": "Siap ditinjau profesional",
    "status_rujukProfesional": "Rujuk profesional",
    "status_dokumenBelumLengkap": "Dokumen belum lengkap",
    "status_perluVerifikasi": "Perlu verifikasi",
    "status_tidakDiketahui": "Tidak diketahui",
}

DOMAIN_TASK = {
    "Pewarisan": "waris",
    "Balik nama": "balik_nama",
    "AJB": "ajb",
    "Surat kuasa": "kuasa",
    "Lintas layanan": "lintas",
}

st.set_page_config(
    page_title="NotExpert · Themis",
    page_icon="§",
    layout="wide",
    initial_sidebar_state="collapsed",
)

CSS = """
:root {
  --bg: #f0e7d5;
  --panel: #f8f2e6;
  --panel2: #eadcc7;
  --ink: #222a24;
  --muted: #5f6b5b;
  --line: #dccdb4;
  --line2: #c4af8f;
  --leather: #1f4d36;
  --leather-soft: #e4ede6;
  --accent: #1f4d36;
  --accent-deep: #153726;
  --accent-soft: #e4ede6;
  --cream: #f0e7d5;
  --cream2: #e4d5bc;
  --gold: #b08a46;
  --gold-soft: #e8d6a8;
  --red: #9b3b34;
  --red-soft: #f2ddd8;
  --green: #1f4d36;
  --green-deep: #153726;
  --aegean: #1f4d36;
  --aegean-soft: #e4ede6;
  --terracotta: #1f4d36;
  --terracotta-soft: #e4ede6;
  --olive: #1f4d36;
  --olive-soft: #e4ede6;
  --wine: #1f4d36;
  --wine-soft: #e4ede6;
  --display: 'Times New Roman', Times, serif;
  --body: 'Times New Roman', Times, serif;
  --mono: 'Times New Roman', Times, serif;
}
.stApp {
  background:
    radial-gradient(circle at 14% -2%, rgba(176,138,70,.18), transparent 32%),
    radial-gradient(circle at 86% 6%, rgba(176,138,70,.10), transparent 28%),
    linear-gradient(120deg, rgba(176,138,70,.04), transparent 42%),
    radial-gradient(rgba(31,77,54,.045) 1px, transparent 1px) 0 0 / 3px 3px,
    var(--bg);
  color: var(--ink);
  box-shadow: inset 0 0 0 1px rgba(176,138,70,.28);
}
#MainMenu, footer, header[data-testid="stHeader"] { visibility: hidden; }
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"],
[data-testid="stExpandSidebarButton"], [data-testid="stSidebarCollapseButton"] { display: none !important; }
.block-container { max-width: 1280px; padding: 0 2rem 3.5rem 2rem; }
html, body, [class*="css"], .stMarkdown, p, div, span, label, button, input { font-family: var(--body); }
h1, h2, h3, .display, .page-title, .hero-title, .rp-title, .why-title,
.layanan-title, .portal-heading, .module-title { font-family: var(--display); font-weight: 700; letter-spacing: -.015em; }
* { text-transform: none !important; }

/* navbar */
[data-testid="stLayoutWrapper"]:has(> .st-key-navbar) {
  position: sticky; top: 0; z-index: 1000;
  margin-top: -16px;
  width: 100vw;
  min-width: 100vw;
  max-width: 100vw;
  margin-left: calc(50% - 50vw);
  margin-right: calc(50% - 50vw);
}
.st-key-navbar {
  position: relative;
  background: rgba(240,231,213,.96);
  backdrop-filter: blur(10px);
  -webkit-backdrop-filter: blur(10px);
  border-bottom: 1px solid var(--line2);
  border-radius: 0 !important;
  padding: 14px 1.5rem 12px 1.5rem;
  margin: 0 0 24px 0;
  box-shadow: none;
}
.st-key-navbar [data-testid="stHorizontalBlock"] { gap: .45rem; align-items: center; }
.st-key-navbar .stButton > button,
.st-key-navbar [data-testid="stMenuButtonButton"] {
  background: transparent; color: var(--ink); border: 1px solid transparent;
  box-shadow: none; border-radius: 0; font-family: var(--mono);
  font-size: 11.5px; font-weight: 700; letter-spacing: .06em; text-transform: uppercase;
  min-height: 40px; padding: 8px 12px; white-space: nowrap;
}
.st-key-navbar .stButton > button p,
.st-key-navbar [data-testid="stMenuButtonButton"] p { color: inherit !important; }
.st-key-navbar .stButton > button:hover,
.st-key-navbar [data-testid="stMenuButtonButton"]:hover {
  background: var(--leather-soft); color: var(--leather);
  border-color: transparent;
}
.st-key-navbar .stButton > button[kind="primary"] {
  background: transparent; color: var(--green); border-color: transparent;
  font-weight: 700; box-shadow: inset 0 -2px 0 var(--green);
}
.st-key-navbar .stButton > button[kind="primary"] p { color: var(--green) !important; }
.st-key-navbar .stButton > button[kind="primary"]:hover {
  background: var(--leather-soft); color: var(--leather); box-shadow: inset 0 -2px 0 var(--leather);
}
.st-key-navbar .stButton > button[kind="primary"]:hover p { color: var(--leather) !important; }
.st-key-nav_start .stButton > button {
  background: var(--gold) !important; color: #1b2a22 !important;
  border-color: var(--gold) !important; font-weight: 700; box-shadow: none;
}
.st-key-nav_start .stButton > button p { color: #1b2a22 !important; }
.st-key-nav_start .stButton > button:hover {
  background: var(--gold-soft) !important; border-color: var(--gold-soft) !important;
}
.st-key-nav_start .stButton > button:hover p { color: #1b2a22 !important; }
.st-key-navbar [data-testid="stMenuButtonButton"][kind="primary"] {
  background: transparent; color: var(--green); border-color: transparent;
  font-weight: 700; box-shadow: inset 0 -2px 0 var(--green);
}
.st-key-navbar [data-testid="stMenuButtonButton"][kind="primary"] p { color: var(--green) !important; }
[data-testid="stMenuButtonBody"] {
  background: var(--panel) !important; border: 1px solid var(--gold) !important;
  box-shadow: 0 10px 24px rgba(21,55,38,.16) !important;
}
[data-testid="stMenuButtonBody"] * { color: var(--ink) !important; }
[data-testid="stMenuButtonBody"] [role="menuitem"]:hover { background: var(--accent-soft) !important; }
.nav-brand { display: flex; gap: 12px; align-items: center; transform: translateY(-8px); }
.nav-mark { width: 48px; height: 48px; display: flex; align-items: center; justify-content: center; color: var(--green); }
.nav-mark svg { width: 48px; height: 48px; }
.nav-word { font-family: var(--display); font-size: 28px; line-height: 1; color: var(--green); letter-spacing: .01em; font-weight: 800; }
.nav-sub { font-family: var(--mono); font-size: 9.5px; letter-spacing: .14em; color: var(--muted); margin-top: 3px; text-transform: uppercase; }
@media (max-width: 1100px) {
  .nav-word { font-size: 20px; }
  .nav-sub { display: none; }
  .nav-mark, .nav-mark svg { width: 36px; height: 36px; }
  .nav-brand { transform: translateY(-5px); }
  .st-key-navbar .stButton > button,
  .st-key-navbar [data-testid="stMenuButtonButton"] {
    font-size: 10px; padding: 6px 7px; letter-spacing: .04em;
  }
}
@media (max-width: 900px) {
  .nav-word { display: none; }
  .nav-brand { gap: 0; transform: translateY(-4px); }
  .st-key-nav_surat { display: none !important; }
}

/* portal bar removed */

/* type */
.kicker, .section-label { font-family: var(--mono); font-size: 10px; letter-spacing: .12em;
  text-transform: uppercase; color: var(--accent); font-weight: 600; }
.kicker { margin-bottom: 8px; }
.section-label { border-top: 1px solid var(--gold-soft); padding-top: 7px; margin: 0 0 12px 0; }
.page-title { font-family: var(--display); font-size: clamp(48px, 6vw, 72px); line-height: .98;
  font-weight: 700; letter-spacing: -.02em; color: var(--ink); margin: 0 0 10px 0; text-transform: none; }
.lede, .page-desc { color: var(--muted); font-size: 15px; line-height: 1.6; max-width: 780px; }
.red-rule { height: 1px; background: var(--gold); margin: 18px 0 24px 0; }
.hr { height: 1px; background: var(--line); margin: 18px 0 16px 0; }
.ornament, .meander { display: none; }

/* hero */
.hero-spacer { height: 4px; }
.hero-title { font-family: var(--display); font-size: clamp(44px, 5vw, 64px); line-height: .98;
  font-weight: 700; color: var(--ink); margin: 8px 0 14px 0; letter-spacing: -.02em; }
.hero-title .accent { color: var(--green); }
.hero-sub { max-width: 640px; color: var(--muted); font-size: 16px; line-height: 1.6; }
.hero-meta { font-family: var(--mono); font-size: 10px; letter-spacing: .1em; color: var(--muted);
  text-transform: uppercase; border-top: 1px dotted var(--line2); margin-top: 20px; padding-top: 8px; }
.right-panel { position: relative; min-height: 480px; border: 1px solid var(--gold);
  background-color: #16281e; background-size: cover; background-position: center 20%; overflow: hidden; }
.right-panel .shade { position: absolute; inset: 0;
  background: linear-gradient(180deg, rgba(22,40,30,.18), rgba(22,40,30,.82) 78%, rgba(22,40,30,.97)); }
.right-panel::after { content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: radial-gradient(rgba(255,255,255,.18) 1px, transparent 1px);
  background-size: 3px 3px; mix-blend-mode: overlay; opacity: .4; }
.rp-copy { position: absolute; z-index: 2; left: 18px; right: 18px; bottom: 18px; }
.rp-label { font-family: var(--mono); font-size: 9.5px; letter-spacing: .14em; color: #eadcc0; text-transform: uppercase; }
.rp-title { font-family: var(--display); font-size: 32px; font-weight: 700; line-height: 1; color: #fff6e8; margin-top: 6px; }
.rp-credit { font-family: var(--mono); font-size: 8px; letter-spacing: .08em; color: #d8c9a8;
  margin-top: 8px; text-transform: uppercase; }

/* sections */
.section-head { display: flex; align-items: flex-end; justify-content: space-between;
  border-top: 1px solid var(--gold); padding-top: 8px; margin: 36px 0 16px 0; }
.section-head h2 { font-family: var(--display); font-size: 36px; font-weight: 700; margin: 0; line-height: 1; color: var(--ink); }
.section-head .meta { font-family: var(--mono); font-size: 10px; color: var(--muted); letter-spacing: .08em; }

/* cards */
.card, .card-soft, .why-card, .protocol-card { border-radius: 0; }
.card { background: var(--panel); border: 1px solid var(--line2); padding: 18px 20px; }
.klien-card { min-height: 156px; }
.card-soft { background: var(--panel2); border: 1px solid var(--line); padding: 15px 17px; }
.why-card { background: var(--panel); border: 1px solid var(--line); border-top: 2px solid var(--gold); padding: 18px; min-height: 180px; }
.why-num { font-family: var(--mono); font-size: 10px; color: var(--accent); letter-spacing: .08em; }
.why-title { font-family: var(--display); font-size: 24px; font-weight: 700; color: var(--ink); margin: 8px 0 6px 0; line-height: 1.05; }
.why-card .small { min-height: 52px; font-size: 12px; }
.image-tile { position: relative; min-height: 300px; border: 1px solid var(--line2);
  background-size: cover; background-position: center; overflow: hidden; }
.image-tile .shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(22,40,30,.1), rgba(22,40,30,.85)); }
.image-tile .cap { position: absolute; left: 16px; right: 16px; bottom: 14px; z-index: 2;
  font-family: var(--mono); font-size: 8px; letter-spacing: .12em; color: #f0e7d5; text-transform: uppercase; }
.image-tile::after { content: ""; position: absolute; inset: 0; pointer-events: none;
  background-image: radial-gradient(rgba(255,255,255,.15) 1px, transparent 1px); background-size: 3px 3px;
  mix-blend-mode: overlay; opacity: .3; }
.evidence-grid { display: grid; grid-template-columns: repeat(4, 1fr); border: 1px solid var(--line2); background: var(--panel); }
.evidence-cell { padding: 18px 20px; border-right: 1px solid var(--line); }
.evidence-cell:last-child { border-right: none; }
.evidence-value { font-family: var(--display); font-size: 50px; line-height: .9; color: var(--ink); }
.evidence-value.accent { color: var(--accent); }
.evidence-label { font-family: var(--mono); font-size: 10px; letter-spacing: .12em; color: var(--muted);
  text-transform: uppercase; margin-top: 8px; line-height: 1.5; }

/* service menu */
.st-key-layanan-menu { background: var(--panel); border: 1px solid var(--leather); border-top: 3px solid var(--gold); padding: 22px 24px; }
.layanan-section { font-family: var(--mono); font-size: 9.5px; letter-spacing: .14em; color: var(--leather);
  text-transform: uppercase; border-bottom: 1px dotted var(--line2); padding-bottom: 5px; margin-bottom: 8px; }
.layanan-title { font-family: var(--display); font-size: 44px; font-weight: 700; color: var(--leather); line-height: .9; }
.layanan-sub { font-family: var(--mono); font-size: 8.5px; letter-spacing: .12em; color: var(--muted);
  text-transform: uppercase; margin: 7px 0 0 0; }
.st-key-layanan-menu .stButton > button { background: transparent; color: var(--ink);
  border: none; border-bottom: 1px dotted var(--line2); border-radius: 0; text-align: left !important;
  justify-content: flex-start !important; font-family: var(--body); font-size: 11px;
  letter-spacing: .01em; padding: 7px 0; min-height: 31px; margin: 0; }
.st-key-layanan-menu .stButton > button p,
.st-key-layanan-menu .stButton > button div {
  text-align: left !important; width: 100%; justify-content: flex-start !important;
}
.st-key-layanan-menu .stButton > button:hover { background: var(--leather-soft); color: var(--leather); }

/* portal panel */
.st-key-portal-panel { background: var(--panel); border: 1px solid var(--leather); border-top: 3px solid var(--gold); padding: 22px 24px; }
.portal-section { font-family: var(--mono); font-size: 9.5px; letter-spacing: .14em; color: var(--leather);
  text-transform: uppercase; border-bottom: 1px dotted var(--line2); padding-bottom: 5px; margin-top: 16px; }
.portal-heading { font-family: var(--display); font-size: 44px; font-weight: 700; line-height: .9; color: var(--leather); margin: 8px 0 10px 0; }
.st-key-portal-panel .stButton > button { background: transparent; border: none; border-bottom: 1px dotted var(--line2);
  border-radius: 0; color: var(--ink); text-align: left !important; justify-content: flex-start !important; font-family: var(--body);
  font-size: 13px; padding: 8px 0; min-height: 34px; }
.st-key-portal-panel .stButton > button p,
.st-key-portal-panel .stButton > button div {
  text-align: left !important; width: 100%; justify-content: flex-start !important;
}
.st-key-portal-panel .stButton > button:hover { background: var(--leather-soft); color: var(--leather); }

/* chips, tables, metrics */
.chip { display: inline-block; padding: 3px 7px; border-radius: 0; font-family: var(--mono);
  font-size: 9.5px; font-weight: 600; letter-spacing: .03em; margin: 2px 4px 2px 0;
  border: 1px solid var(--line2); text-transform: uppercase; }
.chip-ok { background: var(--leather-soft); color: var(--leather); border-color: #b7cdbd; }
.chip-warn { background: #f7eed8; color: #6b5326; border-color: var(--gold); }
.chip-bad { background: var(--red); color: #fff; border-color: var(--red); }
.chip-neutral { background: var(--panel2); color: var(--muted); border-color: var(--line); }
.chip-line { background: transparent; border: 1px solid var(--line2); color: var(--muted); }
.metric-value { font-family: var(--display); font-size: 34px; color: var(--ink); line-height: 1; }
.metric-label { font-family: var(--mono); font-size: 10px; letter-spacing: .12em; color: var(--muted);
  font-weight: 600; margin-top: 7px; text-transform: uppercase; }
.tbl { width: 100%; border-collapse: collapse; font-size: 13.5px; }
.tbl th { text-align: left; font-family: var(--mono); font-size: 9px; letter-spacing: .1em;
  text-transform: uppercase; color: var(--accent); font-weight: 600; padding: 8px 9px;
  border-bottom: 1px solid var(--accent); }
.tbl td { padding: 10px; border-bottom: 1px solid var(--line); vertical-align: top; line-height: 1.45; }
.tbl tr:last-child td { border-bottom: none; }
.rule-card { background: var(--panel); border: 1px solid var(--line); border-left: 2px solid var(--accent);
  padding: 12px 14px; margin-bottom: 8px; }
.rule-code { font-family: var(--mono); font-size: 9.5px; font-weight: 600; color: var(--accent-deep);
  background: var(--accent-soft); padding: 2px 5px; }
.rule-title { font-size: 13.5px; font-weight: 600; color: var(--ink); margin-left: 8px; }
.rule-src { color: var(--muted); font-size: 11.5px; margin-top: 4px; }
.rule-atom { font-family: var(--mono); font-size: 10.5px; color: var(--ink); background: #f7f1e4;
  border: 1px solid var(--line); padding: 7px 8px; margin-top: 6px; line-height: 1.55; overflow-wrap: anywhere; }

/* notes */
.empty { border: 1px dashed var(--line2); padding: 26px 18px; text-align: center; color: var(--muted);
  font-family: var(--mono); font-size: 10px; line-height: 1.7; background: var(--panel); text-transform: uppercase; }
.note { background: var(--leather-soft); border-left: 2px solid var(--leather); padding: 10px 12px; color: var(--ink); font-size: 12.5px; line-height: 1.55; }
.warn { background: #f7eed8; border: 1px solid var(--gold); padding: 10px 12px; color: #5c4a22; font-size: 12.5px; line-height: 1.55; }
.bad { background: var(--red); border: 1px solid var(--red); padding: 10px 12px; color: #ffffff; font-size: 12.5px; line-height: 1.55; }
.ok { background: var(--leather-soft); border: 1px solid #b7cdbd; padding: 10px 12px; color: var(--leather); font-size: 12.5px; line-height: 1.55; }
.small { color: var(--muted); font-size: 12.5px; line-height: 1.5; }
.tiny { font-family: var(--mono); color: var(--muted); font-size: 10px; letter-spacing: .1em; font-weight: 600; text-transform: uppercase; }

/* protocol */
.protocol-card { border: 1px solid var(--line); border-top: 2px solid var(--gold); background: var(--panel); padding: 14px 15px; min-height: 160px; }
.protocol-title { font-family: var(--mono); font-size: 9.5px; letter-spacing: .13em; color: var(--accent); text-transform: uppercase; }
.protocol-list { margin: 8px 0 0 15px; padding: 0; color: var(--muted); font-size: 12.5px; line-height: 1.65; }
.protocol-list li { margin-bottom: 3px; }
.bar { height: 6px; background: var(--accent-soft); border: 1px solid var(--line2); margin: 7px 0 4px 0; }
.bar > i { display: block; height: 100%; background: var(--accent); }
.status-line { font-family: var(--mono); font-size: 10.5px; letter-spacing: .06em; color: var(--muted); text-transform: uppercase; }

/* paper preview */
.papyrus-wrap { position: relative; border: 1px solid var(--line2); background: #fff; }
.papyrus { background: #fbf7ed; padding: 30px 32px; white-space: pre-wrap; font-family: var(--body);
  font-size: 12.5px; line-height: 1.8; color: var(--ink); }
.stamp { position: absolute; top: 14px; right: 14px; border: 2px solid var(--accent); color: var(--accent);
  font-family: var(--mono); font-size: 10px; font-weight: 700; letter-spacing: .18em; padding: 3px 8px;
  transform: rotate(-8deg); background: rgba(255,255,255,.85); z-index: 2; }

/* controls */
.stButton > button { background: transparent; color: var(--ink); border: 1px solid var(--line2);
  border-radius: 0; font-family: var(--mono); font-size: 11px; letter-spacing: .06em; text-transform: uppercase; }
.stButton > button:hover { background: var(--accent); color: #fff6e8; border-color: var(--accent); }
.stButton > button[kind="primary"] { background: var(--accent); color: #fff6e8; border: 1px solid var(--accent); }
.stButton > button[kind="primary"]:hover { background: var(--accent-deep); border-color: var(--accent-deep); }
.st-key-hero_waris .stButton > button[kind="primary"] {
  background: var(--green) !important; border-color: var(--green) !important;
}
.st-key-hero_waris .stButton > button[kind="primary"] p { color: #fff6e8 !important; }
.st-key-hero_waris .stButton > button[kind="primary"]:hover {
  background: var(--green-deep) !important; border-color: var(--green-deep) !important;
}
.st-key-hero_waris .stButton > button[kind="primary"]:hover p { color: #fff6e8 !important; }
[data-testid="stFormSubmitButton"] > button { background: var(--accent); color: #fff6e8;
  border: 1px solid var(--accent); border-radius: 0; font-family: var(--mono);
  font-size: 11px; letter-spacing: .06em; text-transform: uppercase; }
[data-testid="stFormSubmitButton"] > button:hover { background: var(--accent-deep); border-color: var(--accent-deep); }
[data-testid="stFormSubmitButton"] > button p { color: inherit !important; }
.stDownloadButton > button { background: transparent; color: var(--ink); border: 1px solid var(--line2);
  border-radius: 0; font-family: var(--mono); font-size: 11px; text-transform: uppercase; }
.stDownloadButton > button:hover { background: var(--accent); color: #fff6e8; }
[data-testid="stWidgetLabel"] label, .stSelectbox label, .stNumberInput label, .stTextInput label {
  color: var(--muted) !important; font-family: var(--mono); font-size: 11px; letter-spacing: .08em; text-transform: uppercase;
}
div[data-baseweb="select"] > div { background: #fbf7ed; border: 1px solid var(--line2); border-radius: 0; color: var(--ink); }
div[data-baseweb="input"] > div { background: #fbf7ed; border: 1px solid var(--line2); border-radius: 0; }
.stTextInput input, .stNumberInput input { background: #fbf7ed; color: var(--ink); }
div[data-baseweb="select"] * { color: var(--ink); }
div[data-baseweb="popover"] * { color: var(--ink); }
div[data-baseweb="popover"] ul { background: #fbf7ed; border: 1px solid var(--line2); }
div[data-baseweb="popover"] li:hover { background: var(--accent-soft); }
input::placeholder, textarea::placeholder { color: #6f7a6b !important; opacity: 1; }
button[data-testid="stNumberInputStepDown"], button[data-testid="stNumberInputStepUp"] {
  color: var(--ink); background: #fbf7ed; border-color: var(--line2);
}
summary { color: var(--ink); }
[data-testid="stForm"] { border: none; padding: 0; }
[data-testid="stExpander"] details { background: var(--panel); border: 1px solid var(--line2); }
[data-testid="stMarkdownContainer"] p, [data-testid="stMarkdownContainer"] li { color: inherit; }

/* footer */
.footer { border-top: 1px solid var(--gold); margin-top: 40px; padding-top: 12px;
  display: flex; justify-content: space-between; gap: 20px; flex-wrap: wrap;
  font-family: var(--mono); font-size: 9.5px; letter-spacing: .08em; color: var(--muted); text-transform: uppercase; }
html, body, .stApp, .stApp *, button, input, select, textarea {
  font-family: 'Times New Roman', Times, serif !important;
}
[data-testid="stIconMaterial"] {
  font-family: "Material Symbols Rounded", sans-serif !important;
  font-weight: normal !important;
  font-style: normal !important;
}
"""

st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)


# ---------------------------------------------------------------- util
def esc(x) -> str:
    return html.escape(str(x))


def cap(text) -> str:
    text = str(text)
    return text[:1].upper() + text[1:] if text else text


def chip(text: str, kind: str = "neutral") -> str:
    cls = {"ok": "chip-ok", "warn": "chip-warn", "bad": "chip-bad", "line": "chip-line"}.get(kind, "chip-neutral")
    return f'<span class="chip {cls}">{esc(cap(text))}</span>'


def status_kind(s: str) -> str:
    if s in {"Pas", "Siap diperiksa profesional", "Siap ditinjau profesional", "teruji"}:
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
    st.markdown(f'<div class="section-label">{esc(kicker or "Themis / Goddess of Law")}</div>',
                unsafe_allow_html=True)
    st.markdown(f'<h1 class="page-title">{esc(title)}</h1>', unsafe_allow_html=True)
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


SCALES_SVG = (
    '<svg width="20" height="20" viewBox="0 0 48 48" fill="none" xmlns="http://www.w3.org/2000/svg">'
    '<path d="M24 8v30M14 42h20M8 15h32" stroke="currentColor" stroke-width="2.6" stroke-linecap="round"/>'
    '<path d="M8 15l-5 11h10L8 15zM40 15l-5 11h10l-5-11z" stroke="currentColor" stroke-width="2.2"/>'
    '<path d="M3 26c3 4 10 4 13 0M32 26c3 4 10 4 13 0" stroke="currentColor" stroke-width="1.8"/>'
    '<circle cx="24" cy="8" r="2.6" fill="currentColor"/>'
    '</svg>'
)


def top_nav():
    page = st.session_state.page
    with st.container(key="navbar"):
        brand_col, nav_col, action_col = st.columns([1.5, 4.1, 2.0], vertical_alignment="center")

        with brand_col:
            st.markdown(
                f'<div class="nav-brand"><div class="nav-mark">{SCALES_SVG}</div>'
                f'<div><div class="nav-word">NotExpert</div>'
                f'<div class="nav-sub">Themis / Law</div></div></div>',
                unsafe_allow_html=True)

        with nav_col:
            n1, n2, n3, n4, n5 = st.columns([1, 1, 1.35, 1, 1.05], vertical_alignment="center")
            with n1:
                if st.button("Beranda", key="nav_beranda", use_container_width=True,
                             type="primary" if page == "beranda" else "secondary"):
                    goto("beranda")
            with n2:
                if st.button("Portal", key="nav_portal", use_container_width=True,
                             type="primary" if page == "portal" else "secondary"):
                    goto("portal")
            with n3:
                if st.button("Generator Surat", key="nav_surat", use_container_width=True,
                             type="primary" if page == "surat" else "secondary"):
                    goto("surat")
            with n4:
                modul = {t["nama"]: f"modul:{t['id']}" for t in TASKS}
                pilihan = st.menu_button(
                    "Modul", list(modul), key="nav_modul", width="stretch",
                    type="primary" if page.startswith("modul:") else "secondary")
                if pilihan:
                    goto(modul[pilihan])
            with n5:
                if st.session_state.mode == "pakar":
                    resources = {"Ontologi": "ontologi", "Aturan SWRL": "aturan",
                                 "Competency question": "cq", "Rumus & ambang": "rumus",
                                 "Glosarium": "glosarium", "KB & formalisme": "kb"}
                    pilihan = st.menu_button(
                        "Resources", list(resources), key="nav_resources", width="stretch",
                        type="primary" if page in resources.values() else "secondary")
                    if pilihan:
                        goto(resources[pilihan])
                else:
                    st.button("Resources", key="nav_resources_locked",
                              use_container_width=True, disabled=True)

        with action_col:
            a1, a2, a3 = st.columns([1.35, .8, .8], vertical_alignment="center")
            with a1:
                if st.button("Mulai kasus", key="nav_start", use_container_width=True):
                    goto("modul:waris")
            with a2:
                if st.button("Klien", key="nav_klien", use_container_width=True,
                             type="primary" if st.session_state.mode == "klien" else "secondary"):
                    st.session_state.mode = "klien"
                    st.session_state.page = "beranda"
                    st.rerun()
            with a3:
                if st.button("Pakar", key="nav_pakar", use_container_width=True,
                             type="primary" if st.session_state.mode == "pakar" else "secondary"):
                    st.session_state.mode = "pakar"
                    st.session_state.page = "beranda"
                    st.rerun()


top_nav()


# ---------------------------------------------------------------- beranda
def page_beranda():
    tall = asset_b64("themis-legal-green-tall.jpg")
    st.markdown('<div class="hero-spacer"></div>', unsafe_allow_html=True)
    c1, c2 = st.columns([1.6, .85], vertical_alignment="center")
    with c1:
        st.markdown('<div class="kicker">NotExpert / Themis</div>', unsafe_allow_html=True)
        st.markdown('<div class="hero-title">Everything to Power<br><span class="accent">Legal Work</span></div>',
                    unsafe_allow_html=True)
        st.markdown(
            '<p class="hero-sub">NotExpert is an expert system for legal document work. '
            'It remembers the ontology, computes the estate, traces every rule, and produces '
            'a draft that a professional can inspect.</p>', unsafe_allow_html=True)
        b1, b2 = st.columns([1.15, 1])
        with b1:
            if st.button("Mulai pewarisan", key="hero_waris", use_container_width=True, type="primary"):
                goto("modul:waris")
        with b2:
            if st.button("Lihat ontologi", key="hero_ontologi", use_container_width=True):
                goto("ontologi")
        st.markdown(
            f'<div class="hero-meta">{len(Rules)} aturan SWRL / SROIQ(D) / {len(KASUS)} kasus / '
            f'{METRIK["individuals"]} individu / alur pemeriksaan bertahap</div>', unsafe_allow_html=True)
    with c2:
        bg = f' style="background-image:url(data:image/jpeg;base64,{tall})"' if tall else ""
        st.markdown(
            f'<div class="right-panel"{bg}><div class="shade"></div>'
            f'<div class="rp-copy"><div class="rp-label">Themis / Goddess of Law</div>'
            f'<div class="rp-title">The law,<br>engineered.</div>'
            f'<div class="rp-credit">Photo: DP Singh Bhullar / CC BY-SA 4.0 / duotone hijau</div></div></div>',
            unsafe_allow_html=True)

    st.markdown('<div class="section-head"><h2>Why NotExpert?</h2>'
                '<div class="meta">Open ontology / auditable rules</div></div>', unsafe_allow_html=True)
    w1, w2, w3 = st.columns(3)
    cards = [
        ("01", "One ontology, every task", "T-Box, R-Box, and A-Box in a single Turtle. SROIQ(D) with 10 LKIF modules."),
        ("02", "Rules you can audit", f"{len(Rules)} aturan SWRL berstatus draf, dengan anteseden, konsekuen, sumber, dan status validasi."),
        ("03", "Outputs, not answers", "Tabel pembagian, gerbang pemeriksaan, daftar dokumen, jejak alasan, dan draf untuk ditinjau profesional."),
    ]
    for col, (num, title, desc) in zip((w1, w2, w3), cards):
        with col:
            st.markdown(f'<div class="why-card"><div class="why-num">{num} /</div>'
                        f'<div class="why-title">{esc(title)}</div>'
                        f'<div class="small">{esc(desc)}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="section-head"><h2>The work, not just the answer</h2>'
                '<div class="meta">Trace / compute / draft</div></div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="evidence-grid">'
        f'<div class="evidence-cell"><div class="evidence-value accent">{len(Rules)}</div>'
        '<div class="evidence-label">Aturan SWRL, semuanya berstatus draf</div></div>'
        '<div class="evidence-cell"><div class="evidence-value">5</div>'
        '<div class="evidence-label">Task dengan alur pemeriksaan</div></div>'
        f'<div class="evidence-cell"><div class="evidence-value">{len(KASUS)}</div>'
        '<div class="evidence-label">Kasus demo ABox</div></div>'
        '<div class="evidence-cell"><div class="evidence-value">27</div>'
        '<div class="evidence-label">Tes otomatis lulus</div></div>'
        '</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="card-soft" style="margin-top:10px"><div class="kicker">Bukti</div>'
        f'<div class="small">10 modul LKIF · {len(Rules)} aturan SWRL · {len(KASUS)} kasus · '
        '27 tes otomatis. Form task memakai evaluator bertahap Python; aturan SWRL belum '
        'dijalankan langsung oleh Pellet pada setiap input. Semua aturan perlu validasi ahli hukum.'
        '</div></div>',
        unsafe_allow_html=True)

    st.markdown('<div class="section-head"><h2>Pilih layanan</h2>'
                '<div class="meta">05 modul / 15 CQ</div></div>', unsafe_allow_html=True)
    with st.container(key="layanan-menu"):
        lc1, lc2 = st.columns([1, 2.2])
        with lc1:
            st.markdown('<div class="layanan-section">Modul</div>'
                        '<div class="layanan-title">Layanan</div>'
                        '<div class="layanan-sub">05 modul / 15 CQ / SATU Ontology</div>',
                        unsafe_allow_html=True)
        with lc2:
            st.markdown('<div class="layanan-section">Pilih modul</div>', unsafe_allow_html=True)
            deskripsi = {
                "waris": "Hitung bagian, tirkah, aul/radd",
                "balik_nama": "Dokumen dan tahap peralihan",
                "ajb": "Pemeriksaan PPAT",
                "kuasa": "Lingkup dan draf kuasa",
                "lintas": "Alur antar berkas",
            }
            for t in TASKS:
                label = f'{t["nama"]}   /   {deskripsi.get(t["id"], "")}   ↗'
                if st.button(label, key=f"lay_{t['id']}", use_container_width=True):
                    goto(f"modul:{t['id']}")

    st.markdown('<div class="footer"><span>NotExpert / Themis</span>'
                f'<span>{len(Rules)} aturan / SROIQ(D) / LKIF-Core</span><span>v0.1.0</span></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------- module
DEFAULTS = {
    "perkara_balikNama_1": {
        "alasan": "Jual beli", "sertifikat": "Ada", "pajak": "Belum diketahui",
        "blokir": "Tidak", "sengketa": "Tidak",
    },
    "perkara_AJB_1": {
        "pihak": "Ya", "penjual_pemilik": "Ya", "sertifikat": "Ya",
        "objek_cocok": "Belum diketahui", "pajak": "Belum diketahui",
        "sengketa": "Tidak", "objek_warisan": "Ya", "warisan_selesai": "Ya",
        "persetujuan_diperlukan": "Ya", "pasangan_setuju": "Ya", "ppat": "Ya",
        "hak_tanggungan": "Belum diketahui", "bphtb": "Belum diketahui",
        "pph": "Belum diketahui", "ppat_wilayah": "Belum diketahui",
        "ppat_benturan": "Belum diketahui",
    },
    "perkara_kuasa_1": {
        "penerima": "Ya", "lingkup": "Ya", "pengalihan": "Ya",
        "substitusi": "Tidak", "tujuan": "AJB",
    },
}


def form_waris(case_id: str):
    raw = dari_ontology.baca_perkara(str(TTL), case_id)
    aw = raw["ahli_waris"]
    def tri_index(value):
        if value is True or value == "ya":
            return 2
        if value is False or value == "tidak":
            return 1
        return 0

    with st.form(f"form_waris_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            harta = st.number_input("Harta kotor", min_value=0, value=int(raw["harta_kotor"]),
                                    step=1_000_000, format="%d")
            biaya = st.number_input("Biaya jenazah", min_value=0, value=int(raw["biaya_jenazah"]),
                                    step=1_000_000, format="%d")
            utang = st.number_input("Utang pewaris", min_value=0, value=int(raw["hutang"]),
                                    step=1_000_000, format="%d")
            wasiat = st.number_input("Nilai wasiat", min_value=0, value=int(raw["wasiat"]),
                                     step=1_000_000, format="%d")
            setuju = st.selectbox(
                "Semua ahli waris setuju wasiat?",
                ["Belum diketahui", "Tidak", "Ya"],
                index=tri_index(raw["semua_ahli_waris_setuju_wasiat"]),
            )
            untuk_ahli_waris = st.selectbox(
                "Penerima wasiat termasuk ahli waris?",
                ["Belum diketahui", "Tidak", "Ya"],
                index=tri_index(raw["wasiat_untuk_ahli_waris"]),
            )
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
            sengketa = st.selectbox(
                "Sengketa", ["Belum diketahui", "Tidak", "Ya"],
                index=tri_index(raw.get("ada_sengketa")),
            )
            fakta_lengkap = st.selectbox(
                "Fakta lengkap", ["Belum diketahui", "Tidak", "Ya"],
                index=tri_index(raw.get("fakta_lengkap")),
            )
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    if submitted:
        return {
            "rezim": "KHI",
            "harta_kotor": harta,
            "biaya_jenazah": biaya,
            "hutang": utang,
            "wasiat": wasiat,
            "semua_ahli_waris_setuju_wasiat": setuju.lower(),
            "wasiat_untuk_ahli_waris": untuk_ahli_waris.lower(),
            "fakta_lengkap": fakta_lengkap.lower(),
            "ada_sengketa": sengketa.lower(),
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
    defaults = DEFAULTS["perkara_balikNama_1"]
    reasons = ["Jual beli", "Waris", "Hibah", "Tukar menukar", "Lelang",
               "Pemecahan", "Penggabungan", "Belum diketahui"]
    current_reason = KASUS[case_id]["alasan"] or "Belum diketahui"
    if current_reason not in reasons:
        current_reason = "Belum diketahui"
    tri = ["Ya", "Tidak", "Belum diketahui"]
    with st.form(f"form_balik_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            alasan = st.selectbox("Alasan peralihan", reasons, index=reasons.index(current_reason),
                                  key=f"bn_alasan_{case_id}")
            identitas = st.selectbox("Identitas pihak", tri, index=2, key=f"bn_identitas_{case_id}")
            dokumen_dasar = st.selectbox("Dokumen dasar peralihan tersedia", tri, index=2,
                                         key=f"bn_dokumen_{case_id}")
            sertifikat = st.selectbox("Sertifikat", ["Ya", "Tidak", "Belum diketahui"],
                                      index=0 if case_id == "perkara_balikNama_1" else 2,
                                      key=f"bn_sertifikat_{case_id}")
            objek_cocok = st.selectbox("Data objek sesuai", tri, index=2,
                                       key=f"bn_objek_{case_id}")
        with c2:
            pajak = st.selectbox("Status kewajiban pajak", tri, index=2,
                                 key=f"bn_pajak_{case_id}")
            blokir = st.selectbox("Blokir atau sita", tri, index=2,
                                  key=f"bn_blokir_{case_id}")
            sengketa = st.selectbox("Sengketa", tri, index=2,
                                    key=f"bn_sengketa_{case_id}")
            warisan_selesai = st.selectbox("Hak waris sudah diselesaikan", tri, index=2,
                                           key=f"bn_waris_{case_id}")
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    if not submitted:
        return None
    return {
        "alasan": alasan.lower() if alasan != "Belum diketahui" else "belum diketahui",
        "identitas": identitas, "dokumen_dasar": dokumen_dasar,
        "sertifikat": sertifikat, "objek_cocok": objek_cocok,
        "pajak": pajak, "blokir": blokir, "sengketa": sengketa,
        "warisan_selesai": warisan_selesai,
    }


def form_ajb(case_id: str):
    tri = ["Ya", "Tidak", "Belum diketahui"]
    defaults = DEFAULTS["perkara_AJB_1"]

    def pick(key: str) -> int:
        return tri.index(defaults.get(key, "Belum diketahui"))

    with st.form(f"form_ajb_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            pihak = st.selectbox("Identitas dan data pihak lengkap", tri, index=pick("pihak"),
                                 key=f"ajb_pihak_{case_id}")
            penjual_pemilik = st.selectbox("Penjual tercatat sebagai pemilik", tri,
                                           index=pick("penjual_pemilik"),
                                           key=f"ajb_pemilik_{case_id}")
            sertifikat = st.selectbox("Sertifikat atau bukti hak tersedia", tri,
                                      index=pick("sertifikat"),
                                      key=f"ajb_sertifikat_{case_id}")
            objek_cocok = st.selectbox("Data objek sesuai", tri, index=pick("objek_cocok"),
                                       key=f"ajb_objek_{case_id}")
            pajak = st.selectbox("Status kewajiban pajak", tri, index=pick("pajak"),
                                 key=f"ajb_pajak_{case_id}")
            bphtb = st.selectbox("BPHTB sudah dihitung atau dibayar", tri, index=pick("bphtb"),
                                 key=f"ajb_bphtb_{case_id}")
            pph = st.selectbox("PPh pengalihan sudah dihitung atau dibayar", tri,
                               index=pick("pph"), key=f"ajb_pph_{case_id}")
        with c2:
            sengketa = st.selectbox("Objek dalam sengketa", tri, index=pick("sengketa"),
                                    key=f"ajb_sengketa_{case_id}")
            objek_warisan = st.selectbox("Objek berasal dari warisan", tri,
                                         index=pick("objek_warisan"),
                                         key=f"ajb_objek_waris_{case_id}")
            warisan_selesai = st.selectbox("Hak waris atas objek sudah diselesaikan", tri,
                                           index=pick("warisan_selesai"),
                                           key=f"ajb_waris_selesai_{case_id}")
            persetujuan_diperlukan = st.selectbox("Persetujuan pasangan diperlukan", tri,
                                                  index=pick("persetujuan_diperlukan"),
                                                  key=f"ajb_perlu_setuju_{case_id}")
            pasangan_setuju = st.selectbox("Persetujuan pasangan tersedia", tri,
                                           index=pick("pasangan_setuju"),
                                           key=f"ajb_setuju_{case_id}")
            ppat = st.selectbox("Kewenangan atau keterlibatan PPAT dipastikan", tri,
                                index=pick("ppat"), key=f"ajb_ppat_{case_id}")
            hak_tanggungan = st.selectbox("Objek bebas hak tanggungan atau beban", tri,
                                          index=pick("hak_tanggungan"),
                                          key=f"ajb_hak_tanggungan_{case_id}")
            ppat_wilayah = st.selectbox("Objek dalam wilayah kerja PPAT", tri,
                                        index=pick("ppat_wilayah"),
                                        key=f"ajb_ppat_wilayah_{case_id}")
            ppat_benturan = st.selectbox("PPAT bebas benturan kepentingan", tri,
                                         index=pick("ppat_benturan"),
                                         key=f"ajb_ppat_benturan_{case_id}")
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    if not submitted:
        return None
    return {
        "pihak": pihak, "penjual_pemilik": penjual_pemilik,
        "sertifikat": sertifikat, "objek_cocok": objek_cocok,
        "pajak": pajak, "sengketa": sengketa,
        "objek_warisan": objek_warisan, "warisan_selesai": warisan_selesai,
        "persetujuan_diperlukan": persetujuan_diperlukan,
        "pasangan_setuju": pasangan_setuju, "ppat": ppat,
        "hak_tanggungan": hak_tanggungan, "bphtb": bphtb, "pph": pph,
        "ppat_wilayah": ppat_wilayah, "ppat_benturan": ppat_benturan,
    }


def form_kuasa(case_id: str):
    tri = ["Ya", "Tidak", "Belum diketahui"]
    defaults = DEFAULTS["perkara_kuasa_1"]
    with st.form(f"form_kuasa_{case_id}"):
        c1, c2 = st.columns(2)
        with c1:
            identitas_pemberi = st.selectbox("Identitas pemberi kuasa lengkap", tri, index=2,
                                             key=f"kuasa_pemberi_{case_id}")
            identitas_penerima = st.selectbox("Identitas penerima kuasa lengkap", tri, index=2,
                                              key=f"kuasa_penerima_{case_id}")
            tujuan = st.selectbox("Tujuan kuasa", ["Dokumen", "Waris", "AJB"],
                                  index=["Dokumen", "Waris", "AJB"].index(defaults["tujuan"]),
                                  key=f"kuasa_tujuan_{case_id}")
            lingkup = st.selectbox("Tindakan dan batas kuasa dinyatakan", tri, index=0,
                                   key=f"kuasa_lingkup_{case_id}")
        with c2:
            objek_jelas = st.selectbox("Objek atau dokumen dapat diidentifikasi", tri, index=2,
                                       key=f"kuasa_objek_{case_id}")
            masa_berlaku = st.selectbox("Masa berlaku dinyatakan", tri, index=2,
                                        key=f"kuasa_masa_{case_id}")
            pengalihan = st.selectbox("Lingkup mencakup pengalihan hak", tri,
                                      index=0 if defaults["pengalihan"] == "Ya" else 1,
                                      key=f"kuasa_pengalihan_{case_id}")
            substitusi = st.selectbox("Kuasa substitusi diberikan", tri,
                                      index=1 if defaults["substitusi"] == "Tidak" else 0,
                                      key=f"kuasa_substitusi_{case_id}")
        submitted = st.form_submit_button("Jalankan penalaran", type="primary")
    if not submitted:
        return None
    return {
        "identitas_pemberi": identitas_pemberi,
        "identitas_penerima": identitas_penerima, "tujuan": tujuan,
        "lingkup": lingkup, "objek_jelas": objek_jelas,
        "masa_berlaku": masa_berlaku, "pengalihan": pengalihan,
        "substitusi": substitusi,
    }


def form_lintas():
    services = ["Pewarisan", "Balik Nama", "Akta Jual Beli", "Surat Kuasa"]
    relations = {
        "Belum diketahui": "belum diketahui",
        "Waris menjadi dasar balik nama": "waris_ke_balik_nama",
        "Jual beli lalu pendaftaran": "jual_beli_ke_pendaftaran",
        "Surat kuasa mendukung layanan lain": "kuasa_pendukung",
        "Perkara tidak saling terkait": "tidak_terkait",
    }
    with st.form("form_lintas"):
        selected = st.multiselect("Pilih layanan yang terkait", services,
                                  default=["Pewarisan", "Balik Nama"], key="lintas_layanan")
        relation_label = st.selectbox("Hubungan antar layanan", list(relations),
                                      key="lintas_hubungan")
        c1, c2 = st.columns(2)
        with c1:
            previous = st.selectbox("Keluaran atau dokumen tahap sebelumnya tersedia",
                                    ["Ya", "Tidak", "Belum diketahui"], index=2,
                                    key="lintas_keluaran")
        with c2:
            same_case = st.selectbox("Semua layanan merujuk perkara yang sama",
                                     ["Ya", "Tidak", "Belum diketahui"], index=2,
                                     key="lintas_satu_perkara")
        submitted = st.form_submit_button("Petakan tahapan", type="primary")
    if not submitted:
        return None
    return {
        "layanan": selected,
        "hubungan": relations[relation_label],
        "keluaran_sebelumnya": previous,
        "satu_perkara": same_case,
    }


def hasil_waris(h: dict, plain: bool = False):
    if h.get("status") in {"perlu_verifikasi", "rujuk_profesional"}:
        cls = "bad" if h["status"] == "rujuk_profesional" else "warn"
        alasan = "".join(f"<li>{esc(a)}</li>" for a in h.get("alasan", []))
        st.markdown(f'<div class="{cls}"><b>Perhitungan ditahan: {esc(cap(h["status"].replace("_", " ")))}</b>'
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


def enrich_assessment(assessment: dict) -> dict:
    for item in assessment.get("jejak", []):
        rule = RULE_BY_CODE.get(item.get("aturan"))
        if rule:
            item["judul_aturan"] = rule["judul"]
            item["sumber"] = rule["sumber"]
            item["status_aturan"] = rule["status"]
            item["anteseden"] = rule["anteseden"]
            item["konsekuen"] = rule["konsekuen"]
    return assessment


def _gate_kind(status: str) -> str:
    return {
        "Lulus pemeriksaan awal": "ok",
        "Menunggu tinjauan profesional": "neutral",
        "Belum lengkap": "warn",
        "Perlu verifikasi": "warn",
        "Tertahan": "bad",
    }.get(status, "neutral")


def _render_gate_rows(assessment: dict):
    for tahap in assessment["tahap"]:
        st.markdown(
            f'<div style="display:flex;justify-content:space-between;gap:12px;align-items:center;'
            f'border-bottom:1px solid var(--line);padding:5px 0">'
            f'<span>{esc(tahap["nama"])}</span>{chip(tahap["status"], _gate_kind(tahap["status"]))}</div>',
            unsafe_allow_html=True)


def render_sim_summary(sim: dict):
    st.markdown(chip(sim["status"], status_kind(sim["status"])), unsafe_allow_html=True)
    st.markdown(
        f'<div class="card-soft" style="margin:6px 0"><b>{sim["gerbang_lulus"]} / '
        f'{sim["jumlah_level"]} gerbang lulus</b> · {sim["jumlah_fakta"]} fakta · '
        f'{sim["fakta_lulus"]} lulus</div>', unsafe_allow_html=True)
    _render_gate_rows(sim)
    if sim["laporan_kesiapan"]:
        st.markdown('<div class="warn">Masih ada penghambat pada simulasi ini.</div>',
                    unsafe_allow_html=True)
        for line in sim["laporan_kesiapan"]:
            st.markdown(f'<div class="small">- {esc(line)}</div>', unsafe_allow_html=True)
    else:
        st.markdown(
            '<div class="ok">Semua fakta simulasi memenuhi gerbang. Status tetap harus ditinjau '
            'profesional.</div>', unsafe_allow_html=True)


def render_pellet_compare():
    st.markdown(
        '<div class="note">Perbandingan memakai snapshot Pellet 2.2.0 untuk kasus demo '
        '<code>perkara_AJB_1</code>. Ini bukan eksekusi Pellet langsung atas data form.</div>',
        unsafe_allow_html=True)
    if not SNAPSHOT.exists():
        st.markdown('<div class="warn">Snapshot Pellet tidak ditemukan.</div>', unsafe_allow_html=True)
        return
    snap = json.loads(SNAPSHOT.read_text()).get("perkara_AJB_1", {})
    py = task_reasoning.assess("ajb", DEFAULTS["perkara_AJB_1"])
    py_rules = sorted({c["aturan"] for c in py["penghambat"]})
    pel_rules = sorted({str(x).replace("aturan_", "") for x in snap.get("aturan", [])})
    pel_status = [STATUS_LABEL.get(s, s) for s in snap.get("status", [])]
    rows = (
        f'<tr><td><b>Evaluator Python</b></td><td>{esc(py["status"])}</td>'
        f'<td>{esc(", ".join(py_rules) or "-")}</td></tr>'
        f'<tr><td><b>Snapshot Pellet</b></td><td>{esc(", ".join(pel_status) or "-")}</td>'
        f'<td>{esc(", ".join(pel_rules) or "-")}</td></tr>'
    )
    st.markdown(
        f'<table class="tbl"><thead><tr><th>Sumber</th><th>Status</th><th>Aturan</th></tr></thead>'
        f'<tbody>{rows}</tbody></table>', unsafe_allow_html=True)
    overlap = sorted(set(py_rules) & set(pel_rules))
    st.markdown(
        f'<div class="small" style="margin-top:6px">Aturan yang muncul di kedua sumber: '
        f'{esc(", ".join(overlap) or "tidak ada")}.</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="small">Perbedaan wajar terjadi karena evaluator Python memeriksa gerbang form, '
        'sedangkan snapshot Pellet memuat inferensi ABox dan aturan dokumen yang tidak ada di form.</div>',
        unsafe_allow_html=True)


def hasil_task_reasoning(assessment: dict, data: dict | None = None,
                         task_id: str | None = None, show_rules: bool = True):
    if "gerbang_lulus" not in assessment and task_id and data is not None:
        assessment = pellet_runtime.assess_task(task_id, data, RULE_BY_CODE)
    assessment = enrich_assessment(assessment)
    st.markdown(chip(assessment["status"], status_kind(assessment["status"])),
                unsafe_allow_html=True)
    st.markdown(
        f'<div class="card" style="padding:12px 14px;margin:8px 0">'
        f'<div class="tiny">GERBANG PEMERIKSAAN</div>'
        f'<div style="font-size:20px;font-weight:700">{assessment["gerbang_lulus"]} / '
        f'{assessment["jumlah_level"]} gerbang lulus</div>'
        f'<div class="small">{assessment["jumlah_fakta"]} fakta diperiksa: '
        f'{assessment["fakta_lulus"]} lulus, {assessment["fakta_belum_lengkap"]} belum lengkap, '
        f'{assessment["fakta_perlu_verifikasi"]} perlu verifikasi, '
        f'{assessment["fakta_rujuk"]} rujuk profesional</div>'
        f'<div class="small">Tahap berikutnya: {esc(assessment["tahap_berikutnya"])}</div></div>',
        unsafe_allow_html=True)
    pct = int(round(100 * assessment["gerbang_lulus"] / assessment["jumlah_level"]))
    st.markdown(f'<div class="bar"><i style="width:{pct}%"></i></div>', unsafe_allow_html=True)
    _render_gate_rows(assessment)
    if assessment["laporan_kesiapan"]:
        st.markdown('<div class="small" style="margin:12px 0 4px 0">Yang perlu diselesaikan</div>',
                    unsafe_allow_html=True)
        for line in assessment["laporan_kesiapan"]:
            st.markdown(f'<div class="warn" style="margin-bottom:6px">{esc(line)}</div>',
                        unsafe_allow_html=True)
    st.markdown('<div class="small" style="margin:12px 0 4px 0">Jejak alasan</div>',
                unsafe_allow_html=True)
    if show_rules:
        st.markdown(
            '<div class="note" style="margin-bottom:8px">Form dinilai oleh evaluator pemeriksaan '
            'bertahap. Kode, sumber, dan isi SWRL ditampilkan sebagai rujukan aturan, bukan catatan '
            'bahwa mesin SWRL dijalankan langsung.</div>',
            unsafe_allow_html=True)
    hasil_kind = {"lulus": "ok", "belum_lengkap": "warn",
                  "perlu_verifikasi": "warn", "rujuk_profesional": "bad"}
    hasil_label = {"lulus": "Lulus", "belum_lengkap": "Belum lengkap",
                   "perlu_verifikasi": "Perlu verifikasi", "rujuk_profesional": "Rujuk"}
    for item in assessment["jejak"]:
        code = f'<span class="rule-code">{esc(item["aturan"])}</span>' if show_rules else ""
        title = item["nama"]
        rule_title = item.get("judul_aturan") or ""
        sumber = item.get("sumber") or ""
        status_aturan = item.get("status_aturan") or ""
        meta = " · ".join(x for x in [
            f"Aturan: {rule_title}" if rule_title else "",
            sumber,
            f"status {status_aturan}" if status_aturan else "",
        ] if x)
        detail_rule = ""
        if show_rules and item.get("anteseden"):
            detail_rule = (
                '<details style="margin-top:6px"><summary class="small">Lihat aturan SWRL</summary>'
                f'<div class="rule-atom"><b>Anteseden:</b> {esc(item["anteseden"])}</div>'
                f'<div class="rule-atom"><b>Konsekuen:</b> {esc(item["konsekuen"])}</div></details>'
            )
        st.markdown(
            f'<div class="rule-card">{code}'
            f'<span class="rule-title">{esc(title)}</span>'
            f'{chip(hasil_label.get(item["hasil"], item["hasil"]), hasil_kind.get(item["hasil"], "neutral"))}'
            f'<div class="rule-src">{esc(item["detail"])}</div>'
            f'<div class="tiny" style="margin-top:4px">'
            f'{" · " + esc(meta) if meta else ""}</div>{detail_rule}</div>',
            unsafe_allow_html=True)
    for note in assessment["catatan"]:
        st.markdown(f'<div class="note" style="margin-top:8px">{esc(note)}</div>',
                    unsafe_allow_html=True)
    st.markdown(
        f'<div class="card-soft" style="margin-top:8px">'
        f'<div class="kicker">LANGKAH BERIKUTNYA</div>'
        f'<div class="small" style="color:var(--ink)">{esc(assessment["langkah_berikutnya"])}</div></div>',
        unsafe_allow_html=True)

    if data is not None and task_id:
        with st.expander("Simulasi perbaikan"):
            if st.session_state.get(f"sim_data_{task_id}") != data:
                st.session_state.pop(f"sim_hasil_{task_id}", None)
                st.session_state[f"sim_data_{task_id}"] = data
            st.markdown(
                '<div class="small">Simulasi mengisi semua fakta yang menghambat dengan nilai yang '
                'diharapkan. Ini bukan hasil atas fakta saat ini.</div>',
                unsafe_allow_html=True)
            if st.button("Simulasikan semua fakta terpenuhi", key=f"sim_{task_id}"):
                st.session_state[f"sim_hasil_{task_id}"] = pellet_runtime.assess_task(
                    task_id, task_reasoning.clean_data(task_id, data), RULE_BY_CODE)
            sim = st.session_state.get(f"sim_hasil_{task_id}")
            if sim:
                render_sim_summary(enrich_assessment(sim))

    if task_id == "ajb":
        st.markdown('<div class="section-label" style="margin-top:16px">Laporan kesiapan AJB</div>',
                    unsafe_allow_html=True)
        if assessment["boleh_buat_draf"] and data:
            st.session_state["ajb_lolos"] = True
            st.session_state["ajb_data"] = data
            st.markdown(
                '<div class="ok">Semua gerbang terlewati. Draf AJB dibuka sebagai dokumen draf '
                'yang tetap harus diperiksa PPAT atau notaris.</div>', unsafe_allow_html=True)
            draft = surat.surat_ajb(data)
            with st.expander("Lihat draf AJB"):
                st.markdown(
                    f'<div class="papyrus-wrap"><div class="stamp">Draf</div>'
                    f'<div class="papyrus">{html.escape(draft)}</div></div>',
                    unsafe_allow_html=True)
            st.download_button(
                "Unduh draf AJB (.docx)", surat.docx_bytes(draft, "Draf Akta Jual Beli"),
                file_name="draf-ajb.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                key="unduh_ajb",
            )
        else:
            st.session_state["ajb_lolos"] = False
            st.markdown(
                '<div class="warn">Draf AJB belum dibuka. Selesaikan penghambat di atas dan '
                'jalankan ulang pemeriksaan.</div>', unsafe_allow_html=True)
        with st.expander("Bandingkan dengan snapshot Pellet 2.2.0"):
            render_pellet_compare()


def page_modul(tid: str):
    t = task_by_id(tid)
    n = task_count(t)
    mode = st.session_state.mode
    if tid == "lintas" and mode == "klien":
        st.markdown('<div class="note">Modul lintas layanan hanya tersedia di mode pakar.</div>',
                    unsafe_allow_html=True)
        return
    kicker = "Layanan · Klien" if mode == "klien" else f"Modul · {n} aturan"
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
        st.markdown('<div class="section-label">00 / Protokol task</div>', unsafe_allow_html=True)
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
        st.markdown('<div class="section-label">01 / Peta ketergantungan</div>', unsafe_allow_html=True)
        saved = st.session_state.get("hasil_lintas")
        baru = form_lintas()
        if baru is not None:
            st.session_state["hasil_lintas"] = baru
            saved = baru
        if saved is None:
            st.markdown('<div class="empty">Pilih layanan dan nyatakan hubungan faktualnya.</div>',
                        unsafe_allow_html=True)
        else:
            hasil_task_reasoning(pellet_runtime.assess_task("lintas", saved, RULE_BY_CODE), data=saved,
                                 task_id="lintas", show_rules=(mode == "pakar"))
        st.markdown('<h3 style="margin-top:18px">Aturan lintas layanan</h3>', unsafe_allow_html=True)
        for r in [x for x in Rules if x["domain"] == "Lintas layanan"]:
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

    st.markdown('<div class="section-label">01 / Data observasi</div>', unsafe_allow_html=True)
    left, right = st.columns([1.55, 1])
    state_key = f"hasil_{tid}_{case_id}"
    submitted = False
    hasil_h = None
    assessment = None
    data = None
    with left:
        if tid == "waris":
            baru = form_waris(case_id)
            if baru is not None:
                st.session_state[state_key] = baru
            data = st.session_state.get(state_key)
            submitted = data is not None
        elif tid == "balik_nama":
            baru = form_balik_nama(case_id)
            if baru is not None:
                st.session_state[state_key] = baru
            data = st.session_state.get(state_key)
            submitted = data is not None
        elif tid == "ajb":
            baru = form_ajb(case_id)
            if baru is not None:
                st.session_state[state_key] = baru
            data = st.session_state.get(state_key)
            submitted = data is not None
        elif tid == "kuasa":
            baru = form_kuasa(case_id)
            if baru is not None:
                st.session_state[state_key] = baru
            data = st.session_state.get(state_key)
            submitted = data is not None

    with right:
        st.markdown('<div class="section-label">02 / Hasil</div>', unsafe_allow_html=True)
        if not submitted:
            st.markdown('<div class="empty">Isi data di kiri, lalu jalankan pemeriksaan. '
                        'Hanya aturan yang syaratnya terpenuhi yang akan muncul.</div>',
                        unsafe_allow_html=True)
        elif tid == "waris":
            hasil_h = pembagi.hitung(data)
            hasil_waris(hasil_h, plain=(mode == "klien"))
        else:
            assessment = pellet_runtime.assess_task(tid, data, RULE_BY_CODE)
            hasil_task_reasoning(assessment, data=data, task_id=tid,
                                 show_rules=(mode == "pakar"))

        if tid == "waris":
            docs = KASUS[case_id]["dokumen"]
            siap = sum(1 for d in docs if d["status"] == "Ada")
            pct = int(round(100 * siap / len(docs))) if docs else 0
            st.markdown('<div class="small" style="margin-top:14px">Dokumen pada kasus contoh</div>',
                        unsafe_allow_html=True)
            st.markdown(f'<div class="bar"><i style="width:{pct}%"></i></div>', unsafe_allow_html=True)
            st.markdown(f'<div class="status-line">{siap}/{len(docs)} dokumen berstatus ada</div>',
                        unsafe_allow_html=True)
            for d in docs:
                if d["status"] != "Ada":
                    st.markdown(chip(d["dokumen"] + " / " + d["status"],
                                     "warn" if d["status"] == "Belum diketahui" else "bad"),
                                unsafe_allow_html=True)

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
            elif assessment:
                langkah = assessment["langkah_berikutnya"]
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
                        f'<div class="small" style="font-size:12px;color:var(--ink)">{esc(langkah)}</div></div>',
                        unsafe_allow_html=True)
            surat_map = {
                "waris": ("Surat Keterangan Waris", "Buat draf surat keterangan waris"),
                "kuasa": ("Surat Kuasa", "Buat draf surat kuasa"),
                "balik_nama": ("Surat Permohonan Balik Nama", "Buat draf permohonan balik nama"),
            }
            if tid in surat_map and (
                (tid == "waris" and hasil_h and hasil_h.get("status") in {"pas", "aul", "radd"})
                or (assessment and assessment.get("boleh_buat_draf"))
            ):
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
        rules = [r for r in Rules if r["domain"] == domain]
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
    page_header("Eksplorasi ontologi", "Knowledge base",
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
          <div class="kicker">{esc(e["jenis"])}</div>
          <div class="page-title" style="font-size:30px;margin-bottom:4px">{esc(e["nama"])}</div>
          <div class="small">{esc(e["id"])} · {esc(e["lokal"])}</div>
          <div class="hr"></div>
          <div class="tiny">Catatan</div>
          <p class="small" style="font-size:13px;color:var(--ink)">{esc(e["komentar"] or "Belum ada komentar.")}</p>
          {lkif}
          <div class="tiny" style="margin-top:12px">Dipakai oleh aturan</div>
          <div style="margin-top:5px">{used}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------- kb
def page_kb():
    page_header("Knowledge base & formalisme", "Lampiran teknis",
                f"Ontologi dibangun sebagai OWL 2 DL (SROIQ) + SWRL. T-Box memuat skema, R-Box memuat {len(Rules)} aturan, "
                "A-Box memuat 6 perkara demo, dan LKIF-Core dipakai sebagai jangkar makna.")
    metric_grid([
        (f'{METRIK["triples"]:,}'.replace(",", "."), "Triple RDF"),
        (METRIK["classes"], "Class"),
        (METRIK["individuals"], "Individu"),
        (METRIK["rules"], "Aturan SWRL"),
    ])
    st.markdown('<div class="hr"></div>', unsafe_allow_html=True)
    c1, c2 = st.columns(2)
    with c1:
        st.markdown('<h3>Status penalaran</h3>', unsafe_allow_html=True)
        st.markdown(
            f"""
            <div class="card"><table class="tbl">
            <tr><td class="tiny">Form task</td><td>Alur gerbang bertahap dalam Python</td></tr>
            <tr><td class="tiny">Hitung waris</td><td>Pecahan eksak dengan Fraction</td></tr>
            <tr><td class="tiny">Aturan</td><td>{len(Rules)} SWRL, semua berstatus draf</td></tr>
            <tr><td class="tiny">Eksekusi SWRL</td><td>Tidak dijalankan langsung pada setiap kiriman form</td></tr>
            <tr><td class="tiny">Validasi ahli hukum</td><td>0 aturan terverifikasi</td></tr>
            <tr><td class="tiny">Impor LKIF</td><td>10 modul</td></tr>
            <tr><td class="tiny">Uji otomatis</td><td>27 lulus, termasuk struktur aturan dan alur task</td></tr>
            </table></div>
            """,
            unsafe_allow_html=True)
        st.markdown('<div class="note" style="margin-top:10px">Penalaran interaktif memakai evaluator '
                    'bertahap dan kalkulator waris. Aturan SWRL menjadi model pengetahuan yang dapat '
                    'diaudit, tetapi belum menjadi mesin eksekusi langsung untuk form. Semua aturan perlu '
                    'ditinjau ahli hukum sebelum dipakai di perkara nyata.</div>', unsafe_allow_html=True)
    with c2:
        st.markdown('<h3>Ringkasan snapshot kasus</h3>', unsafe_allow_html=True)
        rows = "".join(
            f'<tr><td>{esc(KASUS[c]["judul"])}</td><td>{esc(", ".join(KASUS[c]["status"]))}</td>'
            f'<td>{esc(KASUS[c]["hitung"] or "-")}</td><td>{len(KASUS[c]["aturan"])}</td></tr>'
            for c in KASUS)
        st.markdown(f'<div class="card"><table class="tbl"><thead><tr><th>Kasus</th><th>Status</th>'
                    f'<th>Hitung</th><th>Aturan</th></tr></thead><tbody>{rows}</tbody></table></div>',
                    unsafe_allow_html=True)
        st.markdown('<div class="small" style="margin-top:8px">Ringkasan ini adalah snapshot ABox '
                    'tersimpan, bukan hasil evaluator interaktif terbaru.</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- aturan
def page_aturan():
    page_header("Aturan SWRL", "Audit",
                f"Seluruh {len(Rules)} aturan, lengkap dengan anteseden, konsekuen, sumber, dan status validasi. "
                "Semua aturan masih berstatus draf sampai divalidasi ahli hukum.")
    c1, c2, c3 = st.columns([2, 1, 1])
    with c1:
        q = st.text_input("Cari rule, gejala, atau output...", "")
    with c2:
        domain = st.selectbox("Domain", ["Semua domain"] + sorted({r["domain"] for r in Rules}))
    with c3:
        status = st.selectbox("Status", ["Semua status", "draf", "terverifikasi"])
    subset = [r for r in Rules
              if (domain == "Semua domain" or r["domain"] == domain)
              and (status == "Semua status" or r["status"] == status)
              and (not q or q.lower() in (r["kode"] + " " + r["judul"] + " " + r["anteseden"] + " " + r["konsekuen"]).lower())]
    st.markdown(f'<div class="small" style="text-align:right">{len(subset)} dari {len(Rules)}</div>',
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
            f'<div class="rule-src" style="margin-top:8px">Sumber: {esc(r["sumber"])} · Status: {esc(cap(r["status"]))}</div>'
            f'</div>', unsafe_allow_html=True)


# ---------------------------------------------------------------- rumus
def page_rumus():
    page_header("Rumus & ambang", "Referensi",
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
    page_header("Competency question", "Audit",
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
    page_header("Glosarium & referensi", "Referensi",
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
    page_header("Generator Surat", "Praxis · Grammata",
                "Hasilkan draf surat dari data kasus. Semua keluaran adalah draf untuk diperiksa "
                "notaris atau PPAT, bukan akta final.")
    opsi_jenis = ["Surat Kuasa", "Surat Keterangan Waris", "Surat Permohonan Balik Nama"]
    if st.session_state.get("ajb_lolos"):
        opsi_jenis.append("Akta Jual Beli")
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
        elif jenis == "Akta Jual Beli":
            case_ids = ["perkara_AJB_1"]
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
    elif jenis == "Akta Jual Beli":
        teks = surat.surat_ajb(st.session_state.get("ajb_data", DEFAULTS["perkara_AJB_1"]))
        judul = "Draf Akta Jual Beli"
    else:
        teks = surat.surat_balik_nama(kasus)
        judul = "Draf Surat Permohonan Balik Nama"

    st.markdown('<div class="ornament"><span></span><i></i><span></span></div>', unsafe_allow_html=True)
    st.markdown(f'<div class="tiny">Pratinjau · {esc(jenis)} · {esc(kasus["judul"])}</div>',
                unsafe_allow_html=True)
    st.markdown(
        f'<div class="papyrus-wrap"><div class="stamp">Draf</div>'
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


# ---------------------------------------------------------------- portal
def page_portal():
    page_header("Portal", "NotExpert / Portal",
                "Satu ontology untuk semua task. Pilih platform, audit aturan, atau masuk ke layanan.")
    with st.container(key="portal-panel"):
        c1, c2 = st.columns([1, 2.1])
        with c1:
            st.markdown('<div class="portal-section">Platform</div>'
                        '<div class="portal-heading">Portal</div>', unsafe_allow_html=True)
        with c2:
            st.markdown('<div class="portal-section">Platform</div>', unsafe_allow_html=True)
            if st.button("Overview   /   Power your legal work   ↗", key="portal_overview",
                         use_container_width=True):
                goto("beranda")
            if st.button("Modules   /   Pewarisan, balik nama, AJB, surat kuasa   ↗",
                         key="portal_modules", use_container_width=True):
                goto("beranda")
            if st.button("Ontology   /   Classes, properties, rules   ↗", key="portal_ontology",
                         use_container_width=True):
                goto("ontologi")
            if st.button(f"Rules   /   Audit {len(Rules)} SWRL rules   ↗", key="portal_rules",
                         use_container_width=True):
                goto("aturan")
            if st.button("CQ   /   Test the tasks   ↗", key="portal_cq", use_container_width=True):
                goto("cq")

        c3, c4 = st.columns([1, 2.1])
        with c3:
            st.markdown('<div class="portal-section">Account</div>'
                        '<div class="portal-heading">Access</div>', unsafe_allow_html=True)
        with c4:
            st.markdown('<div class="portal-section">Account</div>', unsafe_allow_html=True)
            if st.button("Mode pakar   /   Audit and trace   ↗", key="portal_pakar",
                         use_container_width=True):
                st.session_state.mode = "pakar"
                goto("beranda")
            if st.button("Mode klien   /   Guided service   ↗", key="portal_klien",
                         use_container_width=True):
                st.session_state.mode = "klien"
                goto("beranda")
            if st.button("Generator   /   Draft legal letters   ↗", key="portal_surat",
                         use_container_width=True):
                goto("surat")
            if st.button("Glossary   /   Terms and sources   ↗", key="portal_glossary",
                         use_container_width=True):
                goto("glosarium")

    st.markdown('<div class="footer"><span>NotExpert / Themis</span>'
                '<span>One ontology / every task</span><span>v0.1.0</span></div>',
                unsafe_allow_html=True)


# ---------------------------------------------------------------- route
page = st.session_state.page
if st.session_state.mode == "klien" and page == "beranda":
    page_header("Layanan", "Mode Klien",
                "Pilih layanan yang ingin diselesaikan. Mode klien menyembunyikan audit aturan; "
                "mode Pakar menampilkan seluruh penalaran.")
    cols = st.columns(2)
    for i, t in enumerate([x for x in TASKS if x["id"] != "lintas"]):
        with cols[i % 2]:
            st.markdown(f'<div class="card klien-card" style="margin-bottom:10px"><div class="kicker">{esc(t["kode"])}</div>'
                        f'<div class="module-title">{esc(t["nama"])}</div>'
                        f'<p class="module-desc">{esc(t["deskripsi"])}</p></div>', unsafe_allow_html=True)
            if st.button("Pilih layanan", key=f"klien_{t['id']}", type="primary"):
                goto(f"modul:{t['id']}")
elif page == "beranda":
    page_beranda()
elif page == "portal":
    page_portal()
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

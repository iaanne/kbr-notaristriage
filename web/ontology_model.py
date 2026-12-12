"""Pembaca ontology untuk halaman eksplorasi, aturan, dan metrik."""
from __future__ import annotations

from collections import defaultdict
from functools import lru_cache
from pathlib import Path

import rdflib
from rdflib import RDF, RDFS, OWL, XSD, URIRef
from rdflib.collection import Collection

ROOT = Path(__file__).resolve().parents[1]
TTL = ROOT / "ontology" / "legalisasi-dokumen.ttl"
BASE = "https://example.org/kbr/legalisasi-dokumen#"
NS = rdflib.Namespace(BASE)
SWRL = rdflib.Namespace("http://www.w3.org/2003/11/swrl#")

DOMAIN = {
    "RW": "Pewarisan", "RH": "Pewarisan", "RA": "Pewarisan",
    "RT": "Pewarisan", "RS": "Pewarisan",
    "RB": "Balik nama", "RJ": "AJB", "RK": "Surat kuasa", "RO": "Pemeriksaan umum",
}


def _lokal(node) -> str:
    if node is None:
        return ""
    return str(node).split("#")[-1]


def _label(g, node) -> str:
    if node is None:
        return ""
    lbl = g.value(node, RDFS.label)
    if lbl is not None:
        return str(lbl).split(" - ", 1)[-1]
    return _lokal(node).replace("_", " ")


def _komentar(g, node) -> str:
    c = g.value(node, RDFS.comment)
    return str(c) if c is not None else ""


def _literal(node) -> str:
    if isinstance(node, rdflib.Literal):
        try:
            return str(node.toPython())
        except Exception:
            return str(node)
    return _lokal(node)


def _term(node) -> str:
    s = _lokal(node)
    if s.startswith("var_"):
        return "?" + s[4:]
    if s in {"nilai_ya", "nilai_tidak", "nilai_belumDiketahui"}:
        return {"nilai_ya": "ya", "nilai_tidak": "tidak",
                "nilai_belumDiketahui": "belum diketahui"}[s]
    if s.startswith("dok_") or s.startswith("status_") or s.startswith("peran_"):
        return s
    return s


def _atom(g, atom) -> str:
    t = g.value(atom, RDF.type)
    if t == SWRL.ClassAtom:
        return f"{_lokal(g.value(atom, SWRL.classPredicate))}({_term(g.value(atom, SWRL.argument1))})"
    if t == SWRL.IndividualPropertyAtom:
        return (f"{_lokal(g.value(atom, SWRL.propertyPredicate))}"
                f"({_term(g.value(atom, SWRL.argument1))}, {_term(g.value(atom, SWRL.argument2))})")
    if t == SWRL.DatavaluedPropertyAtom:
        a2 = g.value(atom, SWRL.argument2)
        a2s = _term(a2) if isinstance(a2, URIRef) else _literal(a2)
        return (f"{_lokal(g.value(atom, SWRL.propertyPredicate))}"
                f"({_term(g.value(atom, SWRL.argument1))}, {a2s})")
    if t == SWRL.BuiltinAtom:
        args = [_term(x) for x in Collection(g, g.value(atom, SWRL.arguments))]
        return f"{_lokal(g.value(atom, SWRL.builtin))}({', '.join(args)})"
    if t == SWRL.DifferentIndividualsAtom:
        return (f"differentFrom({_term(g.value(atom, SWRL.argument1))}, "
                f"{_term(g.value(atom, SWRL.argument2))})")
    return "?"


def _list_atoms(g, node) -> list[str]:
    if node is None:
        return []
    return [_atom(g, a) for a in Collection(g, node)]


def _uris(g, node) -> set[URIRef]:
    out = set()
    for s, p, o in g.cbd(node):
        for term in (s, p, o):
            if isinstance(term, URIRef):
                out.add(term)
    return out


@lru_cache(maxsize=1)
def graph() -> rdflib.Graph:
    g = rdflib.Graph()
    g.parse(TTL, format="turtle")
    return g


@lru_cache(maxsize=1)
def rules() -> list[dict]:
    g = graph()
    out = []
    for rule in g.subjects(RDF.type, SWRL.Imp):
        labels = sorted({str(x) for x in g.objects(rule, RDFS.label)})
        labels = [x for x in labels if x.split(" - ", 1)[0][:2] in DOMAIN]
        if not labels:
            continue
        anteceden = " ∧ ".join(_list_atoms(g, g.value(rule, SWRL.body)))
        consequen = " ∧ ".join(_list_atoms(g, g.value(rule, SWRL.head)))
        uris = _uris(g, rule)
        for label in labels:
            kode = label.split(" - ", 1)[0]
            meta = NS[f"aturan_{kode}"]
            out.append({"kode": kode, "kode_tergabung": [x.split(" - ",1)[0] for x in labels],
                "domain": DOMAIN.get(kode[:2], "Lain"), "judul": label.split(" - ",1)[-1],
                "anteseden": anteceden, "konsekuen": consequen,
                "sumber": str(g.value(meta, NS.sumberPasal) or ""),
                "status": str(g.value(meta, NS.statusValidasi) or "draf"),
                "tindakan": str(g.value(meta, NS.tindakanKorektif) or ""),
                "tautan_sumber": str(g.value(meta, NS.tautanSumber) or ""),
                "iri": str(rule), "_uris": uris})
    return sorted(out, key=lambda x: x["kode"])


@lru_cache(maxsize=1)
def metrics() -> dict:
    g = graph()
    classes = [c for c in g.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)]
    obj = [p for p in g.subjects(RDF.type, OWL.ObjectProperty) if isinstance(p, URIRef)]
    data = [p for p in g.subjects(RDF.type, OWL.DatatypeProperty) if isinstance(p, URIRef)]
    inds = [i for i in g.subjects(RDF.type, OWL.NamedIndividual) if isinstance(i, URIRef)]
    domain_inds = [i for i in inds if not _lokal(i).startswith(("aturan_", "var_"))]
    return {
        "triples": len(g),
        "classes": len(classes),
        "object_props": len(obj),
        "data_props": len(data),
        "properties": len(obj) + len(data),
        "elements": len(classes) + len(obj) + len(data),
        "individuals": len(domain_inds),
        "rules": len(set(g.subjects(RDF.type, SWRL.Imp))),
        "audit_codes": len(rules()),
        "imports": len(list(g.objects(None, OWL.imports))),
    }


@lru_cache(maxsize=1)
def elements() -> list[dict]:
    g = graph()
    used = defaultdict(set)
    for r in rules():
        for uri in r["_uris"]:
            used[uri].add(r["kode"])

    def rows(kind: str, iris, prefix: str):
        rows_ = []
        for i, iri in enumerate(sorted(iris, key=lambda x: _label(g, x).lower()), 1):
            rows_.append({
                "id": f"ONT-{prefix}-{i:03d}",
                "iri": str(iri),
                "nama": _label(g, iri),
                "lokal": _lokal(iri),
                "jenis": kind,
                "komentar": _komentar(g, iri),
                "lkif": _lokal(g.value(iri, NS.konsepLKIF)),
                "dipakai": sorted(used.get(iri, [])),
            })
        return rows_

    classes = [c for c in g.subjects(RDF.type, OWL.Class)
               if isinstance(c, URIRef) and c != OWL.Thing and not _lokal(c).startswith("owl")]
    obj = [p for p in g.subjects(RDF.type, OWL.ObjectProperty) if isinstance(p, URIRef)]
    data = [p for p in g.subjects(RDF.type, OWL.DatatypeProperty) if isinstance(p, URIRef)]
    inds = [i for i in g.subjects(RDF.type, OWL.NamedIndividual)
            if isinstance(i, URIRef) and not _lokal(i).startswith(("aturan_", "var_"))]
    return (
        rows("Class", classes, "C")
        + rows("Object property", obj, "O")
        + rows("Data property", data, "D")
        + rows("Individual", inds, "I")
    )


def task_counts() -> dict[str, int]:
    out = defaultdict(int)
    for r in rules():
        out[r["domain"]] += 1
    return dict(out)

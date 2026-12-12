"""Read-only structural SWRL audit; never evaluates legal rules or SPARQL.

Run: python demo/audit_semantik.py > bukti-validasi/audit-swrl.md
Alpha-renaming covers built-ins, preserving literal datatypes. Subsumption is
syntactic, not a proof of logical equivalence or legal validity.
"""
from collections import defaultdict
from itertools import permutations
from pathlib import Path
import sys

from rdflib import RDF, RDFS, OWL, Literal, URIRef
from rdflib.collection import Collection

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'web'))
from ontology_model import graph, rules, metrics, NS, SWRL


def audit():
    g = graph()
    variables = set(g.subjects(RDF.type, SWRL.Variable))
    metadata = {r['kode']: r for r in rules()}
    def atoms(rule, side):
        result = []
        for atom in Collection(g, g.value(rule, side)):
            kind = g.value(atom, RDF.type)
            predicate = g.value(atom, SWRL.classPredicate) or g.value(atom, SWRL.propertyPredicate) or g.value(atom, SWRL.builtin)
            if side == SWRL.head and predicate == NS.terpicuAturan:
                continue
            arguments = list(Collection(g, g.value(atom, SWRL.arguments))) if kind == SWRL.BuiltinAtom else [
                g.value(atom, SWRL.argument1)] + ([] if kind == SWRL.ClassAtom else [g.value(atom, SWRL.argument2)])
            result.append((kind, predicate, *arguments))
        return result
    def term(x, mapping):
        if x in mapping: return ('var', mapping[x])
        if isinstance(x, Literal): return ('literal', str(x), str(x.datatype), x.language or '')
        return ('iri', str(x))
    def canonical(body, head):
        vs = sorted(set(x for a in body + head for x in a if x in variables), key=str)
        best = None
        for order in permutations(range(len(vs))):
            mapping = dict(zip(vs, order))
            key = (tuple(sorted(tuple(term(x, mapping) for x in a) for a in body)),
                   tuple(sorted(tuple(term(x, mapping) for x in a) for a in head)))
            if best is None or key < best: best = key
        return best
    groups = defaultdict(list)
    shape_groups = defaultdict(list)
    pending, hazards, duplicates = [], [], []
    prefixes = defaultdict(int)
    for rule in g.subjects(RDF.type, SWRL.Imp):
        codes = sorted(str(label).split(' - ', 1)[0] for label in g.objects(rule, RDFS.label))
        body, head = atoms(rule, SWRL.body), atoms(rule, SWRL.head)
        # Avoid factorial work for signatures with unique atom/variable counts.
        shape = (len(body), len(head), tuple(sorted(str(a[:2]) for a in body)), tuple(sorted(str(a[:2]) for a in head)))
        shape_groups[shape].append((codes, body, head))
        prefixes[codes[0][:2]] += 1
        bvars = {x for a in body for x in a if x in variables}
        hvars = {x for a in head for x in a if x in variables}
        if hvars - bvars: hazards.append((codes, 'Variabel head tidak terikat pada body'))
        if len(set(body)) != len(body): hazards.append((codes, 'Atom body berulang'))
        if len(set(head)) != len(head): hazards.append((codes, 'Atom head berulang'))
        conclusions = [a[-1] for a in head if len(a) == 4 and a[1] == NS.memilikiStatus]
        if NS.status_siapDiperiksaProfesional in conclusions and len(set(conclusions)) > 1:
            hazards.append((codes, 'Status siap dan penghambat dalam head yang sama'))
        for code in codes:
            r = metadata[code]
            if not r['sumber']: pending.append((code, 'Sumber kosong'))
            if not r['tindakan'] and any(x != NS.status_siapDiperiksaProfesional for x in conclusions):
                pending.append((code, 'Belum ada tindakan korektif khusus'))
    for entries in shape_groups.values():
        if len(entries) < 2: continue
        equivalent = defaultdict(list)
        for codes, body, head in entries: equivalent[canonical(body, head)].append(codes)
        duplicates.extend(v for v in equivalent.values() if len(v) > 1)
    # Conservative redundancy report for rules whose only variable is the case.
    # These are candidates to review, never automatically deleted.
    simple = []
    for rule in g.subjects(RDF.type, SWRL.Imp):
        body, head = atoms(rule, SWRL.body), atoms(rule, SWRL.head)
        vs = {x for a in body+head for x in a if x in variables}
        if vs <= {NS.var_p}:
            simple.append((sorted(str(x).split(' - ',1)[0] for x in g.objects(rule,RDFS.label)),set(body),set(head)))
    redundant = []
    for a,body,head in simple:
        for b,bbody,bhead in simple:
            if body > bbody and head <= bhead: redundant.append((a,b))
    print('# Audit SWRL struktural yang dapat direproduksi\n')
    print('Tidak menjalankan inferensi Python. Temuan kandidat memerlukan pemeriksaan Pellet dan hukum.\n')
    print('Metrik:', metrics(), '\n')
    print('Aturan per prefiks utama:',dict(sorted(prefixes.items())), '\n')
    print('## Hasil pemeriksaan\n')
    print('- Head terikat, atom berulang, dan head status bertentangan:', hazards or 'tidak ditemukan')
    print('- Duplikasi setelah alpha-renaming dan mengabaikan atom audit:', duplicates or 'tidak ditemukan')
    print('- Kandidat redundansi struktural (aturan lebih sempit, aturan lebih umum):', redundant or 'tidak ditemukan')
    print('- Metadata/tindakan yang masih kurang:',pending or 'tidak ditemukan')
    print('\nOpen-world: body yang meminta nilai ya dan tidak bukan otomatis tidak terjangkau; OWL tidak menganggap nama individu berbeda tanpa aksioma. Audit ini tidak membuktikan keterjangkauan seluruh aturan, ekuivalensi built-in aritmetika yang berbeda bentuk, atau tidak adanya interaksi lintas aturan.\n')
    print('## Inventaris seluruh kode, sumber, aturan dan tindakan\n')
    print('| Kode | Sumber | Tautan | Premis → kesimpulan | Tindakan |\n|---|---|---|---|---|')
    for code,r in sorted(metadata.items()):
        cells=[code,r['sumber'],r['tautan_sumber'] or 'Belum ada tautan',r['anteseden']+' → '+r['konsekuen'],r['tindakan'] or 'Belum spesifik']
        print('| '+' | '.join(str(x).replace('|',' / ').replace('\n',' ') for x in cells)+' |')


if __name__ == '__main__':
    audit()

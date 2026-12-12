from collections import Counter
from pathlib import Path

from rdflib import Graph, Namespace, RDF, RDFS, OWL, URIRef
from rdflib.collection import Collection


ROOT = Path(__file__).resolve().parents[1]
NS = Namespace("https://example.org/kbr/legalisasi-dokumen#")
SWRL = Namespace("http://www.w3.org/2003/11/swrl#")


def graph():
    g = Graph()
    g.parse(ROOT / "ontology" / "legalisasi-dokumen.ttl", format="turtle")
    return g


def variables(g, atoms):
    found = set()
    for atom in atoms:
        kind = g.value(atom, RDF.type)
        if kind in {SWRL.ClassAtom, SWRL.IndividualPropertyAtom, SWRL.DatavaluedPropertyAtom}:
            arity = 1 if kind == SWRL.ClassAtom else 2
            for index in range(1, arity + 1):
                arg = g.value(atom, SWRL[f"argument{index}"])
                if isinstance(arg, URIRef) and str(arg).split("#")[-1].startswith("var_"):
                    found.add(arg)
        elif kind == SWRL.BuiltinAtom:
            for arg in Collection(g, g.value(atom, SWRL.arguments)):
                if isinstance(arg, URIRef) and str(arg).split("#")[-1].startswith("var_"):
                    found.add(arg)
    return found


def test_ontology_has_213_unique_complete_swr_rules():
    g = graph()
    rules = list(g.subjects(RDF.type, SWRL.Imp))
    assert len(rules) == 213
    labels = [str(g.value(rule, RDFS.label)) for rule in rules]
    assert len(set(labels)) == 213

    metadata = {}
    for individual in g.subjects(NS.kodeAturan, None):
        code = str(g.value(individual, NS.kodeAturan))
        assert code not in metadata
        metadata[code] = individual
        assert str(g.value(individual, NS.statusValidasi)) == "draf"
    assert len(metadata) == 213

    object_properties = set(g.subjects(RDF.type, OWL.ObjectProperty))
    data_properties = set(g.subjects(RDF.type, OWL.DatatypeProperty))
    classes = set(g.subjects(RDF.type, OWL.Class))
    codes_seen = Counter()

    for rule in rules:
        label = str(g.value(rule, RDFS.label))
        code = label.split(" - ", 1)[0]
        codes_seen[code] += 1
        assert code in metadata
        assert g.value(rule, SWRL.body) is not None
        assert g.value(rule, SWRL.head) is not None
        body = list(Collection(g, g.value(rule, SWRL.body)))
        head = list(Collection(g, g.value(rule, SWRL.head)))
        assert body and head
        assert variables(g, head) <= variables(g, body)

        triggers = [
            g.value(atom, SWRL.argument2)
            for atom in head
            if g.value(atom, RDF.type) == SWRL.IndividualPropertyAtom
            and g.value(atom, SWRL.propertyPredicate) == NS.terpicuAturan
        ]
        assert triggers == [NS[f"aturan_{code}"]]

        for atom in body + head:
            kind = g.value(atom, RDF.type)
            if kind == SWRL.ClassAtom:
                assert g.value(atom, SWRL.classPredicate) in classes
            elif kind in {SWRL.IndividualPropertyAtom, SWRL.DatavaluedPropertyAtom}:
                prop = g.value(atom, SWRL.propertyPredicate)
                declared = object_properties if kind == SWRL.IndividualPropertyAtom else data_properties
                assert prop in declared, (label, prop)
    assert set(codes_seen) == set(metadata)
    assert all(value == 1 for value in codes_seen.values())


def test_ajb_swr_rules_cover_the_form_specific_checks():
    g = graph()
    rules = {str(g.value(rule, RDFS.label)).split(" - ", 1)[0]: rule
             for rule in g.subjects(RDF.type, SWRL.Imp)}
    added = {f"RJ{n:02d}" for n in range(31, 43)}
    assert added <= rules.keys()

    required_properties = {
        NS.nilaiBPHTBLengkap,
        NS.nilaiPPhLengkap,
        NS.nilaiHakTanggunganBebas,
        NS.nilaiPPATWilayah,
        NS.nilaiPPATBebasBenturan,
    }
    object_properties = set(g.subjects(RDF.type, OWL.ObjectProperty))
    assert required_properties <= object_properties

    for code in ("RJ09", "RJ30", "RJ41", "RJ42"):
        body = Collection(g, g.value(rules[code], SWRL.body))
        predicates = {g.value(atom, SWRL.propertyPredicate) for atom in body}
        assert required_properties <= predicates

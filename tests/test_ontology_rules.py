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


def test_ontology_rule_labels_metadata_and_triggers_match():
    g = graph()
    rules = list(g.subjects(RDF.type, SWRL.Imp))
    assert len(rules) == 237
    labels = [str(label) for rule in rules for label in g.objects(rule, RDFS.label)]
    assert len(set(labels)) == len(labels)

    metadata = {}
    for individual in g.subjects(NS.kodeAturan, None):
        code = str(g.value(individual, NS.kodeAturan))
        assert code not in metadata
        metadata[code] = individual
        assert str(g.value(individual, NS.statusValidasi)) == "draf"
    assert len(metadata) == len(labels) == 261
    assert not {f"RO{i:02}" for i in (14, 15, 16, 17, 18, 28)} & metadata.keys()
    assert not list(g.subjects(RDF.type, SWRL.AtomList))

    object_properties = set(g.subjects(RDF.type, OWL.ObjectProperty))
    data_properties = set(g.subjects(RDF.type, OWL.DatatypeProperty))
    classes = set(g.subjects(RDF.type, OWL.Class))
    codes_seen = Counter()

    for rule in rules:
        labels = [str(x) for x in g.objects(rule, RDFS.label)]
        assert labels
        codes = [label.split(" - ", 1)[0] for label in labels]
        assert all(code in metadata for code in codes)
        for code in codes:
            codes_seen[code] += 1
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
        assert set(triggers) == {NS[f"aturan_{code}"] for code in codes}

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


def test_obstacles_have_specific_corrective_guidance_in_ontology():
    g = graph()
    blockers = {NS.status_rujukProfesional, NS.status_dokumenBelumLengkap, NS.status_perluVerifikasi}
    for rule in g.subjects(RDF.type, SWRL.Imp):
        head = list(Collection(g, g.value(rule, SWRL.head)))
        if not any(g.value(atom, SWRL.propertyPredicate) == NS.memilikiStatus
                   and g.value(atom, SWRL.argument2) in blockers for atom in head):
            continue
        for label in g.objects(rule, RDFS.label):
            code = str(label).split(" - ", 1)[0]
            actions = list(g.objects(NS[f"aturan_{code}"], NS.tindakanKorektif))
            assert len(actions) == 1 and str(actions[0]).strip(), code

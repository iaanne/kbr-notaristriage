import java.io.*;
import java.util.*;
import java.util.stream.Collectors;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.model.parameters.Imports;
import org.semanticweb.owlapi.util.SimpleIRIMapper;
import org.semanticweb.owlapi.reasoner.*;
import com.clarkparsia.protege.plugin.pellet.PelletReasonerFactory;

/** Executes the ontology's SWRL rules on an isolated set of asserted case facts. */
public class PelletFormServer {
    private static final String NS = "https://example.org/kbr/legalisasi-dokumen#";

    public static void main(String[] args) throws Exception {
        OWLOntologyManager manager = OWLManager.createOWLOntologyManager();
        File root = new File(args[0]).getCanonicalFile();
        File modules = new File(root.getParentFile(), "external/lkif");
        String base = "http://www.estrellaproject.org/lkif-core/";
        for (File module : Objects.requireNonNull(modules.listFiles())) {
            String name = module.getName();
            if (name.endsWith(".ttl")) {
                manager.getIRIMappers().add(new SimpleIRIMapper(
                    IRI.create(base + name.replace(".ttl", ".owl")), IRI.create(module)));
            }
        }
        OWLOntology source = manager.loadOntologyFromOntologyDocument(root);
        OWLReasonerFactory factory = new PelletReasonerFactory().getReasonerFactory();
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in, "UTF-8"));
        PrintWriter out = new PrintWriter(new OutputStreamWriter(System.out, "UTF-8"), true);
        out.println("READY");
        String line;
        while ((line = in.readLine()) != null) {
            try {
                out.println(infer(manager, source, factory, line));
            } catch (Exception e) {
                out.println("ERROR|" + e.getClass().getSimpleName() + ": " +
                    String.valueOf(e.getMessage()).replaceAll("[\\r\\n|]", " "));
            }
        }
    }

    private static String infer(OWLOntologyManager manager, OWLOntology source,
                               OWLReasonerFactory factory, String request) throws Exception {
        String[] parts = request.split("\\t", 2);
        String[] spec = parts[0].split(",");
        String className = spec[0];
        // Reference mode is used only by differential regression tests. It adds
        // the demonstration ABox as well as the same schema and rules.
        boolean reference = Arrays.asList(spec).contains("REFERENCE");

        OWLDataFactory d = manager.getOWLDataFactory();
        Set<OWLAxiom> axioms = new HashSet<>(source.getTBoxAxioms(Imports.INCLUDED));
        axioms.addAll(source.getRBoxAxioms(Imports.INCLUDED));
        Set<OWLNamedIndividual> constants = new HashSet<>();
        for (OWLOntology module : source.getImportsClosure()) {
            axioms.addAll(module.getAxioms(AxiomType.DECLARATION));
            // A label prefix is audit metadata, not a semantic module boundary.
            for (SWRLRule rule : module.getAxioms(AxiomType.SWRL_RULE)) {
                axioms.add(rule);
                constants.addAll(rule.getIndividualsInSignature());
            }
            if (reference) axioms.addAll(module.getAxioms());
        }
        // Preserve the vocabulary individuals' types and identity constraints,
        // without leaking facts from example cases or their document instances.
        for (OWLOntology module : source.getImportsClosure()) {
            for (OWLClassAssertionAxiom ax : module.getAxioms(AxiomType.CLASS_ASSERTION)) {
                if (constants.contains(ax.getIndividual())) axioms.add(ax);
            }
            for (OWLSameIndividualAxiom ax : module.getAxioms(AxiomType.SAME_INDIVIDUAL)) {
                if (constants.containsAll(ax.getIndividuals())) axioms.add(ax);
            }
            for (OWLDifferentIndividualsAxiom ax : module.getAxioms(AxiomType.DIFFERENT_INDIVIDUALS)) {
                if (constants.containsAll(ax.getIndividuals())) axioms.add(ax);
            }
        }
        OWLNamedIndividual p = d.getOWLNamedIndividual(IRI.create(NS + "perkara_form"));
        axioms.add(d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create(NS + className)), p));
        axioms.add(d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create(NS + "Perkara")), p));
        if (parts.length > 1 && !parts[1].isEmpty()) {
            for (String pair : parts[1].split(";")) {
                String[] kv = pair.split("=", 2);
                if (kv[0].startsWith("int:")) {
                    axioms.add(d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(
                        IRI.create(NS + kv[0].substring(4))), p, Integer.parseInt(kv[1])));
                } else if (kv[0].startsWith("decimal:")) {
                    axioms.add(d.getOWLDataPropertyAssertionAxiom(d.getOWLDataProperty(
                        IRI.create(NS + kv[0].substring(8))), p,
                        d.getOWLLiteral(kv[1], d.getOWLDatatype(IRI.create("http://www.w3.org/2001/XMLSchema#decimal")))));
                } else if (kv[0].startsWith("heir:")) {
                    OWLNamedIndividual heir = d.getOWLNamedIndividual(IRI.create(NS + "form_heir_" + kv[1]));
                    OWLNamedIndividual share = d.getOWLNamedIndividual(IRI.create(NS + "form_share_" + kv[1]));
                    axioms.add(d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create(NS + kv[1])), heir));
                    axioms.add(d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create(NS + "BagianWaris")), share));
                    axioms.add(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(
                        IRI.create(NS + "memilikiAhliWaris")), p, heir));
                    axioms.add(d.getOWLObjectPropertyAssertionAxiom(d.getOWLObjectProperty(
                        IRI.create(NS + "menerimaBagian")), heir, share));
                } else {
                    axioms.add(d.getOWLObjectPropertyAssertionAxiom(
                        d.getOWLObjectProperty(IRI.create(NS + kv[0])), p,
                        d.getOWLNamedIndividual(IRI.create(NS + kv[1]))));
                }
            }
        }
        OWLOntology instance = manager.createOntology(axioms);
        OWLReasoner reasoner = null;
        try {
            reasoner = factory.createReasoner(instance);
            if (!reasoner.isConsistent()) {
                throw new IllegalStateException("Fakta perkara dan aksioma OWL tidak konsisten.");
            }
            OWLReasoner active = reasoner;
            String classes = Arrays.asList("PerkaraDenganFaktaBertentangan", "PerkaraDalamCakupanHitungKHI",
                "PerkaraMandatUmumPengalihan", "PerkaraAJBHartaBersama").stream()
                .map(name -> d.getOWLClass(IRI.create(NS + name)))
                .filter(c -> active.isEntailed(d.getOWLClassAssertionAxiom(c, p)))
                .map(c -> c.getIRI().getShortForm())
                .sorted().collect(Collectors.joining(","));
            return String.join("|", values(reasoner, d, p, "memilikiStatus", ""),
                values(reasoner, d, p, "terpicuAturan", "aturan_"),
                values(reasoner, d, p, "membutuhkanDokumen", ""), classes,
                dataValues(reasoner, d, p), values(reasoner, d, p, "menghasilkanKeluaran", ""),
                values(reasoner, d, p, "ditanganiOleh", ""),
                values(reasoner, d, p, "statusPerhitungan", ""));
        } finally {
            if (reasoner != null) reasoner.dispose();
            manager.removeOntology(instance);
        }
    }

    private static String dataValues(OWLReasoner reasoner, OWLDataFactory d, OWLNamedIndividual p) {
        List<String> values = new ArrayList<>();
        for (String name : Arrays.asList("tirkah", "batasWasiat", "nilaiWasiatBerlaku", "tirkahBersih")) {
            for (OWLLiteral value : reasoner.getDataPropertyValues(p, d.getOWLDataProperty(IRI.create(NS + name)))) {
                values.add(name + "=" + value.getLiteral());
            }
        }
        Collections.sort(values);
        return String.join(",", values);
    }

    private static String values(OWLReasoner reasoner, OWLDataFactory d, OWLNamedIndividual p,
                                 String prop, String prefix) {
        return reasoner.getObjectPropertyValues(p, d.getOWLObjectProperty(IRI.create(NS + prop)))
            .getFlattened().stream().map(i -> i.getIRI().getShortForm())
            .map(value -> value.startsWith(prefix) ? value.substring(prefix.length()) : value)
            .sorted().collect(Collectors.joining(","));
    }
}

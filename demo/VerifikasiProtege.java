import java.io.File;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.util.*;
import java.util.stream.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.profiles.OWL2DLProfile;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.owlapi.util.*;
import org.protege.editor.owl.rdf.SparqlResultSet;
import org.protege.editor.owl.rdf.repository.BasicSparqlReasoner;
import com.clarkparsia.protege.plugin.pellet.PelletReasonerFactory;

public class VerifikasiProtege {
    private static final String NS = "https://example.org/kbr/legalisasi-dokumen#";

    public static void main(String[] args) throws Exception {
        File file = new File(args[0]).getCanonicalFile();
        OWLOntologyManager m = OWLManager.createOWLOntologyManager();
        File modules = new File(file.getParentFile(), "external/lkif");
        String base = "http://www.estrellaproject.org/lkif-core/";
        for (File module : Objects.requireNonNull(modules.listFiles())) {
            String name = module.getName();
            if (name.endsWith(".ttl")) m.getIRIMappers().add(new SimpleIRIMapper(
                IRI.create(base + name.replace(".ttl", ".owl")), IRI.create(module)));
        }
        OWLOntology ont = m.loadOntologyFromOntologyDocument(file);
        Set<OWLOntology> closure = m.getImportsClosure(ont);
        boolean dl = new OWL2DLProfile().checkOntology(ont).isInProfile();
        System.out.printf("closure=%d rules=%d OWL2DL=%s DL=%s%n", closure.size(),
            ont.getAxiomCount(AxiomType.SWRL_RULE), dl, new DLExpressivityChecker(closure).getDescriptionLogicName());

        OWLDataFactory d = m.getOWLDataFactory();
        OWLReasoner r = new PelletReasonerFactory().getReasonerFactory().createReasoner(ont);
        Set<OWLAxiom> inferred = new HashSet<>();
        try {
            boolean consistent = r.isConsistent();
            System.out.println("consistent=" + consistent);
            if (!dl || !consistent || closure.size() != 11) throw new AssertionError("Profile, imports or consistency");
            for (OWLNamedIndividual i : ont.getIndividualsInSignature()) {
                String name = i.getIRI().getShortForm();
                if (!name.startsWith("uji_")) continue;
                for (String property : Arrays.asList("tirkah", "batasWasiat", "nilaiWasiatBerlaku", "tirkahBersih")) {
                    OWLDataProperty p = d.getOWLDataProperty(IRI.create(NS + property));
                    Set<OWLLiteral> values = r.getDataPropertyValues(i,p);
                    if (!values.isEmpty()) System.out.println(name + " " + property + " " + values);
                    for (OWLLiteral v : values) inferred.add(d.getOWLDataPropertyAssertionAxiom(p,i,v));
                }
                for (String property : Arrays.asList("memilikiStatus", "terpicuAturan", "membutuhkanDokumen",
                                                     "nilaiAdaAshabah", "statusPerhitungan")) {
                    OWLObjectProperty p = d.getOWLObjectProperty(IRI.create(NS + property));
                    Set<OWLNamedIndividual> values = r.getObjectPropertyValues(i,p).getFlattened();
                    if (!values.isEmpty()) System.out.println(name + " " + property + " " + values.stream()
                        .map(v -> v.getIRI().getShortForm()).sorted().collect(Collectors.joining(",")));
                    for (OWLNamedIndividual v : values) inferred.add(d.getOWLObjectPropertyAssertionAxiom(p,i,v));
                }
                if (name.endsWith("_bagian")) for (String property : Arrays.asList("pembilang","penyebut")) {
                    OWLDataProperty p = d.getOWLDataProperty(IRI.create(NS + property));
                    Set<OWLLiteral> values = r.getDataPropertyValues(i,p);
                    if (!values.isEmpty()) System.out.println(name + " " + property + " " + values);
                    for (OWLLiteral v : values) inferred.add(d.getOWLDataPropertyAssertionAxiom(p,i,v));
                }
            }
            for (String pair : Arrays.asList("uji_waris_siap:PerkaraDalamCakupanHitungKHI",
                                             "uji_ajb_harta_bertentangan:PerkaraDenganFaktaBertentangan")) {
                String[] split = pair.split(":");
                OWLAxiom ax = d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create(NS + split[1])),
                    d.getOWLNamedIndividual(IRI.create(NS + split[0])));
                if (!r.isEntailed(ax) || ont.containsAxiom(ax)) throw new AssertionError(pair);
                System.out.println("inferred class " + pair);
                inferred.add(ax);
            }
            for (String name : Arrays.asList("uji_waris_radd_duda", "uji_waris_radd_janda")) {
                OWLNamedIndividual i = d.getOWLNamedIndividual(IRI.create(NS + name));
                for (String[] pair : new String[][] {{"terpicuAturan", "aturan_RA05"},
                        {"statusPerhitungan", "status_radd"}, {"memilikiStatus", "status_perluVerifikasi"}}) {
                    OWLAxiom ax = d.getOWLObjectPropertyAssertionAxiom(
                        d.getOWLObjectProperty(IRI.create(NS + pair[0])), i,
                        d.getOWLNamedIndividual(IRI.create(NS + pair[1])));
                    if (!r.isEntailed(ax) || ont.containsAxiom(ax)) {
                        throw new AssertionError(name + " " + pair[0] + " " + pair[1]);
                    }
                }
            }
        } finally {
            r.dispose();
        }
        runQueries(m, Paths.get(args[1]), "asserted");
        m.addAxioms(ont, inferred);
        runQueries(m, Paths.get(args[1]), "materialized");
        if (args.length > 2) m.saveOntology(ont, new org.semanticweb.owlapi.formats.TurtleDocumentFormat(),
            IRI.create(new File(args[2])));
    }

    private static void runQueries(OWLOntologyManager m, Path folder, String graph) throws Exception {
        BasicSparqlReasoner sparql = new BasicSparqlReasoner(m);
        try (Stream<Path> paths = Files.list(folder)) {
            for (Path p : paths.filter(f -> f.toString().endsWith(".rq")).sorted().collect(Collectors.toList())) {
                String query = new String(Files.readAllBytes(p), StandardCharsets.UTF_8);
                SparqlResultSet result = sparql.executeQuery(query);
                System.out.printf("%s %s %d%n", graph, p.getFileName(), result.getRowCount());
                if (p.getFileName().toString().equals("16_waris_radd_pasangan.rq")
                        && result.getRowCount() != (graph.equals("materialized") ? 2 : 0)) {
                    throw new AssertionError("Unexpected radd query results on " + graph);
                }
            }
        } finally {
            sparql.dispose();
        }
    }
}

import java.io.*;
import java.nio.file.*;
import java.util.*;
import java.util.zip.*;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.model.*;
import org.semanticweb.owlapi.util.SimpleIRIMapper;
import org.semanticweb.owlapi.reasoner.*;
import com.clarkparsia.protege.plugin.pellet.PelletReasonerFactory;

/** Persistent Protégé-bundled Pellet server; stdin is one tab-separated request per line. */
public class PelletFormServer {
  static final String NS="https://example.org/kbr/legalisasi-dokumen#";
  public static void main(String[] args) throws Exception {
    OWLOntologyManager m=OWLManager.createOWLOntologyManager();
    File root=new File(args[0]).getCanonicalFile();
    File lk=new File(root.getParentFile(),"external/lkif");
    String base="http://www.estrellaproject.org/lkif-core/";
    String[] names={"lkif-top","mereology","relative-places","process","time","action","role","expression","legal-action","legal-role"};
    for(String n:names) m.getIRIMappers().add(new SimpleIRIMapper(IRI.create(base+n+".owl"),IRI.create(new File(lk,n+".ttl"))));
    OWLOntology source=m.loadOntologyFromOntologyDocument(root);
    OWLDataFactory d=m.getOWLDataFactory();
    OWLReasonerFactory factory=new PelletReasonerFactory().getReasonerFactory();
    BufferedReader in=new BufferedReader(new InputStreamReader(System.in,"UTF-8"));
    PrintWriter out=new PrintWriter(new OutputStreamWriter(System.out,"UTF-8"),true);
    out.println("READY");
    String line;
    while((line=in.readLine())!=null) try {
      Set<OWLAxiom> added=new HashSet<OWLAxiom>();
      String[] parts=line.split("\\t",2);
      String[] spec=parts[0].split(",",3);
      String prefix=spec[0], className=spec.length>1?spec[1]:"PerkaraAJB";
      OWLOntology o=m.createOntology(IRI.create(NS+"runtime-"+prefix+"-"+System.nanoTime()));
      Set<OWLAxiom> runtimeAxioms=new HashSet<OWLAxiom>(); Set<OWLEntity> signature=new HashSet<OWLEntity>();
      for(SWRLRule rule:source.getAxioms(AxiomType.SWRL_RULE)) for(OWLAnnotation an:rule.getAnnotations())
        if(an.getProperty().getIRI().toString().equals("http://www.w3.org/2000/01/rdf-schema#label") && an.getValue().toString().startsWith("\""+prefix)) {
          runtimeAxioms.add(rule); signature.addAll(rule.getSignature()); break;
        }
      for(OWLEntity entity:signature) runtimeAxioms.add(d.getOWLDeclarationAxiom(entity));
      m.addAxioms(o,runtimeAxioms);
      OWLNamedIndividual p=d.getOWLNamedIndividual(IRI.create(NS+"form_"+prefix));
      added.add(d.getOWLClassAssertionAxiom(d.getOWLClass(IRI.create(NS+className)),p));
      if(parts.length>1) for(String pair:parts[1].split(";")) {
        String[] kv=pair.split("=",2); if(kv.length!=2) continue;
        OWLObjectProperty prop=d.getOWLObjectProperty(IRI.create(NS+kv[0]));
        for(String v:kv[1].split(",")) { OWLNamedIndividual val=d.getOWLNamedIndividual(IRI.create(NS+v)); added.add(d.getOWLObjectPropertyAssertionAxiom(prop,p,val)); }
      }
      m.addAxioms(o,added);
      OWLReasoner reasoner=factory.createReasoner(o);
      reasoner.precomputeInferences(InferenceType.CLASS_ASSERTIONS,InferenceType.OBJECT_PROPERTY_ASSERTIONS);
      Set<OWLNamedIndividual> statuses=reasoner.getObjectPropertyValues(p,d.getOWLObjectProperty(IRI.create(NS+"memilikiStatus"))).getFlattened();
      Set<OWLNamedIndividual> rules=reasoner.getObjectPropertyValues(p,d.getOWLObjectProperty(IRI.create(NS+"terpicuAturan"))).getFlattened();
      List<String> statusNames=new ArrayList<String>(); for(OWLNamedIndividual x:statuses) statusNames.add(x.getIRI().getShortForm());
      Collections.sort(statusNames); List<String> ruleNames=new ArrayList<String>(); for(OWLNamedIndividual x:rules) ruleNames.add(x.getIRI().getShortForm().replace("aturan_",""));
      Collections.sort(ruleNames);
      String status=statusNames.contains("status_rujukProfesional")?"status_rujukProfesional":statusNames.contains("status_dokumenBelumLengkap")?"status_dokumenBelumLengkap":statusNames.contains("status_perluVerifikasi")?"status_perluVerifikasi":statusNames.contains("status_siapDiperiksaProfesional")?"status_siapDiperiksaProfesional":"status_perluVerifikasi";
      out.println(status+"|"+String.join(",",ruleNames));
      reasoner.dispose(); m.removeAxioms(o,added); m.removeOntology(o);
    } catch(Throwable e) { out.println("ERROR|"+e.getClass().getSimpleName()+":"+String.valueOf(e.getMessage()).replace('|','/')); }
  }
}

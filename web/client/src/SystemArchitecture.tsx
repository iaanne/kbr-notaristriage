import { ArrowDown, ArrowLeft, ClipboardList, Database, FileText, Network, Server, ShieldCheck } from 'lucide-react';
import type { LucideIcon } from 'lucide-react';

function ArchitectureNode({ Icon, title, detail }: { Icon: LucideIcon; title: string; detail: string }) {
  return <div className="architecture-node">
    <Icon size={19} aria-hidden="true" />
    <div><strong>{title}</strong><span>{detail}</span></div>
  </div>;
}

export function SystemArchitecture() {
  return <figure className="architecture-diagram glass-surface" aria-labelledby="architecture-caption">
    <figcaption id="architecture-caption">Alur analisis dan pembuatan draf</figcaption>
    <ol className="architecture-flow" role="list">
      <li>
        <ArchitectureNode Icon={ClipboardList} title="Formulir React" detail="Pengguna memilih layanan dan mengisi fakta perkara." />
        <ArrowDown className="architecture-arrow" size={18} aria-hidden="true" />
      </li>
      <li>
        <ArchitectureNode Icon={Server} title="FastAPI" detail="Memvalidasi isian sebelum mengirim fakta kasus ke adaptor Pellet." />
        <ArrowDown className="architecture-arrow" size={18} aria-hidden="true" />
      </li>
      <li>
        <div className="architecture-reasoning">
          <ArchitectureNode Icon={Network} title="Pellet" detail="Menalar fakta kasus yang dibentuk sebagai A-Box sementara." />
          <div className="architecture-ontology">
            <ArrowLeft className="architecture-model-arrow" size={18} aria-hidden="true" />
            <ArchitectureNode Icon={Database} title="Basis pengetahuan" detail="Ontologi OWL 2 DL dan aturan SWRL yang dimuat Pellet." />
          </div>
        </div>
        <ArrowDown className="architecture-arrow" size={18} aria-hidden="true" />
      </li>
      <li>
        <ArchitectureNode Icon={ShieldCheck} title="Hasil triase" detail="FastAPI mengirim status, dokumen, dan jejak aturan untuk ditampilkan di web." />
        <ArrowDown className="architecture-arrow" size={18} aria-hidden="true" />
      </li>
      <li className="architecture-draft">
        <ArchitectureNode Icon={FileText} title="Generator Surat" detail="Membuat draf akademik jika fakta terbaru lolos pemeriksaan ulang Pellet." />
      </li>
    </ol>
    <p className="architecture-note"><strong>SPARQL</strong> digunakan secara terpisah untuk memeriksa isi ontologi dan menjawab pertanyaan kompetensi.</p>
  </figure>;
}

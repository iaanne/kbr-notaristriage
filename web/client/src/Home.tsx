import { useEffect, useRef, useState } from 'react';
import type { PointerEvent } from 'react';
import {
  ArrowDown, ArrowRight, ArrowRightLeft, ClipboardList, FileCheck2, FileText,
  Network, PenLine, Scale, ShieldCheck,
} from 'lucide-react';
import type { Service, TaskId } from './models';
import themis from './assets/themis-studio.webp';
import colonnade from './assets/legal-colonnade.webp';
import warisPhoto from './assets/archive-waris.webp';
import balikNamaPhoto from './assets/estate-balik-nama.webp';
import ajbPhoto from './assets/plans-ajb.webp';
import kuasaPhoto from './assets/letter-kuasa.webp';
import './landing.css';

export const serviceIcons = { waris: Scale, balik_nama: ArrowRightLeft, ajb: FileCheck2, kuasa: PenLine };

const gallery: Record<TaskId, { image: string; topic: string }> = {
  waris: { image: warisPhoto, topic: 'Waris keluarga · KHI' },
  balik_nama: { image: balikNamaPhoto, topic: 'Peralihan hak atas tanah' },
  ajb: { image: ajbPhoto, topic: 'Pemeriksaan awal sebelum AJB' },
  kuasa: { image: kuasaPhoto, topic: 'Mandat dan kewenangan' },
};

const steps = [
  { Icon: ClipboardList, title: 'Input fakta', description: 'Pilih layanan dan isi informasi perkara. Tandai hal yang belum bisa kamu pastikan.' },
  { Icon: Network, title: 'Penalaran semantik', description: 'Pellet memeriksa fakta terhadap model OWL dan aturan SWRL.' },
  { Icon: FileCheck2, title: 'Hasil analisis', description: 'Baca status, penghambat, dokumen yang diperlukan, dan jejak aturan yang tersedia.' },
  { Icon: FileText, title: 'Generator Surat', description: 'Siapkan draf akademik jika status perkara mengizinkan dan pemeriksaan ulang lolos.' },
];

function moveHero(event: PointerEvent<HTMLElement>) {
  if (event.pointerType !== 'mouse' ||
      !matchMedia('(hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)').matches) return;
  const bounds = event.currentTarget.getBoundingClientRect();
  event.currentTarget.style.setProperty('--pointer-x', ((event.clientX - bounds.left) / bounds.width - .5).toFixed(3));
  event.currentTarget.style.setProperty('--pointer-y', ((event.clientY - bounds.top) / bounds.height - .5).toFixed(3));
}

function resetHero(event: PointerEvent<HTMLElement>) {
  event.currentTarget.style.removeProperty('--pointer-x');
  event.currentTarget.style.removeProperty('--pointer-y');
}

function Hero() {
  return <section className="cinema-hero" aria-labelledby="landing-heading" onPointerMove={moveHero} onPointerLeave={resetHero}>
    <div className="hero-scenery" aria-hidden="true">
      <img className="hero-architecture" src={colonnade} alt="" width={1536} height={1024} fetchPriority="high" />
      <div className="hero-halo" />
      <div className="hero-statue">
        <img src={themis} alt="" width={880} height={1173} fetchPriority="high" />
      </div>
    </div>
    <div className="shell hero-layout">
      <div className="hero-copy">
        <p className="eyeline hero-kicker">Sistem pakar kenotariatan</p>
        <h1 id="landing-heading"><span>Hukum dan </span><span>pengetahuan. </span><em>Dalam satu sistem.</em></h1>
        <p className="hero-description">Eksplorasi perkara notaris dan PPAT melalui basis pengetahuan yang dapat ditelusuri, dari fakta hingga alasan di balik hasil analisis.</p>
        <div className="cinema-actions">
          <a className="cinema-button gold-button magnetic-button" href="#layanan">Mulai Analisis <ArrowRight size={19} aria-hidden="true" /></a>
          <a className="cinema-button quiet-button" href="#sistem">Jelajahi Sistem <ArrowDown size={17} aria-hidden="true" /></a>
        </div>
      </div>
      <div className="hero-foot">
        <a href="#cakupan">Prototipe akademik <span aria-hidden="true">↗</span></a>
        <a className="scroll-cue" href="#sistem"><span aria-hidden="true" /> Gulir untuk menjelajahi</a>
      </div>
    </div>
  </section>;
}

function ServiceGallery({ services }: { services: Service[] }) {
  const list = useRef<HTMLOListElement>(null);
  const [activeId, setActiveId] = useState<TaskId>('waris');
  useEffect(() => {
    if (!list.current || !('IntersectionObserver' in window)) return;
    const observer = new IntersectionObserver(entries => {
      const current = entries.find(entry => entry.isIntersecting);
      if (current) setActiveId((current.target as HTMLElement).dataset.service as TaskId);
    }, { rootMargin: '-44% 0px -44% 0px' });
    list.current.querySelectorAll('[data-service]').forEach(row => observer.observe(row));
    return () => observer.disconnect();
  }, [services]);

  const activeIndex = services.findIndex(service => service.id === activeId);
  const active = services[activeIndex] ?? services[0];
  return <section className="cinema-services" id="layanan" tabIndex={-1} aria-labelledby="services-heading">
    <div className="shell scene">
      <div className="scene-heading scroll-reveal">
        <p className="eyeline">Layanan triase</p>
        <h2 id="services-heading">Empat layanan.<br /><em>Satu basis pengetahuan.</em></h2>
        <p>Pilih layanan yang sesuai dengan perkara yang ingin kamu periksa.</p>
      </div>
      <div className="gallery-layout">
        {active && <div className="gallery-pin" aria-hidden="true">
          <div className="gallery-frame">
            {services.map(service => <img key={service.id} src={gallery[service.id].image} alt="" width={960} height={720}
              loading="lazy" decoding="async" data-active={service.id === active.id} />)}
          </div>
          <div className="gallery-caption"><span>{'0' + (Math.max(0, activeIndex) + 1)} / 0{services.length}</span><span>{gallery[active.id].topic}</span></div>
        </div>}
        <ol className="gallery-list" ref={list}>{services.map((service, index) => <li key={service.id} data-service={service.id}>
          <div className="gallery-entry scroll-reveal">
            <div className="gallery-mobile-image">
              <img src={gallery[service.id].image} alt="" width={960} height={720} loading="lazy" decoding="async" />
            </div>
            <span className="gallery-number" aria-hidden="true">0{index + 1}</span>
            <div>
              <p className="eyeline">{gallery[service.id].topic}</p>
              <h3>{service.nama}{service.id === 'ajb' ? ' (AJB)' : ''}</h3>
              <p>{service.deskripsi}</p>
              <a className="text-cta" href={'#/' + service.id} aria-label={'Buka layanan ' + service.nama}>
                Buka layanan <ArrowRight size={20} aria-hidden="true" />
              </a>
            </div>
          </div>
        </li>)}</ol>
      </div>
    </div>
  </section>;
}

function Architecture() {
  return <section className="cinema-architecture" id="arsitektur" tabIndex={-1} aria-labelledby="architecture-heading">
    <div className="shell scene architecture-layout">
      <div className="scene-heading scroll-reveal">
        <p className="eyeline">Arsitektur sistem</p>
        <h2 id="architecture-heading">Di balik <em>hasil analisis.</em></h2>
        <p>Ontologi OWL menata konsep, relasi, dan fakta. Aturan SWRL menyatakan kondisi yang dipakai Pellet untuk menarik kesimpulan dari fakta perkara.</p>
        <a className="text-cta" href="#/pengetahuan">Buka Basis Pengetahuan <ArrowRight size={19} aria-hidden="true" /></a>
      </div>
      <div className="reasoning-graph scroll-reveal" role="group" aria-label="Alur penalaran berbasis ontologi">
        <div className="graph-inputs">
          <div className="graph-node"><span className="node-dot" /><strong>OWL 2 DL</strong><span>Konsep, relasi &amp; fakta</span></div>
          <div className="graph-node"><span className="node-dot" /><strong>SWRL</strong><span>Aturan penalaran</span></div>
        </div>
        <div className="graph-connector graph-join" aria-hidden="true"><span /></div>
        <div className="graph-node graph-core"><span className="node-dot" /><strong>Pellet Reasoner</strong><span>Penalaran semantik</span></div>
        <div className="graph-connector graph-output-line" aria-hidden="true"><span /></div>
        <div className="graph-node"><span className="node-dot" /><strong>Hasil analisis</strong><span>Status, dokumen &amp; jejak aturan</span></div>
      </div>
    </div>
  </section>;
}

export function Home({ services }: { services: Service[] }) {
  return <>
    <Hero />
    <section className="cinema-intro" id="sistem" tabIndex={-1} aria-labelledby="intro-heading">
      <div className="shell scene intro-layout">
        <div className="scene-heading scroll-reveal">
          <p className="eyeline">Tentang NOTEXPERT</p>
          <h2 id="intro-heading">Dari fakta perkara,<br /><em>ke alasan yang jelas.</em></h2>
          <p>Satu perkara membawa banyak pertanyaan. Apa yang perlu dibuktikan? Dokumen mana yang relevan? Apa yang masih menghambat?</p>
          <p>NOTEXPERT menghubungkan fakta yang kamu isi dengan aturan dalam ontologi. Hasilnya dapat ditelusuri melalui status perkara, dokumen yang disyaratkan, dan dasar aturan yang tersedia.</p>
          <a className="text-cta" href="#arsitektur">Lihat cara sistem menalar <ArrowDown size={18} aria-hidden="true" /></a>
        </div>
        <figure className="intro-frame scroll-reveal">
          <img src={colonnade} alt="" width={1536} height={1024} loading="lazy" decoding="async" />
          <figcaption><span>Fakta</span><span>Aturan</span><span>Hasil</span></figcaption>
        </figure>
      </div>
    </section>
    <ServiceGallery services={services} />
    <Architecture />
    <section className="cinema-process" id="cara-kerja" tabIndex={-1} aria-labelledby="process-heading">
      <div className="shell scene">
        <div className="scene-heading scroll-reveal">
          <p className="eyeline">Cara kerja</p>
          <h2 id="process-heading">Dari perkara <em>ke pratinjau.</em></h2>
        </div>
        <ol className="cinema-steps">{steps.map(({ Icon, title, description }) => <li className="scroll-reveal" key={title}>
          <span className="workflow-icon"><Icon size={24} aria-hidden="true" /></span>
          <h3>{title}</h3><p>{description}</p>
        </li>)}</ol>
      </div>
    </section>
    <section className="cinema-scope" id="cakupan" tabIndex={-1} aria-labelledby="scope-heading">
      <div className="shell scope-layout">
        <div className="scope-heading scroll-reveal"><ShieldCheck size={29} aria-hidden="true" /><div>
          <p className="eyeline">Cakupan akademik</p>
          <h2 id="scope-heading">Untuk pembelajaran dan pemeriksaan awal.</h2>
        </div></div>
        <div className="scope-copy scroll-reveal">
          <p>NOTEXPERT adalah prototipe untuk mata kuliah Basis Pengetahuan dan Penalaran. Cakupannya mengikuti fakta, skenario, dan aturan yang dimodelkan dalam proyek.</p>
          <p>Hasil analisis dan draf akademik perlu diperiksa oleh notaris, PPAT, atau ahli hukum sesuai bidang perkaranya sebelum digunakan dalam perkara nyata.</p>
        </div>
      </div>
    </section>
    <section className="cinema-finale" aria-labelledby="finale-heading">
      <img src={colonnade} alt="" width={1536} height={1024} loading="lazy" decoding="async" />
      <div className="shell finale-copy scroll-reveal">
        <h2 id="finale-heading">Memahami hukum.<br /><em>Melalui pengetahuan.</em></h2>
        <a className="cinema-button gold-button magnetic-button" href="#layanan">Mulai Analisis <ArrowRight size={19} aria-hidden="true" /></a>
      </div>
    </section>
  </>;
}

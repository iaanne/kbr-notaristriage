import { useEffect, useRef, useState } from 'react';
import {
  ArrowDown, ArrowRight, ArrowRightLeft, ClipboardList, FileCheck2, FileText,
  Network, Pause, PenLine, Play, Scale, ShieldCheck,
} from 'lucide-react';
import type { Service } from './models';
import { CinematicPreloader, CustomCursor, MagneticLink, moveDepth, resetDepth, SplitWords } from './MotionElements';
import { useCinematicTimeline } from './cinemaMotion';
import { ServiceGallery } from './ServiceGallery';
import { KnowledgeNetwork } from './KnowledgeNetwork';
import { AuroraScene } from './AuroraScene';
import scales from './assets/glass-scales.webp';
import './landing.css';

export const serviceIcons = { waris: Scale, balik_nama: ArrowRightLeft, ajb: FileCheck2, kuasa: PenLine };

const steps = [
  { Icon: ClipboardList, title: 'Input fakta', description: 'Pilih layanan dan isi informasi perkara. Tandai hal yang belum bisa kamu pastikan.' },
  { Icon: Network, title: 'Penalaran semantik', description: 'Pellet memeriksa fakta terhadap model OWL dan aturan SWRL.' },
  { Icon: FileCheck2, title: 'Hasil analisis', description: 'Baca status, penghambat, dokumen yang diperlukan, dan jejak aturan yang tersedia.' },
  { Icon: FileText, title: 'Generator Surat', description: 'Siapkan draf akademik jika status perkara mengizinkan dan pemeriksaan ulang lolos.' },
];

function Hero({ paused, onPause }: { paused: boolean; onPause: () => void }) {
  return <section className="cinema-hero" aria-labelledby="landing-heading" onPointerMove={moveDepth} onPointerLeave={resetDepth}>
    <div className="hero-scenery" aria-hidden="true">
      <div className="hero-type-back">NOTEXPERT</div>
      <div className="hero-orbit-depth"><div className="hero-orbit" /><div className="hero-orbit hero-orbit-inner" /></div>
      <div className="hero-emission" />
      <div className="hero-figure-depth">
        <div className="hero-figure-tilt">
          <img className="hero-sculpture" src={scales} alt="" width={1254} height={1254} fetchPriority="high" />
        </div>
      </div>
      <div className="hero-foreground"><span /><span /></div>
    </div>
    <div className="shell hero-layout">
      <div className="hero-copy">
        <p className="eyeline hero-kicker">Sistem pakar kenotariatan</p>
        <h1 id="landing-heading" aria-label="Hukum bertemu kecerdasan.">
          <SplitWords>Hukum bertemu</SplitWords>
          <span className="hero-gradient"><SplitWords>kecerdasan.</SplitWords></span>
        </h1>
        <p className="hero-description">Sistem pakar kenotariatan berbasis ontologi untuk menelusuri fakta, aturan, dan alasan di balik hasil analisis perkara notaris dan PPAT.</p>
        <div className="cinema-actions">
          <MagneticLink className="cinema-button glass-surface primary-glass" href="#layanan">Mulai Analisis</MagneticLink>
          <a className="cinema-button glass-surface quiet-glass" href="#sistem">Jelajahi Sistem <ArrowDown size={17} aria-hidden="true" /></a>
        </div>
        <a className="hero-scope" href="#cakupan">Prototipe akademik <ArrowRight size={15} aria-hidden="true" /></a>
      </div>
      <div className="hero-foot">
        <a className="scroll-cue" href="#sistem"><span aria-hidden="true" /> Gulir untuk menjelajahi</a>
        <button type="button" className="motion-toggle" aria-controls="notexpert-aurora" onClick={onPause}>
          {paused ? <Play size={14} aria-hidden="true" /> : <Pause size={14} aria-hidden="true" />}
          {paused ? 'Lanjutkan gerak latar' : 'Jeda gerak latar'}
        </button>
      </div>
    </div>
  </section>;
}

function Architecture() {
  return <section className="cinema-architecture" id="arsitektur" tabIndex={-1} aria-labelledby="architecture-heading">
    <div className="shell scene architecture-layout">
      <div className="scene-heading">
        <p className="eyeline">Arsitektur sistem</p>
        <h2 id="architecture-heading">Dari aturan <em>ke kesimpulan.</em></h2>
        <p>Ontologi OWL menata konsep, relasi, dan fakta. Aturan SWRL menyatakan kondisi yang diperiksa Pellet untuk menarik kesimpulan dari fakta perkara.</p>
        <a className="text-cta" href="#/pengetahuan">Buka Basis Pengetahuan <ArrowRight size={19} aria-hidden="true" /></a>
      </div>
      <KnowledgeNetwork />
    </div>
  </section>;
}

export function Home({ services }: { services: Service[] }) {
  const root = useRef<HTMLDivElement>(null);
  const [paused, setPaused] = useState(false);
  useCinematicTimeline(root);

  useEffect(() => {
    const element = root.current;
    if (!element) return;
    const update = () => element.toggleAttribute('data-tab-hidden', document.hidden);
    update();
    document.addEventListener('visibilitychange', update);
    return () => document.removeEventListener('visibilitychange', update);
  }, []);

  return <div ref={root} className="cinema-home" data-motion-paused={paused || undefined}>
    <AuroraScene />
    <CinematicPreloader />
    <CustomCursor />
    <div className="landing-progress" aria-hidden="true"><i /></div>
    <Hero paused={paused} onPause={() => setPaused(value => !value)} />
    <section className="cinema-intro" id="sistem" tabIndex={-1} aria-labelledby="intro-heading">
      <div className="shell scene intro-layout">
        <div className="scene-heading">
          <p className="eyeline">Tentang NOTEXPERT</p>
          <h2 className="intro-title" id="intro-heading" aria-label="Hukum. Pengetahuan. Teknologi.">
            <SplitWords>Hukum.</SplitWords><SplitWords>Pengetahuan.</SplitWords><em><SplitWords>Teknologi.</SplitWords></em>
          </h2>
        </div>
        <div className="intro-copy">
          <p>NOTEXPERT menghubungkan fakta yang kamu isi dengan aturan dalam ontologi. Kamu dapat menelusuri status perkara, dokumen yang disyaratkan, dan dasar aturan yang tersedia.</p>
          <a className="text-cta" href="#arsitektur">Lihat cara sistem menalar <ArrowDown size={18} aria-hidden="true" /></a>
        </div>
      </div>
    </section>
    <ServiceGallery services={services} />
    <Architecture />
    <section className="cinema-process" id="cara-kerja" tabIndex={-1} aria-labelledby="process-heading">
      <div className="shell scene">
        <div className="scene-heading">
          <p className="eyeline">Cara kerja</p>
          <h2 id="process-heading">Dari perkara <em>ke pratinjau.</em></h2>
        </div>
        <div className="process-timeline">
          <span className="process-line" aria-hidden="true" />
          <ol className="cinema-steps">{steps.map(({ Icon, title, description }) => <li key={title}>
            <span className="workflow-icon glass-surface"><Icon size={23} aria-hidden="true" /></span>
            <h3>{title}</h3><p>{description}</p>
          </li>)}</ol>
        </div>
      </div>
    </section>
    <section className="cinema-scope" id="cakupan" tabIndex={-1} aria-labelledby="scope-heading">
      <div className="shell scene">
        <div className="scope-layout glass-surface">
          <div className="scope-heading"><ShieldCheck size={29} aria-hidden="true" /><div>
            <p className="eyeline">Cakupan akademik</p>
            <h2 id="scope-heading">Untuk pembelajaran dan pemeriksaan awal.</h2>
          </div></div>
          <div className="scope-copy">
            <p>NOTEXPERT adalah prototipe untuk mata kuliah Basis Pengetahuan dan Penalaran. Cakupannya mengikuti fakta, skenario, dan aturan yang dimodelkan dalam proyek.</p>
            <p>Hasil analisis dan draf akademik perlu diperiksa oleh notaris, PPAT, atau ahli hukum sesuai bidang perkaranya sebelum digunakan dalam perkara nyata.</p>
          </div>
        </div>
      </div>
    </section>
    <section className="cinema-finale" aria-labelledby="finale-heading">
      <div className="finale-orbit" aria-hidden="true" />
      <div className="shell finale-copy">
        <h2 id="finale-heading" aria-label="Memahami hukum. Melalui pengetahuan.">
          <SplitWords>Memahami hukum.</SplitWords><em><SplitWords>Melalui pengetahuan.</SplitWords></em>
        </h2>
        <div className="finale-rule" aria-hidden="true" />
        <MagneticLink className="cinema-button glass-surface primary-glass" href="#layanan">Mulai Analisis</MagneticLink>
      </div>
    </section>
  </div>;
}

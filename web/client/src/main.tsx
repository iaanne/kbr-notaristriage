import { useEffect, useRef, useState } from 'react';
import type { FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import { domAnimation, LazyMotion } from 'motion/react';
import {
  AlertCircle, ArrowDownToLine, ArrowLeft, BookOpen,
  ChevronRight, CircleHelp, ClipboardCheck, FileText, Landmark, LoaderCircle, Scale,
} from 'lucide-react';
import type { LucideIcon } from 'lucide-react';
import { api, defaults, request, RequestError } from './models';
import type { Analysis, Case, Draft, Facts, Report, Service, TaskId, Value } from './models';
import { FactsSummary, ReportView } from './Results';
import { Home, serviceIcons } from './Home';
import { PageCurtain } from './MotionElements';
import { serviceArtwork } from './serviceArtwork';
import '@fontsource-variable/plus-jakarta-sans/wght.css';
import '@fontsource-variable/cormorant-garamond/wght.css';
import '@fontsource-variable/space-grotesk/wght.css';
import './theme.css';
import './style.css';

const link = (name: string) => '#/' + name;
const landingAnchors = new Set(['#sistem', '#layanan', '#arsitektur', '#cara-kerja', '#cakupan']);

type CaseState = { facts: Facts; analysis?: Analysis; preview?: Report; changed?: boolean; error?: string };

function ErrorBox({ children }: { children: string }) {
  return <div className="error" role="alert"><AlertCircle size={20} aria-hidden="true" />{children}</div>;
}

function LoadingStatus({ children }: { children: string }) {
  return <p role="status" className="loading-status"><LoaderCircle size={20} aria-hidden="true" />{children}</p>;
}

function PageHeader({ Icon, title, description, service }: { Icon: LucideIcon; title: string; description: string; service?: TaskId }) {
  return <header className={service ? 'page-heading service-page-heading' : 'page-heading'} data-service={service}>
    <div>
      <a className="back" href={link('beranda')}><ArrowLeft size={16} aria-hidden="true" /> Ke beranda</a>
      <div className="heading-row"><span className="service-icon"><Icon size={26} aria-hidden="true" /></span><h1>{title}</h1></div>
      <p>{description}</p>
    </div>
    {service && <img className="service-page-art" src={serviceArtwork[service]} alt="" width={1448} height={1086} />}
  </header>;
}

function ServicePage({ service, item, state, busy, onCase, onEdit, onAnalyze, onSimulate }: {
  service: Service; item: Case; state: CaseState; busy: string;
  onCase: (id: string) => void; onEdit: (key: string, value: Value, parent?: string) => void;
  onAnalyze: () => void; onSimulate: () => void;
}) {
  const Icon = serviceIcons[service.id];
  const result = useRef<HTMLElement>(null);
  function submit(event: FormEvent) {
    event.preventDefault();
    onAnalyze();
    if (window.innerWidth < 950) result.current?.scrollIntoView();
  }
  return <>
    <PageHeader Icon={Icon} title={service.nama} description={service.deskripsi} service={service.id} />
    <div className="workspace">
      <section className="panel facts-panel">
        <h2>Fakta perkara</h2>
        <p className="panel-intro">Gunakan kasus contoh untuk mencoba alurnya, atau pilih kasus baru untuk mengisi fakta sendiri.</p>
        <label className="case-select">Pilih perkara
          <select value={item.id} onChange={event => onCase(event.target.value)} disabled={!!busy}>
            {service.cases.map(option => <option key={option.id} value={option.id}>{option.title}</option>)}
          </select>
        </label>
        {item.description && <p className="example-note">Contoh sintetis · {item.description}</p>}
        <p className="facts-help" id="facts-help">Pilih “Belum diketahui” jika bukti belum bisa dipastikan.{service.id === 'waris' ? ' Jika nominal belum diketahui, kosongkan. Isi 0 hanya jika nilainya pasti nol.' : ''}</p>
        <form onSubmit={submit} aria-describedby="facts-help">
          {service.groups.map(group => <fieldset key={group.title} disabled={!!busy}>
            <legend>{group.title}</legend>
            <div className="field-grid">{group.fields.map(field => {
              const value = field.parent ? (state.facts[field.parent] as Record<string, Value>)[field.key] : state.facts[field.key];
              return <label className="field" key={field.key}><span>{field.label}{field.unit && ' (' + field.unit + ')'}</span>
                {field.options ? <select value={String(value)} onChange={event => onEdit(field.key, event.target.value, field.parent)}>
                  {field.options.map(option => <option key={option}>{option}</option>)}
                </select> : <input type="number" min={0} max={field.max} step={1} required={!!field.parent} value={String(value)}
                  onChange={event => onEdit(field.key, event.target.value === '' ? '' : event.target.valueAsNumber, field.parent)} />}
              </label>;
            })}</div>
          </fieldset>)}
          <div className="form-actions"><button type="submit" className="button dark" disabled={!!busy}><ClipboardCheck size={19} aria-hidden="true" />{busy === 'analysis' ? 'Pellet sedang memeriksa…' : 'Jalankan penalaran'}</button></div>
        </form>
        {service.protocol && <details className="disclosure"><summary>Cakupan layanan</summary>
          <p>{service.protocol.tujuan}</p><ol>{service.protocol.langkah.map(step => <li key={step}>{step}</li>)}</ol>
        </details>}
      </section>
      <section className="panel results" ref={result} aria-busy={busy === 'analysis'}>
        <h2>Hasil penalaran</h2>
        {state.error && <ErrorBox>{state.error}</ErrorBox>}
        {busy === 'analysis' && <LoadingStatus>Pellet sedang memeriksa fakta perkara.</LoadingStatus>}
        {!state.analysis && busy !== 'analysis' && <div className="placeholder">
          <CircleHelp size={26} aria-hidden="true" />
          <p>{state.changed ? 'Fakta berubah. Jalankan penalaran ulang untuk memperbarui hasil dan status draf.' : 'Isi fakta perkara dan jalankan penalaran untuk melihat hasilnya di sini.'}</p>
        </div>}
        {state.analysis && <>
          <ReportView report={state.analysis.report} />
          <FactsSummary facts={state.facts} service={service} />
          <a className="button outline" href={link('generator')}><FileText size={18} aria-hidden="true" />{state.analysis.report.boleh_buat_draf ? 'Ke Generator Surat' : 'Lihat status draf'} <ChevronRight size={16} aria-hidden="true" /></a>
          {service.id !== 'waris' && <details className="disclosure"><summary>Simulasi kelengkapan informasi</summary>
            <p className="muted">Pellet memeriksa salinan fakta dengan sebagian isian yang belum diketahui dilengkapi. Fakta perkara dan status draf tetap mengacu pada analisis yang diajukan.</p>
            <button type="button" className="button outline" disabled={!!busy} onClick={onSimulate}>{busy === 'simulation' ? 'Memeriksa simulasi…' : 'Jalankan simulasi'}</button>
            {state.preview && <section className="simulation"><h3>Hasil simulasi</h3><ReportView report={state.preview} hypothetical /></section>}
          </details>}
        </>}
      </section>
    </div>
  </>;
}

type KnowledgeData = {
  metrics: Record<string, string | number>;
  questions: { id: string; task: string; teks: string; aturan: string; status: string; input: string; output: string }[];
  glossary: [string, string][];
  sources: [string, string, string][];
  formulas: { kode: string; judul: string; rumus: string; sumber: string }[];
};
type KnowledgeRow = { id?: string; kode?: string; nama?: string; judul?: string; komentar?: string; jenis?: string; domain?: string; anteseden?: string; konsekuen?: string; sumber?: string; status?: string };

function Knowledge() {
  const [data, setData] = useState<KnowledgeData>();
  const [error, setError] = useState('');
  const [view, setView] = useState('questions');
  const [search, setSearch] = useState('');
  const [rows, setRows] = useState<KnowledgeRow[]>();
  useEffect(() => { api<KnowledgeData>('knowledge').then(setData).catch(err => setError(err.message)); }, []);
  useEffect(() => {
    if (view !== 'rules' && view !== 'ontology') return;
    let current = true;
    api<KnowledgeRow[]>(view).then(value => { if (current) setRows(value); }).catch(err => { if (current) setError(err.message); });
    return () => { current = false; };
  }, [view]);
  const matches = (values: unknown) => JSON.stringify(values).toLowerCase().includes(search.toLowerCase().trim());
  const tabs = { questions: 'Pertanyaan kompetensi', rules: 'Aturan SWRL', ontology: 'Ontologi', formulas: 'Rumus', glossary: 'Glosarium', sources: 'Referensi' };
  return <>
    <PageHeader Icon={BookOpen} title="Basis pengetahuan" description="Fakta dari formulir dipetakan ke ontologi OWL. Pellet menjalankan aturan SWRL dan mengirim hasilnya kembali ke aplikasi." />
    <section className="panel knowledge">
      <div className="tabs" aria-label="Bagian basis pengetahuan">{Object.entries(tabs).map(([key, label]) =>
        <button key={key} type="button" aria-pressed={key === view} onClick={() => { setRows(undefined); setSearch(''); setError(''); setView(key); }} disabled={key === view}>{label}</button>,
      )}</div>
      {error && <ErrorBox>{error}</ErrorBox>}
      <label className="field search">Cari {tabs[view as keyof typeof tabs].toLowerCase()}
        <input type="search" value={search} onChange={event => setSearch(event.target.value)} />
      </label>
      {(view === 'rules' || view === 'ontology' || view === 'questions' && !data) && !rows && !error && <LoadingStatus>Memuat data…</LoadingStatus>}
      {(view === 'rules' || view === 'ontology') && rows?.filter(matches).map(row => <details className="disclosure" key={row.kode || row.id}>
        <summary>{row.kode || row.jenis} · {row.judul || row.nama}</summary>
        {row.komentar && <p>{row.komentar}</p>}
        {row.anteseden && <p><code>{row.anteseden} → {row.konsekuen}</code></p>}
        <p className="muted">{[row.domain, row.sumber, row.status].filter(Boolean).join(' · ')}</p>
      </details>)}
      {view === 'questions' && data?.questions.filter(matches).map(row => <details className="disclosure" key={row.id}>
        <summary>{row.id} · {row.teks}</summary>
        <p>Masukan: {row.input}</p><p>Keluaran: {row.output}</p><p>Aturan: {row.aturan} · Cakupan: {row.status}</p>
      </details>)}
      {view === 'formulas' && data?.formulas.filter(matches).map(row => <article className="result-group" key={row.kode}><h3>{row.judul}</h3><p>{row.rumus}</p><small>{row.sumber}</small></article>)}
      {view === 'glossary' && data?.glossary.filter(matches).map(([term, definition]) => <article className="result-group" key={term}><h3>{term}</h3><p>{definition}</p></article>)}
      {view === 'sources' && data?.sources.filter(matches).map(([id, name, note]) => <article className="result-group" key={id}><h3>{name}</h3><p>{note}</p></article>)}
      {((view === 'rules' || view === 'ontology') && rows && !rows.some(matches) ||
        view === 'questions' && data && !data.questions.some(matches) ||
        view === 'formulas' && data && !data.formulas.some(matches) ||
        view === 'glossary' && data && !data.glossary.some(matches) ||
        view === 'sources' && data && !data.sources.some(matches)) && <p className="placeholder">Tidak ada hasil pencarian.</p>}
    </section>
  </>;
}

function SiteNavigation({ locationKey, landingSection, page, service }: {
  locationKey: string; landingSection: string; page: string; service?: Service;
}) {
  const [menuAt, setMenuAt] = useState<string>();
  const trigger = useRef<HTMLButtonElement>(null);
  const open = menuAt === locationKey;
  const hide = () => setMenuAt(undefined);

  return <div className="header-navigation" data-open={open} onKeyDown={event => {
    if (event.key !== 'Escape' || !open) return;
    hide();
    trigger.current?.focus();
  }}>
    <button type="button" className="navigation-toggle" ref={trigger} aria-expanded={open} aria-controls="main-navigation"
      onClick={() => setMenuAt(open ? undefined : locationKey)}>
      <span className="menu-symbol" aria-hidden="true"><i /><i /></span> Menu
    </button>
    <nav id="main-navigation" aria-label="Navigasi utama">
      <a href="#layanan" onClick={hide} aria-current={landingSection === 'layanan' || service ? 'location' : undefined}>Layanan</a>
      <a href={link('pengetahuan')} onClick={hide} aria-current={page === 'pengetahuan' ? 'page' : undefined}>Basis Pengetahuan</a>
      <a className="nav-generator" href={link('generator')} onClick={hide} aria-current={page === 'generator' ? 'page' : undefined}><FileText size={16} aria-hidden="true" /> Generator Surat</a>
    </nav>
  </div>;
}

function App() {
  const [hash, setHash] = useState(() => window.location.hash);
  const landingSection = landingAnchors.has(hash) ? hash.slice(1) : '';
  const page = landingSection ? 'beranda' : hash.replace(/^#\/?/, '') || 'beranda';
  const home = page === 'beranda';
  const [services, setServices] = useState<Service[]>();
  const [startupError, setStartupError] = useState('');
  const [chosen, setChosen] = useState<Record<string, string>>({});
  const [states, setStates] = useState<Record<string, CaseState>>({});
  const [generator, setGenerator] = useState({ task: '', caseId: '' });
  const [draft, setDraft] = useState<Draft>();
  const [draftError, setDraftError] = useState('');
  const [draftReport, setDraftReport] = useState<Report>();
  const [busy, setBusy] = useState('');
  const pending = useRef<Promise<unknown>>(Promise.resolve());
  const operation = useRef(false);

  useEffect(() => {
    const change = () => setHash(window.location.hash);
    window.addEventListener('hashchange', change);
    return () => window.removeEventListener('hashchange', change);
  }, []);
  useEffect(() => {
    if (landingSection) {
      const section = document.getElementById(landingSection);
      section?.focus({ preventScroll: true });
      section?.scrollIntoView();
    } else if (hash) {
      window.scrollTo({ top: 0, behavior: 'instant' });
      document.getElementById('main')?.focus({ preventScroll: true });
    }
  }, [hash, landingSection, services]);
  useEffect(() => { api<Service[]>('services').then(setServices).catch(err => setStartupError(err.message)); }, []);

  const service = services?.find(entry => entry.id === page);
  const item = service && (service.cases.find(entry => entry.id === chosen[service.id]) || service.cases[0]);
  const state = service && item && (states[item.id] || { facts: defaults(service, item) });
  const draftService = services?.find(entry => entry.id === generator.task) || services?.[0];
  const draftCase = draftService && (draftService.cases.find(entry => entry.id === generator.caseId) || draftService.cases[0]);
  const draftState = draftCase && states[draftCase.id];
  const currentDraftReport = draftReport || draftState?.analysis?.report;
  const update = (id: string, next: CaseState) => setStates(previous => ({ ...previous, [id]: next }));
  const clearDraft = () => { setDraft(undefined); setDraftError(''); setDraftReport(undefined); };

  function edit(key: string, value: Value, parent?: string) {
    if (!service || !item || !state) return;
    if (state.analysis) {
      const revision = state.analysis.revision;
      pending.current = pending.current.then(() => request('invalidate', { task: service.id, case_id: item.id, revision })).catch(() => undefined);
    }
    const facts = { ...state.facts, [parent || key]: parent ? { ...(state.facts[parent] as object), [key]: value } : value };
    update(item.id, { facts, changed: true });
    clearDraft();
  }

  async function run(simulate = false) {
    if (!state || !item || !service || operation.current) return;
    operation.current = true;
    const payload = { task: service.id, case_id: item.id };
    setBusy(simulate ? 'simulation' : 'analysis');
    update(item.id, simulate ? { ...state, error: undefined, preview: undefined } : { facts: state.facts, changed: true });
    if (!simulate) clearDraft();
    try {
      await pending.current;
      if (simulate) {
        const preview = await api<Report>('simulate', { ...payload, revision: state.analysis?.revision });
        update(item.id, { ...state, preview, error: undefined });
      } else {
        const analysis = await api<Analysis>('analyze', { ...payload, facts: state.facts });
        update(item.id, { facts: state.facts, analysis });
        setGenerator({ task: service.id, caseId: item.id });
      }
    } catch (err) {
      update(item.id, { facts: state.facts, changed: true, ...(simulate ? state : {}), error: (err as Error).message });
    } finally {
      operation.current = false;
      setBusy('');
    }
  }

  async function generate(format?: 'txt' | 'docx') {
    if (!draftService || !draftCase || !draftState?.analysis || operation.current) return;
    operation.current = true;
    setBusy('draft');
    setDraftError('');
    setDraftReport(undefined);
    try {
      await pending.current;
      const payload = { task: draftService.id, case_id: draftCase.id, revision: draftState.analysis.revision };
      if (!format) {
        setDraft(undefined);
        setDraft(await api<Draft>('draft', payload));
      } else {
        const response = await request('draft?format=' + format, payload);
        const href = URL.createObjectURL(await response.blob());
        const anchor = document.createElement('a');
        anchor.href = href;
        anchor.download = 'draf-' + draftCase.id + '.' + format;
        anchor.click();
        window.setTimeout(() => URL.revokeObjectURL(href), 1000);
      }
    } catch (error) {
      setDraft(undefined);
      setDraftError((error as Error).message);
      if (error instanceof RequestError) setDraftReport(error.report);
    } finally {
      operation.current = false;
      setBusy('');
    }
  }

  return <div className={home ? "app-frame landing-frame" : "app-frame workspace-frame"}>
    <a href="#main" className="skip-link" onClick={event => { event.preventDefault(); document.getElementById('main')?.focus(); }}>Langsung ke isi</a>
    <header className="site-header"><div className="shell header-inner">
      <a href={link('beranda')} className="brand"><span className="brand-icon"><Landmark size={21} aria-hidden="true" /></span><span>NOTEXPERT<small>Triase dokumen hukum</small></span></a>
      <SiteNavigation locationKey={hash} landingSection={landingSection} page={page} service={service} />
    </div></header>
    <main className={home ? 'main landing' : 'shell main workspace-main'} key={page} id="main" tabIndex={-1}>
      {startupError && <ErrorBox>{startupError}</ErrorBox>}
      {!services && !startupError && <LoadingStatus>Memuat layanan…</LoadingStatus>}
      {services && page === 'beranda' && <Home services={services} />}
      {services && page === 'pengetahuan' && <Knowledge />}
      {service && item && state && <ServicePage service={service} item={item} state={state} busy={busy}
        onCase={id => setChosen(previous => ({ ...previous, [service.id]: id }))}
        onEdit={edit} onAnalyze={() => run()} onSimulate={() => run(true)} />}
      {page === 'generator' && services && draftService && draftCase && <>
        <PageHeader Icon={FileText} title="Generator Surat" description="Siapkan draf akademik dari fakta perkara yang sudah diperiksa." />
        <div className="document-workspace">
        <section className="panel draft-panel">
          <h2>Perkara dan status</h2>
          <div className="field-grid">
            <label className="field">Layanan <select value={draftService.id} disabled={!!busy} onChange={event => { clearDraft(); setGenerator({ task: event.target.value, caseId: '' }); }}>
              {services.map(entry => <option value={entry.id} key={entry.id}>{entry.nama}</option>)}
            </select></label>
            <label className="field">Perkara <select value={draftCase.id} disabled={!!busy} onChange={event => { clearDraft(); setGenerator({ task: draftService.id, caseId: event.target.value }); }}>
              {draftService.cases.map(entry => <option value={entry.id} key={entry.id}>{entry.title}</option>)}
            </select></label>
          </div>
          {draftError && <ErrorBox>{draftError}</ErrorBox>}
          {currentDraftReport ? <ReportView report={currentDraftReport} /> :
            <p className="placeholder">{draftState?.changed ? 'Fakta berubah. Jalankan penalaran ulang.' : 'Jalankan penalaran untuk perkara ini sebelum membuat draf.'}</p>}
          {busy === 'draft' && <LoadingStatus>Pellet sedang memeriksa ulang fakta…</LoadingStatus>}
          <div className="draft-actions">
            <a className="button outline" href={link(draftService.id)} onClick={() => setChosen(previous => ({ ...previous, [draftService.id]: draftCase.id }))}><ArrowLeft size={16} /> Ke fakta perkara</a>
            <button className="button dark" disabled={!!busy || !currentDraftReport?.boleh_buat_draf} onClick={() => generate()}><FileText size={18} aria-hidden="true" /> Buat pratinjau</button>
          </div>
        </section>
        {draft ? <section className="panel draft-panel draft-paper" aria-label="Pratinjau draf akademik">
          <div className="draft-header"><div><h2>{draft.title}</h2><p>{draft.case}</p></div><span className="audit-code">Draf akademik</span></div>
          <pre className="draft-text">{draft.text}</pre>
          <div className="draft-actions">
            <button className="button outline" disabled={!!busy} onClick={() => generate('txt')}><ArrowDownToLine size={17} /> Unduh TXT</button>
            <button className="button dark" disabled={!!busy} onClick={() => generate('docx')}><ArrowDownToLine size={17} /> Unduh DOCX</button>
          </div>
        </section> : <section className="paper-placeholder" aria-labelledby="preview-heading">
          <FileText size={30} aria-hidden="true" />
          <h2 id="preview-heading">Pratinjau draf</h2>
          <p>Draf akademik muncul di sini setelah pemeriksaan ulang berhasil.</p>
        </section>}
        </div>
      </>}
      {services && !service && !['beranda', 'generator', 'pengetahuan'].includes(page) && <div className="panel"><h1>Halaman tidak ditemukan</h1><a href={link('beranda')}>Ke beranda</a></div>}
    </main>
    <PageCurtain page={page} home={home} />
    <footer className="site-footer"><div className="shell"><a href={link('beranda')}><Scale size={17} aria-hidden="true" /> NOTEXPERT</a><p>Prototipe akademik · Basis Pengetahuan dan Penalaran</p></div></footer>
  </div>;
}

createRoot(document.getElementById('root')!).render(<LazyMotion features={domAnimation}><App /></LazyMotion>);

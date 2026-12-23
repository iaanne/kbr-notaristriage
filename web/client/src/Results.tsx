import { AlertCircle, CheckCircle2, ChevronRight } from 'lucide-react';
import type { Facts, Report, Service } from './models';

const outcomes: Record<string, string> = {
  lulus: 'Lulus', belum_lengkap: 'Belum lengkap', perlu_verifikasi: 'Perlu verifikasi',
  rujuk_profesional: 'Rujuk profesional', informasi: 'Temuan',
};
const calculations: Record<string, string> = {
  status_pas: 'Pas', status_sisaAshabah: 'Sisa untuk ashabah', status_aul: 'Aul', status_radd: 'Radd',
};
const amounts: Record<string, string> = {
  tirkah: 'Tirkah', batasWasiat: 'Batas wasiat', nilaiWasiatBerlaku: 'Wasiat berlaku', tirkahBersih: 'Tirkah bersih',
};

function rupiah(value: string | number) {
  const [whole, decimal] = String(value).split('.');
  if (!/^-?\d+$/.test(whole)) return 'Rp ' + value;
  const fraction = decimal?.replace(/0+$/, '');
  return 'Rp ' + BigInt(whole).toLocaleString('id-ID') + (fraction ? ',' + fraction : '');
}

export function FactsSummary({ service, facts }: { service: Service; facts: Facts }) {
  return <details className="disclosure">
    <summary>Fakta yang diajukan</summary>
    {service.groups.map(group => <section key={group.title}>
      <h4>{group.title}</h4>
      <dl className="facts-summary">{group.fields.map(field => {
        const value = field.parent ? (facts[field.parent] as Record<string, string>)[field.key] : facts[field.key];
        return <div key={field.key}><dt>{field.label}</dt><dd>{value === '' ? 'Belum diketahui' : field.unit ? rupiah(String(value)) : String(value)}</dd></div>;
      })}</dl>
    </section>)}
  </details>;
}

export function ReportView({ report, hypothetical = false }: { report: Report; hypothetical?: boolean }) {
  const StatusIcon = report.boleh_buat_draf ? CheckCircle2 : AlertCircle;
  const inheritance = report.simulasi_waris;
  const lists = [
    ['Dokumen yang disyaratkan', report.dokumen],
    ['Instansi yang ditunjuk', report.instansi],
    ['Keluaran dan peringatan', report.keluaran],
  ] as const;
  return <>
    <div className={'status-box ' + (report.boleh_buat_draf ? 'ready' : 'hold')} role="status">
      <StatusIcon aria-hidden="true" size={22} />
      <div><strong>{report.status}</strong><span>{hypothetical ? 'Hasil simulasi dari fakta hipotetis.' : report.boleh_buat_draf ? 'Draf dapat disiapkan untuk ditinjau.' : 'Pembuatan draf ditahan.'}</span></div>
    </div>
    {report.kelas.length > 0 && <section className="result-summary">
      <h3>Ringkasan kesimpulan</h3>
      <p title={report.kelas.join(' · ')}>{report.kelas.map(label => label.replace(/([a-z0-9])([A-Z])/g, '$1 $2')).join(' · ')}</p>
    </section>}
    {report.laporan_kesiapan.length > 0 && <div className="blockers">
      <h3>Yang perlu diselesaikan</h3>
      <ul>{report.laporan_kesiapan.map((item, index) => <li key={index}>{item}</li>)}</ul>
    </div>}
    {lists.some(([, values]) => values.length > 0) && <section className="report-findings">
      <h3>Dokumen dan keluaran</h3>
      <div className="finding-grid">{lists.map(([label, values]) => values.length > 0 && <section className="finding" key={label}>
        <h4>{label}</h4><ul>{values.map(text => <li key={text}>{text}</li>)}</ul>
      </section>)}</div>
    </section>}
    {report.total_bagian_tetap && <section className="result-group">
      <h3>Klasifikasi perhitungan Pellet</h3>
      <p>{report.status_perhitungan.map(value => calculations[value] || value).join(', ')}</p>
      <p>Jumlah bagian tetap sebelum penyesuaian: <strong>{report.total_bagian_tetap}</strong></p>
    </section>}
    {inheritance && <section className="result-group">
      <h3>Simulasi bagian waris</h3>
      <p>Tirkah bersih <strong>{rupiah(inheritance.tirkah.tirkah_bersih)}</strong></p>
      <p>Asal masalah {inheritance.asal_masalah}{inheritance.penyebut_akhir ? ' · Penyebut akhir ' + inheritance.penyebut_akhir : ''}</p>
      <div className="table-wrap"><table>
        <thead><tr><th>Ahli waris</th><th>Bagian</th><th>Nominal</th><th>Dasar</th></tr></thead>
        <tbody>{inheritance.bagian.map(row => <tr key={row.ahli}>
          <td className="role-name">{row.ahli.replaceAll('_', ' ')}</td><td>{row.bagian}</td><td>{row.nominal ? rupiah(row.nominal) : '—'}</td><td>{row.dasar}</td>
        </tr>)}</tbody>
      </table></div>
    </section>}
    {Object.keys(report.nilai_terinferensi).length > 0 && <details className="disclosure">
      <summary>Nominal yang diturunkan Pellet</summary>
      <dl className="facts-summary">{Object.entries(report.nilai_terinferensi).map(([name, values]) =>
        <div key={name}><dt>{amounts[name] || name}</dt><dd>{values.map(rupiah).join(', ')}</dd></div>,
      )}</dl>
    </details>}
    {report.jejak.length > 0 && <details className="disclosure">
      <summary>Jejak aturan SWRL ({report.jejak.length})</summary>
      <div className="trace-list">{report.jejak.map(rule => <article key={rule.aturan}>
        <span className="audit-code">{rule.aturan}</span> <small>{outcomes[rule.hasil] || rule.hasil}</small>
        <h4>{rule.nama}</h4><p>{rule.detail}</p>
        <p className="muted">{[rule.sumber, rule.status && 'Status aturan: ' + rule.status].filter(Boolean).join(' · ')}</p>
        {rule.tautan_sumber?.startsWith('https://') && <a href={rule.tautan_sumber} target="_blank" rel="noreferrer">Buka sumber hukum</a>}
        {rule.anteseden && <details className="atoms"><summary>Lihat kondisi dan kesimpulan SWRL</summary>
          <code>{rule.anteseden} → {rule.konsekuen}</code>
        </details>}
      </article>)}</div>
    </details>}
    {report.catatan.map(note => <p className="muted small" key={note}>{note}</p>)}
    {report.langkah_berikutnya && <div className="next-step"><ChevronRight size={20} aria-hidden="true" /><div><h3>Langkah berikutnya</h3><p>{report.langkah_berikutnya}</p></div></div>}
  </>;
}

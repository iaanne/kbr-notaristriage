export type TaskId = 'waris' | 'balik_nama' | 'ajb' | 'kuasa';
export type Value = string | number;
export type Facts = Record<string, Value | Record<string, Value>>;
export type Field = { key: string; label: string; options?: string[]; max?: number; unit?: string; parent?: string };
export type Case = { id: string; title: string; description: string; facts: Facts };
export type Service = {
  id: TaskId; nama: string; deskripsi: string; cases: Case[];
  groups: { title: string; fields: Field[] }[];
  protocol: { tujuan: string; input: string[]; langkah: string[]; output: string[] };
};
export type Trace = {
  aturan: string; nama: string; hasil: string; detail: string; sumber?: string;
  status?: string; tautan_sumber?: string; anteseden?: string; konsekuen?: string;
};
export type Inheritance = {
  status: string; tirkah: Record<string, string>; asal_masalah: number;
  total_sebelum_normalisasi: string; penyebut_akhir?: number;
  bagian: { ahli: string; bagian: string; dasar: string; nominal?: string }[];
};
export type Report = {
  status: string; kelas: string[]; dokumen: string[]; instansi: string[]; keluaran: string[];
  laporan_kesiapan: string[]; catatan: string[]; langkah_berikutnya: string; jejak: Trace[];
  boleh_buat_draf: boolean; nilai_terinferensi: Record<string, string[]>;
  status_perhitungan: string[]; total_bagian_tetap?: string; simulasi_waris?: Inheritance;
};
export type Analysis = { revision: string; report: Report };
export type Draft = { title: string; case: string; text: string };

export function defaults(service: Service, item: Case): Facts {
  const result: Facts = {};
  for (const group of service.groups) {
    for (const field of group.fields) {
      const given = field.parent ? (item.facts[field.parent] as Record<string, Value>)?.[field.key] : item.facts[field.key];
      const value = (given as Value | undefined) ?? field.options?.[0] ?? '';
      if (field.parent) {
        const nested = (result[field.parent] ??= {}) as Record<string, Value>;
        nested[field.key] = value;
      } else {
        result[field.key] = value;
      }
    }
  }
  return result;
}

export class RequestError extends Error {
  constructor(message: string, public report?: Report) {
    super(message);
  }
}

export async function request(path: string, data?: object): Promise<Response> {
  const response = await fetch('/api/' + path, data ? {
    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(data),
  } : undefined);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const detail = body.detail;
    throw new RequestError(
      typeof detail === 'string' ? detail : detail?.message || 'Permintaan gagal. Periksa koneksi dan coba lagi.',
      detail?.report,
    );
  }
  return response;
}

export async function api<T>(path: string, data?: object): Promise<T> {
  return (await request(path, data)).json();
}

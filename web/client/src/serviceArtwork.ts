import type { TaskId } from './models';
import waris from './assets/archive-waris.webp';
import balikNama from './assets/estate-balik-nama.webp';
import ajb from './assets/plans-ajb.webp';
import kuasa from './assets/letter-kuasa.webp';

export const serviceArtwork: Record<TaskId, string> = { waris, balik_nama: balikNama, ajb, kuasa };

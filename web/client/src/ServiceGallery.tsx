import { useLayoutEffect, useRef } from 'react';
import { ArrowDown } from 'lucide-react';
import type { Service, TaskId } from './models';
import { cinematicDesktop, MagneticLink, moveDepth, resetDepth } from './MotionElements';
import { gsap, ScrollTrigger } from './cinemaMotion';
import { serviceArtwork } from './serviceArtwork';

const topics: Record<TaskId, string> = {
  waris: 'Waris keluarga · KHI',
  balik_nama: 'Peralihan hak atas tanah',
  ajb: 'Pemeriksaan awal sebelum AJB',
  kuasa: 'Mandat dan kewenangan',
};

const number = (index: number) => String(index + 1).padStart(2, '0');

export function ServiceGallery({ services }: { services: Service[] }) {
  const stage = useRef<HTMLDivElement>(null);
  const track = useRef<HTMLOListElement>(null);
  const counter = useRef<HTMLElement>(null);

  useLayoutEffect(() => {
    const theater = stage.current;
    const reel = track.current;
    const count = counter.current;
    if (!theater || !reel || !count || services.length < 2) return;
    const panels = [...reel.querySelectorAll<HTMLElement>('.service-panel')];
    const last = panels.length - 1;
    const media = gsap.matchMedia();

    media.add(cinematicDesktop, () => {
      theater.dataset.horizontal = 'true';
      let previous = -1;
      const reflectPosition = () => {
        const value = shift.progress();
        const position = value * last;
        const active = Math.round(position);
        theater.style.setProperty('--gallery-progress', String(value));
        panels.forEach((panel, index) => {
          const offset = gsap.utils.clamp(-1, 1, index - position);
          panel.style.setProperty('--panel-offset', offset.toFixed(3));
        });
        if (active === previous) return;
        count.textContent = number(active);
        previous = active;
      };
      const shift = gsap.to(reel, {
        xPercent: -100 * last,
        ease: 'none',
        scrollTrigger: {
          trigger: theater,
          pin: true,
          start: 'top top',
          end: () => '+=' + Math.max(window.innerHeight * .78, theater.clientWidth * .61) * last,
          scrub: .42,
          refreshPriority: 1,
          invalidateOnRefresh: true,
        },
      });
      shift.eventCallback('onUpdate', reflectPosition);
      reflectPosition();

      // Tab follows normal DOM order. Bring the focused panel onscreen without intercepting the wheel.
      const revealFocused = (event: FocusEvent) => {
        const target = event.target as HTMLElement;
        if (!target.matches(':focus-visible')) return;
        const index = panels.indexOf(target.closest<HTMLElement>('.service-panel')!);
        const trigger = shift.scrollTrigger;
        if (index < 0 || !trigger) return;
        const fraction = index / last;
        window.scrollTo({ top: Math.ceil(trigger.start + (trigger.end - trigger.start) * fraction), behavior: 'instant' });
        ScrollTrigger.update();
        trigger.getTween()?.progress(1);
        shift.progress(fraction);
      };
      theater.addEventListener('focusin', revealFocused);
      return () => {
        theater.removeEventListener('focusin', revealFocused);
        delete theater.dataset.horizontal;
        theater.style.removeProperty('--gallery-progress');
        for (const panel of panels) {
          panel.style.removeProperty('--panel-offset');
        }
        count.textContent = '01';
      };
    });

    return () => media.revert();
  }, [services]);

  return <section className="cinema-services" id="layanan" tabIndex={-1} aria-labelledby="services-heading">
    <div className="shell service-overview">
      <div className="scene-heading">
        <p className="eyeline">Layanan triase</p>
        <h2 id="services-heading">Empat layanan.<br /><em>Satu basis pengetahuan.</em></h2>
      </div>
      <p className="service-overview-detail">Pilih layanan yang sesuai dengan perkara yang ingin kamu periksa.</p>
    </div>
    <div className="service-theater" ref={stage}>
      <div className="service-window">
        <ol className="service-reel" role="list" ref={track}>{services.map(service =>
          <li className="service-panel" key={service.id} data-service={service.id}>
            <div className="shell service-composition">
              <div className="service-art glass-surface" data-cinema-cursor="art" onPointerMove={moveDepth} onPointerLeave={resetDepth}>
                <div className="service-art-window"><img src={serviceArtwork[service.id]} alt="" width={1448} height={1086}
                  loading="lazy" decoding="async" /></div>
              </div>
              <div className="service-copy">
                <p className="eyeline">{topics[service.id]}</p>
                <h3>{service.nama}{service.id === 'ajb' ? ' (AJB)' : ''}</h3>
                <p>{service.deskripsi}</p>
                <MagneticLink className="cinema-button glass-surface primary-glass" href={'#/' + service.id} aria-label={'Mulai analisis ' + service.nama}>
                  Mulai analisis
                </MagneticLink>
              </div>
            </div>
          </li>
        )}</ol>
      </div>
      <div className="shell service-controls">
        <div className="service-count" aria-hidden="true"><strong ref={counter}>01</strong> / {number(services.length - 1)}</div>
        <div className="service-meter" aria-hidden="true"><i /></div>
        <a className="text-cta" href="#arsitektur">Lanjut ke arsitektur <ArrowDown size={15} aria-hidden="true" /></a>
      </div>
    </div>
  </section>;
}

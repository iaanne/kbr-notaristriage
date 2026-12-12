import { useLayoutEffect } from 'react';
import type { RefObject } from 'react';
import gsap from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { claimIntro, cinematicDesktop } from './MotionElements';

gsap.registerPlugin(ScrollTrigger);

export { gsap, ScrollTrigger };

const reflectionColors = ['#6ee7b7', '#6ee7b7', '#80eed6', '#67e8f9', '#e8d5aa', '#e8d5aa'];

function animateEnvironment(element: HTMLElement, frame: HTMLElement) {
  const find = gsap.utils.selector(element);
  const atmosphere = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: {
    trigger: element, start: 0, end: 'max', scrub: .48, refreshPriority: -1,
    onUpdate: () => frame.toggleAttribute('data-compact', window.scrollY > 78),
  } });
  const [first, ...transitions] = reflectionColors;
  const washes = find('.scene-wash');
  gsap.set(frame, { '--environment-glint': first });
  for (const [index, reflection] of transitions.entries()) {
    const phase = index * .2;
    atmosphere.to(frame, {
      '--environment-glint': reflection,
      duration: .2,
    }, phase);
    if (washes[index]) atmosphere.to(washes[index], { opacity: .78, duration: .2 }, phase);
    if (washes[index - 1]) atmosphere.to(washes[index - 1], { opacity: 0, duration: .2 }, phase);
  }

  atmosphere.to(find('.scene-ribbon-depth'), { duration: 1, keyframes: {
    '0%': { xPercent: 0, yPercent: 0, rotation: -8, scale: 1 },
    '27%': { xPercent: -30, yPercent: -1, rotation: 11, scale: 1.18 },
    '53%': { xPercent: -13, yPercent: 10, rotation: -14, scale: 1.27 },
    '77%': { xPercent: 7, yPercent: -7, rotation: 10, scale: .96 },
    '100%': { xPercent: -31, yPercent: 9, rotation: -17, scale: 1.42 },
  } }, 0)
    .to(find('.aurora-emerald'), { duration: 1, keyframes: {
      '32%': { xPercent: -26, yPercent: 23, scale: 1.35, opacity: .65 },
      '65%': { xPercent: 7, yPercent: -23, scale: .89, opacity: .35 },
      '100%': { xPercent: -21, yPercent: 9, scale: 1.2, opacity: .47 },
    } }, 0)
    .to(find('.aurora-teal'), { duration: 1, keyframes: {
      '28%': { xPercent: 17, yPercent: -22, scale: 1.28, opacity: .7 },
      '62%': { xPercent: -15, yPercent: 24, scale: 1.45, opacity: .55 },
      '100%': { xPercent: 13, yPercent: 3, scale: 1, opacity: .49 },
    } }, 0)
    .to(find('.aurora-cyan'), { duration: 1, keyframes: {
      '25%': { xPercent: -13, yPercent: 18, scale: 1, opacity: .3 },
      '56%': { xPercent: -46, yPercent: 4, scale: 1.33, opacity: .64 },
      '100%': { xPercent: -8, yPercent: -13, scale: .96, opacity: .28 },
    } }, 0)
    .to(find('.aurora-gold'), { duration: 1, keyframes: {
      '37%': { xPercent: 20, yPercent: 14, opacity: .13 },
      '78%': { xPercent: -9, yPercent: -18, scale: 1.45, opacity: .6 },
      '100%': { xPercent: 19, yPercent: 6, scale: .86, opacity: .17 },
    } }, 0)
    .to(find('.scene-orb-depth-near'), { duration: 1, xPercent: -91, yPercent: -117, rotate: 120, scale: 1.45 }, 0)
    .to(find('.scene-orb-depth-far'), { duration: 1, xPercent: 160, yPercent: 197, rotate: -130, scale: .8 }, 0)
    .to(find('.scene-dust'), { duration: 1, xPercent: 13, yPercent: -9, opacity: .44 }, 0)
    .fromTo(find('.landing-progress i'), { scaleX: 0 }, { scaleX: 1, duration: 1 }, 0);

  return () => frame.removeAttribute('data-compact');
}

function playOpening(element: HTMLElement) {
  const select = gsap.utils.selector(element);
  const opening = element.querySelector<HTMLElement>('.cinema-preloader')!;
  const counter = opening.querySelector<HTMLElement>('.preload-count')!;
  const meter = opening.querySelector<HTMLElement>('.preload-meter')!;
  const art = element.querySelector<HTMLImageElement>('.hero-sculpture')!;
  const homeEntry = !location.hash || /^#\/?beranda$/.test(location.hash);
  const firstVisit = claimIntro();
  if (!homeEntry) return;

  const font = '600 1em "Space Grotesk Variable"';
  const pending: Promise<unknown>[] = [];
  if (!art.complete) pending.push(art.decode());
  if (!document.fonts.check(font)) pending.push(document.fonts.load(font));
  const showOpening = firstVisit && pending.length > 0;
  const timeline = gsap.timeline({ paused: true });
  let alive = true;

  if (showOpening) {
    gsap.set(opening, { visibility: 'visible', clipPath: 'inset(0% 0% 0% 0% round 0% 0% 0% 0%)' });
    gsap.from(select('.preload-core .split-letter'), { yPercent: 110, duration: .4, stagger: .024, ease: 'power3.out' });
    gsap.from(select('.preload-emblem'), { opacity: 0, scale: .82, duration: .35 });
    timeline.to(opening, {
      clipPath: 'inset(0% 0% 100% 0% round 0% 0% 37% 37%)', duration: .48, ease: 'power2.inOut',
    }, 0).set(opening, { visibility: 'hidden' });
  }
  const start = showOpening ? .13 : 0;
  timeline.from(select('.hero-sculpture'), { yPercent: 8, opacity: .35, duration: .98, ease: 'power3.out' }, start)
    .from(select('.hero-copy .split-letter'), { yPercent: 114, duration: .69, stagger: .019, ease: 'power3.out' }, start + .06)
    .from(select('.hero-kicker, .hero-description, .cinema-actions'), { y: 14, opacity: .63, duration: .46, stagger: .08 }, start + .18);

  const skip = () => timeline.progress(1);
  const skipScroll = () => { if (window.scrollY > 100) skip(); };
  window.addEventListener('pointerdown', skip, { passive: true });
  window.addEventListener('keydown', skip);
  window.addEventListener('scroll', skipScroll, { passive: true });

  if (showOpening) {
    let loaded = 2 - pending.length;
    const reflect = () => {
      const ratio = loaded / 2;
      counter.textContent = Math.round(ratio * 100) + '%';
      meter.style.setProperty('--loaded', String(ratio));
    };
    reflect();
    for (const work of pending) {
      void work.catch(() => undefined).then(() => {
        if (!alive) return;
        loaded++;
        reflect();
        if (loaded === 2 && timeline.progress() < 1) timeline.play();
      });
    }
  } else timeline.play();

  skipScroll();
  return () => {
    alive = false;
    window.removeEventListener('pointerdown', skip);
    window.removeEventListener('keydown', skip);
    window.removeEventListener('scroll', skipScroll);
    counter.textContent = '0%';
    meter.style.removeProperty('--loaded');
  };
}

function choreographSections(element: HTMLElement) {
  const select = gsap.utils.selector(element);
  const one = (selector: string) => select(selector)[0];
  const hero = one('.cinema-hero');
  const intro = one('.cinema-intro');
  const architecture = one('.cinema-architecture');
  const process = one('.cinema-process');
  const finale = one('.cinema-finale');

  gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: {
    trigger: hero, start: 'top top', end: 'bottom top', scrub: .38,
  } })
    .to(select('.hero-copy'), { yPercent: -15, scale: .96 }, 0)
    .to(select('.hero-type-back'), { xPercent: -19, yPercent: 11, scale: 1.16 }, 0)
    .to(select('.hero-orbit-depth'), { rotation: -14, yPercent: -17, scale: 1.22 }, 0)
    .to(select('.hero-emission'), { scale: 1.27, xPercent: -12, opacity: .4 }, 0)
    .to(select('.hero-figure-depth'), { xPercent: 8, yPercent: -17, rotate: 7, scale: 1.21 }, 0)
    .to(select('.hero-foreground'), { xPercent: -12, yPercent: -18, scale: 1.45 }, 0);

  gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: {
    trigger: intro, start: 'top 89%', end: 'top 31%', scrub: .52,
  } })
    .fromTo(select('.intro-title .split-word'), { yPercent: 27, clipPath: 'inset(0 0 38% 0)' },
      { yPercent: 0, clipPath: 'inset(0 0 0 0)', stagger: .11 }, 0)
    .fromTo(select('.intro-copy'), { xPercent: 8 }, { xPercent: 0 }, .08);

  gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: {
    trigger: architecture, start: 'top 88%', end: 'bottom 35%', scrub: .55,
  } })
    .fromTo(select('.network-stage'), { rotateX: 9, rotateY: -8, scale: .91, clipPath: 'inset(5% 9% round 26px)' },
      { rotateX: 0, rotateY: 0, scale: 1, clipPath: 'inset(0% round 26px)' }, 0)
    .fromTo(select('.network-edge'), { strokeDashoffset: 1, opacity: .12 }, { strokeDashoffset: 0, opacity: .75, stagger: .019 }, 0)
    .fromTo(select('.network-speck'), { scale: .23, opacity: .2, transformOrigin: 'center' },
      { scale: 1, opacity: .85, stagger: .013 }, .11)
    .fromTo(select('.network-light'), { scale: .65, opacity: .32 }, { scale: 1.34, opacity: .86 }, .18);

  gsap.timeline({ scrollTrigger: { trigger: process, start: 'top 72%', end: 'bottom 58%', scrub: .38 } })
    .fromTo(select('.process-line'), { scaleX: 0 }, { scaleX: 1, ease: 'none' }, 0)
    .fromTo(select('.workflow-icon'), { rotate: -18, y: 15 }, { rotate: 0, y: 0, stagger: .12 }, 0);

  gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: {
    trigger: finale, start: 'top 93%', end: 'top 19%', scrub: .48,
  } })
    .fromTo(select('.finale-orbit'), { scale: .48, rotate: -12, opacity: .12 }, { scale: 1, rotate: -25, opacity: .75 }, 0)
    .fromTo(select('.finale-copy .split-word'), { yPercent: 32, clipPath: 'inset(0 0 56% 0)' },
      { yPercent: 0, clipPath: 'inset(0)', stagger: .045 }, .14)
    .fromTo(select('.finale-rule'), { scaleX: .045 }, { scaleX: 1 }, .24);
}

export function useCinematicTimeline(root: RefObject<HTMLDivElement | null>) {
  useLayoutEffect(() => {
    const element = root.current;
    const frame = element?.closest<HTMLElement>('.app-frame');
    if (!element || !frame) return;
    const media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => animateEnvironment(element, frame), element);
    media.add(cinematicDesktop, () => {
      const resetOpening = playOpening(element);
      choreographSections(element);
      const scene = element.querySelector<HTMLElement>('.liquid-scene')!;
      let pending: number | undefined;
      let x = 0;
      let y = 0;
      const follow = (event: PointerEvent) => {
        if (event.pointerType !== 'mouse') return;
        x = event.clientX / innerWidth - .5;
        y = event.clientY / innerHeight - .5;
        pending ??= requestAnimationFrame(() => {
          scene.style.setProperty('--scene-x', x.toFixed(3));
          scene.style.setProperty('--scene-y', y.toFixed(3));
          pending = undefined;
        });
      };
      window.addEventListener('pointermove', follow, { passive: true });
      return () => {
        resetOpening?.();
        window.removeEventListener('pointermove', follow);
        if (pending !== undefined) cancelAnimationFrame(pending);
        scene.style.removeProperty('--scene-x');
        scene.style.removeProperty('--scene-y');
      };
    }, element);

    return () => media.revert();
  }, [root]);
}

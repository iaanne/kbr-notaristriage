import { useEffect, useRef } from 'react';
import type { AnchorHTMLAttributes, PointerEvent, ReactNode } from 'react';
import { m, useReducedMotion, useSpring } from 'motion/react';
import { ArrowRight, Landmark } from 'lucide-react';

export const cinematicDesktop = '(min-width: 961px) and (min-height: 560px) and (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)';
let introSeen = false;

export function claimIntro() {
  if (introSeen) return false;
  introSeen = true;
  try {
    const seen = sessionStorage.getItem('notexpert:intro');
    sessionStorage.setItem('notexpert:intro', '1');
    return !seen;
  } catch {
    return true;
  }
}

export function SplitWords({ children }: { children: string }) {
  return <span className="split-line" aria-hidden="true">{children.split(' ').map((word, index) =>
    <span className="split-word" key={index}><span className="split-letters">
      {Array.from(word).map((letter, i) => <span className="split-letter" key={i}>{letter}</span>)}
    </span></span>,
  )}</span>;
}

export function CinematicPreloader() {
  return <div className="cinema-preloader" aria-hidden="true">
    <div className="preload-core">
      <Landmark className="preload-emblem" size={34} />
      <p><SplitWords>NOTEXPERT</SplitWords></p>
      <div className="preload-track"><div className="preload-meter" /></div>
      <span className="preload-count">0%</span>
    </div>
  </div>;
}

type MagneticLinkProps = AnchorHTMLAttributes<HTMLAnchorElement> & {
  children: ReactNode;
  arrow?: boolean;
};

export function MagneticLink({ children, arrow = true, className = '', ...props }: MagneticLinkProps) {
  const reduce = useReducedMotion();
  const spring = { stiffness: 285, damping: 24, mass: .45 };
  const x = useSpring(0, spring);
  const y = useSpring(0, spring);
  function move(event: PointerEvent<HTMLAnchorElement>) {
    if (reduce || event.pointerType !== 'mouse' || !matchMedia(cinematicDesktop).matches) return;
    const box = event.currentTarget.getBoundingClientRect();
    x.set((event.clientX - box.left - box.width / 2) * .15);
    y.set((event.clientY - box.top - box.height / 2) * .22);
  }
  function reset() {
    x.set(0);
    y.set(0);
  }
  return <a {...props} className={'magnetic-link ' + className} data-cinema-cursor="action"
    onPointerMove={move} onPointerLeave={reset} onBlur={reset}>
    <m.span className="magnetic-content" style={reduce ? undefined : { x, y }}>
      {children}{arrow && <ArrowRight size={19} aria-hidden="true" />}
    </m.span>
  </a>;
}

export function CustomCursor() {
  const ref = useRef<HTMLDivElement>(null);
  const spring = { stiffness: 450, damping: 36, mass: .35 };
  const x = useSpring(-100, spring);
  const y = useSpring(-100, spring);

  useEffect(() => {
    const cursor = ref.current;
    if (!cursor) return;
    const desktop = matchMedia(cinematicDesktop);
    const hide = () => { delete cursor.dataset.kind; };
    const move = (event: globalThis.PointerEvent) => {
      const kind = (event.target as Element).closest<HTMLElement>('[data-cinema-cursor]')?.dataset.cinemaCursor;
      if (event.pointerType !== 'mouse' || !kind) return hide();
      if (!cursor.dataset.kind) {
        x.jump(event.clientX);
        y.jump(event.clientY);
      }
      x.set(event.clientX);
      y.set(event.clientY);
      cursor.dataset.kind = kind;
    };
    const update = () => {
      window.removeEventListener('pointermove', move);
      if (desktop.matches) window.addEventListener('pointermove', move, { passive: true });
      hide();
    };
    desktop.addEventListener('change', update);
    window.addEventListener('blur', hide);
    window.addEventListener('scroll', hide, { passive: true });
    document.documentElement.addEventListener('pointerleave', hide);
    update();
    return () => {
      desktop.removeEventListener('change', update);
      window.removeEventListener('pointermove', move);
      window.removeEventListener('blur', hide);
      window.removeEventListener('scroll', hide);
      document.documentElement.removeEventListener('pointerleave', hide);
    };
  }, [x, y]);

  return <m.div ref={ref} className="cinema-cursor" style={{ x, y }} aria-hidden="true"><i /></m.div>;
}

export function PageCurtain({ page, home }: { page: string; home: boolean }) {
  const previous = useRef(home);
  const entered = useRef(false);
  const reduce = useReducedMotion();
  const crossesLanding = entered.current && previous.current !== home;
  useEffect(() => {
    previous.current = home;
    entered.current = true;
  }, [home]);

  if (!crossesLanding || reduce) return null;
  return <m.div key={page} aria-hidden="true" className="route-curtain"
    initial={{ clipPath: home ? 'ellipse(112% 110% at 58% 50%)' : 'ellipse(43% 100% at 0% 58%)', opacity: .67 }}
    animate={{ clipPath: home ? 'ellipse(0% 0% at 100% 0%)' : 'ellipse(0% 0% at 0% 58%)', opacity: 0, transitionEnd: { visibility: 'hidden' } }}
    transition={{ duration: .48, ease: [.22, 1, .36, 1] }} />;
}

export function moveDepth(event: PointerEvent<HTMLElement>) {
  if (event.pointerType !== 'mouse' || !matchMedia(cinematicDesktop).matches) return;
  const element = event.currentTarget;
  const rect = element.getBoundingClientRect();
  element.style.setProperty('--pointer-x', ((event.clientX - rect.left) / rect.width - .5).toFixed(3));
  element.style.setProperty('--pointer-y', ((event.clientY - rect.top) / rect.height - .5).toFixed(3));
}

export function resetDepth(event: PointerEvent<HTMLElement>) {
  event.currentTarget.style.removeProperty('--pointer-x');
  event.currentTarget.style.removeProperty('--pointer-y');
}

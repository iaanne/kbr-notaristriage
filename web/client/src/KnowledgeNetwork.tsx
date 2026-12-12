import { useEffect, useRef } from 'react';
import { moveDepth, resetDepth } from './MotionElements';

const nodes = [
  [56,165], [110,105], [128,224], [185,60], [191,153], [195,278],
  [263,99], [271,222], [325,169], [343,51], [357,286], [407,108],
  [432,197], [480,57], [490,271], [523,133], [561,224], [595,155],
] as const;
const edges = [
  [0,1], [0,2], [0,4], [1,3], [1,4], [2,4], [2,5], [3,6], [4,6], [4,7],
  [5,7], [6,8], [6,9], [7,8], [7,10], [8,9], [8,10], [8,11], [8,12],
  [9,11], [10,12], [10,14], [11,12], [11,13], [11,15], [12,14], [12,15],
  [12,16], [13,15], [14,16], [15,17], [16,17],
];
const pulses = [7, 12, 17, 18, 24, 30];
const specks = Array.from({ length: 28 }, (_, index) => ({
  x: 25 + (index * 107) % 600,
  y: 24 + (index * 59) % 278,
  radius: index % 4 === 0 ? 1.8 : .85,
}));

export function KnowledgeNetwork() {
  const stage = useRef<HTMLElement>(null);

  useEffect(() => {
    const element = stage.current;
    if (!element || !('IntersectionObserver' in window)) return;
    const observer = new IntersectionObserver(([entry]) => {
      element.toggleAttribute('data-network-visible', entry.isIntersecting);
    }, { threshold: .1 });
    observer.observe(element);
    return () => observer.disconnect();
  }, []);

  return <figure className="network-figure" ref={stage} onPointerMove={moveDepth} onPointerLeave={resetDepth}>
    <div className="network-stage glass-surface" aria-hidden="true">
      <div className="network-light" />
      <svg viewBox="0 0 650 340" className="network-diagram" focusable="false">
        <ellipse className="network-orbit" cx="325" cy="168" rx="290" ry="101" transform="rotate(-10 325 168)" />
        <ellipse className="network-orbit" cx="325" cy="168" rx="275" ry="126" transform="rotate(12 325 168)" />
        {edges.map(([a, b], i) => <line className="network-edge" key={i} pathLength={1}
          x1={nodes[a][0]} y1={nodes[a][1]} x2={nodes[b][0]} y2={nodes[b][1]} />)}
        {pulses.map((edge, i) => {
          const [a, b] = edges[edge];
          return <line className="network-pulse" key={edge} pathLength={1}
            x1={nodes[a][0]} y1={nodes[a][1]} x2={nodes[b][0]} y2={nodes[b][1]}
            style={{ animationDelay: (i * -.71) + 's' }} />;
        })}
        {specks.map(({ x, y, radius }, i) => <circle className="network-speck" key={i} cx={x} cy={y} r={radius} />)}
        {nodes.map(([x, y], i) => <g key={i}>
          {i % 3 === 2 && <circle className="network-node-ring" cx={x} cy={y} r={i === 8 ? 17 : 9} />}
          <circle className="network-node" cx={x} cy={y} r={i === 8 ? 5 : i % 3 === 2 ? 3 : 1.8} />
        </g>)}
      </svg>
    </div>
    <figcaption>
      <span>Ilustrasi alur penalaran</span>
      <ol aria-label="Tahap penalaran">
        <li><strong>OWL 2 DL</strong><span>Konsep dan fakta</span></li>
        <li><strong>SWRL</strong><span>Aturan</span></li>
        <li><strong>Pellet</strong><span>Penalaran</span></li>
        <li><strong>Hasil</strong><span>Status dan jejak aturan</span></li>
      </ol>
    </figcaption>
  </figure>;
}

const dust = Array.from({ length: 36 }, (_, index) => ({
  x: 24 + (index * 149) % 950,
  y: 20 + (index * 107) % 590,
  radius: index % 5 === 0 ? 1.6 : .7,
}));

export function AuroraScene() {
  return <div id="notexpert-aurora" className="liquid-scene" aria-hidden="true">
    <div className="scene-palette">
      <i className="scene-wash wash-forest" />
      <i className="scene-wash wash-teal" />
      <i className="scene-wash wash-cyan" />
      <i className="scene-wash wash-gold" />
    </div>
    <div className="scene-mesh">
      <i className="aurora aurora-emerald"><i /></i>
      <i className="aurora aurora-teal"><i /></i>
      <i className="aurora aurora-cyan"><i /></i>
      <i className="aurora aurora-gold"><i /></i>
    </div>
    <div className="scene-ribbon-depth">
      <svg className="glass-ribbon" viewBox="0 0 960 660" focusable="false">
        <defs>
          <linearGradient id="ribbon-material" x1="4%" y1="9%" x2="91%" y2="84%">
            <stop stopColor="#e8d5aa" stopOpacity=".24" />
            <stop offset=".22" stopColor="#d5fff3" stopOpacity=".65" />
            <stop offset=".41" stopColor="#42ceb0" stopOpacity=".12" />
            <stop offset=".58" stopColor="#4cecf7" stopOpacity=".43" />
            <stop offset=".75" stopColor="#d6fff6" stopOpacity=".76" />
            <stop offset="1" stopColor="#c7f9fa" stopOpacity=".1" />
          </linearGradient>
          <linearGradient id="ribbon-edge" x1="8%" y1="3%" x2="75%" y2="100%">
            <stop stopColor="#b8fff3" stopOpacity=".04" />
            <stop offset=".25" stopColor="#cafff2" />
            <stop offset=".55" stopColor="#87e8ef" stopOpacity=".28" />
            <stop offset=".83" stopColor="#f1ddae" stopOpacity=".86" />
            <stop offset="1" stopColor="#b9faf4" stopOpacity=".15" />
          </linearGradient>
          <linearGradient id="ribbon-fold" x1="6%" y1="5%" x2="88%" y2="90%">
            <stop stopColor="#d9fff9" stopOpacity=".08" />
            <stop offset=".42" stopColor="#083e42" stopOpacity=".7" />
            <stop offset=".78" stopColor="#76f0dd" stopOpacity=".46" />
            <stop offset="1" stopColor="#e2fff8" stopOpacity=".08" />
          </linearGradient>
        </defs>
        <path fill="url(#ribbon-material)" stroke="url(#ribbon-edge)" strokeWidth="2"
          d="M-28 571C130 636 349 597 325 484C300 380 387 312 582 324C724 333 852 280 780 198C714 124 555 162 485 119C408 71 494 39 644 59C827 83 913 39 973-47L1027 9C927 130 782 120 626 105C519 95 490 116 561 143C643 174 777 133 847 215C943 328 760 393 602 385C451 377 373 424 396 517C426 635 171 697-37 629Z" />
        <path fill="url(#ribbon-fold)"
          d="M-24 597C151 667 389 607 359 494C330 403 430 351 600 355C756 361 901 307 818 217C748 141 610 166 540 141C456 111 492 78 626 105C797 133 943 121 1027 9C922 143 759 95 624 92C501 89 471 115 554 148C639 180 770 145 836 223C924 333 767 379 600 369C428 359 345 413 377 511C408 613 207 682-24 608Z" />
        <path fill="none" stroke="url(#ribbon-edge)" strokeWidth="1.5"
          d="M-43 607C170 669 391 599 363 499C336 406 429 352 598 362C761 370 911 315 827 224C753 148 628 176 551 144C470 110 494 83 628 99C806 119 931 89 1013-8" />
      </svg>
    </div>
    <div className="scene-orb-depth scene-orb-depth-near"><i className="scene-orb" /></div>
    <div className="scene-orb-depth scene-orb-depth-far"><i className="scene-orb" /></div>
    <svg className="scene-dust" viewBox="0 0 1000 630" preserveAspectRatio="xMidYMid slice" focusable="false">
      {dust.map(({ x, y, radius }, index) => <circle key={index} cx={x} cy={y} r={radius} />)}
    </svg>
    <div className="scene-spotlight" />
    <div className="scene-grain" />
  </div>;
}

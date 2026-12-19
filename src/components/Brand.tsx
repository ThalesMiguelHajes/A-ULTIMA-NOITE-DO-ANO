/** Marca original da Pousada Vale do Cedro: araucária estilizada. */
export function AraucariaMark({ size = 48, color = 'currentColor', accent = '#D1B57B' }: { size?: number; color?: string; accent?: string }) {
  return (
    <svg width={size} height={size} viewBox="0 0 64 64" aria-hidden="true">
      <circle cx="32" cy="32" r="30" fill="none" stroke={accent} strokeWidth="1.5" />
      <path d="M32 50 V20" stroke={color} strokeWidth="2.4" strokeLinecap="round" />
      <path d="M32 20 C24 18 16 21 12 26 M32 20 C40 18 48 21 52 26" stroke={color} strokeWidth="2.2" fill="none" strokeLinecap="round" />
      <path d="M32 27 C25 25.5 19 28 15.5 32 M32 27 C39 25.5 45 28 48.5 32" stroke={color} strokeWidth="2" fill="none" strokeLinecap="round" />
      <path d="M32 34 C27 33 22.5 35 20 38 M32 34 C37 33 41.5 35 44 38" stroke={color} strokeWidth="1.8" fill="none" strokeLinecap="round" />
      <path d="M12 26 l-2 2 M52 26 l2 2 M15.5 32 l-2 1.5 M48.5 32 l2 1.5" stroke={color} strokeWidth="1.6" strokeLinecap="round" />
      <path d="M16 51 Q32 46 48 51" stroke={accent} strokeWidth="1.6" fill="none" strokeLinecap="round" />
    </svg>
  );
}

export function BrandLockup({ light = false, small = false }: { light?: boolean; small?: boolean }) {
  return (
    <div className={`brand ${light ? 'brand-light' : ''} ${small ? 'brand-small' : ''}`}>
      <AraucariaMark size={small ? 34 : 56} />
      <div>
        <div className="brand-name">Vale do Cedro</div>
        <div className="brand-sub">Pousada · Urubici · SC</div>
      </div>
    </div>
  );
}

/** Ilustração vetorial do vale (substitui fotografia enquanto não houver imagem). */
export function ValleyIllustration({ altered = 0, className = '' }: { altered?: number; className?: string }) {
  const tree = (x: number, y: number, s: number, k: number) => (
    <g key={k} transform={`translate(${x} ${y}) scale(${s})`} opacity={altered >= 4 && k % 3 === 0 ? 0.35 : 1}>
      <path d="M0 0 V-40" stroke="#1c2b23" strokeWidth="2.5" />
      <path d="M0 -40 C-10 -42 -20 -38 -24 -32 M0 -40 C10 -42 20 -38 24 -32 M0 -32 C-8 -34 -15 -30 -18 -26 M0 -32 C8 -34 15 -30 18 -26" stroke="#1c2b23" strokeWidth="3" fill="none" strokeLinecap="round" />
    </g>
  );
  return (
    <svg className={className} viewBox="0 0 400 200" preserveAspectRatio="xMidYMid slice" role="img" aria-label="Vale com araucárias e neblina">
      <defs>
        <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor={altered >= 5 ? '#1a1320' : '#9fb0a6'} />
          <stop offset="1" stopColor={altered >= 5 ? '#2c2233' : '#dfe3da'} />
        </linearGradient>
        <linearGradient id="fog" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#f5efe3" stopOpacity="0" />
          <stop offset="1" stopColor="#f5efe3" stopOpacity="0.85" />
        </linearGradient>
      </defs>
      <rect width="400" height="200" fill="url(#sky)" />
      {altered >= 3 && <circle cx="300" cy="50" r={altered >= 5 ? 60 : 22} fill="#e8e2d0" opacity="0.6" />}
      <path d="M0 120 L60 70 L110 105 L170 55 L240 110 L300 65 L360 100 L400 80 V200 H0Z" fill="#6f8378" />
      <path d="M0 140 L80 100 L150 130 L220 95 L290 135 L350 110 L400 125 V200 H0Z" fill="#4b5f53" />
      <rect y="110" width="400" height="60" fill="url(#fog)" />
      <path d="M0 170 Q200 150 400 172 V200 H0Z" fill="#2f4238" />
      {[30, 70, 115, 160, 250, 300, 345, 385].map((x, i) => tree(x, 178 - (i % 3) * 6, 0.9 + (i % 2) * 0.3, i))}
      <g transform="translate(205 168)">
        <rect x="-18" y="-16" width="36" height="16" fill="#5a4636" />
        <path d="M-22 -16 L0 -30 L22 -16Z" fill="#332b24" />
        <rect x="-4" y="-10" width="8" height="10" fill={altered >= 4 ? '#222' : '#e9c46a'} opacity="0.9" />
      </g>
      {altered >= 2 && <g transform="translate(120 160)" opacity="0.55"><circle r="5" fill="#1c1c1c" /><path d="M0 5 V22" stroke="#1c1c1c" strokeWidth="3" /></g>}
    </svg>
  );
}

// Illustrations vectorielles du contexte (opérateur télécom, clients, radar de risque).
// Dessinées pour le projet : aucune image externe, pas de droits à gérer.

function Person({ x, y, r = 18, ring, fill = "#1e2a45", glyph = "#e2e8f0" }: { x: number; y: number; r?: number; ring: string; fill?: string; glyph?: string }) {
  const s = r / 18;
  return (
    <g transform={`translate(${x} ${y})`}>
      <circle r={r} fill={fill} stroke={ring} strokeWidth={2.5} />
      <circle cy={-4 * s} r={5.2 * s} fill={glyph} />
      <path d={`M ${-9 * s} ${10 * s} a ${9 * s} ${8 * s} 0 0 1 ${18 * s} 0`} fill={glyph} />
    </g>
  );
}

function Ping({ x, y, color }: { x: number; y: number; color: string }) {
  return <circle cx={x} cy={y} r={20} fill="none" stroke={color} strokeWidth={2} className="animate-ping-soft" />;
}

/** Grande illustration de l'accueil : radar de churn au-dessus d'un réseau d'abonnés. */
export function HeroIllustration({ className }: { className?: string }) {
  const cx = 250;
  const cy = 200;
  const nodes = [
    { x: 250, y: 58, c: "#34d399" },
    { x: 372, y: 118, c: "#fb7185", risk: true },
    { x: 398, y: 248, c: "#818cf8" },
    { x: 318, y: 334, c: "#34d399" },
    { x: 166, y: 338, c: "#fbbf24" },
    { x: 104, y: 220, c: "#fb7185", risk: true },
    { x: 140, y: 108, c: "#818cf8" },
    { x: 326, y: 196, c: "#34d399", small: true },
    { x: 196, y: 262, c: "#818cf8", small: true },
  ];
  return (
    <svg viewBox="0 0 500 400" className={className} role="img" aria-label="Radar détectant les abonnés à risque dans le réseau">
      <defs>
        <radialGradient id="h-glow" cx="50%" cy="50%" r="50%">
          <stop offset="0" stopColor="#6366f1" stopOpacity="0.45" />
          <stop offset="1" stopColor="#6366f1" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="h-sweep" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#a5b4fc" stopOpacity="0" />
          <stop offset="1" stopColor="#a5b4fc" stopOpacity="0.45" />
        </linearGradient>
        <linearGradient id="h-tower" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#c7d2fe" />
          <stop offset="1" stopColor="#6366f1" />
        </linearGradient>
        <filter id="h-shadow" x="-30%" y="-30%" width="160%" height="160%">
          <feDropShadow dx="0" dy="8" stdDeviation="10" floodColor="#020617" floodOpacity="0.45" />
        </filter>
      </defs>

      <circle cx={cx} cy={cy} r={190} fill="url(#h-glow)" />
      {[60, 110, 160].map((r) => (
        <circle key={r} cx={cx} cy={cy} r={r} fill="none" stroke="#c7d2fe" strokeOpacity={0.16} strokeDasharray="3 6" />
      ))}
      <line x1={cx - 175} y1={cy} x2={cx + 175} y2={cy} stroke="#c7d2fe" strokeOpacity={0.08} />
      <line x1={cx} y1={cy - 175} x2={cx} y2={cy + 175} stroke="#c7d2fe" strokeOpacity={0.08} />

      {/* Balayage du radar */}
      <g className="animate-sweep">
        <circle cx={cx} cy={cy} r={160} fill="none" />
        <path d={`M ${cx} ${cy} L ${cx + 160} ${cy} A 160 160 0 0 0 ${cx + 160 * Math.cos(0.9)} ${cy - 160 * Math.sin(0.9)} Z`} fill="url(#h-sweep)" />
        <line x1={cx} y1={cy} x2={cx + 160} y2={cy} stroke="#c7d2fe" strokeOpacity={0.7} strokeWidth={1.5} />
      </g>

      {/* Liens du réseau */}
      {nodes.map((n, i) => (
        <line key={i} x1={cx} y1={cy} x2={n.x} y2={n.y} stroke={n.risk ? "#fb7185" : "#818cf8"} strokeOpacity={n.risk ? 0.5 : 0.18} strokeDasharray={n.risk ? "4 4" : undefined} />
      ))}

      {/* Antenne relais */}
      <g transform={`translate(${cx} ${cy})`}>
        <circle r={30} fill="#0b1220" stroke="#6366f1" strokeOpacity={0.6} strokeWidth={1.5} />
        <path d="M -9 16 L 0 -14 L 9 16 M -6 6 L 6 6 M -4 -2 L 4 -2" stroke="url(#h-tower)" strokeWidth={2.4} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <circle cy={-16} r={3} fill="#e0e7ff" />
        <path d="M -12 -24 a 14 14 0 0 1 24 0 M -18 -30 a 22 22 0 0 1 36 0" stroke="#a5b4fc" strokeWidth={2} fill="none" strokeLinecap="round" opacity={0.8} />
      </g>

      {/* Abonnés */}
      {nodes.map((n, i) => (
        <g key={i}>
          {n.risk && <Ping x={n.x} y={n.y} color={n.c} />}
          <Person x={n.x} y={n.y} r={n.small ? 11 : 18} ring={n.c} />
        </g>
      ))}

      {/* Carte flottante : alerte */}
      <g className="animate-float" filter="url(#h-shadow)">
        <rect x={350} y={36} width={142} height={56} rx={12} fill="#ffffff" />
        <circle cx={370} cy={56} r={9} fill="#ffe4e6" />
        <path d="M 370 51 v 6 M 370 60.5 v 0.5" stroke="#e11d48" strokeWidth={2.2} strokeLinecap="round" />
        <text x={386} y={54} fontSize={10.5} fontWeight={600} fill="#0f172a">Risque critique</text>
        <text x={386} y={68} fontSize={9.5} fill="#64748b">Contrat mensuel · fibre</text>
        <rect x={362} y={77} width={118} height={5} rx={2.5} fill="#f1f5f9" />
        <rect x={362} y={77} width={108} height={5} rx={2.5} fill="#e11d48" />
      </g>

      {/* Carte flottante : action réussie */}
      <g className="animate-float" style={{ animationDelay: "-2.5s" }} filter="url(#h-shadow)">
        <rect x={8} y={300} width={150} height={48} rx={12} fill="#ffffff" />
        <circle cx={30} cy={324} r={10} fill="#d1fae5" />
        <path d="M 25 324 l 3.5 3.5 l 6.5 -7" stroke="#059669" strokeWidth={2.2} fill="none" strokeLinecap="round" strokeLinejoin="round" />
        <text x={48} y={320} fontSize={10.5} fontWeight={600} fill="#0f172a">Offre 1 an acceptée</text>
        <text x={48} y={334} fontSize={9.5} fill="#64748b">Risque −38 points</text>
      </g>
    </svg>
  );
}

/** En-tête « Analyse client » : fiche abonné et jauge. */
export function SpotClient({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 220 150" className={className} aria-hidden>
      <defs>
        <linearGradient id="sc-card" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="1" stopColor="#eef2ff" />
        </linearGradient>
      </defs>
      <circle cx={150} cy={70} r={62} fill="#e0e7ff" opacity={0.6} />
      <rect x={28} y={26} width={132} height={100} rx={14} fill="url(#sc-card)" stroke="#c7d2fe" />
      <Person x={58} y={58} r={16} ring="#6366f1" fill="#4f46e5" glyph="#e0e7ff" />
      <rect x={82} y={48} width={60} height={7} rx={3.5} fill="#1e293b" />
      <rect x={82} y={61} width={42} height={6} rx={3} fill="#cbd5e1" />
      {[0, 1, 2].map((i) => (
        <g key={i}>
          <rect x={44} y={86 + i * 12} width={52} height={6} rx={3} fill="#e2e8f0" />
          <rect x={102} y={86 + i * 12} width={[38, 26, 44][i]} height={6} rx={3} fill={["#a5b4fc", "#fda4af", "#a5b4fc"][i]} />
        </g>
      ))}
      <g transform="translate(168 102)"><g className="animate-float">
        <circle r={30} fill="#fff" stroke="#e2e8f0" />
        <path d="M -20 6 A 20 20 0 0 1 20 6" fill="none" stroke="#f1f5f9" strokeWidth={6} strokeLinecap="round" />
        <path d="M -20 6 A 20 20 0 0 1 14 -8" fill="none" stroke="#f97316" strokeWidth={6} strokeLinecap="round" />
        <text y={14} textAnchor="middle" fontSize={11} fontWeight={700} fill="#0f172a">72</text>
      </g></g>
    </svg>
  );
}

/** En-tête « Portefeuille » : file de clients priorisés. */
export function SpotPortfolio({ className }: { className?: string }) {
  const rows = [
    { c: "#e11d48", w: 70 },
    { c: "#f97316", w: 56 },
    { c: "#f59e0b", w: 40 },
    { c: "#10b981", w: 22 },
  ];
  return (
    <svg viewBox="0 0 220 150" className={className} aria-hidden>
      <circle cx={70} cy={80} r={62} fill="#e0e7ff" opacity={0.6} />
      <rect x={34} y={18} width={150} height={118} rx={14} fill="#fff" stroke="#c7d2fe" />
      {rows.map((r, i) => (
        <g key={i} transform={`translate(0 ${i * 26})`}>
          <Person x={56} y={40} r={9} ring={r.c} fill="#eef2ff" glyph="#6366f1" />
          <rect x={72} y={34} width={40} height={5} rx={2.5} fill="#334155" />
          <rect x={72} y={43} width={26} height={4} rx={2} fill="#cbd5e1" />
          <rect x={120} y={37} width={52} height={6} rx={3} fill="#f1f5f9" />
          <rect x={120} y={37} width={(52 * r.w) / 70} height={6} rx={3} fill={r.c} />
        </g>
      ))}
      <g transform="translate(178 22)"><g className="animate-float">
        <circle r={16} fill="#4f46e5" />
        <path d="M -6 -1 h 12 M -6 -1 l 4 -4 M -6 -1 l 4 4" stroke="#fff" strokeWidth={2} fill="none" strokeLinecap="round" transform="rotate(90)" />
      </g></g>
    </svg>
  );
}

/** En-tête « Modèle » : courbe ROC et arbre de décision. */
export function SpotModel({ className }: { className?: string }) {
  return (
    <svg viewBox="0 0 220 150" className={className} aria-hidden>
      <circle cx={140} cy={72} r={62} fill="#e0e7ff" opacity={0.6} />
      <rect x={24} y={22} width={120} height={104} rx={14} fill="#fff" stroke="#c7d2fe" />
      <path d="M 40 110 L 40 38 M 40 110 L 130 110" stroke="#cbd5e1" strokeWidth={1.5} />
      <path d="M 40 110 L 130 38" stroke="#cbd5e1" strokeDasharray="3 4" />
      <path d="M 40 110 C 46 64, 70 48, 130 40" stroke="#4f46e5" strokeWidth={3} fill="none" strokeLinecap="round" />
      <path d="M 40 110 C 50 72, 76 56, 130 44" stroke="#a5b4fc" strokeWidth={2} fill="none" strokeLinecap="round" />
      <g transform="translate(166 86)"><g className="animate-float">
        <rect x={-36} y={-44} width={72} height={88} rx={14} fill="#fff" stroke="#e2e8f0" />
        <circle cy={-26} r={7} fill="#4f46e5" />
        <path d="M 0 -19 L -16 -2 M 0 -19 L 16 -2 M -16 6 L -24 22 M -16 6 L -8 22 M 16 6 L 24 22" stroke="#94a3b8" strokeWidth={1.6} />
        <circle cx={-16} cy={2} r={5.5} fill="#818cf8" />
        <circle cx={16} cy={2} r={5.5} fill="#10b981" />
        {[-24, -8, 24].map((x, i) => (
          <circle key={x} cx={x} cy={26} r={4.5} fill={["#e11d48", "#10b981", "#10b981"][i]} />
        ))}
      </g></g>
    </svg>
  );
}

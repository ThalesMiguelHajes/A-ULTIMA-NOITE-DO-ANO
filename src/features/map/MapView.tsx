import { useEffect, useRef, useState, type ReactNode } from 'react';
import { Maximize2, Minus, Plus } from 'lucide-react';
import type { MapLocation } from '../../types';

export interface MapToken { id: string; label: string; short: string; color: string; x: number; y: number; npc?: boolean; dim?: boolean }

/** Em qual local (retângulo) um ponto cai. */
export function placeAt(locations: MapLocation[], x: number, y: number): MapLocation | null {
  return locations.find((l) => x >= l.x - 8 && x <= l.x + l.w + 8 && y >= l.y - 8 && y <= l.y + l.h + 8) ?? null;
}

/** Planta vetorial com zoom e arraste (toque, mouse e botões). */
export function MapView({ locations, extraPaths = [], level = 0, onSelect, selected, renderDetail, master, tokens = [], onTokenDrop, hideLegend }: {
  tokens?: MapToken[];
  onTokenDrop?: (id: string, x: number, y: number) => void;
  hideLegend?: boolean;
  locations: MapLocation[];
  extraPaths?: { d: string }[];
  level?: number;
  onSelect?: (id: string) => void;
  selected?: string | null;
  renderDetail?: (loc: MapLocation) => ReactNode;
  master?: boolean;
}) {
  const [view, setView] = useState({ s: 1, x: 0, y: 0 });
  const [sel, setSel] = useState<string | null>(null);
  const current = selected !== undefined ? selected : sel;
  const pointers = useRef(new Map<number, { x: number; y: number }>());
  const last = useRef<{ dist?: number; cx: number; cy: number } | null>(null);
  const box = useRef<HTMLDivElement>(null);
  const svg = useRef<SVGSVGElement>(null);
  const [drag, setDrag] = useState<{ id: string; x: number; y: number } | null>(null);
  const toSvg = (cx: number, cy: number) => {
    const el = svg.current;
    const m = el?.getScreenCTM();
    if (!el || !m) return null;
    const pt = new DOMPoint(cx, cy).matrixTransform(m.inverse());
    return { x: Math.max(8, Math.min(992, pt.x)), y: Math.max(8, Math.min(692, pt.y)) };
  };

  const clampS = (s: number) => Math.min(4, Math.max(1, s));
  const zoom = (f: number) => setView((v) => ({ ...v, s: clampS(v.s * f) }));

  function pick(id: string) {
    setSel(id);
    onSelect?.(id);
  }

  function onDown(e: React.PointerEvent) {
    pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    last.current = null;
  }
  function onMove(e: React.PointerEvent) {
    if (!pointers.current.has(e.pointerId)) return;
    pointers.current.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const pts = [...pointers.current.values()];
    const cx = pts.reduce((a, p) => a + p.x, 0) / pts.length;
    const cy = pts.reduce((a, p) => a + p.y, 0) / pts.length;
    const dist = pts.length >= 2 ? Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y) : undefined;
    const prev = last.current;
    if (prev) {
      const w = box.current?.clientWidth ?? 1;
      const k = 1000 / w;
      setView((v) => {
        let s = v.s;
        if (dist && prev.dist) s = clampS(v.s * (dist / prev.dist));
        return { s, x: v.x + ((cx - prev.cx) * k) / v.s, y: v.y + ((cy - prev.cy) * k) / v.s };
      });
    }
    last.current = { dist, cx, cy };
  }
  function onUp(e: React.PointerEvent) {
    pointers.current.delete(e.pointerId);
    last.current = null;
  }

  const W = 1000;
  const H = 700;
  const vw = W / view.s;
  const vh = H / view.s;
  const vx = Math.min(W - vw, Math.max(0, (W - vw) / 2 - view.x));
  const vy = Math.min(H - vh, Math.max(0, (H - vh) / 2 - view.y));
  const selLoc = locations.find((l) => l.id === current);
  // Roda do mouse só dá zoom no mapa: listener nativo não passivo para a página não rolar junto.
  const zoomRef = useRef(zoom);
  zoomRef.current = zoom;
  useEffect(() => {
    const el = box.current;
    if (!el) return;
    const onWheel = (e: WheelEvent) => { e.preventDefault(); zoomRef.current(e.deltaY < 0 ? 1.15 : 1 / 1.15); };
    el.addEventListener('wheel', onWheel, { passive: false });
    return () => el.removeEventListener('wheel', onWheel);
  }, []);

  return (
    <div className={`map lvl-map-${level} ${master ? 'map-master' : ''}`}>
      <div
        className="map-box"
        ref={box}
        onPointerDown={onDown}
        onPointerMove={onMove}
        onPointerUp={onUp}
        onPointerCancel={onUp}
      >
        <svg ref={svg} viewBox={`${vx} ${vy} ${vw} ${vh}`} role="img" aria-label="Planta da pousada">
          <defs>
            <pattern id="grass" width="20" height="20" patternUnits="userSpaceOnUse">
              <rect width="20" height="20" fill="#dfe5d3" />
              <circle cx="4" cy="6" r="0.8" fill="#c3ceb4" />
              <circle cx="14" cy="15" r="0.8" fill="#c3ceb4" />
            </pattern>
          </defs>
          <rect width={W} height={H} fill="url(#grass)" />
          {/* estrada e caminhos */}
          <path d="M505 700 L505 520 C505 500 500 470 500 450" stroke="#c9b892" strokeWidth="22" fill="none" />
          <path d="M500 450 C560 400 700 560 755 565 M500 430 C620 380 760 480 805 490 M520 360 C650 360 800 420 840 414 M560 300 C680 300 820 340 850 336 M600 250 C700 250 800 270 835 259 M640 210 C700 200 760 190 795 184" stroke="#d8c9a6" strokeWidth="7" fill="none" strokeLinecap="round" />
          <path d="M440 420 C380 380 300 330 230 300 C200 260 190 220 175 205 M345 265 C360 240 420 200 470 190 M560 225 C520 250 480 240 470 190" stroke="#d8c9a6" strokeWidth="6" fill="none" strokeDasharray="2 8" strokeLinecap="round" />
          {extraPaths.map((p, i) => (
            <path key={i} d={p.d} stroke="#3b2f2f" strokeWidth="5" fill="none" strokeDasharray="6 6" opacity="0.7" className="extra-path" />
          ))}
          {/* árvores */}
          {Array.from({ length: 46 }, (_, i) => {
            const x = (i * 97) % 990;
            const y = (i * 61) % 690;
            const inside = locations.some((l) => x > l.x - 15 && x < l.x + l.w + 15 && y > l.y - 15 && y < l.y + l.h + 15);
            if (inside || (x > 430 && x < 560 && y > 330)) return null;
            return <circle key={i} cx={x} cy={y} r={level >= 4 && i % 3 === 0 ? 6 : 9} fill={level >= 4 && i % 3 === 0 ? '#8a7d6a' : '#6b8a6e'} opacity="0.65" />;
          })}
          {locations.map((l) => {
            const active = l.id === current;
            const cls = `map-loc ${l.hidden ? 'hidden-loc' : ''} ${active ? 'active' : ''}`;
            return (
              <g key={l.id} className={cls} onClick={() => pick(l.id)} role="button" tabIndex={0} aria-label={`${l.number}. ${l.name}`} onKeyDown={(e) => (e.key === 'Enter' || e.key === ' ') && pick(l.id)}>
                {l.shape === 'lake' ? (
                  <ellipse cx={l.x + l.w / 2} cy={l.y + l.h / 2} rx={l.w / 2} ry={l.h / 2} className="lake" />
                ) : l.shape === 'path' ? (
                  <rect x={l.x} y={l.y} width={l.w} height={l.h} rx="20" className="trail" />
                ) : (
                  <rect x={l.x} y={l.y} width={l.w} height={l.h} rx="6" />
                )}
                <text x={l.x + l.w / 2} y={l.y + l.h / 2 - 2} textAnchor="middle" className="loc-num">{l.number}</text>
                <text x={l.x + l.w / 2} y={l.y + l.h / 2 + 14} textAnchor="middle" className="loc-name">{l.name.length > 16 ? l.name.slice(0, 15) + '…' : l.name}</text>
              </g>
            );
          })}
          {tokens.map((t) => {
            const d = drag?.id === t.id ? drag : null;
            const x = d ? d.x : t.x;
            const y = d ? d.y : t.y;
            const draggable = !!onTokenDrop;
            return (
              <g key={t.id} className={`map-token ${t.npc ? 'npc' : ''} ${t.dim ? 'dim' : ''} ${d ? 'dragging' : ''}`} transform={`translate(${x} ${y})`}
                style={{ cursor: draggable ? 'grab' : 'default', touchAction: 'none' }}
                onPointerDown={draggable ? (e) => { e.stopPropagation(); (e.currentTarget as Element).setPointerCapture(e.pointerId); setDrag({ id: t.id, x: t.x, y: t.y }); } : undefined}
                onPointerMove={draggable ? (e) => { if (drag?.id !== t.id) return; e.stopPropagation(); const p = toSvg(e.clientX, e.clientY); if (p) setDrag({ id: t.id, ...p }); } : undefined}
                onPointerUp={draggable ? (e) => { if (drag?.id !== t.id) return; e.stopPropagation(); const fin = drag; setDrag(null); if (fin.x !== t.x || fin.y !== t.y) onTokenDrop!(t.id, fin.x, fin.y); } : undefined}
                onPointerCancel={() => setDrag(null)}>
                <title>{t.label}</title>
                <circle r={t.npc ? 17 : 22} fill={t.color} stroke="#111" strokeWidth="2" />
                <text y="6" textAnchor="middle" className="token-txt">{t.short}</text>
                <text y={t.npc ? 32 : 38} textAnchor="middle" className="token-name">{t.label.split(' ')[0]}</text>
              </g>
            );
          })}
          <g transform="translate(950 60)" className="compass">
            <circle r="22" />
            <path d="M0 -18 L6 0 L0 18 L-6 0Z" />
            <text y="-26" textAnchor="middle">N</text>
          </g>
        </svg>
        <div className="map-zoom">
          <button className="icon-btn" onClick={() => zoom(1.3)} aria-label="Ampliar"><Plus size={18} /></button>
          <button className="icon-btn" onClick={() => zoom(1 / 1.3)} aria-label="Reduzir"><Minus size={18} /></button>
          <button className="icon-btn" onClick={() => setView({ s: 1, x: 0, y: 0 })} aria-label="Ver mapa inteiro"><Maximize2 size={18} /></button>
        </div>
      </div>
      {selLoc && (
        <div className="map-detail">
          <p className="card-kicker">Local {selLoc.number}</p>
          <h2>{selLoc.name}</h2>
          <p>{selLoc.description}</p>
          {renderDetail?.(selLoc)}
        </div>
      )}
      {!selLoc && <p className="muted tiny">Toque em um local para ver a descrição.</p>}
      {!hideLegend && <ul className="map-legend">
        {locations.map((l) => (
          <li key={l.id}>
            <button className={`link-btn ${l.id === current ? 'active' : ''}`} onClick={() => pick(l.id)}>
              <strong>{l.number}</strong> {l.name}
            </button>
          </li>
        ))}
      </ul>}
    </div>
  );
}

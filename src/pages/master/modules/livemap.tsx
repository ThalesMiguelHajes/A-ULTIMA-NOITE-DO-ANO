// Mapa ao vivo: o mestre arrasta agentes e NPCs; cada jogador vê o próprio marcador no mapa dele.
import { useEffect, useMemo, useState } from 'react';
import { CheckCheck, Eye, EyeOff } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { MapView, placeAt, type MapToken } from '../../../features/map/MapView';
import { mapLocations } from '../../../content/shared/map';
import { moveToken, subscribeTokens, type TokenRow } from '../../../services/maptokens';
import { toast } from '../../../components/ui';

const loc = (id: string) => mapLocations.find((l) => l.id === id)!;
const at = (id: string, dx = 0, dy = 0) => { const l = loc(id); return { x: l.x + l.w / 2 + dx, y: l.y + l.h / 2 + dy }; };

// Posições sugeridas (retomada do ciclo 02). Só valem depois que você confirmar ou arrastar.
const PEOPLE: { id: string; label: string; short: string; color: string; npc?: boolean; start: { x: number; y: number } }[] = [
  { id: 'j1', label: 'Kaio Salles', short: 'KS', color: '#2f6fb3', start: at('L16', -20, 0) },
  { id: 'j3', label: 'Caio Henrique', short: 'CH', color: '#2e8b57', start: at('L09', -18, 0) },
  { id: 'j4', label: 'Agnes Andrade', short: 'AA', color: '#8e44ad', start: at('L09', 18, 0) },
  { id: 'j5', label: 'Kim Min-ho', short: 'KM', color: '#c0392b', start: at('L19', 0, 0) },
  { id: 'npc:Leroy Zuch', label: 'Leroy (NPC)', short: 'LZ', color: '#d35400', npc: true, start: at('L03', -30, 0) },
  { id: 'npc:Lívia Martins', label: 'Lívia', short: 'LM', color: '#d35400', npc: true, start: at('L03', 0, 0) },
  { id: 'npc:Osvaldo Ribeiro', label: 'Osvaldo', short: 'OR', color: '#d35400', npc: true, start: at('L03', 30, 0) },
  { id: 'npc:Helena Duarte', label: 'Helena', short: 'HD', color: '#d35400', npc: true, start: at('L02', 0, 0) },
  { id: 'npc:Gustavo Nogueira', label: 'Gustavo', short: 'GN', color: '#d35400', npc: true, start: at('L02', 30, 0) },
  { id: 'npc:Mauro Becker', label: 'Mauro', short: 'MB', color: '#d35400', npc: true, start: at('L19', 30, 0) },
  { id: 'npc:Beatriz Ribeiro', label: 'Beatriz', short: 'BR', color: '#d35400', npc: true, start: at('L04', 0, 0) },
];

export function LiveMapModule(ctx: MasterCtx) {
  const [rows, setRows] = useState<TokenRow[]>([]);
  const [err, setErr] = useState('');
  useEffect(() => subscribeTokens('mestre', (r, e) => { setRows(r); setErr(e ?? ''); }), []);
  const byId = useMemo(() => new Map(rows.map((r) => [r.id, r])), [rows]);

  const tokens: MapToken[] = PEOPLE.map((p) => {
    const r = byId.get(p.id);
    return { id: p.id, label: p.label, short: p.short, color: p.color, npc: p.npc, x: r?.x ?? p.start.x, y: r?.y ?? p.start.y, dim: !r };
  });

  async function drop(id: string, x: number, y: number) {
    const prev = byId.get(id);
    setRows((rs) => [...rs.filter((r) => r.id !== id), { id, x, y, visible: prev?.visible ?? true, updated_at: new Date().toISOString() }]);
    try {
      await moveToken(id, x, y, prev?.visible ?? true);
      const place = placeAt(mapLocations, x, y);
      const who = PEOPLE.find((p) => p.id === id)?.label ?? id;
      ctx.log(`${who} → ${place?.name ?? 'área externa'}`);
    } catch (e) { toast(e instanceof Error ? e.message : 'Falha ao mover', 'erro'); }
  }
  async function confirmAll() {
    const missing = tokens.filter((t) => t.dim);
    for (const t of missing) { try { await moveToken(t.id, t.x, t.y); } catch { /* segue */ } }
    toast(`${missing.length} posição(ões) confirmada(s).`, 'ok');
  }
  async function toggleVisible(id: string) {
    const r = byId.get(id);
    const t = tokens.find((x) => x.id === id)!;
    try { await moveToken(id, t.x, t.y, !(r?.visible ?? true)); } catch (e) { toast(e instanceof Error ? e.message : 'Falha', 'erro'); }
  }

  return (
    <div className="m-page">
      <h1 className="m-h1">Mapa ao vivo</h1>
      <p className="muted">Arraste os marcadores. Cada jogador vê <strong>só o próprio</strong> marcador no mapa dele, na hora. NPCs nunca aparecem para os jogadores. Marcadores apagados ainda não foram posicionados (só sugestão).</p>
      {err && <p className="warn-text">{err}</p>}
      <div className="livemap">
        <div className="livemap-map">
          <MapView locations={mapLocations} tokens={tokens} onTokenDrop={(id, x, y) => void drop(id, x, y)} master hideLegend />
        </div>
        <aside className="livemap-list m-card">
          <button className="m-tbtn gold" onClick={() => void confirmAll()} disabled={!tokens.some((t) => t.dim)}><CheckCheck size={14} /> Confirmar posições sugeridas</button>
          <ul>
            {tokens.map((t) => {
              const place = placeAt(mapLocations, t.x, t.y);
              const vis = byId.get(t.id)?.visible ?? true;
              return (
                <li key={t.id} className={t.dim ? 'muted' : ''}>
                  <span className="livemap-dot" style={{ background: t.color }}>{t.short}</span>
                  <span><strong>{t.label}</strong><br /><span className="tiny">{place?.name ?? 'área externa'}{t.dim ? ' · sugestão' : ''}</span></span>
                  {!t.npc && !t.dim && (
                    <button className="icon-btn" title={vis ? 'Jogador vê a própria posição — clique para esconder' : 'Escondido do jogador — clique para mostrar'} onClick={() => void toggleVisible(t.id)}>
                      {vis ? <Eye size={16} /> : <EyeOff size={16} />}
                    </button>
                  )}
                </li>
              );
            })}
          </ul>
        </aside>
      </div>
    </div>
  );
}

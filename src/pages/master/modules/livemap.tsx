// Mapa ao vivo: o mestre arrasta agentes e NPCs; cada jogador vê o próprio marcador no mapa dele.
import { useEffect, useMemo, useState } from 'react';
import { CheckCheck, Eye, EyeOff, RotateCcw } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { MapView, placeAt, type MapToken } from '../../../features/map/MapView';
import { mapLocations } from '../../../content/shared/map';
import { clearToken, moveToken, subscribeTokens, type TokenRow } from '../../../services/maptokens';
import { useNar } from '../narrative/useNar';
import { parseTime } from '../../../utils/time';
import { toast } from '../../../components/ui';
import { storage } from '../../../services/storage';

const loc = (id: string) => mapLocations.find((l) => l.id === id)!;
const at = (id: string, dx = 0, dy = 0) => { const l = loc(id); return { x: l.x + l.w / 2 + dx, y: l.y + l.h / 2 + dy }; };

// Posições sugeridas (retomada do ciclo 02). Só valem depois que você confirmar ou arrastar.
// Ambiente das rotinas → ponto no mapa.
const ENV_POINT: Record<string, { x: number; y: number }> = {
  antena: at('L17'), 'area-chales': { x: 715, y: 470 }, 'area-servico': at('L06', 0, -60), 'casa-maquinas': at('L16'),
  cozinha: at('L06'), deposito: at('L19'), escritorio: at('L03', 0, -20), estacionamento: at('L02'), estrada: at('L01'),
  recepcao: at('L03'), 'sala-estar': at('L04'), 'sala-jogos': at('L07'), salao: at('L05'), varanda: at('L03', 0, 50),
  'chale-01': at('L08'), 'chale-02': at('L09'), 'chale-03': at('L10'), 'chale-04': at('L11'), 'chale-05': at('L12'), 'chale-06': at('L13'),
  lago: at('L14'), trilha: at('L15'), 'construcao': at('L18'), portao: at('L01'),
};
const norm = (t: string) => t.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').replace(/-(de|do|da)-/g, '-');
const NPC_KEY: Record<string, string> = {
  'npc:Lívia Martins': 'livia', 'npc:Osvaldo Ribeiro': 'osvaldo', 'npc:Helena Duarte': 'helena', 'npc:Gustavo Nogueira': 'gustavo',
  'npc:Mauro Becker': 'mauro', 'npc:Beatriz Ribeiro': 'beatriz',
};

const PEOPLE: { id: string; label: string; short: string; color: string; npc?: boolean; start: { x: number; y: number } }[] = [
  { id: 'j1', label: 'Kaio Salles', short: 'KS', color: '#2f6fb3', start: at('L16', -20, 0) },
  { id: 'j3', label: 'Caio Henrique', short: 'CH', color: '#2e8b57', start: at('L09', -18, 0) },
  { id: 'j4', label: 'Agnes Andrade', short: 'AA', color: '#8e44ad', start: at('L09', 18, 0) },
  { id: 'j5', label: 'Kim Min-ho', short: 'KM', color: '#c0392b', start: at('L19', 0, 0) },
  { id: 'j2', label: 'Leroy Zuch', short: 'LZ', color: '#b8860b', start: at('L03', -30, 0) },
  { id: 'npc:Lívia Martins', label: 'Lívia', short: 'LM', color: '#d35400', npc: true, start: at('L03', 0, 0) },
  { id: 'npc:Osvaldo Ribeiro', label: 'Osvaldo', short: 'OR', color: '#d35400', npc: true, start: at('L03', 30, 0) },
  { id: 'npc:Helena Duarte', label: 'Helena', short: 'HD', color: '#d35400', npc: true, start: at('L02', 0, 0) },
  { id: 'npc:Gustavo Nogueira', label: 'Gustavo', short: 'GN', color: '#d35400', npc: true, start: at('L02', 30, 0) },
  { id: 'npc:Mauro Becker', label: 'Mauro', short: 'MB', color: '#d35400', npc: true, start: at('L19', 30, 0) },
  { id: 'npc:Beatriz Ribeiro', label: 'Beatriz', short: 'BR', color: '#d35400', npc: true, start: at('L04', 0, 0) },
];

export function LiveMapModule(props: MasterCtx & { embedded?: boolean; follow?: Record<string, string> }) {
  const { embedded, ...ctx } = props;
  // NPCs que acompanham um agente (definido em Conduzir ao vivo).
  const follow: Record<string, string> = props.follow ?? (storage.get<{ follow?: Record<string, string> }>('mestre', 'ao-vivo', {})?.follow ?? {});
  const nar = useNar(ctx);
  const [rows, setRows] = useState<TokenRow[]>([]);
  const [err, setErr] = useState('');
  useEffect(() => subscribeTokens('mestre', (r, e) => { setRows(r); setErr(e ?? ''); }), []);
  const byId = useMemo(() => new Map(rows.map((r) => [r.id, r])), [rows]);

  // Onde o NPC estaria agora pela rotina (respeita rotinas editadas e ajustes em NPCs e rotinas).
  const retomada = ctx.vault.narrative.retomada;
  const routineEnv = (id: string): { env: string; why: string } | null => {
    const key = NPC_KEY[id];
    if (!key) return null;
    if (key === 'mauro' && ctx.ms.cycle >= 2 && !ctx.ms.nar.npcManual.mauro && retomada) {
      const stops = retomada.mauroRoutine.filter((x) => !x.place.includes('?')).map((x) => ({ t: parseTime(x.time), env: norm(x.place) })).filter((x) => x.t != null);
      const cur = [...stops].reverse().find((x) => (x.t as number) <= ctx.ms.time) ?? stops[0];
      return cur ? { env: cur.env, why: 'rotina do ciclo 02' } : null;
    }
    const l = nar.locate(key);
    return l.location ? { env: l.location, why: l.source === 'manual' ? 'ajuste em NPCs e rotinas' : 'rotina' } : null;
  };
  const slot = new Map<string, number>();
  const spread = (env: string, pt: { x: number; y: number }) => { const i = slot.get(env) ?? 0; slot.set(env, i + 1); return { x: pt.x + (i % 3) * 26 - 26, y: pt.y + Math.floor(i / 3) * 26 + 18 }; };
  const tokens: (MapToken & { mode: 'manual' | 'rotina' | 'sugestao'; why?: string; env?: string })[] = PEOPLE.map((p) => {
    const r = byId.get(p.id);
    const base = { id: p.id, label: p.label, short: p.short, color: p.color, npc: p.npc };
    if (r) return { ...base, x: r.x, y: r.y, mode: 'manual' };
    const re = p.npc ? routineEnv(p.id) : null;
    const pt = re ? ENV_POINT[re.env] : undefined;
    if (re && pt) return { ...base, ...spread(re.env, pt), mode: 'rotina', why: re.why, env: nar.envName(re.env) };
    return { ...base, x: p.start.x, y: p.start.y, dim: true, mode: 'sugestao' };
  });

  async function drop(id: string, x: number, y: number) {
    const prev = byId.get(id);
    setRows((rs) => [...rs.filter((r) => r.id !== id), { id, x, y, visible: prev?.visible ?? true, updated_at: new Date().toISOString() }]);
    try {
      await moveToken(id, x, y, prev?.visible ?? true);
      const place = placeAt(mapLocations, x, y);
      const who = PEOPLE.find((p) => p.id === id)?.label ?? id;
      ctx.log(`${who} → ${place?.name ?? 'área externa'}`);
      // Quem acompanha este agente vai junto.
      const followers = Object.entries(follow).filter(([, p]) => p === id).map(([n]) => n);
      for (const [i, n] of followers.entries()) {
        const fx = x + 22 * (i + 1), fy = y + 16;
        setRows((rs) => [...rs.filter((r) => r.id !== n), { id: n, x: fx, y: fy, visible: true, updated_at: new Date().toISOString() }]);
        await moveToken(n, fx, fy, true);
        ctx.log(`${PEOPLE.find((p) => p.id === n)?.label ?? n} acompanha ${who}`);
      }
    } catch (e) { toast(e instanceof Error ? e.message : 'Falha ao mover', 'erro'); }
  }
  async function confirmAll() {
    const missing = tokens.filter((t) => t.dim && !t.npc);
    for (const t of missing) { try { await moveToken(t.id, t.x, t.y); } catch { /* segue */ } }
    toast(`${missing.length} posição(ões) confirmada(s).`, 'ok');
  }
  async function toggleVisible(id: string) {
    const r = byId.get(id);
    const t = tokens.find((x) => x.id === id)!;
    try { await moveToken(id, t.x, t.y, !(r?.visible ?? true)); } catch (e) { toast(e instanceof Error ? e.message : 'Falha', 'erro'); }
  }

  return (
    <div className={embedded ? 'livemap-embedded' : 'm-page'}>
      {!embedded && <h1 className="m-h1">Mapa ao vivo</h1>}
      {!embedded && <p className="muted">Arraste os marcadores. Cada jogador vê <strong>só o próprio</strong> marcador no mapa dele, na hora. NPCs nunca aparecem para os jogadores. NPCs andam sozinhos conforme a rotina e o horário; ao arrastar um, ele fica parado até você clicar em ↺.</p>}
      {err && <p className="warn-text">{err}</p>}
      <div className="livemap">
        <div className="livemap-map">
          <MapView locations={mapLocations} tokens={tokens} onTokenDrop={(id, x, y) => void drop(id, x, y)} master hideLegend />
        </div>
        <aside className="livemap-list m-card">
          <button className="m-tbtn gold" onClick={() => void confirmAll()} disabled={!tokens.some((t) => t.dim && !t.npc)}><CheckCheck size={14} /> Confirmar posições dos agentes</button>
          {tokens.some((t) => t.npc && t.mode === 'manual' && NPC_KEY[t.id]) && (
            <button className="m-tbtn" onClick={() => void Promise.all(tokens.filter((t) => t.npc && t.mode === 'manual' && NPC_KEY[t.id]).map((t) => clearToken(t.id))).then(() => setRows((rs) => rs.filter((r) => !NPC_KEY[r.id])), () => toast('Falha ao liberar', 'erro'))}><RotateCcw size={14} /> Todos os NPCs voltam à rotina</button>
          )}
          {!embedded && <p className="tiny muted">NPCs seguem a rotina pelo horário até você arrastá-los. Arrastado = fica parado ali.</p>}
          <ul>
            {tokens.map((t) => {
              const place = placeAt(mapLocations, t.x, t.y);
              const vis = byId.get(t.id)?.visible ?? true;
              return (
                <li key={t.id} className={t.dim ? 'muted' : ''}>
                  <span className="livemap-dot" style={{ background: t.color }}>{t.short}</span>
                  <span><strong>{t.label}</strong><br /><span className="tiny">{t.mode === 'rotina' && t.env ? t.env : place?.name ?? 'área externa'} · {t.mode === 'manual' ? 'posicionado (manual)' : t.mode === 'rotina' ? (t.why ?? 'rotina') : 'sugestão'}{follow[t.id] ? ` · acompanha ${PEOPLE.find((p) => p.id === follow[t.id])?.label ?? follow[t.id]}` : ''}</span></span>
                  {t.npc && t.mode === 'manual' && NPC_KEY[t.id] && (
                    <button className="icon-btn" title="Voltar a seguir a rotina" onClick={() => void clearToken(t.id).then(() => setRows((rs) => rs.filter((x) => x.id !== t.id)), (e) => toast(e instanceof Error ? e.message : 'Falha', 'erro'))}><RotateCcw size={16} /></button>
                  )}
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

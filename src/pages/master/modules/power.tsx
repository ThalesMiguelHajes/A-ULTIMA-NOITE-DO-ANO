import { useEffect, useState } from 'react';
import { Zap } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';
import { INACTIVE } from '../../../content/shared/participants';
import { mesaClient, mesaEnabled } from '../../../services/mesa';
import { circuits, PANEL_CAPACITY } from '../../../content/shared/map';
import { effectiveLoad, load, type PanelState } from '../../../features/electrical/panel';

const ACTIVE = PLAYER_IDS.filter((p) => !INACTIVE.includes(p));
type Row = { pid: string; name: string; panel?: PanelState; at?: string };

/** Lê o painel elétrico salvo de cada jogador (player_saves) a cada 5 s. */
export function usePanels(): Row[] {
  const [rows, setRows] = useState<Row[]>(() => ACTIVE.map((p) => ({ pid: p, name: nameOf(p) })));
  useEffect(() => {
    if (!mesaEnabled) return;
    let alive = true;
    const tick = async () => {
      try {
        const sb = await mesaClient();
        const { data } = await sb.from('player_saves').select('player_id, data, updated_at');
        if (!alive || !data) return;
        setRows(ACTIVE.map((p) => {
          const r = data.find((d) => d.player_id === p);
          const panel = (r?.data as { cycleState?: { electrical?: PanelState } } | undefined)?.cycleState?.electrical;
          return { pid: p, name: nameOf(p), panel, at: r?.updated_at };
        }));
      } catch { /* tenta de novo */ }
    };
    void tick();
    const t = setInterval(tick, 5000);
    return () => { alive = false; clearInterval(t); };
  }, []);
  return rows;
}

function nameOf(p: string) {
  return profilesBundle.profiles.find((x) => x.id === p)?.characterName ?? p;
}
const hhmm = (iso?: string) => (iso ? new Date(iso).toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit', second: '2-digit' }) : '—');

/** Faixa compacta, visível em todas as telas do mestre. */
export function PowerStrip({ onOpen }: { onOpen: () => void }) {
  const rows = usePanels();
  return (
    <button type="button" className="power-strip" onClick={onOpen} title="Quadro de energia">
      <Zap size={14} />
      {rows.map((r) => (
        <span key={r.pid} className={r.panel?.tripped ? 'is-trip' : ''}>
          {r.name.split(' ')[0]} {r.panel ? (r.panel.tripped ? 'DESARMADO' : `${effectiveLoad(r.panel)}W`) : '—'}
        </span>
      ))}
    </button>
  );
}

export function PowerModule(_ctx: MasterCtx) {
  const rows = usePanels();
  return (
    <div className="m-page">
      <h1 className="m-h1">Quadro de energia</h1>
      <p className="muted">Situação atual do painel elétrico de cada jogador (atualiza sozinho a cada 5 s; o celular do jogador envia poucos segundos depois de mexer). Capacidade: {PANEL_CAPACITY} W.</p>
      <div className="power-grid">
        {rows.map((r) => {
          const p = r.panel;
          return (
            <div key={r.pid} className={`m-card power-card${p?.tripped ? ' is-trip' : ''}`}>
              <h3>{r.name}</h3>
              {!p ? <p className="muted">Sem dados ainda.</p> : (
                <>
                  <p><b>Geral:</b> {p.tripped ? '⚠ DESARMADO' : 'Ligado'} · <b>Consumo:</b> {effectiveLoad(p)} / {PANEL_CAPACITY} W{p.tripped ? ` (pedido ${load(p.on)} W)` : ''}</p>
                  <ul className="power-list">
                    {circuits.map((c) => (
                      <li key={c.id} className={p.on.includes(c.id) ? 'on' : ''}>{p.on.includes(c.id) ? '■' : '□'} {c.name} <span className="muted">{c.watts} W</span></li>
                    ))}
                  </ul>
                  {p.secretSeen && <p className="muted">Já viu a combinação secreta.</p>}
                </>
              )}
              <p className="muted small">Atualizado: {hhmm(r.at)}</p>
            </div>
          );
        })}
      </div>
    </div>
  );
}

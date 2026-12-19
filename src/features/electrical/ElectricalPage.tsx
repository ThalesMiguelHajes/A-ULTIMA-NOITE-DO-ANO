import { AlertTriangle, Power, Share2 } from 'lucide-react';
import type { PlayerCtx } from '../../pages/player/PlayerApp';
import { circuits, PANEL_CAPACITY } from '../../content/shared/map';
import { comboActive, effectiveLoad, load, panelSummary, resetMain, toggleCircuit, type PanelState } from './panel';
import { blip } from '../audio/engine';
import { shareText } from '../../utils/download';
import { toast } from '../../components/ui';

export function ElectricalPage(ctx: PlayerCtx) {
  const { state, setState, hidden } = ctx;
  const panel = state.cycleState.electrical;
  const set = (p: PanelState) => setState((s) => ({ ...s, cycleState: { ...s.cycleState, electrical: p } }));
  const current = effectiveLoad(panel);
  const pending = load(panel.on);
  const secret = hidden.electricalSecret;
  const secretOn = comboActive(panel, secret.combo) && state.flags.includes(secret.requiresFlag);

  function toggle(id: string) {
    const r = toggleCircuit(panel, id);
    set(r.state);
    if (state.settings.sound) blip(r.overload ? 90 : 520, r.overload ? 0.5 : 0.04, r.overload ? 0.3 : 0.12);
    if (r.overload) {
      if (state.settings.vibration) navigator.vibrate?.([80, 60, 160]);
      toast('Sobrecarga! O disjuntor geral desarmou.', 'erro');
    }
  }

  function reset() {
    const r = resetMain(panel);
    if (!r.ok) {
      toast(`Reduza a carga para no máximo ${PANEL_CAPACITY} W antes de religar.`, 'erro');
      return;
    }
    set(r.state);
    if (state.settings.sound) blip(330, 0.15, 0.15);
  }

  const pct = Math.min(100, (current / PANEL_CAPACITY) * 100);
  return (
    <div className="page">
      <h1 className="page-title">Painel elétrico</h1>
      <div className={`epanel ${panel.tripped ? 'tripped' : ''}`}>
        <div className="epanel-head">
          <span>QUADRO GERAL · CASA DE MÁQUINAS</span>
          <span className={`led ${panel.tripped ? 'red' : 'green'}`} aria-label={panel.tripped ? 'Geral desarmado' : 'Geral ligado'} />
        </div>
        <div className="meter" role="meter" aria-valuemin={0} aria-valuemax={PANEL_CAPACITY} aria-valuenow={current} aria-label="Consumo">
          <div className="meter-bar" style={{ width: `${pct}%` }} data-high={pct > 85} />
        </div>
        <div className="meter-legend">
          <span>Consumo: <strong>{current} W</strong></span>
          <span>Disponível: <strong>{panel.tripped ? 0 : PANEL_CAPACITY - current} W</strong></span>
          <span>Capacidade: {PANEL_CAPACITY} W</span>
        </div>
        {panel.tripped && (
          <div className="alert" role="alert">
            <AlertTriangle size={18} /> Sobrecarga detectada. Carga selecionada: {pending} W.
            <button className="btn btn-danger" onClick={reset}><Power size={16} /> Religar geral</button>
          </div>
        )}
        <div className="breakers">
          {circuits.map((c) => {
            const on = panel.on.includes(c.id);
            return (
              <button key={c.id} className={`breaker ${on ? 'on' : 'off'}`} onClick={() => toggle(c.id)} aria-pressed={on} aria-label={`${c.name}, ${c.watts} watts, ${on ? 'ligado' : 'desligado'}`}>
                <span className="breaker-switch"><i /></span>
                <span className="breaker-name">{c.name}</span>
                <span className="breaker-w">{c.watts} W</span>
                <span className={`led small ${on && !panel.tripped ? 'green' : ''}`} />
              </button>
            );
          })}
        </div>
      </div>
      {secretOn && (
        <div className="secret-record" role="status">
          <p className="card-kicker">Novo registro detectado</p>
          <p>{secret.message}</p>
        </div>
      )}
      <button className="btn btn-outline btn-block" onClick={async () => {
        const r = await shareText('Painel elétrico', panelSummary(panel, ctx.profile.displayName, ctx.clock));
        if (r === 'copied') toast('Resumo copiado.', 'ok');
      }}>
        <Share2 size={16} /> Compartilhar configuração
      </button>
      <p className="tiny muted">O estado do painel fica salvo apenas neste aparelho.</p>
    </div>
  );
}

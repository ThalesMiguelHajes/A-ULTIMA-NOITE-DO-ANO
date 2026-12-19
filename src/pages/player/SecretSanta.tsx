import { useMemo, useState } from 'react';
import { Gift } from 'lucide-react';
import type { PlayerCtx } from './PlayerApp';
import { secretSanta } from '../../content/shared/map';
import { profilesBundle } from '../../services/vault';

/** Amigo secreto com resultado predeterminado (não sorteia de novo ao recarregar). */
export function SecretSantaPage(ctx: PlayerCtx) {
  const { state, setState, cv } = ctx;
  const [opening, setOpening] = useState(false);
  const base = secretSanta[state.profileId];
  const over = cv.santaOverride?.[state.profileId];
  const targetRaw = over?.target ?? base?.target ?? '—';
  const targetName = profilesBundle.profiles.find((p) => p.id === targetRaw)?.characterName ?? targetRaw;
  const confetti = useMemo(() => Array.from({ length: 24 }, (_, i) => ({ left: (i * 37) % 100, delay: (i % 6) * 0.15, hue: [45, 140, 20, 0][i % 4] })), []);

  function open() {
    setOpening(true);
    setTimeout(() => {
      setState((s) => ({ ...s, santaOpened: true }));
      setOpening(false);
    }, state.settings.reduceEffects ? 50 : 1400);
  }

  return (
    <div className="page santa">
      <h1 className="page-title">Amigo secreto</h1>
      <p className="muted">Confraternização · 20h30 · Sala da lareira</p>
      {!state.santaOpened ? (
        <div className="gift-stage">
          <button className={`gift ${opening ? 'opening' : ''}`} onClick={open} disabled={opening} aria-label="Abrir presente">
            <span className="gift-lid" />
            <span className="gift-box">
              <Gift size={56} />
            </span>
          </button>
          <p>{opening ? 'Abrindo…' : 'Toque no presente para descobrir quem você tirou.'}</p>
          <p className="tiny muted">Não mostre a tela para ninguém!</p>
        </div>
      ) : (
        <div className="santa-reveal">
          {!state.settings.reduceEffects && (
            <div className="confetti" aria-hidden="true">
              {confetti.map((c, i) => (
                <i key={i} style={{ left: `${c.left}%`, animationDelay: `${c.delay}s`, background: `hsl(${c.hue} 55% 55%)` }} />
              ))}
            </div>
          )}
          <p className="card-kicker">Você tirou</p>
          <p className="santa-name">{targetName}</p>
          <div className="info-block">
            <p>
              <strong>Preferências:</strong> {over?.gift ?? base?.preferences}
            </p>
            <p className="santa-note">“{over?.note ?? base?.message}”</p>
          </div>
        </div>
      )}
    </div>
  );
}

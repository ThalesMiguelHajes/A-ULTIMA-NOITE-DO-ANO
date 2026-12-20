import { useEffect, useRef, useState } from 'react';
import type { Pending } from '../../App';
import { Spinner } from '../../components/ui';
import { useHashRoute } from '../../hooks/useHashRoute';
import { usePersistent } from '../../hooks/usePersistent';
import { openHiddenVault } from '../../services/vault';
import { processCode, processSyncToken } from '../../features/player/actions';
import { createPlayerState, migratePlayerState } from '../../features/player/state';
import type { HiddenVault, PlayerId, PublicProfile } from '../../types';
import { PlayerApp } from './PlayerApp';
import { uid } from '../../utils/random';
import { ackSync, resumeMesa, subscribeMySync, trackPresence } from '../../services/mesa';
import { savePlayer } from '../../services/cloudsave';

export function PlayerRoot({ profile, onLogout, pending, onPendingDone }: { profile: PublicProfile; onLogout: () => void; pending: Pending | null; onPendingDone: () => void }) {
  const pid = profile.id as PlayerId;
  const [state, setState] = usePersistent(pid, 'state', () => createPlayerState(pid), (raw) => migratePlayerState(raw, pid));
  const [hidden, setHidden] = useState<HiddenVault | null>(null);
  const [error, setError] = useState(false);
  const [route, navigate] = useHashRoute();
  const processing = useRef(false);

  useEffect(() => {
    openHiddenVault().then(setHidden, () => setError(true));
  }, []);

  // Evento/sincronização recebidos por link antes ou depois do login
  useEffect(() => {
    if (!pending || processing.current) return;
    processing.current = true;
    (async () => {
      const r = pending.type === 'event' ? await processCode(state, pending.code) : await processSyncToken(state, pending.token);
      onPendingDone();
      processing.current = false;
      if (r.ok) {
        setState({ ...r.state, notices: [...r.state.notices, { id: uid('n'), title: r.title, body: r.body, route: r.redirect }] });
      } else {
        setState((s) => ({ ...s, notices: [...s.notices, { id: uid('n'), title: 'Não foi possível concluir', body: r.error }] }));
      }
    })();
  }, [pending, state, setState, onPendingDone]);

  // Mesa ao vivo: aplica a liberação mais recente gravada pelo mestre
  const stateRef = useRef(state);
  stateRef.current = state;
  useEffect(() => trackPresence(pid), [pid]);
  // Cópia do progresso na nuvem (para trocar de aparelho)
  useEffect(() => {
    const t = setTimeout(() => void resumeMesa(pid).then((ok) => ok && savePlayer(pid, state)), 20_000);
    return () => clearTimeout(t);
  }, [pid, state]);
  useEffect(() => {
    let running = false;
    return subscribeMySync(pid, async (row) => {
      if (running) return;
      if (row.seq <= stateRef.current.lastSyncSeq) {
        if (row.received_seq !== row.seq) void ackSync(row.seq);
        return;
      }
      running = true;
      const r = await processSyncToken(stateRef.current, row.token);
      running = false;
      if (!r.ok) return;
      if (r.changed) {
        const next = { ...r.state, notices: [...r.state.notices, { id: uid('n'), title: r.title, body: r.body, route: r.redirect }] };
        stateRef.current = next;
        setState(next);
      }
      void ackSync(row.seq);
    });
  }, [pid, setState]);

  if (error) return <div className="fatal"><p>Não foi possível carregar o portal. Recarregue a página.</p></div>;
  if (!hidden) return <Spinner label="Preparando seu acesso…" />;
  return <PlayerApp profile={profile} state={state} setState={setState} hidden={hidden} route={route} navigate={navigate} onLogout={onLogout} />;
}

import { leaveMesa } from './services/mesa';
import { lazy, Suspense, useEffect, useState } from 'react';
import { Login, type LoginResult } from './pages/Login';
import { PlayerRoot } from './pages/player/PlayerRoot';
import { Spinner, ToastHost } from './components/ui';
import { readHash } from './hooks/useHashRoute';
import { session } from './services/storage';
import { getProfile } from './services/vault';
import type { PublicProfile } from './types';

const MasterRoot = lazy(() => import('./pages/master/MasterRoot'));

export type Pending = { type: 'event'; code: string } | { type: 'sync'; token: string };
const PENDING_KEY = 'vdc:pending';

/** Lê #/evento/123456 ou #/sync/<token> e guarda até o login. */
function capturePending(): Pending | null {
  const h = readHash();
  let p: Pending | null = null;
  const ev = /^\/evento\/(\d{6})\/?$/.exec(h);
  const sy = /^\/sync\/([A-Za-z0-9_-]+)\/?$/.exec(h);
  if (ev) p = { type: 'event', code: ev[1] };
  else if (sy) p = { type: 'sync', token: sy[1] };
  if (p) {
    try {
      sessionStorage.setItem(PENDING_KEY, JSON.stringify(p));
    } catch {
      /* ignora */
    }
    // remove o código da barra de endereço
    window.history.replaceState(null, '', `${window.location.pathname}${window.location.search}#/`);
    return p;
  }
  try {
    const raw = sessionStorage.getItem(PENDING_KEY);
    return raw ? (JSON.parse(raw) as Pending) : null;
  } catch {
    return null;
  }
}

export function clearPending() {
  try {
    sessionStorage.removeItem(PENDING_KEY);
  } catch {
    /* ignora */
  }
}

export default function App() {
  const [pending, setPending] = useState<Pending | null>(capturePending);
  const [profile, setProfile] = useState<PublicProfile | null>(() => {
    const s = session.get();
    const p = s ? getProfile(s.profileId) : undefined;
    if (p?.id === 'mestre' && !s?.masterKey) return null;
    return p ?? null;
  });
  const [masterKey, setMasterKey] = useState<string | undefined>(() => session.get()?.masterKey);

  useEffect(() => {
    const on = () => {
      const p = capturePending();
      if (p) setPending(p);
    };
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);

  function login(r: LoginResult) {
    session.set({ profileId: r.profile.id, masterKey: r.masterKey }, r.remember);
    setMasterKey(r.masterKey);
    setProfile(r.profile);
  }

  function logout() {
    void leaveMesa();
    session.clear();
    setProfile(null);
    setMasterKey(undefined);
    window.location.hash = '/';
  }

  let content;
  if (!profile) {
    content = <Login onLogin={login} pendingLabel={pending ? 'Entre para concluir a solicitação recebida.' : undefined} />;
  } else if (profile.id === 'mestre') {
    content = (
      <Suspense fallback={<Spinner label="Abrindo arquivo…" />}>
        <MasterRoot masterKey={masterKey!} onLogout={logout} />
      </Suspense>
    );
  } else {
    content = (
      <PlayerRoot
        profile={profile}
        onLogout={logout}
        pending={pending}
        onPendingDone={() => {
          clearPending();
          setPending(null);
        }}
      />
    );
  }
  return (
    <>
      {content}
      <ToastHost />
    </>
  );
}

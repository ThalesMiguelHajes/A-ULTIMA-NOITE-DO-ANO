// Armazenamento local isolado por perfil. As chaves usam o ID interno
// do perfil (ex.: "j1"), nunca o PIN.

const PREFIX = 'vdc:v1:';
const memory = new Map<string, string>();

function backend(): Storage | null {
  try {
    const s = globalThis.localStorage;
    const k = PREFIX + '__t';
    s.setItem(k, '1');
    s.removeItem(k);
    return s;
  } catch {
    return null;
  }
}

export const storage = {
  key(scope: string, name: string) {
    return `${PREFIX}${scope}:${name}`;
  },
  get<T>(scope: string, name: string, fallback: T): T {
    const k = this.key(scope, name);
    try {
      const raw = backend()?.getItem(k) ?? memory.get(k) ?? null;
      if (raw == null) return fallback;
      return JSON.parse(raw) as T;
    } catch {
      return fallback;
    }
  },
  set(scope: string, name: string, value: unknown) {
    const k = this.key(scope, name);
    const raw = JSON.stringify(value);
    try {
      const b = backend();
      if (b) b.setItem(k, raw);
      else memory.set(k, raw);
    } catch {
      memory.set(k, raw);
    }
  },
  remove(scope: string, name: string) {
    const k = this.key(scope, name);
    try {
      backend()?.removeItem(k);
    } catch {
      /* ignora */
    }
    memory.delete(k);
  },
  clearScope(scope: string) {
    const b = backend();
    const p = `${PREFIX}${scope}:`;
    if (b) {
      const keys: string[] = [];
      for (let i = 0; i < b.length; i++) {
        const k = b.key(i);
        if (k && k.startsWith(p)) keys.push(k);
      }
      keys.forEach((k) => b.removeItem(k));
    }
    for (const k of [...memory.keys()]) if (k.startsWith(p)) memory.delete(k);
  },
};

/** Sessão: lembrada (localStorage) ou somente nesta aba (sessionStorage). */
export const session = {
  get(): { profileId: string; masterKey?: string } | null {
    try {
      const raw = sessionStorage.getItem(PREFIX + 'session') ?? localStorage.getItem(PREFIX + 'session');
      return raw ? JSON.parse(raw) : null;
    } catch {
      return null;
    }
  },
  set(value: { profileId: string; masterKey?: string }, remember: boolean) {
    try {
      const raw = JSON.stringify(value);
      sessionStorage.setItem(PREFIX + 'session', raw);
      if (remember) localStorage.setItem(PREFIX + 'session', raw);
      else localStorage.removeItem(PREFIX + 'session');
    } catch {
      /* ignora */
    }
  },
  clear() {
    try {
      sessionStorage.removeItem(PREFIX + 'session');
      localStorage.removeItem(PREFIX + 'session');
    } catch {
      /* ignora */
    }
  },
};

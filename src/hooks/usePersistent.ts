import { useCallback, useEffect, useRef, useState } from 'react';
import { storage } from '../services/storage';

/** Estado React salvo automaticamente no armazenamento local do perfil. */
export function usePersistent<T>(scope: string, name: string, init: () => T, migrate?: (raw: unknown) => T, persist = true) {
  const [value, setValue] = useState<T>(() => {
    if (!persist) return init();
    const raw = storage.get<unknown>(scope, name, null);
    if (raw == null) return init();
    return migrate ? migrate(raw) : (raw as T);
  });
  const first = useRef(true);
  useEffect(() => {
    if (first.current) {
      first.current = false;
      if (!persist) return;
    }
    if (persist) storage.set(scope, name, value);
  }, [scope, name, value, persist]);
  // Aparelho auxiliar do mestre: recarrega quando o espelho ao vivo muda esta chave.
  useEffect(() => {
    if (!persist) return;
    const k = storage.key(scope, name);
    const on = (e: Event) => {
      if ((e as CustomEvent<string>).detail !== k) return;
      const raw = storage.get<unknown>(scope, name, null);
      if (raw != null) setValue(migrate ? migrate(raw) : (raw as T));
    };
    window.addEventListener('vdc-remote-storage', on);
    return () => window.removeEventListener('vdc-remote-storage', on);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [scope, name, persist]);
  const update = useCallback((fn: T | ((prev: T) => T)) => setValue(fn), []);
  return [value, update] as const;
}

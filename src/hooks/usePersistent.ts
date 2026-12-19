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
  const update = useCallback((fn: T | ((prev: T) => T)) => setValue(fn), []);
  return [value, update] as const;
}

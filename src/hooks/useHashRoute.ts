import { useCallback, useEffect, useState } from 'react';

/** Rota baseada em hash: "#/radio" → "/radio". Compatível com GitHub Pages. */
export function readHash(): string {
  const h = window.location.hash.replace(/^#/, '');
  return h.startsWith('/') ? h : '/' + h;
}

export function useHashRoute(): [string, (to: string, replace?: boolean) => void] {
  const [route, setRoute] = useState(readHash);
  useEffect(() => {
    const on = () => setRoute(readHash());
    window.addEventListener('hashchange', on);
    return () => window.removeEventListener('hashchange', on);
  }, []);
  const navigate = useCallback((to: string, replace = false) => {
    const url = `${window.location.pathname}${window.location.search}#${to}`;
    if (replace) {
      window.history.replaceState(null, '', url);
      setRoute(to);
    } else {
      window.location.hash = to;
    }
    window.scrollTo?.(0, 0);
  }, []);
  return [route, navigate];
}

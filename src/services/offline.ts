// Cache offline opcional (service worker gerado no build em dist/sw.js).
// Estratégia: index.html sempre pela rede (com fallback ao cache) e
// arquivos versionados pelo cache. Versões antigas são removidas na ativação,
// então novas publicações sempre chegam aos aparelhos.
export function registerServiceWorker() {
  if (!import.meta.env.PROD || !('serviceWorker' in navigator)) return;
  if (localStorage.getItem('vdc:v1:offline') === 'off') return;
  window.addEventListener('load', () => {
    navigator.serviceWorker
      .register('./sw.js')
      .then((reg) => {
        reg.addEventListener('updatefound', () => {
          const w = reg.installing;
          w?.addEventListener('statechange', () => {
            if (w.state === 'activated' && navigator.serviceWorker.controller) {
              document.dispatchEvent(new CustomEvent('vdc:update'));
            }
          });
        });
        setInterval(() => void reg.update(), 5 * 60 * 1000);
      })
      .catch(() => {
        /* sem cache offline */
      });
  });
}

export async function disableOffline() {
  localStorage.setItem('vdc:v1:offline', 'off');
  const regs = (await navigator.serviceWorker?.getRegistrations?.()) ?? [];
  await Promise.all(regs.map((r) => r.unregister()));
  const keys = (await caches?.keys?.()) ?? [];
  await Promise.all(keys.map((k) => caches.delete(k)));
}

export function enableOffline() {
  localStorage.removeItem('vdc:v1:offline');
}

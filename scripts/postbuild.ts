// Gera dist/sw.js versionado depois do build.
// Estratégia: rede primeiro para o HTML (atualizações nunca ficam presas
// no cache), cache primeiro para arquivos com hash. Caches antigos são
// removidos na ativação. O cache é opcional e nunca bloqueia atualizações.
import { readdirSync, statSync, writeFileSync, existsSync, rmSync } from 'node:fs';
import { join, relative } from 'node:path';
import { createHash } from 'node:crypto';

const dist = join(import.meta.dirname, '..', 'dist');
if (!existsSync(dist)) throw new Error('dist/ não encontrado — rode o build antes.');

// Documentação nunca deve ir para o site público.
for (const f of ['docs', 'content-src']) if (existsSync(join(dist, f))) rmSync(join(dist, f), { recursive: true });

function walk(dir: string): string[] {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f);
    return statSync(p).isDirectory() ? walk(p) : [p];
  });
}

const files = walk(dist)
  .map((p) => relative(dist, p).split('\\').join('/'))
  .filter((f) => f !== 'sw.js' && !f.endsWith('.gitkeep') && !f.endsWith('.map'));
const precache = files.filter((f) => f.startsWith('assets/') && /\.(js|css|json|svg|woff2?)$/.test(f));
const version = createHash('sha256').update(files.join('|')).digest('hex').slice(0, 12);

const sw = `/* gerado por scripts/postbuild.ts */
const VERSION = 'vdc-${version}';
const PRECACHE = ${JSON.stringify(precache.map((f) => './' + f))};
self.addEventListener('install', (e) => {
  e.waitUntil(caches.open(VERSION).then((c) => c.addAll(PRECACHE)).catch(() => {}).then(() => self.skipWaiting()));
});
self.addEventListener('activate', (e) => {
  e.waitUntil(
    caches.keys().then((keys) => Promise.all(keys.filter((k) => k !== VERSION).map((k) => caches.delete(k)))).then(() => self.clients.claim()),
  );
});
self.addEventListener('fetch', (e) => {
  const req = e.request;
  if (req.method !== 'GET' || new URL(req.url).origin !== self.location.origin) return;
  const isDoc = req.mode === 'navigate' || req.destination === 'document' || req.url.endsWith('/') || req.url.endsWith('.html');
  if (isDoc) {
    e.respondWith(
      fetch(req)
        .then((res) => {
          const copy = res.clone();
          caches.open(VERSION).then((c) => c.put(req, copy)).catch(() => {});
          return res;
        })
        .catch(() => caches.match(req).then((r) => r || caches.match('./index.html'))),
    );
    return;
  }
  e.respondWith(
    caches.match(req).then(
      (hit) =>
        hit ||
        fetch(req).then((res) => {
          if (res.ok && res.type === 'basic') {
            const copy = res.clone();
            caches.open(VERSION).then((c) => c.put(req, copy)).catch(() => {});
          }
          return res;
        }),
    ),
  );
});
`;
writeFileSync(join(dist, 'sw.js'), sw);
// GitHub Pages: evita processamento Jekyll
writeFileSync(join(dist, '.nojekyll'), '');
console.log(`sw.js gerado (vdc-${version}) com ${precache.length} arquivos em pré-cache.`);

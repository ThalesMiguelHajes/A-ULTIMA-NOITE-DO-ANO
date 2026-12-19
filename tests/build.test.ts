import { describe, expect, it } from 'vitest';
import { existsSync, readdirSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import config from '../vite.config';

const dist = join(__dirname, '..', 'dist');
function walk(dir: string): string[] {
  return readdirSync(dir).flatMap((f) => (statSync(join(dir, f)).isDirectory() ? walk(join(dir, f)) : [join(dir, f)]));
}

describe('publicação', () => {
  it('usa base relativa (funciona em subdiretório do GitHub Pages)', () => {
    expect((config as { base?: string }).base).toBe('./');
  });
  it.skipIf(!existsSync(dist))('o build público não contém segredos da história nem documentação', () => {
    const files = walk(dist);
    expect(files.some((f) => f.includes(`${'/'}docs${'/'}`))).toBe(false);
    const text = files.filter((f) => /\.(js|html|json|css|webmanifest)$/.test(f)).map((f) => readFileSync(f, 'utf8')).join('\n');
    for (const secret of ['Pêndulo', 'Pendulo', 'Último Instante', 'P2_REGULADOR', 'Mauro descer sozinho', 'salvaria a Lívia']) {
      expect(text.includes(secret), secret).toBe(false);
    }
    for (const pin of ['8317', '4926', '1758', '6043', '9271', '3569', '7482']) {
      expect(new RegExp(`(?<![A-Za-z0-9+/=_-])${pin}(?![A-Za-z0-9+/=_-])`).test(text), `PIN ${pin}`).toBe(false);
    }
    const html = readFileSync(join(dist, 'index.html'), 'utf8');
    expect(html).toContain('./assets/');
  });
});

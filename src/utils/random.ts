/** Inteiro uniforme em [1, sides] sem viés (rejeição) via crypto.getRandomValues. */
export function rollDie(sides: number): number {
  if (!Number.isInteger(sides) || sides < 1) throw new Error('Dado inválido');
  const max = 0x1_0000_0000;
  const limit = max - (max % sides);
  const buf = new Uint32Array(1);
  for (;;) {
    globalThis.crypto.getRandomValues(buf);
    if (buf[0] < limit) return (buf[0] % sides) + 1;
  }
}

export function uid(prefix = ''): string {
  const b = new Uint8Array(8);
  globalThis.crypto.getRandomValues(b);
  return prefix + Array.from(b, (x) => x.toString(36).padStart(2, '0')).join('').slice(0, 12);
}

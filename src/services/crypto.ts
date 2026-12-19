// Primitivas criptográficas (Web Crypto API): PBKDF2 + AES-GCM.
// Usado no navegador e nos scripts de build (Node expõe globalThis.crypto).
// ATENÇÃO: PINs de 4 dígitos e códigos de 6 dígitos oferecem apenas uma
// barreira limitada contra spoilers casuais — não protegem dados confidenciais.

const subtle = (): SubtleCrypto => {
  const c = globalThis.crypto;
  if (!c?.subtle) throw new Error('Criptografia indisponível neste navegador.');
  return c.subtle;
};

const enc = new TextEncoder();
const dec = new TextDecoder();

export function toB64(bytes: Uint8Array): string {
  let s = '';
  for (let i = 0; i < bytes.length; i++) s += String.fromCharCode(bytes[i]);
  return btoa(s);
}

export function fromB64(b64: string): Uint8Array<ArrayBuffer> {
  const s = atob(b64);
  const out = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) out[i] = s.charCodeAt(i);
  return out;
}

export function toB64Url(bytes: Uint8Array): string {
  return toB64(bytes).replace(/\+/g, '-').replace(/\//g, '_').replace(/=+$/, '');
}

export function fromB64Url(s: string): Uint8Array<ArrayBuffer> {
  const b = s.replace(/-/g, '+').replace(/_/g, '/');
  return fromB64(b + '='.repeat((4 - (b.length % 4)) % 4));
}

export function toHex(bytes: Uint8Array): string {
  return Array.from(bytes, (b) => b.toString(16).padStart(2, '0')).join('');
}

export function randomBytes(n: number): Uint8Array<ArrayBuffer> {
  const out = new Uint8Array(n);
  globalThis.crypto.getRandomValues(out);
  return out;
}

export async function pbkdf2Bits(secret: string, salt: Uint8Array<ArrayBuffer>, iterations: number, bits: number): Promise<Uint8Array<ArrayBuffer>> {
  const base = await subtle().importKey('raw', enc.encode(secret), 'PBKDF2', false, ['deriveBits']);
  const out = await subtle().deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt, iterations }, base, bits);
  return new Uint8Array(out);
}

export async function importAesKey(raw: Uint8Array<ArrayBuffer>, extractable = false): Promise<CryptoKey> {
  return subtle().importKey('raw', raw, { name: 'AES-GCM' }, extractable, ['encrypt', 'decrypt']);
}

export async function aesEncrypt(key: CryptoKey, plaintext: string): Promise<{ iv: string; data: string }> {
  const iv = randomBytes(12);
  const ct = await subtle().encrypt({ name: 'AES-GCM', iv }, key, enc.encode(plaintext));
  return { iv: toB64(iv), data: toB64(new Uint8Array(ct)) };
}

export async function aesDecrypt(key: CryptoKey, iv: string, data: string): Promise<string> {
  const pt = await subtle().decrypt({ name: 'AES-GCM', iv: fromB64(iv) }, key, fromB64(data));
  return dec.decode(pt);
}

export async function aesEncryptBytes(key: CryptoKey, bytes: Uint8Array<ArrayBuffer>): Promise<Uint8Array<ArrayBuffer>> {
  const iv = randomBytes(12);
  const ct = new Uint8Array(await subtle().encrypt({ name: 'AES-GCM', iv }, key, bytes));
  const out = new Uint8Array(12 + ct.length);
  out.set(iv, 0);
  out.set(ct, 12);
  return out;
}

export async function aesDecryptBytes(key: CryptoKey, packed: Uint8Array<ArrayBuffer>): Promise<Uint8Array<ArrayBuffer>> {
  const iv = packed.slice(0, 12);
  const pt = await subtle().decrypt({ name: 'AES-GCM', iv }, key, packed.slice(12));
  return new Uint8Array(pt);
}

export async function sha256(text: string): Promise<Uint8Array<ArrayBuffer>> {
  return new Uint8Array(await subtle().digest('SHA-256', enc.encode(text)));
}

export async function hmac(keyText: string, data: Uint8Array<ArrayBuffer>): Promise<Uint8Array<ArrayBuffer>> {
  const key = await subtle().importKey('raw', enc.encode(keyText), { name: 'HMAC', hash: 'SHA-256' }, false, ['sign']);
  return new Uint8Array(await subtle().sign('HMAC', key, data));
}

/* ---------- Derivações específicas da aplicação ---------- */

export const PIN_ITERATIONS = 20_000;
export const MASTER_ITERATIONS = 250_000;
export const EVENT_ITERATIONS = 60_000;

/** Hash de PIN para comparação no login (o PIN nunca é armazenado). */
export async function hashPin(pin: string, saltB64: string, iterations = PIN_ITERATIONS): Promise<string> {
  return toHex(await pbkdf2Bits('pin:' + pin, fromB64(saltB64), iterations, 256));
}

/** Deriva a chave do cofre do mestre a partir do PIN. */
export async function deriveVaultKey(pin: string, saltB64: string, iterations: number, extractable = false): Promise<CryptoKey> {
  const raw = await pbkdf2Bits('vault:' + pin, fromB64(saltB64), iterations, 256);
  return importAesKey(raw, extractable);
}

/** Código de evento → (identificador de busca, chave AES). */
export async function deriveEventKey(code: string, saltB64: string, iterations: number): Promise<{ lookup: string; key: CryptoKey }> {
  const bits = await pbkdf2Bits('evento:' + code, fromB64(saltB64), iterations, 384);
  return { lookup: toHex(bits.slice(0, 16)), key: await importAesKey(bits.slice(16, 48)) };
}

/**
 * Chave fixa de ofuscação do conteúdo oculto dos jogadores e dos links de
 * sincronização. Não é segredo real: apenas impede leitura casual do bundle.
 */
export const OBFUSCATION_SECRET = 'vale-do-cedro::araucaria::1947';

export async function obfuscationKey(): Promise<CryptoKey> {
  return importAesKey((await sha256(OBFUSCATION_SECRET)).slice(0, 32));
}

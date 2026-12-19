// Sincronização individual mestre → jogador, sem servidor.
//
// 1) Link/QR: payload JSON cifrado (AES-GCM) em base64url, aberto em #/sync/<token>.
//    Pode carregar ferramentas, ciclo, horário, códigos de eventos, fitas e desfecho.
// 2) Código curto digitável (12 caracteres, base32): ferramentas + ciclo + modo.
//
// Ambos são vinculados a UM perfil: só funcionam no aparelho daquele jogador.
import type { ModuleId, OutcomeId, PlayerId } from '../types';
import { PLAYER_IDS } from '../types';
import { MODULES } from '../content/shared/modules';
import { aesDecryptBytes, aesEncryptBytes, fromB64Url, hmac, obfuscationKey, toB64Url, OBFUSCATION_SECRET } from './crypto';

export interface SyncPayload {
  v: 1;
  p: PlayerId;
  s: number; // sequência (cresce a cada alteração do mestre)
  m: ModuleId[]; // ferramentas liberadas
  mode: 'set' | 'add'; // set = bloqueia as não listadas
  c?: number; // ciclo
  t?: number; // horário narrativo (min)
  e?: string[]; // códigos de eventos a aplicar
  g?: string[]; // fitas liberadas
  o?: OutcomeId | null; // desfecho exibido
  ch?: string; // chalé atribuído pelo mestre
}

export async function encodeSyncToken(p: SyncPayload): Promise<string> {
  const key = await obfuscationKey();
  const bytes = new TextEncoder().encode(JSON.stringify(p));
  return toB64Url(await aesEncryptBytes(key, bytes));
}

export async function decodeSyncToken(token: string): Promise<SyncPayload | null> {
  try {
    const key = await obfuscationKey();
    const bytes = await aesDecryptBytes(key, fromB64Url(token.trim()));
    const p = JSON.parse(new TextDecoder().decode(bytes)) as SyncPayload;
    if (p.v !== 1 || !PLAYER_IDS.includes(p.p) || !Array.isArray(p.m)) return null;
    return p;
  } catch {
    return null;
  }
}

/* ---------- Código curto ---------- */
const ALPHA = '0123456789ABCDEFGHJKMNPQRSTVWXYZ'; // Crockford base32

export interface ShortSync {
  p: PlayerId;
  seq8: number;
  cycle: number; // 0 = manter
  mode: 'set' | 'add';
  modules: ModuleId[];
}

function modulesToMask(mods: ModuleId[]): bigint {
  let mask = 0n;
  MODULES.forEach((m, i) => {
    if (mods.includes(m.id)) mask |= 1n << BigInt(i);
  });
  return mask;
}

function maskToModules(mask: bigint): ModuleId[] {
  return MODULES.filter((_, i) => (mask >> BigInt(i)) & 1n).map((m) => m.id);
}

async function checksum(data: bigint): Promise<bigint> {
  const bytes = new Uint8Array(5);
  for (let i = 0; i < 5; i++) bytes[i] = Number((data >> BigInt(8 * i)) & 0xffn);
  const h = await hmac(OBFUSCATION_SECRET + ':curto', bytes);
  return BigInt(h[0]) | (BigInt(h[1]) << 8n) | (BigInt(h[2] & 0x3f) << 16n); // 22 bits
}

// Layout (38 bits de dados): versão 2 | jogador 3 | seq 8 | ciclo 3 | modo 1 | módulos 21
export async function encodeShortCode(s: ShortSync): Promise<string> {
  const pIdx = BigInt(PLAYER_IDS.indexOf(s.p) + 1);
  let data = 1n;
  data |= pIdx << 2n;
  data |= BigInt(s.seq8 & 0xff) << 5n;
  data |= BigInt(s.cycle & 7) << 13n;
  data |= (s.mode === 'add' ? 1n : 0n) << 16n;
  data |= modulesToMask(s.modules) << 17n;
  const full = data | ((await checksum(data)) << 38n); // 60 bits
  let out = '';
  for (let i = 11; i >= 0; i--) out += ALPHA[Number((full >> BigInt(5 * i)) & 31n)];
  return `${out.slice(0, 4)}-${out.slice(4, 8)}-${out.slice(8)}`;
}

export function normalizeShortCode(text: string): string | null {
  const t = text.toUpperCase().replace(/[\s-]/g, '').replace(/O/g, '0').replace(/[IL]/g, '1');
  if (t.length !== 12) return null;
  for (const ch of t) if (!ALPHA.includes(ch)) return null;
  return t;
}

export async function decodeShortCode(text: string): Promise<ShortSync | null> {
  const t = normalizeShortCode(text);
  if (!t) return null;
  let full = 0n;
  for (const ch of t) full = (full << 5n) | BigInt(ALPHA.indexOf(ch));
  const data = full & ((1n << 38n) - 1n);
  const sum = full >> 38n;
  if ((data & 3n) !== 1n) return null;
  if ((await checksum(data)) !== sum) return null;
  const pIdx = Number((data >> 2n) & 7n);
  const p = PLAYER_IDS[pIdx - 1];
  if (!p) return null;
  return {
    p,
    seq8: Number((data >> 5n) & 0xffn),
    cycle: Number((data >> 13n) & 7n),
    mode: (data >> 16n) & 1n ? 'add' : 'set',
    modules: maskToModules(data >> 17n),
  };
}

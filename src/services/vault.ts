// Carregamento dos cofres gerados no build.
import profilesJson from '../generated/profiles.json';
import masterJson from '../generated/master.vault.json';
import eventsJson from '../generated/events.vault.json';
import hiddenJson from '../generated/hidden.vault.json';
import buildInfo from '../generated/build-info.json';
import type { EventPayload, EventsVaultFile, HiddenVault, MasterVault, ProfilesBundle, PublicProfile, VaultFile } from '../types';
import { aesDecrypt, deriveEventKey, deriveVaultKey, fromB64, hashPin, importAesKey, obfuscationKey, toB64 } from './crypto';

export const profilesBundle = profilesJson as ProfilesBundle;
export const BUILD = buildInfo as { version: string; builtAt: string };
const masterFile = masterJson as VaultFile;
const eventsFile = eventsJson as EventsVaultFile;
const hiddenFile = hiddenJson as { iv: string; data: string };

export function getProfile(id: string): PublicProfile | undefined {
  return profilesBundle.profiles.find((p) => p.id === id);
}

/** Retorna o perfil correspondente ao PIN, ou null. */
export async function verifyPin(pin: string): Promise<PublicProfile | null> {
  if (!/^\d{4}$/.test(pin)) return null;
  const h = await hashPin(pin, profilesBundle.salt, profilesBundle.iterations);
  return profilesBundle.profiles.find((p) => p.pinHash === h) ?? null;
}

/** Deriva a chave do mestre a partir do PIN e a exporta (para lembrar o acesso). */
export async function masterKeyFromPin(pin: string): Promise<string> {
  const key = await deriveVaultKey(pin, masterFile.salt, masterFile.iterations, true);
  const raw = new Uint8Array(await crypto.subtle.exportKey('raw', key));
  return toB64(raw);
}

export async function openMasterVault(rawKeyB64: string): Promise<MasterVault> {
  const key = await importAesKey(fromB64(rawKeyB64));
  return JSON.parse(await aesDecrypt(key, masterFile.iv, masterFile.data)) as MasterVault;
}

let hiddenCache: HiddenVault | null = null;
export async function openHiddenVault(): Promise<HiddenVault> {
  if (hiddenCache) return hiddenCache;
  const key = await obfuscationKey();
  hiddenCache = JSON.parse(await aesDecrypt(key, hiddenFile.iv, hiddenFile.data)) as HiddenVault;
  return hiddenCache;
}

/** Resolve um código de 6 dígitos para o payload do evento, ou null. */
export async function resolveEventCode(code: string): Promise<EventPayload | null> {
  if (!/^\d{6}$/.test(code)) return null;
  const { lookup, key } = await deriveEventKey(code, eventsFile.salt, eventsFile.iterations);
  const entry = eventsFile.entries[lookup];
  if (!entry) return null;
  try {
    return JSON.parse(await aesDecrypt(key, entry.iv, entry.data)) as EventPayload;
  } catch {
    return null;
  }
}

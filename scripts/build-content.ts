/**
 * Build de conteúdo:
 *  1. Valida todo o conteúdo narrativo (IDs duplicados, referências, códigos).
 *  2. Gera src/generated/profiles.json (perfis públicos + hash do PIN).
 *  3. Criptografa o cofre do mestre (AES-GCM, chave PBKDF2 do PIN do mestre).
 *  4. Criptografa cada evento com uma chave derivada do próprio código.
 *  5. Ofusca o conteúdo oculto dos jogadores.
 *
 * Uso: npm run content        (gera)
 *      npm run validate       (somente valida)
 */
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import {
  aesEncrypt, deriveEventKey, deriveVaultKey, hashPin, obfuscationKey, randomBytes, toB64,
  EVENT_ITERATIONS, MASTER_ITERATIONS, PIN_ITERATIONS,
} from '../src/services/crypto.ts';
import type { EventsVaultFile, MasterVault, ProfilesBundle, VaultFile } from '../src/types/index.ts';
import { PLAYER_IDS } from '../src/types/index.ts';
import { events } from '../content-src/events.ts';
import { hidden } from '../content-src/hidden.ts';
import { profiles } from '../content-src/profiles.ts';
import { scenes, cycles } from '../content-src/master/scenes.ts';
import { story, rules, narrations, guide } from '../content-src/master/story.ts';
import { tapes } from '../content-src/master/tapes.ts';
import { timeline, npcs, locations, questions, evidence, tests, anomalies, anomalyIntensity } from '../content-src/master/world.ts';
import { radio, finalAct, outcomes, threats, sounds, checklist, electricalCombos } from '../content-src/master/session.ts';
import { mapLocations } from '../src/content/shared/map.ts';
import { narrative } from '../content-src/master/narrative/index.ts';
import { stations } from '../src/content/shared/radio.ts';
import { MODULES } from '../src/content/shared/modules.ts';

const root = join(dirname(fileURLToPath(import.meta.url)), '..');
const outDir = join(root, 'src', 'generated');
const checkOnly = process.argv.includes('--check');

const errors: string[] = [];
const warnings: string[] = [];

function dupes(label: string, ids: string[]) {
  const seen = new Set<string>();
  for (const id of ids) {
    if (seen.has(id)) errors.push(`${label}: ID duplicado "${id}"`);
    seen.add(id);
  }
  return seen;
}

/* ---------- Validação ---------- */
export function validate() {
  // Perfis
  dupes('Perfis', profiles.map((p) => p.id));
  dupes('PINs', profiles.map((p) => p.pin));
  for (const p of profiles) if (!/^\d{4}$/.test(p.pin)) errors.push(`Perfil ${p.id}: PIN deve ter exatamente 4 dígitos`);
  if (!profiles.some((p) => p.id === 'mestre')) errors.push('Perfil "mestre" ausente');

  // Eventos
  dupes('Eventos', events.map((e) => e.id));
  dupes('Códigos de evento', events.map((e) => e.code));
  const moduleIds = new Set(MODULES.map((m) => m.id));
  const tapeIds = dupes('Fitas', tapes.map((t) => t.id));
  for (const e of events) {
    if (!/^\d{6}$/.test(e.code)) errors.push(`Evento ${e.id}: código deve ter 6 dígitos`);
    if (profiles.some((p) => p.pin === e.code.slice(0, 4) && e.code.length === 4)) errors.push(`Evento ${e.id}: código conflita com PIN`);
    const all = [...e.actions, ...Object.values(e.perProfile ?? {}).flat()];
    for (const a of all) {
      if ((a.type === 'unlockModule' || a.type === 'lockModule') && !moduleIds.has(a.module)) errors.push(`Evento ${e.id}: módulo inexistente "${a.module}"`);
      if (a.type === 'unlockTape' && !tapeIds.has(a.tapeId)) errors.push(`Evento ${e.id}: fita inexistente "${a.tapeId}"`);
      if (a.type === 'setCycle' && !hidden.cycles[String(a.cycle)]) errors.push(`Evento ${e.id}: ciclo ${a.cycle} sem configuração visual`);
    }
    if (e.targets !== 'all') for (const t of e.targets) if (!PLAYER_IDS.includes(t)) errors.push(`Evento ${e.id}: alvo inválido "${t}"`);
    for (const p of Object.keys(e.perProfile ?? {})) if (!PLAYER_IDS.includes(p as never)) errors.push(`Evento ${e.id}: perfil inválido "${p}"`);
  }
  const codes = new Set(events.map((e) => e.code));

  // Mestre
  const npcIds = dupes('NPCs', npcs.map((n) => n.id));
  const evIds = dupes('Evidências', evidence.map((e) => e.id));
  const qIds = dupes('Perguntas', questions.map((q) => q.id));
  const soundIds = dupes('Sons', sounds.map((s) => s.id));
  const sceneIds = dupes('Cenas', scenes.map((s) => s.id));
  dupes('Linha do tempo', timeline.map((t) => t.id));
  dupes('Testes', tests.map((t) => t.id));
  dupes('Checklist', checklist.map((c) => c.id));
  dupes('História', [...story, ...rules, ...narrations, ...guide].map((s) => s.id));
  dupes('Documentos', hidden.documents.map((d) => d.id));
  dupes('Registros de câmera', hidden.cameraRecords.map((r) => r.id));
  const locIds = dupes('Locais', [...mapLocations, ...hidden.hiddenLocations].map((l) => l.id));
  dupes('Frequências', stations.map((s) => s.freq.toFixed(2)));

  for (const s of scenes) {
    for (const n of s.npcs) if (!npcIds.has(n)) errors.push(`Cena ${s.id}: NPC inexistente "${n}"`);
    for (const e of s.evidence) if (!evIds.has(e)) errors.push(`Cena ${s.id}: evidência inexistente "${e}"`);
    for (const a of s.audio) if (!soundIds.has(a)) errors.push(`Cena ${s.id}: áudio inexistente "${a}"`);
    for (const c of s.events) if (!codes.has(c)) errors.push(`Cena ${s.id}: código de evento inexistente "${c}"`);
    for (const n of s.next) if (!sceneIds.has(n)) errors.push(`Cena ${s.id}: próxima cena inexistente "${n}"`);
    for (const b of s.blocks) {
      if (b.kind === 'audio' && b.ref && !soundIds.has(b.ref)) errors.push(`Cena ${s.id}: áudio inexistente "${b.ref}"`);
      if (b.kind === 'evento' && b.ref && !codes.has(b.ref)) errors.push(`Cena ${s.id}: código inexistente "${b.ref}"`);
    }
  }
  for (const e of evidence) for (const q of e.questions) if (!qIds.has(q)) errors.push(`Evidência ${e.id}: pergunta inexistente "${q}"`);
  for (const l of locations) {
    if (!locIds.has(l.id)) errors.push(`Local secreto ${l.id}: não existe no mapa`);
    for (const n of l.npcs) if (!npcIds.has(n)) errors.push(`Local ${l.id}: NPC inexistente "${n}"`);
    for (const e of l.evidence) if (!evIds.has(e)) errors.push(`Local ${l.id}: evidência inexistente "${e}"`);
  }
  for (const r of radio) if (!stations.some((s) => s.freq.toFixed(2) === r.freq)) errors.push(`Roteiro de rádio ${r.freq}: frequência não configurada`);
  for (const c of cycles) if (c.code && !codes.has(c.code)) errors.push(`Ciclo ${c.cycle}: código inexistente`);

  // Narrativa (Conduzir sessão)
  {
    const n = narrative;
    const envIds = dupes('Ambientes', n.environments.map((e) => e.id));
    dupes('Números de ambiente', n.environments.map((e) => String(e.number)));
    const npcSet = new Set(npcs.map((x) => x.id));
    const codeSet = new Set(events.map((e) => e.code));
    const soundSet = new Set(sounds.map((x) => x.id));
    const clueIds = dupes('Pistas', n.clues.map((x) => x.id));
    const hIds = dupes('Acontecimentos', n.baseTimeline.map((h) => h.id));
    const storyIds = new Set(narrations.map((x) => x.id));
    dupes('Objetos', n.environments.flatMap((e) => e.objects.map((o) => o.id)));
    const checkH = (label: string, h: { location?: string; npcs?: string[]; events?: string[]; audio?: string[]; narrationRef?: string }) => {
      if (h.location && !envIds.has(h.location)) errors.push(`${label}: ambiente inexistente "${h.location}"`);
      for (const x of h.npcs ?? []) if (!npcSet.has(x)) errors.push(`${label}: NPC inexistente "${x}"`);
      for (const x of h.events ?? []) if (!codeSet.has(x)) errors.push(`${label}: código inexistente "${x}"`);
      for (const x of h.audio ?? []) if (!soundSet.has(x)) errors.push(`${label}: áudio inexistente "${x}"`);
      if (h.narrationRef && !storyIds.has(h.narrationRef)) errors.push(`${label}: narração inexistente "${h.narrationRef}"`);
    };
    for (const h of n.baseTimeline) checkH(`Acontecimento ${h.id}`, h);
    for (const cy of n.cycles) {
      for (const [id, ov] of Object.entries(cy.overrides)) {
        if (!hIds.has(id)) errors.push(`Ciclo ${cy.cycle}: substituição de acontecimento inexistente "${id}"`);
        checkH(`Ciclo ${cy.cycle} / ${id}`, ov);
      }
      for (const h of cy.extra) checkH(`Ciclo ${cy.cycle} / ${h.id}`, h);
      for (const x of cy.clues) if (!clueIds.has(x)) errors.push(`Ciclo ${cy.cycle}: pista inexistente "${x}"`);
      for (const x of cy.codes) if (!codeSet.has(x.code)) errors.push(`Ciclo ${cy.cycle}: código inexistente "${x.code}"`);
    }
    for (const e of n.environments) {
      for (const x of e.connections) if (!envIds.has(x)) errors.push(`Ambiente ${e.id}: conexão inexistente "${x}"`);
      for (const x of e.sounds) if (!soundSet.has(x)) errors.push(`Ambiente ${e.id}: áudio inexistente "${x}"`);
      for (const x of e.events) if (!codeSet.has(x)) errors.push(`Ambiente ${e.id}: código inexistente "${x}"`);
      if (!e.narration.first) errors.push(`Ambiente ${e.id}: sem narração de primeira entrada`);
      for (const o of e.objects) {
        for (const x of o.evidence ?? []) if (!clueIds.has(x)) errors.push(`Objeto ${o.id}: pista inexistente "${x}"`);
        for (const x of o.events ?? []) if (!codeSet.has(x)) errors.push(`Objeto ${o.id}: código inexistente "${x}"`);
        if (!o.found && !o.description) errors.push(`Objeto ${o.id}: sem descrição`);
      }
    }
    for (const rt of n.routines) {
      if (!npcSet.has(rt.npc)) errors.push(`Rotina: NPC inexistente "${rt.npc}"`);
      for (const st of rt.stops) if (!envIds.has(st.location)) errors.push(`Rotina ${rt.npc}: ambiente inexistente "${st.location}"`);
    }
    const mIds = new Set(n.mysteries.map((m) => m.id));
    for (const cl of n.clues) {
      if (!envIds.has(cl.location)) errors.push(`Pista ${cl.id}: ambiente inexistente "${cl.location}"`);
      for (const x of cl.related) if (!clueIds.has(x)) errors.push(`Pista ${cl.id}: relação inexistente "${x}"`);
      for (const x of cl.mysteries) if (!mIds.has(x)) errors.push(`Pista ${cl.id}: mistério inexistente "${x}"`);
    }
    for (const pr of n.procedure) if (!envIds.has(pr.location)) errors.push(`Procedimento ${pr.id}: ambiente inexistente`);
  }

  // Arquivos de mídia (ausência é apenas aviso: há placeholders)
  const pub = join(root, 'public', 'assets', 'audio');
  for (const s of stations) if (!existsSync(join(pub, 'radio', s.file))) warnings.push(`Áudio ausente (placeholder ativo): radio/${s.file}`);
  for (const t of tapes) if (!existsSync(join(pub, 'recordings', t.file))) warnings.push(`Áudio ausente (placeholder ativo): recordings/${t.file}`);
  for (const s of sounds) if (!existsSync(join(pub, s.file))) warnings.push(`Áudio ausente (placeholder ativo): ${s.file}`);
}

async function generate() {
  mkdirSync(outDir, { recursive: true });

  // Perfis
  const pinSalt = toB64(randomBytes(16));
  const bundle: ProfilesBundle = { salt: pinSalt, iterations: PIN_ITERATIONS, profiles: [] };
  for (const p of profiles) {
    bundle.profiles.push({
      id: p.id, characterName: p.characterName, displayName: p.displayName, chalet: p.chalet, avatar: p.avatar,
      pinHash: await hashPin(p.pin, pinSalt),
    });
  }
  writeFileSync(join(outDir, 'profiles.json'), JSON.stringify(bundle));

  // Cofre do mestre
  const master: MasterVault = {
    story, rules, guide, narrations, scenes, timeline, npcs, locations, evidence, questions, tests, anomalies, anomalyIntensity,
    radio, tapes, outcomes, finalAct, threats, sounds, checklist, events, hidden, cycles, electricalCombos, narrative,
  };
  const masterPin = profiles.find((p) => p.id === 'mestre')!.pin;
  const mSalt = toB64(randomBytes(16));
  const mKey = await deriveVaultKey(masterPin, mSalt, MASTER_ITERATIONS);
  const mEnc = await aesEncrypt(mKey, JSON.stringify(master));
  const mFile: VaultFile = { salt: mSalt, iterations: MASTER_ITERATIONS, ...mEnc };
  writeFileSync(join(outDir, 'master.vault.json'), JSON.stringify(mFile));

  // Eventos
  const eSalt = toB64(randomBytes(16));
  const eFile: EventsVaultFile = { salt: eSalt, iterations: EVENT_ITERATIONS, entries: {} };
  for (const ev of events) {
    const { code, ...payload } = ev;
    const { lookup, key } = await deriveEventKey(code, eSalt, EVENT_ITERATIONS);
    eFile.entries[lookup] = await aesEncrypt(key, JSON.stringify(payload));
  }
  writeFileSync(join(outDir, 'events.vault.json'), JSON.stringify(eFile));

  // Conteúdo oculto dos jogadores
  const hKey = await obfuscationKey();
  writeFileSync(join(outDir, 'hidden.vault.json'), JSON.stringify(await aesEncrypt(hKey, JSON.stringify(hidden))));

  // Informação de build (versão para o cache offline)
  const version = createHash('sha256').update(JSON.stringify(master)).update(String(Date.now())).digest('hex').slice(0, 10);
  writeFileSync(join(outDir, 'build-info.json'), JSON.stringify({ version, builtAt: new Date().toISOString() }));
}

validate();
for (const w of warnings) console.log(`  aviso: ${w}`);
if (warnings.length) console.log(`  (${warnings.length} arquivos de mídia usam placeholder — veja docs/LISTA-DE-AUDIOS.md)`);
if (errors.length) {
  for (const e of errors) console.error(`  ERRO: ${e}`);
  console.error(`Conteúdo inválido: ${errors.length} erro(s).`);
  process.exit(1);
}
console.log('Conteúdo válido.');
if (!checkOnly) {
  await generate();
  console.log('Cofres de conteúdo gerados em src/generated/.');
}

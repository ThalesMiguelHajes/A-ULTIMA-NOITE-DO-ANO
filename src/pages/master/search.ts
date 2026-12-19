import type { MasterVault } from '../../types';
import type { ModuleKey } from './MasterRoot';

export interface SearchHit {
  module: ModuleKey;
  focus?: string;
  title: string;
  text: string;
}

/** Índice de busca global sobre todo o conteúdo do mestre. */
export function buildSearchIndex(v: MasterVault): SearchHit[] {
  const h: SearchHit[] = [];
  const add = (module: ModuleKey, title: string, text: string, focus?: string) => h.push({ module, title, text: `${title} ${text}`, focus });
  v.story.forEach((s) => add('historia', s.title, s.body, s.id));
  v.rules.forEach((s) => add('historia', s.title, s.body, s.id));
  v.narrations.forEach((s) => add('guia', s.title, s.body, s.id));
  v.guide.forEach((s) => add('guia', s.title, s.body, s.id));
  v.scenes.forEach((s) => add('cena', `Cena: ${s.title}`, [s.goal, s.location, ...s.blocks.map((b) => b.text), s.success, s.failure].join(' '), s.id));
  v.timeline.forEach((t) => add('linha', `${t.time} — ${t.title}`, t.detail, t.id));
  v.npcs.forEach((n) => add('npcs', n.name, [n.occupation, n.appearance, n.personality, n.quote, n.secrets, n.role, ...n.routine, ...n.knows, ...n.cycleChanges.map((c) => c.text)].join(' '), n.id));
  [...v.hidden.hiddenLocations].forEach((l) => add('locais', l.name, l.description, l.id));
  v.locations.forEach((l) => add('locais', `Local ${l.id}`, [l.secret, ...l.objects, ...l.tests, ...l.cycleChanges].join(' '), l.id));
  v.evidence.forEach((e) => add('evidencias', e.title, e.description + ' ' + e.source, e.id));
  v.questions.forEach((q) => add('evidencias', q.title, q.clues.join(' '), q.id));
  v.tests.forEach((t) => add('testes', `${t.skill} DT ${t.dt}`, t.purpose + ' ' + t.failure, t.id));
  v.anomalies.forEach((a) => add('anomalias', `Anomalia ${a.n}`, a.text));
  v.radio.forEach((r) => add('radio', `${r.freq} MHz — ${r.title}`, [r.description, r.clue, r.script].join(' '), r.freq));
  v.tapes.forEach((t) => add('gravacoes', `${t.label} — ${t.title}`, t.transcript ?? '', t.id));
  const n = v.narrative;
  n.environments.forEach((e) => add('ambientes', `Ambiente ${String(e.number).padStart(2, '0')}: ${e.name}`, [e.short, ...Object.values(e.narration), ...e.objects.map((o) => `${o.name} ${o.description} ${o.found ?? ''}`), ...e.secrets].join(' '), e.id));
  n.baseTimeline.forEach((x) => add('linha', `${String(Math.floor(x.time / 60)).padStart(2, '0')}h${String(x.time % 60).padStart(2, '0')} — ${x.title}`, [x.narration, x.secret ?? '', ...(x.lines ?? []).map((l) => l.text)].join(' '), x.id));
  n.cycles.forEach((c) => Object.entries(c.overrides).forEach(([id, o]) => add('linha', `Ciclo ${c.cycle}: ${o.title ?? id}`, [o.change, o.narration ?? '', ...(o.lines ?? []).map((l) => l.text)].join(' '), id)));
  n.clues.forEach((c) => add('pistas', `${c.id} — ${c.name}`, [c.description, c.reveals, c.masterOnly].join(' '), c.id));
  v.events.forEach((e) => add('eventos', `${e.code} — ${e.name}`, [e.description, e.masterEffect].join(' '), e.code));
  v.outcomes.forEach((o) => add('desfechos', `Desfecho ${o.id} — ${o.title}`, o.narration + ' ' + o.requirements, o.id));
  add('desfechos', 'Ato final', v.finalAct.narration + ' ' + v.finalAct.objectives.join(' '));
  v.threats.forEach((t) => add('combate', t.name, t.notes + ' ' + t.abilities.map((a) => a.name + ' ' + a.text).join(' '), t.id));
  v.hidden.documents.forEach((d) => add('evidencias', `Documento: ${d.title}`, d.body, d.id));
  v.hidden.cameraRecords.forEach((r) => add('eventos', `Registro ${r.cam} ${r.label}`, r.frames.map((f) => f.at + ' ' + f.caption).join(' ')));
  return h;
}

// Componentes narrativos compartilhados: acontecimento, ambiente, objeto,
// Modo Narração e Consulta Rápida.
import { useEffect, useState, type ReactNode } from 'react';
import { BookOpenText, Check, Clock, Copy, DoorOpen, Eye, Hand, Maximize2, MapPin, Music, Package, Search, Users, X, Zap } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import type { EnvObject, Environment, HappeningStatus, ResolvedHappening, VariantKey } from '../../../types/narrative';
import { Modal } from '../../../components/ui';
import { EventCode, copy } from '../kit';
import { fmtTime } from '../../../utils/time';
import { objectsForCycle, VARIANT_LABEL } from '../../../features/narrative/engine';
import { soundboard } from '../../../features/audio/engine';
import { STATUS_LABEL, type Nar } from './useNar';
import { PLAYER_IDS } from '../../../types';

export function Txt({ text }: { text: string }) {
  return <>{text.split('\n\n').map((p, i) => <p key={i}>{p}</p>)}</>;
}

export function AudioChip({ ctx, id }: { ctx: MasterCtx; id: string }) {
  const s = ctx.vault.sounds.find((x) => x.id === id);
  const [on, setOn] = useState(() => soundboard.isPlaying(id));
  if (!s) return null;
  const toggle = async () => {
    if (soundboard.isPlaying(id)) {
      soundboard.stop(id, s.loop ? ctx.ms.sound.fade : 0);
      setOn(false);
    } else {
      await soundboard.play(s.id, s.file, s.recipe, { loop: s.loop, volume: ctx.ms.sound.volumes[s.id] ?? s.volume, fadeIn: s.loop ? ctx.ms.sound.fade : 0 });
      setOn(true);
    }
  };
  return (
    <button className={`chip audio ${on ? 'on' : ''}`} onClick={toggle} title={s.loop ? 'Ambiente (loop)' : 'Efeito'}>
      <Music size={12} /> {s.name}
    </button>
  );
}

export function EnvLink({ nar, id, onGo }: { nar: Nar; id: string; onGo: (id: string) => void }) {
  return <button className="chip env" onClick={() => onGo(id)}><MapPin size={12} /> {nar.envName(id)}</button>;
}

export function NpcChip({ ctx, nar, id }: { ctx: MasterCtx; nar: Nar; id: string }) {
  const l = nar.locate(id);
  return (
    <button className={`chip npc ${l.lock ? `lock-${l.lock}` : ''}`} onClick={() => ctx.go('npcs', id)} title={l.lock ? `${l.lock}` : 'Ficha do NPC'}>
      <Users size={12} /> {nar.npcName(id)}{l.lock ? ` · ${l.lock}` : ''}
    </button>
  );
}

/** Acontecimento completo (com tudo que o mestre precisa) ou resumido. */
export function HappeningCard({ ctx, nar, h, compact, hideSecret, onGoEnv, open: initialOpen }: { ctx: MasterCtx; nar: Nar; h: ResolvedHappening; compact?: boolean; hideSecret?: boolean; onGoEnv?: (id: string) => void; open?: boolean }) {
  const [open, setOpen] = useState(!!initialOpen || !compact);
  const st = nar.status(h);
  const past = h.time < ctx.ms.time;
  const story = h.narrationRef ? ctx.vault.story.find((s) => s.id === h.narrationRef) ?? ctx.vault.narrations.find((s) => s.id === h.narrationRef) : undefined;
  const narration = h.narration || story?.body || '';
  const goEnv = onGoEnv ?? ((id: string) => { nar.enter(id); ctx.go('conduzir'); });
  const key = `${h.cycle}:${h.id}`;
  return (
    <article className={`hp-card st-${st} ${past ? 'past' : ''} ${h.changes.length ? 'changed' : ''}`} id={`h-${h.id}`}>
      <header className="hp-head" onClick={() => compact && setOpen((o) => !o)}>
        <span className="hp-time">{fmtTime(h.time)}</span>
        <strong className="hp-title">{h.title}</strong>
        {h.isExtra && <span className="tag tiny">exclusivo do ciclo</span>}
        {h.irreversible && <span className="tag tiny danger">irreversível</span>}
        <span className={`tag tiny st st-${st}`}>{STATUS_LABEL[st]}</span>
      </header>
      {open && (
        <div className="hp-body">
          <div className="chips">
            <EnvLink nar={nar} id={h.location} onGo={goEnv} />
            {h.npcs.map((id) => <NpcChip key={id} ctx={ctx} nar={nar} id={id} />)}
          </div>
          {h.changes.length > 0 && (
            <section className="block block-instrucao hp-changes">
              <span className="block-kind">O QUE MUDA NESTE CICLO</span>
              {h.changes.map((c, i) => <p key={i}>{c}</p>)}
            </section>
          )}
          {narration && (
            <section className="block block-narracao">
              <span className="block-kind">NARRAÇÃO</span>
              <Txt text={narration} />
              <div className="row">
                <button className="icon-btn" title="Modo leitura" onClick={() => ctx.read(`${fmtTime(h.time)} — ${h.title}`, narration)}><BookOpenText size={15} /></button>
                <button className="icon-btn" title="Copiar" onClick={() => copy(narration)}><Copy size={15} /></button>
              </div>
            </section>
          )}
          {h.lines && h.lines.length > 0 && (
            <section className="block hp-lines">
              <span className="block-kind">FALAS</span>
              {h.lines.map((l, i) => <p key={i}><strong>{nar.npcName(l.npc)}:</strong> “{l.text}”</p>)}
            </section>
          )}
          {h.details && h.details.length > 0 && <ul className="hp-details">{h.details.map((d, i) => <li key={i}>{d}</li>)}</ul>}
          {h.questions && h.questions.length > 0 && (
            <section className="block block-preparacao"><span className="block-kind">PERGUNTE AOS JOGADORES</span><ul>{h.questions.map((q, i) => <li key={i}>{q}</li>)}</ul></section>
          )}
          {!hideSecret && h.tests && h.tests.length > 0 && <section className="block block-teste"><span className="block-kind">TESTES</span><ul>{h.tests.map((t, i) => <li key={i}>{t}</li>)}</ul></section>}
          {!hideSecret && h.secret && <section className="block block-segredo"><span className="block-kind">SEGREDO</span><p>{h.secret}</p></section>}
          {!hideSecret && h.consequences && <section className="block block-consequencia"><span className="block-kind">CONSEQUÊNCIAS</span><p>{h.consequences}</p></section>}
          {(h.events?.length || h.audio?.length) ? (
            <div className="chips">
              {!hideSecret && h.events?.map((c) => <EventCode key={c} code={c} compact />)}
              {h.audio?.map((a) => <AudioChip key={a} ctx={ctx} id={a} />)}
            </div>
          ) : null}
          <div className="hp-foot">
            <select value={st} onChange={(e) => nar.setStatus(h, e.target.value as HappeningStatus)} aria-label="Estado do acontecimento">
              {Object.entries(STATUS_LABEL).map(([k, v]) => <option key={k} value={k}>{v}</option>)}
            </select>
            <button className="m-tbtn" onClick={() => ctx.requestTime(h.time)}><Clock size={14} /> Ir para {fmtTime(h.time)}</button>
            <input className="hp-note" value={nar.n.hNotes[key] ?? ''} onChange={(e) => nar.setNar((x) => ({ ...x, hNotes: { ...x.hNotes, [key]: e.target.value } }))} placeholder="Nota do mestre…" aria-label="Nota" />
          </div>
        </div>
      )}
    </article>
  );
}

const playerName = (ctx: MasterCtx, p: string) => ctx.ms.nar.characters[p]?.character || p.toUpperCase();

/** Modal de objeto clicável. */
export function ObjectModal({ ctx, nar, obj, onClose }: { ctx: MasterCtx; nar: Nar; obj: (EnvObject & { cycleNote?: string }) | null; onClose: () => void }) {
  if (!obj) return null;
  const s = nar.objState(obj.id);
  return (
    <Modal open onClose={onClose} title={obj.name} wide>
      <p>{obj.description}</p>
      {obj.cycleNote && <p className="iv-change">Neste ciclo: {obj.cycleNote}</p>}
      {obj.actions && obj.actions.length > 0 && <p><strong>Ações possíveis:</strong> {obj.actions.join(' · ')}</p>}
      {obj.tests && obj.tests.length > 0 && <section className="block block-teste"><span className="block-kind">TESTE</span><ul>{obj.tests.map((t) => <li key={t}>{t}</li>)}</ul></section>}
      {obj.found && <section className="block block-narracao"><span className="block-kind">O QUE É ENCONTRADO</span><Txt text={obj.found} /></section>}
      {obj.failure && <section className="block block-consequencia"><span className="block-kind">EM CASO DE FALHA</span><p>{obj.failure}</p></section>}
      {obj.secret && <section className="block block-segredo"><span className="block-kind">SEGREDO</span><p>{obj.secret}</p></section>}
      {obj.evidence && obj.evidence.length > 0 && (
        <div className="chips">
          {obj.evidence.map((e) => {
            const c = nar.nv.clues.find((x) => x.id === e);
            const found = nar.clueFound(e);
            return (
              <button key={e} className={`chip clue ${found ? 'on' : ''}`} onClick={() => nar.markClue(e, s.by)} title={found ? 'Já descoberta' : 'Marcar como descoberta'}>
                {found ? <Check size={12} /> : <Search size={12} />} {e} — {c?.name ?? ''}
              </button>
            );
          })}
        </div>
      )}
      {obj.events && obj.events.length > 0 && <div className="chips">{obj.events.map((c) => <EventCode key={c} code={c} compact />)}</div>}
      <div className="obj-state">
        <label className="check"><input type="checkbox" checked={!!s.investigated} onChange={(e) => nar.setObj(obj.id, { investigated: e.target.checked })} /> Investigado</label>
        {obj.collectable && <label className="check"><input type="checkbox" checked={!!s.collected} onChange={(e) => nar.setObj(obj.id, { collected: e.target.checked })} /> Coletado</label>}
        <select value={s.by ?? ''} onChange={(e) => nar.setObj(obj.id, { by: e.target.value || undefined })} aria-label="Quem encontrou">
          <option value="">Quem?</option>
          {PLAYER_IDS.map((p) => <option key={p} value={playerName(ctx, p)}>{playerName(ctx, p)}</option>)}
        </select>
      </div>
      <div className="row wrap">
        {obj.time ? <button className="m-tbtn gold" onClick={() => { nar.setObj(obj.id, { investigated: true }); ctx.requestTime(ctx.ms.time + obj.time!); onClose(); }}><Clock size={14} /> Aceitar tempo (+{obj.time} min)</button> : null}
        <button className="m-tbtn" onClick={() => { nar.setObj(obj.id, { investigated: true }); onClose(); }}>Marcar investigado sem passar tempo</button>
      </div>
    </Modal>
  );
}

/** Painel completo de um ambiente. */
export function EnvDetail({ ctx, nar, env, hideSecret, onGo, onTake, here }: { ctx: MasterCtx; nar: Nar; env: Environment; hideSecret?: boolean; onGo: (id: string) => void; onTake?: (id: string) => void; here?: boolean }) {
  const [obj, setObj] = useState<(EnvObject & { cycleNote?: string }) | null>(null);
  const variant = nar.variantFor(env);
  const manual = nar.n.variant[env.id];
  const text = env.narration[variant] ?? env.narration.first ?? '';
  const npcs = nar.npcsAt(env.id);
  const objects = objectsForCycle(env, ctx.ms.cycle);
  const nowH = nar.list.filter((h) => h.location === env.id && Math.abs(h.time - ctx.ms.time) <= 30);
  const pendingClues = nar.nv.clues.filter((c) => c.location === env.id && !nar.clueFound(c.id));
  return (
    <div className="env-detail">
      <header className="env-head">
        <span className="env-num">{String(env.number).padStart(2, '0')}</span>
        <div>
          <h2 className="m-h1">{env.name}</h2>
          <p className="muted">{env.short}</p>
        </div>
        {!here && <button className="m-tbtn gold" onClick={() => (onTake ?? onGo)(env.id)}><DoorOpen size={14} /> Levar a cena para cá</button>}
      </header>
      {env.hiddenUntil && <p className="tiny muted">Acesso: {env.hiddenUntil}</p>}
      <div className="variant-bar" role="tablist" aria-label="Variação da narração">
        {(Object.keys(VARIANT_LABEL) as VariantKey[]).filter((k) => env.narration[k]).map((k) => (
          <button key={k} role="tab" aria-selected={variant === k} className={`seg-btn ${variant === k ? 'on' : ''}`} onClick={() => nar.setNar((x) => ({ ...x, variant: { ...x.variant, [env.id]: k } }))}>{VARIANT_LABEL[k]}</button>
        ))}
        {manual && <button className="seg-btn" onClick={() => nar.setNar((x) => { const v = { ...x.variant }; delete v[env.id]; return { ...x, variant: v }; })}>Automático</button>}
      </div>
      <section className="block block-narracao">
        <span className="block-kind">NARRAÇÃO — {VARIANT_LABEL[variant].toUpperCase()}{manual ? ' (manual)' : ''}</span>
        <Txt text={text} />
        <div className="row">
          <button className="icon-btn" title="Modo leitura" onClick={() => ctx.read(env.name, text)}><BookOpenText size={15} /></button>
          <button className="icon-btn" title="Copiar" onClick={() => copy(text)}><Copy size={15} /></button>
        </div>
      </section>
      <dl className="sense">
        <div><dt>Sons</dt><dd className="chips">{env.sounds.length ? env.sounds.map((s) => <AudioChip key={s} ctx={ctx} id={s} />) : '—'}</dd></div>
        <div><dt>Cheiro</dt><dd>{env.smell}</dd></div>
        <div><dt>Temperatura</dt><dd>{env.temperature}</dd></div>
        <div><dt>Iluminação</dt><dd>{nar.blackout ? 'Sem energia. ' : ''}{env.lighting}</dd></div>
        {env.occupants && <div><dt>Ocupantes</dt><dd>{env.occupants}</dd></div>}
      </dl>
      <h3 className="m-h3"><Users size={14} /> NPCs aqui agora</h3>
      <div className="chips">{npcs.length ? npcs.map((id) => <NpcChip key={id} ctx={ctx} nar={nar} id={id} />) : <span className="muted tiny">Ninguém pela rotina.</span>}</div>
      {nowH.length > 0 && (
        <>
          <h3 className="m-h3"><Zap size={14} /> Acontecimentos aqui (±30 min)</h3>
          {nowH.map((h) => <HappeningCard key={h.id} ctx={ctx} nar={nar} h={h} compact hideSecret={hideSecret} onGoEnv={onGo} />)}
        </>
      )}
      <h3 className="m-h3"><Hand size={14} /> Objetos</h3>
      <div className="obj-grid">
        {objects.map((o) => {
          const s = nar.objState(o.id);
          return (
            <button key={o.id} className={`obj ${s.investigated ? 'done' : ''} ${s.collected ? 'taken' : ''}`} onClick={() => setObj(o)}>
              <strong>{o.name}</strong>
              <span className="tiny">{o.description}</span>
              <span className="obj-tags">
                {o.tests?.length ? <em>teste</em> : null}
                {o.evidence?.length && !hideSecret ? <em>{o.evidence.join(' ')}</em> : null}
                {o.collectable ? <em><Package size={10} /> coletável</em> : null}
                {o.cycleNote ? <em className="hot">muda</em> : null}
                {s.investigated ? <em><Eye size={10} /> visto</em> : null}
                {s.collected ? <em>com {s.by ?? 'alguém'}</em> : null}
              </span>
            </button>
          );
        })}
      </div>
      {env.items && env.items.length > 0 && <p className="tiny"><strong>Itens:</strong> {env.items.join(', ')}</p>}
      {!hideSecret && env.tests.length > 0 && <section className="block block-teste"><span className="block-kind">TESTES</span><ul>{env.tests.map((t) => <li key={t}>{t}</li>)}</ul></section>}
      {!hideSecret && env.secrets.length > 0 && <section className="block block-segredo"><span className="block-kind">SEGREDOS</span><ul>{env.secrets.map((t) => <li key={t}>{t}</li>)}</ul></section>}
      {!hideSecret && pendingClues.length > 0 && <p className="tiny"><strong>Pistas pendentes aqui:</strong> {pendingClues.map((c) => `${c.id} ${c.name}`).join(' · ')}</p>}
      {!hideSecret && env.events.length > 0 && <div className="chips">{env.events.map((c) => <EventCode key={c} code={c} compact />)}</div>}
      {env.specialScene && <section className="block block-preparacao"><span className="block-kind">CENA ESPECIAL</span><p>{env.specialScene}</p></section>}
      <h3 className="m-h3"><Clock size={14} /> Tempo de investigação</h3>
      <p className="tiny muted">{env.investigationTime}</p>
      <div className="row wrap">
        {nar.nv.timeCosts.map((t) => <button key={t.label} className="m-tbtn" onClick={() => ctx.requestTime(ctx.ms.time + t.minutes)}>{t.label} +{t.minutes}</button>)}
      </div>
      <h3 className="m-h3"><DoorOpen size={14} /> Saídas</h3>
      <div className="chips">{env.connections.map((c) => <EnvLink key={c} nar={nar} id={c} onGo={onGo} />)}</div>
      <label className="m-label">Notas do mestre
        <textarea rows={2} value={nar.n.envNotes[env.id] ?? ''} onChange={(e) => nar.setNar((x) => ({ ...x, envNotes: { ...x.envNotes, [env.id]: e.target.value } }))} />
      </label>
      <ObjectModal ctx={ctx} nar={nar} obj={obj} onClose={() => setObj(null)} />
    </div>
  );
}

/** MODO NARRAÇÃO: só o que pode ser lido em voz alta. */
export function NarrationMode({ ctx, nar, env, onClose }: { ctx: MasterCtx; nar: Nar; env: Environment; onClose: () => void }) {
  const [size, setSize] = useState(() => Number(localStorage.getItem('vdc:v1:mestre:narrsize')) || 30);
  useEffect(() => localStorage.setItem('vdc:v1:mestre:narrsize', String(size)), [size]);
  useEffect(() => {
    const k = (e: KeyboardEvent) => e.key === 'Escape' && onClose();
    window.addEventListener('keydown', k);
    return () => window.removeEventListener('keydown', k);
  }, [onClose]);
  const variant = nar.variantFor(env);
  const now = nar.list.filter((h) => h.location === env.id && Math.abs(h.time - ctx.ms.time) <= 15);
  const parts: { title: string; text: string }[] = [{ title: env.name, text: env.narration[variant] ?? env.narration.first ?? '' }];
  for (const h of now) {
    const story = h.narrationRef ? ctx.vault.story.find((s) => s.id === h.narrationRef) : undefined;
    const text = [h.narration || story?.body || '', ...(h.lines ?? []).map((l) => `${nar.npcName(l.npc)}: “${l.text}”`)].filter(Boolean).join('\n\n');
    if (text) parts.push({ title: `${fmtTime(h.time)} — ${h.title}`, text });
  }
  const all = parts.map((p) => p.text).join('\n\n');
  return (
    <div className="reading narr-mode" role="dialog" aria-modal="true" aria-label="Modo narração">
      <div className="reading-bar">
        <strong>Modo narração · {fmtTime(ctx.ms.time)}</strong>
        <div className="row">
          <button className="m-tbtn" onClick={() => setSize((s) => Math.max(16, s - 2))} aria-label="Diminuir fonte">A−</button>
          <button className="m-tbtn" onClick={() => setSize((s) => Math.min(72, s + 2))} aria-label="Aumentar fonte">A+</button>
          <button className="m-tbtn" onClick={() => copy(all)} aria-label="Copiar"><Copy size={16} /></button>
          <button className="m-tbtn" onClick={() => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen?.())} aria-label="Tela cheia"><Maximize2 size={16} /></button>
          <button className="m-tbtn gold" onClick={onClose} aria-label="Voltar ao painel"><X size={16} /> Voltar</button>
        </div>
      </div>
      <div className="reading-text" style={{ fontSize: size }}>
        {parts.map((p, i) => (
          <section key={i} className="narr-part">
            <h2>{p.title}</h2>
            <Txt text={p.text} />
          </section>
        ))}
      </div>
    </div>
  );
}

/** CONSULTA RÁPIDA do ambiente atual. */
export function QuickRef({ ctx, nar, env }: { ctx: MasterCtx; nar: Nar; env: Environment }) {
  const next = nar.list.find((h) => h.time >= ctx.ms.time && h.location === env.id) ?? nar.list.find((h) => h.time >= ctx.ms.time);
  const clues = [...new Set(env.objects.flatMap((o) => o.evidence ?? []))];
  const Row = ({ k, children }: { k: string; children: ReactNode }) => <div className="qr-row"><dt>{k}</dt><dd>{children}</dd></div>;
  return (
    <dl className="quickref">
      <Row k="Resumo">{env.short}</Row>
      <Row k="NPCs">{nar.npcsAt(env.id).map(nar.npcName).join(', ') || '—'}</Row>
      <Row k="Pistas">{clues.map((c) => `${c}${nar.clueFound(c) ? ' ✓' : ''}`).join(' · ') || '—'}</Row>
      <Row k="Testes">{env.tests.join(' · ') || env.objects.flatMap((o) => o.tests ?? []).slice(0, 4).join(' · ') || '—'}</Row>
      <Row k="Próximo">{next ? `${fmtTime(next.time)} ${next.title} (${nar.envName(next.location)})` : '—'}</Row>
      <Row k="Saídas">{env.connections.map(nar.envName).join(' · ')}</Row>
    </dl>
  );
}

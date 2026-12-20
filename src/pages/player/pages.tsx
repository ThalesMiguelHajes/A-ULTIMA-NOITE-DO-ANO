import { mesaEnabled } from '../../services/mesa';
import { loadPlayer } from '../../services/cloudsave';
import { migratePlayerState } from '../../features/player/state';
import { useState } from 'react';
import {
  BedDouble, CalendarClock, CassetteTape as Cassette, Cctv, ChevronRight, CloudRain, ConciergeBell, Dices, Download, FlaskConical, FolderOpen, Gift, KeyRound, Layers,
  LogOut, Map as MapIcon, MessageSquare, Minus, Plus, Radio, Settings, ShoppingBag, Sunrise, Trash2, UtensilsCrossed, Wifi, Zap, type LucideIcon,
} from 'lucide-react';
import type { PlayerCtx } from './PlayerApp';
import { hotel, menu, schedule } from '../../content/shared/hotel';
import { MODULES } from '../../content/shared/modules';
import { ValleyIllustration } from '../../components/Brand';
import { Confirm, Empty, toast } from '../../components/ui';
import { corrupt } from '../../utils/corrupt';
import { fmtTime, cycleLabel } from '../../utils/time';
import { uid } from '../../utils/random';
import { processCode } from '../../features/player/actions';
import { downloadText, shareText } from '../../utils/download';
import { BUILD } from '../../services/vault';
import { disableOffline, enableOffline } from '../../services/offline';
import { storage } from '../../services/storage';
import { createPlayerState } from '../../features/player/state';
import { effectiveLoad } from '../../features/electrical/panel';

export const ICONS: Record<string, LucideIcon> = {
  BedDouble, Map: MapIcon, UtensilsCrossed, CalendarClock, CloudRain, MessageSquare, ConciergeBell, KeyRound, Dices, Radio, Cassette, Cctv, FolderOpen, Zap, Gift, FlaskConical, Layers, Sunrise,
};

const T = (ctx: PlayerCtx, text: string) => corrupt(text, ctx.state.theme ?? ctx.cv.level);

/* ---------------- Início ---------------- */
export function HomePage(ctx: PlayerCtx & { unread: number }) {
  const { profile, cv, state, has, navigate } = ctx;
  const weather = state.weather ?? cv.weather;
  const level = state.theme ?? cv.level;
  const greet = cv.greetingOverride ?? (state.time < 18 * 60 ? 'Boa tarde' : 'Boa noite');
  const tools = MODULES.filter((m) => !m.base && has(m.id) && m.id !== 'subsolo');
  const quick = MODULES.filter((m) => m.base && has(m.id) && !['dados'].includes(m.id));
  return (
    <div className="page home">
      <section className={`hero ${cv.photoAltered ? 'hero-altered' : ''}`}>
        <ValleyIllustration altered={level} className="hero-img" />
        <div className="hero-text">
          <p className="hero-kicker">{T(ctx, cv.dateText ?? `${hotel.weekday}, ${hotel.dateText}`)}</p>
          <h1 className="hero-title">
            {greet}, {profile.displayName}.
          </h1>
          <p className="hero-slogan">{hotel.slogan}</p>
        </div>
      </section>

      <section className="stat-row" aria-label="Agora na pousada">
        <div className="stat">
          <span className="stat-label">Horário</span>
          <span className="stat-value">—</span>
        </div>
        <div className="stat">
          <span className="stat-label">Temperatura</span>
          <span className="stat-value">{weather.temperature}°C</span>
        </div>
        <div className="stat">
          <span className="stat-label">Tempo</span>
          <span className="stat-value small">{weather.condition}</span>
        </div>
      </section>

      {has('reserva') && (
        <button className="card card-link" onClick={() => navigate('/reserva')}>
          <div>
            <p className="card-kicker">Sua reserva</p>
            <p className="card-title">{profile.chalet} · {hotel.reservation.nights} noites</p>
            <p className="muted">Check-in {T(ctx, hotel.reservation.checkin)}</p>
          </div>
          <ChevronRight />
        </button>
      )}

      {tools.length > 0 && (
        <section>
          <h2 className="section-title">Seus acessos</h2>
          <div className="tile-grid">
            {tools.map((m) => {
              const Icon = ICONS[m.icon] ?? KeyRound;
              return (
                <button key={m.id} className="tile tile-special" onClick={() => navigate(m.route)}>
                  <Icon size={26} />
                  <span>{m.label}</span>
                </button>
              );
            })}
          </div>
        </section>
      )}

      <section>
        <h2 className="section-title">Avisos</h2>
        <div className="notices">
          {cv.notices.map((n, i) => (
            <article key={i} className={`notice-card ${n.old ? 'old' : ''}`}>
              <h3>{T(ctx, n.title)}</h3>
              <p>{T(ctx, n.body)}</p>
            </article>
          ))}
        </div>
      </section>

      {has('mensagens') && (
        <button className="card card-link" onClick={() => navigate('/mensagens')}>
          <div>
            <p className="card-kicker">Mensagens</p>
            <p className="card-title">{ctx.unread ? `${ctx.unread} não lida${ctx.unread > 1 ? 's' : ''}` : 'Nenhuma mensagem nova'}</p>
          </div>
          <ChevronRight />
        </button>
      )}

      <section>
        <h2 className="section-title">Serviços</h2>
        <div className="tile-grid">
          {quick.map((m) => {
            const Icon = ICONS[m.icon] ?? KeyRound;
            return (
              <button key={m.id} className="tile" onClick={() => navigate(m.route)}>
                <Icon size={24} />
                <span>{m.label}</span>
              </button>
            );
          })}
        </div>
      </section>

      <section className="services-list">
        <h2 className="section-title">Na pousada</h2>
        {hotel.services.map((s) => (
          <div key={s.id} className="service">
            <h3>{s.title}</h3>
            <p>{s.text}</p>
          </div>
        ))}
      </section>
    </div>
  );
}

/* ---------------- Serviços (todos os módulos) ---------------- */
export function ToolsPage(ctx: PlayerCtx) {
  const visible = MODULES.filter((m) => ctx.has(m.id) && m.id !== 'subsolo');
  const route = (r: string) => r;
  return (
    <div className="page">
      <h1 className="page-title">Serviços</h1>
      <div className="list">
        {visible.map((m) => {
          const Icon = ICONS[m.icon] ?? KeyRound;
          return (
            <button key={m.id} className={`list-item ${m.base ? '' : 'special'}`} onClick={() => ctx.navigate(route(m.route))}>
              <Icon size={22} />
              <span className="list-main">
                <span className="list-title">{m.label}</span>
                <span className="list-sub">{m.description}</span>
              </span>
              <ChevronRight size={18} />
            </button>
          );
        })}
        <button className="list-item" onClick={() => ctx.navigate('/config')}>
          <Settings size={22} />
          <span className="list-main">
            <span className="list-title">Configurações</span>
            <span className="list-sub">Preferências e conta</span>
          </span>
          <ChevronRight size={18} />
        </button>
      </div>
    </div>
  );
}

/* ---------------- Reserva ---------------- */
export function ReservaPage(ctx: PlayerCtx) {
  const r = hotel.reservation;
  const card = (dup = false) => (
    <article className={`reservation ${dup ? 'dup' : ''}`} key={dup ? 'b' : 'a'}>
      <div className="res-head">
        <span className="card-kicker">Reserva confirmada</span>
        <span className="res-code">{r.code}</span>
      </div>
      <dl className="res-grid">
        <dt>Hóspede</dt>
        <dd>{ctx.profile.characterName}</dd>
        <dt>Acomodação</dt>
        <dd>{ctx.profile.chalet}</dd>
        <dt>Grupo</dt>
        <dd>{r.group}</dd>
        <dt>Check-in</dt>
        <dd>{T(ctx, r.checkin)}</dd>
        <dt>Check-out</dt>
        <dd>{r.checkout}</dd>
        <dt>Plano</dt>
        <dd>{r.plan}</dd>
        <dt>Responsável</dt>
        <dd>{r.responsible}</dd>
      </dl>
    </article>
  );
  return (
    <div className="page">
      <h1 className="page-title">Minha reserva</h1>
      {card()}
      {ctx.cv.duplicateReservation && card(true)}
      <section className="info-block">
        <h2 className="section-title">Informações de hospedagem</h2>
        <p><strong>Horários:</strong> {hotel.checkin}</p>
        <p><strong>Café da manhã:</strong> {hotel.breakfast}</p>
        <p><strong>Jantar:</strong> {hotel.dinner}</p>
        <p><strong>Recepção:</strong> {hotel.reception.hours} · {hotel.reception.phone}</p>
        <p className="wifi"><Wifi size={16} /> <strong>{hotel.wifi.network}</strong> · senha <code>{hotel.wifi.password}</code></p>
      </section>
      <section className="info-block">
        <h2 className="section-title">Política de silêncio</h2>
        <p>{hotel.silence}</p>
        <h2 className="section-title">Regras da pousada</h2>
        <ul className="rules">{hotel.rules.map((x) => <li key={x}>{x}</li>)}</ul>
      </section>
      <section className="info-block">
        <h2 className="section-title">Sobre a pousada</h2>
        {hotel.about.split('\n\n').map((p) => <p key={p}>{p}</p>)}
        <h2 className="section-title">A região</h2>
        <p>{hotel.region}</p>
      </section>
    </div>
  );
}

/* ---------------- Cardápio ---------------- */
const brl = (n: number) => n.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });

export function CardapioPage(ctx: PlayerCtx) {
  return (
    <div className="page">
      <h1 className="page-title">Cardápio</h1>
      <p className="muted">Cozinha serrana · ingredientes da região</p>
      {menu.map((sec) => (
        <section key={sec.id} className="menu-sec">
          <h2 className="section-title">{sec.title}</h2>
          {sec.items.map((it) => (
            <div key={it.id} className="menu-item">
              <div>
                <h3>{T(ctx, it.name)}</h3>
                <p>{it.desc}</p>
              </div>
              <span className="price">{brl(it.price)}</span>
            </div>
          ))}
        </section>
      ))}
    </div>
  );
}

/* ---------------- Programação ---------------- */
export function ProgramacaoPage(ctx: PlayerCtx) {
  const items = ctx.cv.duplicateMessages && ctx.cv.level >= 3 ? [...schedule, schedule[0]] : schedule;
  return (
    <div className="page">
      <h1 className="page-title">Programação</h1>
      <p className="muted">{T(ctx, hotel.dateText)}</p>
      <ol className="agenda">
        {items.map((s, i) => {
          const past = false; // não revela o horário narrativo
          return (
            <li key={i} className={past ? 'past' : ''}>
              <span className="agenda-time">{s.time}</span>
              <span>
                <strong>{T(ctx, s.title)}</strong>
                <span className="muted"> · {s.place}</span>
              </span>
            </li>
          );
        })}
      </ol>
    </div>
  );
}

/* ---------------- Clima ---------------- */
export function ClimaPage(ctx: PlayerCtx) {
  const w = ctx.state.weather ?? ctx.cv.weather;
  return (
    <div className="page">
      <h1 className="page-title">Previsão do tempo</h1>
      <section className="weather-now">
        <CloudRain size={48} />
        <div>
          <p className="weather-temp">{w.temperature}°C</p>
          <p>{T(ctx, w.condition)}</p>
          <p className="muted">{w.detail}</p>
        </div>
      </section>
      <p className="muted">Urubici</p>
      <div className="forecast">
        {ctx.cv.forecast.map((f, i) => (
          <div key={i} className="forecast-day">
            <span className="fd-label">{f.label}</span>
            <span className="fd-temp">{f.temp}</span>
            <span className="fd-cond">{T(ctx, f.condition)}</span>
          </div>
        ))}
      </div>
      {ctx.cv.impossibleTemps && (
        <div className="temps-strip" aria-label="Sensores da pousada">
          {ctx.cv.impossibleTemps.map((t, i) => (
            <span key={i}>Sensor {i + 1}: {t}°C</span>
          ))}
        </div>
      )}
    </div>
  );
}

/* ---------------- Serviço de quarto ---------------- */
export function ServicoPage(ctx: PlayerCtx) {
  const [cart, setCart] = useState<Record<string, number>>({});
  const [note, setNote] = useState('');
  const items = menu.flatMap((s) => s.items).filter((i) => i.roomService);
  const total = items.reduce((a, i) => a + (cart[i.id] ?? 0) * i.price, 0);
  const count = Object.values(cart).reduce((a, b) => a + b, 0);
  const orders = ctx.state.cycleState.orders;
  const set = (id: string, d: number) => setCart((c) => ({ ...c, [id]: Math.max(0, Math.min(9, (c[id] ?? 0) + d)) }));
  function confirm() {
    const order = {
      id: uid('o'),
      items: items.filter((i) => cart[i.id]).map((i) => ({ id: i.id, name: i.name, qty: cart[i.id], price: i.price })),
      note,
      at: new Date().toISOString(),
      narrativeTime: ctx.state.time,
    };
    ctx.setState((s) => ({ ...s, cycleState: { ...s.cycleState, orders: [...s.cycleState.orders, order] } }));
    setCart({});
    setNote('');
    toast('Pedido registrado. A cozinha foi avisada.', 'ok');
  }
  return (
    <div className="page">
      <h1 className="page-title">Serviço de quarto</h1>
      <p className="muted">Entrega no {ctx.profile.chalet} em cerca de 30 minutos. Até as 23h.</p>
      <div className="rs-list">
        {items.map((i) => (
          <div key={i.id} className="rs-item">
            <div>
              <h3>{i.name}</h3>
              <span className="price">{brl(i.price)}</span>
            </div>
            <div className="stepper">
              <button className="icon-btn" onClick={() => set(i.id, -1)} aria-label={`Remover ${i.name}`} disabled={!cart[i.id]}>
                <Minus size={18} />
              </button>
              <span aria-live="polite">{cart[i.id] ?? 0}</span>
              <button className="icon-btn" onClick={() => set(i.id, 1)} aria-label={`Adicionar ${i.name}`}>
                <Plus size={18} />
              </button>
            </div>
          </div>
        ))}
      </div>
      <label className="field">
        <span>Observações</span>
        <textarea value={note} onChange={(e) => setNote(e.target.value)} rows={2} placeholder="Ex.: sem cebola, talheres extras…" />
      </label>
      <div className="cart-bar">
        <span>
          <ShoppingBag size={18} /> {count} {count === 1 ? 'item' : 'itens'} · <strong>{brl(total)}</strong>
        </span>
        <button className="btn btn-gold" disabled={!count} onClick={confirm}>
          Confirmar pedido
        </button>
      </div>
      <p className="tiny muted">Solicitação simulada, registrada apenas neste aparelho.</p>
      {orders.length > 0 && (
        <section>
          <h2 className="section-title">Pedidos de hoje</h2>
          {orders.map((o) => (
            <div key={o.id} className="order">
              <strong>{fmtTime(o.narrativeTime)}</strong> — {o.items.map((i) => `${i.qty}× ${i.name}`).join(', ')}
              <span className="muted"> · Em preparo</span>
            </div>
          ))}
        </section>
      )}
    </div>
  );
}

/* ---------------- Inserir código ---------------- */
export function CodigoPage(ctx: PlayerCtx) {
  const [code, setCode] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  async function submit() {
    setBusy(true);
    setError('');
    try {
      const r = await processCode(ctx.state, code);
      if (!r.ok) {
        setError(r.error);
        return;
      }
      ctx.setState({ ...r.state, notices: [...r.state.notices, { id: uid('n'), title: r.title, body: r.body, route: r.redirect }] });
      setCode('');
    } finally {
      setBusy(false);
    }
  }
  return (
    <div className="page">
      <h1 className="page-title">Inserir código</h1>
      <p className="muted">Recebeu um voucher, um código de acesso ou um QR Code da recepção? Digite aqui.</p>
      <form
        className="code-form"
        onSubmit={(e) => {
          e.preventDefault();
          void submit();
        }}
      >
        <label className="field">
          <span>Código</span>
          <input
            className="code-input"
            value={code}
            onChange={(e) => {
              setCode(e.target.value.toUpperCase().slice(0, 16));
              setError('');
            }}
            inputMode="text"
            autoCapitalize="characters"
            autoComplete="off"
            placeholder="000000"
            aria-describedby="code-err"
          />
        </label>
        <p id="code-err" className="login-error" role="alert">
          {error}
        </p>
        <button className="btn btn-gold btn-block" disabled={busy || code.replace(/[\s-]/g, '').length < 6}>
          {busy ? 'Validando…' : 'Validar código'}
        </button>
      </form>
    </div>
  );
}

/* ---------------- Configurações ---------------- */
export function ConfigPage(ctx: PlayerCtx) {
  const { state, setState, profile } = ctx;
  const [confirmReset, setConfirmReset] = useState(false);
  const s = state.settings;
  const upd = (patch: Partial<typeof s>) => setState((st) => ({ ...st, settings: { ...st.settings, ...patch } }));
  const offline = typeof localStorage !== 'undefined' && localStorage.getItem('vdc:v1:offline') !== 'off';
  async function shareStatus() {
    const panel = state.cycleState.electrical;
    const text = `Portal — ${profile.displayName}\nCiclo de acesso: ${cycleLabel(state.cycle)}\nAcessos: ${state.modules.filter((m) => !MODULES.find((x) => x.id === m)?.base).join(', ') || 'padrão'}\nFitas: ${state.tapes.join(', ') || '—'}\nPainel elétrico: ${effectiveLoad(panel)} W${panel.tripped ? ' (desarmado)' : ''}`;
    const r = await shareText('Status do portal', text);
    if (r === 'copied') toast('Resumo copiado.', 'ok');
  }
  return (
    <div className="page">
      <h1 className="page-title">Configurações</h1>
      <section className="info-block">
        <p className="card-kicker">Conectado como</p>
        <p className="card-title">{profile.characterName}</p>
        <p className="muted">{profile.chalet}</p>
      </section>
      <section className="settings">
        <label className="switch-row">
          <span>Reduzir efeitos visuais</span>
          <input type="checkbox" checked={s.reduceEffects} onChange={(e) => upd({ reduceEffects: e.target.checked })} />
        </label>
        <label className="switch-row">
          <span>Sons da interface</span>
          <input type="checkbox" checked={s.sound} onChange={(e) => upd({ sound: e.target.checked })} />
        </label>
        <label className="switch-row">
          <span>Vibração</span>
          <input type="checkbox" checked={s.vibration} onChange={(e) => upd({ vibration: e.target.checked })} />
        </label>
        <label className="switch-row">
          <span>Tamanho do texto</span>
          <select value={s.textScale} onChange={(e) => upd({ textScale: Number(e.target.value) })}>
            <option value={0.9}>Pequeno</option>
            <option value={1}>Normal</option>
            <option value={1.15}>Grande</option>
            <option value={1.3}>Muito grande</option>
          </select>
        </label>
        <label className="switch-row">
          <span>Disponível sem internet</span>
          <input
            type="checkbox"
            defaultChecked={offline}
            onChange={async (e) => {
              if (e.target.checked) enableOffline();
              else await disableOffline();
              toast('Preferência salva. Vale a partir da próxima abertura.', 'ok');
            }}
          />
        </label>
      </section>
      <div className="stack">
        {mesaEnabled && !ctx.preview && (
          <button className="btn btn-outline btn-block" onClick={async () => {
            try {
              const r = await loadPlayer(profile.id);
              if (!r) return toast('Nenhuma cópia salva no servidor ainda.', 'info');
              if (!confirm(`Substituir o progresso deste aparelho pela cópia do servidor de ${new Date(r.updated_at).toLocaleString('pt-BR')}?`)) return;
              setState(migratePlayerState(r.data, profile.id as Parameters<typeof migratePlayerState>[1]));
              toast('Progresso recuperado.', 'ok');
            } catch {
              toast('Sem conexão com o servidor. Saia e entre de novo com seu código.', 'erro');
            }
          }}>
            Recuperar meu progresso de outro aparelho
          </button>
        )}
        <button className="btn btn-outline btn-block" onClick={shareStatus}>
          Compartilhar status do portal
        </button>
        <button className="btn btn-outline btn-block" onClick={() => downloadText(`rolagens-${profile.id}.json`, JSON.stringify(state.dice.history, null, 2))}>
          <Download size={18} /> Exportar histórico de dados
        </button>
        {!ctx.preview && (
          <>
            <button className="btn btn-outline btn-block danger-text" onClick={() => setConfirmReset(true)}>
              <Trash2 size={18} /> Apagar dados deste aparelho
            </button>
            <button className="btn btn-primary btn-block" onClick={ctx.onLogout}>
              <LogOut size={18} /> Sair da conta
            </button>
          </>
        )}
      </div>
      <p className="tiny muted center">Portal Vale do Cedro · versão {BUILD.version}</p>
      <Confirm
        open={confirmReset}
        onClose={() => setConfirmReset(false)}
        title="Apagar dados?"
        text="Todo o progresso, histórico de dados e preferências deste perfil neste aparelho serão apagados."
        danger
        confirmLabel="Apagar"
        onConfirm={() => {
          storage.clearScope(profile.id);
          setState(createPlayerState(state.profileId));
          toast('Dados apagados.', 'ok');
        }}
      />
    </div>
  );
}

/* ---------------- Arquivos ---------------- */
export function ArquivosPage(ctx: PlayerCtx) {
  const tabs = [
    { id: 'adm', label: 'Administrativos', show: ctx.has('arquivos-adm') },
    { id: 'cientifico', label: 'Científicos', show: ctx.has('arquivos-cientificos') },
    { id: 'evidencia', label: 'Anotações', show: ctx.state.documents.length > 0 },
  ].filter((t) => t.show);
  const [tab, setTab] = useState(tabs[0]?.id ?? 'adm');
  const [open, setOpen] = useState<string | null>(null);
  const docs = [...ctx.hidden.documents, ...ctx.state.documents].filter((d) => d.category === tab);
  return (
    <div className="page">
      <h1 className="page-title">Arquivos</h1>
      <div className="tabs" role="tablist">
        {tabs.map((t) => (
          <button key={t.id} role="tab" aria-selected={tab === t.id} className={`tab ${tab === t.id ? 'active' : ''}`} onClick={() => setTab(t.id)}>
            {t.label}
          </button>
        ))}
      </div>
      {docs.length === 0 && <Empty>Nenhum arquivo nesta pasta.</Empty>}
      <div className="docs">
        {docs.map((d) => (
          <article key={d.id} className={`doc ${tab === 'cientifico' ? 'doc-sci' : ''}`}>
            <button className="doc-head" onClick={() => setOpen(open === d.id ? null : d.id)} aria-expanded={open === d.id}>
              <FolderOpen size={18} />
              <span className="list-main">
                <span className="list-title">{d.title}</span>
                {d.date && <span className="list-sub">{d.date}</span>}
              </span>
              <ChevronRight size={18} className={open === d.id ? 'rot90' : ''} />
            </button>
            {open === d.id && <div className="doc-body">{d.body}</div>}
          </article>
        ))}
      </div>
    </div>
  );
}

/* ---------------- Desfecho ---------------- */
export function DesfechoPage(ctx: PlayerCtx) {
  const o = ctx.state.outcome ? ctx.hidden.outcomes[ctx.state.outcome] : null;
  if (!o)
    return (
      <div className="page">
        <h1 className="page-title">Sua reserva</h1>
        <Empty>Aguardando atualização da recepção…</Empty>
      </div>
    );
  return (
    <div className={`page outcome outcome-${ctx.state.outcome}`}>
      <p className="hero-kicker">{o.date}</p>
      <h1 className="page-title">{o.title}</h1>
      {o.lines.map((l, i) => (
        <p key={i} className="outcome-line" style={{ animationDelay: `${i * 1.2}s` }}>
          {l}
        </p>
      ))}
    </div>
  );
}

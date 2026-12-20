import { getRole } from '../../../services/masterlive';
// Status da mesa: diagnósticos reais (cada item faz uma chamada de verdade ao Supabase).
import { useEffect, useState } from 'react';
import type { MasterCtx } from '../MasterRoot';
import { PLAYER_IDS } from '../../../types';
import { profilesBundle } from '../../../services/vault';
import { INACTIVE } from '../../../content/shared/participants';
import { mesaClient, mesaEnabled, subscribeAllSync, trackPresence, type SyncRow } from '../../../services/mesa';
import { useChat } from '../../../features/chat/useChat';

type Check = { label: string; ok: boolean | null; detail: string };
const ACTIVE = PLAYER_IDS.filter((p) => !INACTIVE.includes(p));
const nameOf = (id: string) => profilesBundle.profiles.find((x) => x.id === id)?.characterName ?? id;

async function runChecks(): Promise<Check[]> {
  const out: Check[] = [];
  const t = async (label: string, fn: () => Promise<string>) => {
    try { out.push({ label, ok: true, detail: await fn() }); } catch (e) { out.push({ label, ok: false, detail: e instanceof Error ? e.message : String(e) }); }
  };
  const sb = await mesaClient();
  await t('Supabase conectado', async () => { const r = await sb.from('campaign_settings').select('id').limit(1); if (r.error) throw r.error; return 'respondeu'; });
  await t('Autenticação (mestre)', async () => { const r = await sb.rpc('my_role'); if (r.error) throw r.error; if (r.data !== 'mestre') throw new Error(`perfil atual: ${r.data ?? 'nenhum'} — entre de novo com o PIN`); return 'mestre'; });
  await t('Realtime', () => new Promise<string>((res, rej) => {
    const ch = sb.channel(`diag-${Math.random().toString(36).slice(2)}`, { config: { broadcast: { self: true } } });
    const timer = setTimeout(() => { void sb.removeChannel(ch); rej(new Error('sem resposta em 6 s')); }, 6000);
    ch.on('broadcast', { event: 'ping' }, () => { clearTimeout(timer); void sb.removeChannel(ch); res('eco recebido'); })
      .subscribe((s) => { if (s === 'SUBSCRIBED') void ch.send({ type: 'broadcast', event: 'ping', payload: {} }); });
  }));
  await t('Mensagens', async () => { const r = await sb.from('messages').select('id', { count: 'exact', head: true }); if (r.error) throw r.error; return `${r.count ?? 0} no banco`; });
  await t('Rolagens', async () => { const r = await sb.from('dice_rolls').select('id', { count: 'exact', head: true }); if (r.error) throw r.error; return `${r.count ?? 0} no banco`; });
  await t('Liberações (player_sync)', async () => { const r = await sb.from('player_sync').select('player_id'); if (r.error) throw r.error; return `${r.data.length} jogador(es) com envio`; });
  await t('Salvamento da campanha', async () => { const r = await sb.from('campaign_snapshots').select('created_at').order('id', { ascending: false }).limit(1); if (r.error) throw r.error; return r.data[0] ? `última versão ${new Date(r.data[0].created_at).toLocaleString('pt-BR')}` : 'nenhuma versão ainda'; });
  await t('Progresso dos jogadores', async () => { const r = await sb.from('player_saves').select('player_id'); if (r.error) throw r.error; return `${r.data.length} com cópia na nuvem`; });
  return out;
}

export function StatusModule(ctx: MasterCtx) {
  void ctx;
  const [checks, setChecks] = useState<Check[] | null>(null);
  const [running, setRunning] = useState(false);
  const [online, setOnline] = useState<string[]>([]);
  const [sync, setSync] = useState<SyncRow[]>([]);
  const [saves, setSaves] = useState<{ player_id: string; updated_at: string }[]>([]);
  const chat = useChat('mestre', mesaEnabled);
  useEffect(() => trackPresence('mestre', setOnline), []);
  useEffect(() => subscribeAllSync(setSync), []);
  useEffect(() => { void mesaClient().then((sb) => sb.from('player_saves').select('player_id, updated_at')).then((r) => r.data && setSaves(r.data), () => {}); }, [checks]);
  async function run() { setRunning(true); try { setChecks(await runChecks()); } finally { setRunning(false); } }
  if (!mesaEnabled) return <div className="m-page"><h1 className="m-h1">Status da mesa</h1><p>Mesa ao vivo desligada.</p></div>;
  return (
    <div className="m-page">
      <h1 className="m-h1">Status da mesa</h1>
      <p>Este aparelho: <strong>{getRole() ?? 'não definido'}</strong>{' '}
        <button className="m-tbtn" onClick={() => { localStorage.removeItem('vdc-device-role'); location.reload(); }}>Trocar (Principal / Auxiliar)</button>
      </p>
      <table className="m-table">
        <thead><tr><th>Personagem</th><th>Agora</th><th>Liberação</th><th>Última mensagem dele</th><th>Cópia do progresso</th></tr></thead>
        <tbody>
          {ACTIVE.map((p) => {
            const s = sync.find((x) => x.player_id === p);
            const lastMsg = chat ? [...chat.messages].reverse().find((m) => m.created_by === p) : null;
            const sv = saves.find((x) => x.player_id === p);
            return (
              <tr key={p}>
                <td>{nameOf(p)}</td>
                <td>{online.includes(p) ? '● conectado' : '○ desconectado'}</td>
                <td>{!s ? '—' : s.received_seq != null && s.received_seq >= s.seq ? `recebida (seq ${s.seq})` : `pendente (seq ${s.seq})`}</td>
                <td>{lastMsg ? new Date(lastMsg.created_at).toLocaleTimeString('pt-BR') : '—'}</td>
                <td>{sv ? new Date(sv.updated_at).toLocaleTimeString('pt-BR') : '—'}</td>
              </tr>
            );
          })}
        </tbody>
      </table>
      <p className="tiny muted">“Conectado” = portal aberto agora (presença em tempo real). Horários são reais, não narrativos.</p>
      <button className="m-tbtn gold" disabled={running} onClick={run}>{running ? 'Verificando…' : 'Executar diagnóstico'}</button>
      {checks && (
        <ul>
          {checks.map((c) => <li key={c.label}>{c.ok ? '✅' : '❌'} <strong>{c.label}</strong> — <span className="tiny">{c.detail}</span></li>)}
        </ul>
      )}
    </div>
  );
}

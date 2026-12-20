import { useState } from 'react';
import { Download, History, Upload } from 'lucide-react';
import type { MasterCtx } from '../MasterRoot';
import { autoSnapshot, diffBackup, listSnapshots, makeBackup, parseBackup, restoreBackup, summarize, type BackupFile } from '../../../services/backup';
import { downloadText } from '../../../utils/download';
import { fmtTime, cycleLabel } from '../../../utils/time';
import { toast } from '../../../components/ui';

export function Summary({ keys }: { keys: Record<string, string> }) {
  const s = summarize(keys);
  return (
    <ul className="tiny">
      <li>Dados do mestre: {s.hasMaster ? 'sim' : 'não'}</li>
      {s.cycle != null && <li>Ciclo: {cycleLabel(s.cycle)}</li>}
      {s.time != null && <li>Horário narrativo: {fmtTime(s.time)}</li>}
      <li>Pistas registradas: {s.clues}</li>
      <li>Perfis de jogador neste aparelho: {s.players.join(', ') || '—'}</li>
      <li>Itens salvos: {s.keyCount}</li>
    </ul>
  );
}

export function BackupModule(ctx: MasterCtx) {
  const [pending, setPending] = useState<BackupFile | null>(null);
  const [snaps, setSnaps] = useState(listSnapshots);
  const current = makeBackup('mestre');
  function exportNow() {
    const b = makeBackup('mestre');
    downloadText(`backup-ultima-noite-${b.createdAt.slice(0, 16).replace(/[:T]/g, '-')}.json`, JSON.stringify(b, null, 2));
    ctx.log('Backup completo exportado');
  }
  async function pick(file: File) {
    const b = parseBackup(await file.text());
    if (!b) return toast('Arquivo inválido ou corrompido. Nada foi alterado.', 'erro');
    setPending(b);
  }
  const diff = pending ? diffBackup(pending) : null;
  return (
    <div className="m-page">
      <h1 className="m-h1">Backup e restauração</h1>
      <div className="m-card info-card">
        <p><strong>Antes de qualquer mudança, exporte um backup.</strong> O arquivo guarda tudo o que este navegador salvou: estado do mestre, ciclo, horário, pistas, notas, edições narrativas e o progresso de qualquer jogador que tenha entrado neste aparelho.</p>
        <p className="tiny muted">O backup não inclui a sessão de login nem a chave do cofre. Restaurar sempre cria uma cópia automática do estado atual antes.</p>
      </div>
      <section className="m-card">
        <h2 className="m-h2">Dados deste navegador</h2>
        <Summary keys={current.keys} />
        <button className="m-tbtn gold" onClick={exportNow}><Download size={14} /> Exportar backup completo (JSON)</button>
        <button className="m-tbtn" onClick={() => { autoSnapshot('cópia manual'); setSnaps(listSnapshots()); toast('Cópia guardada neste navegador.', 'ok'); }}><History size={14} /> Guardar cópia aqui</button>
      </section>
      <section className="m-card">
        <h2 className="m-h2">Importar / restaurar</h2>
        <label className="m-tbtn"><Upload size={14} /> Escolher arquivo de backup
          <input type="file" accept="application/json,.json" hidden onChange={(e) => e.target.files?.[0] && pick(e.target.files[0])} />
        </label>
        {pending && diff && (
          <div>
            <p><strong>Pré-visualização</strong> — backup de {new Date(pending.createdAt).toLocaleString('pt-BR')}</p>
            <Summary keys={pending.keys} />
            <p className="tiny">Novos: {diff.added.length} · Diferentes do atual: {diff.changed.length} · Iguais: {diff.same.length} · Só neste navegador (mantidos): {diff.onlyLocal.length}</p>
            {diff.changed.length > 0 && <p className="tiny muted">Serão substituídos: {diff.changed.join(', ')}</p>}
            <div className="row wrap">
              <button className="m-tbtn gold" onClick={() => { restoreBackup(pending); toast('Backup restaurado. Recarregando…', 'ok'); setTimeout(() => location.reload(), 600); }}>Restaurar tudo</button>
              <button className="m-tbtn" onClick={() => { restoreBackup(pending, diff.added); toast('Itens novos importados. Recarregando…', 'ok'); setTimeout(() => location.reload(), 600); }}>Importar só o que falta</button>
              <button className="m-tbtn" onClick={() => setPending(null)}>Cancelar</button>
            </div>
          </div>
        )}
      </section>
      <section className="m-card">
        <h2 className="m-h2">Cópias automáticas neste navegador</h2>
        {snaps.length === 0 && <p className="tiny muted">Nenhuma ainda.</p>}
        {snaps.map((s) => (
          <div key={s.createdAt} className="row wrap">
            <span className="tiny">{new Date(s.createdAt).toLocaleString('pt-BR')} — {s.reason}</span>
            <button className="m-tbtn" onClick={() => downloadText(`copia-${s.createdAt.slice(0, 16)}.json`, JSON.stringify(s, null, 2))}>Baixar</button>
            <button className="m-tbtn" onClick={() => setPending(s)}>Restaurar…</button>
          </div>
        ))}
      </section>
    </div>
  );
}

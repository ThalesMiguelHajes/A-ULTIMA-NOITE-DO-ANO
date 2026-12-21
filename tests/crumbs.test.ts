import { describe, expect, it } from 'vitest';
import { countdown, cronHealthy, isDue, isoToLocalInput, localInputToIso, messageIdems, newCrumbIdem, senderKindOf, shouldDeliverFromPanel, validateDraft, type CrumbDraft } from '../src/services/crumbs';

const NOW = Date.parse('2026-12-21T12:00:00Z');
const draft = (o: Partial<CrumbDraft> = {}): CrumbDraft => ({ sender_name: 'Lívia Martins', members: ['j5'], as_group: false, group_title: '', allow_reply: true, body: 'Você voltou.', effect: 'normal', fake_time: '23:47', send_at: '2026-12-22T02:47:00Z', note: '', ...o });

describe('migalhas agendadas', () => {
  it('idem estável por jogador e cabe no limite do banco', () => {
    const idem = newCrumbIdem('00000000-0000-0000-0000-000000000000');
    expect(idem.length).toBeLessThanOrEqual(60);
    expect(messageIdems({ idem, members: ['j1', 'j3'], as_group: false })).toEqual([`${idem}:j1`, `${idem}:j3`]);
    expect(messageIdems({ idem, members: ['j1', 'j3'], as_group: true })).toEqual([`${idem}:grupo`]);
    for (const m of messageIdems({ idem, members: ['j1'], as_group: false })) expect(m.length).toBeLessThanOrEqual(80);
  });
  it('vencida só quando agendada e no passado', () => {
    expect(isDue({ status: 'agendada', send_at: '2026-12-21T11:59:00Z' }, NOW)).toBe(true);
    expect(isDue({ status: 'agendada', send_at: '2026-12-21T12:01:00Z' }, NOW)).toBe(false);
    expect(isDue({ status: 'enviada', send_at: '2026-12-21T11:00:00Z' }, NOW)).toBe(false);
    expect(isDue({ status: 'cancelada', send_at: '2026-12-21T11:00:00Z' }, NOW)).toBe(false);
  });
  it('só o Principal entrega pelo painel', () => {
    expect(shouldDeliverFromPanel('principal')).toBe(true);
    expect(shouldDeliverFromPanel('auxiliar')).toBe(false);
    expect(shouldDeliverFromPanel(null)).toBe(false);
  });
  it('cron saudável se rodou há menos de 3 min', () => {
    expect(cronHealthy({ last_run: '2026-12-21T11:58:30Z', last_sent: 0 }, NOW)).toBe(true);
    expect(cronHealthy({ last_run: '2026-12-21T11:50:00Z', last_sent: 0 }, NOW)).toBe(false);
    expect(cronHealthy(null, NOW)).toBe(false);
  });
  it('valida o rascunho', () => {
    expect(validateDraft(draft(), NOW)).toBeNull();
    expect(validateDraft(draft({ members: [] }), NOW)).toMatch(/destinatário/);
    expect(validateDraft(draft({ members: ['mestre'] }), NOW)).toMatch(/inválido/);
    expect(validateDraft(draft({ body: '  ' }), NOW)).toMatch(/Escreva/);
    expect(validateDraft(draft({ send_at: '' }), NOW)).toMatch(/dia e hora/);
    expect(validateDraft(draft({ send_at: '2026-12-20T00:00:00Z' }), NOW)).toMatch(/passou/);
    expect(validateDraft(draft({ sender_name: '' }), NOW)).toMatch(/remetente/);
  });
  it('remetente sistema vs npc', () => {
    expect(senderKindOf('Sistema da pousada')).toBe('sistema');
    expect(senderKindOf('Número desconhecido')).toBe('npc');
  });
  it('converte horário local de ida e volta e mostra a contagem', () => {
    expect(isoToLocalInput(localInputToIso('2026-12-22T23:47'))).toBe('2026-12-22T23:47');
    expect(localInputToIso('lixo')).toBe('');
    expect(countdown('2026-12-21T11:00:00Z', NOW)).toBe('vencida');
    expect(countdown('2026-12-21T12:30:00Z', NOW)).toBe('em 30min');
    expect(countdown('2026-12-23T14:00:00Z', NOW)).toBe('em 2d 2h');
  });
});

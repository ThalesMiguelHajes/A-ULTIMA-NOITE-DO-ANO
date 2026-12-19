import { describe, expect, it, vi } from 'vitest';

describe('evento aberto antes do login', () => {
  it('guarda o código pendente e limpa a URL', async () => {
    window.location.hash = '#/evento/847291';
    vi.resetModules();
    const { render } = await import('./render');
    const { default: App } = await import('../src/App');
    await render(App);
    expect(JSON.parse(sessionStorage.getItem('vdc:pending')!)).toEqual({ type: 'event', code: '847291' });
    expect(window.location.hash).toBe('#/');
  });
});

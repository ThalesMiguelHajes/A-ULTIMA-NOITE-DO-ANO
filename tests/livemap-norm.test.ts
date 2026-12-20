import { describe, expect, it } from 'vitest';
const norm = (t: string) => t.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').replace(/-(de|do|da)-/g, '-');
describe('locais da rotina de Mauro (ciclo 02)', () => {
  it('viram ids de ambiente', () => {
    expect(['Depósito', 'Área de serviço', 'Casa de máquinas', 'Varanda', 'Antena'].map(norm)).toEqual(['deposito', 'area-servico', 'casa-maquinas', 'varanda', 'antena']);
  });
});

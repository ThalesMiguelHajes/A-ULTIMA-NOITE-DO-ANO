import type { TapeInfo } from '../../src/types';

// Fitas do gravador. Arquivos em public/assets/audio/recordings/.
// Enquanto o arquivo não existir, o app gera um placeholder sonoro.
export const tapes: TapeInfo[] = [
  {
    id: 'fita-01', label: 'FITA 01', title: 'Teste de receptor', file: 'fita-01.mp3', persistent: true, duration: 42,
    transcript: 'MAURO: "Dia dezessete. Testando o receptor depois de trocar a antena. Tem uma estação estranha perto de cento e um ponto trinta e sete. Não aparece no catálogo. Vou deixar gravando durante a noite."',
  },
  {
    id: 'fita-02', label: 'FITA 02', title: 'Lívia — 19/12', file: 'fita-02.mp3', persistent: true, duration: 38,
    transcript: 'LÍVIA: "Meu nome é Lívia Martins. Hoje é dia dezenove de dezembro. Se eu estiver escutando isso e não lembrar de ter gravado, por favor, confia em mim. Você não está ficando maluca. Já aconteceu antes."\n[Canal direito, invertido: "a caixa… não derruba a caixa"]',
  },
  {
    id: 'fita-03', label: 'FITA 03', title: 'Registro P-2', file: 'fita-03.mp3', persistent: true, duration: 51,
    transcript: 'PESQUISADOR: "O regulador não está voltando no tempo da maneira que imaginávamos. Ele está preservando um intervalo. Tudo que produzimos dentro dele permanece acumulado em algum lugar. E alguma coisa encontrou esse lugar."',
  },
  {
    id: 'fita-04', label: 'FITA 04', title: 'Sem etiqueta', file: 'fita-04.mp3', persistent: true, duration: 33,
    transcript: 'BEATRIZ: "Eu só precisava de mais alguns minutos. Se eu tivesse chegado antes... Se eu tivesse pedido para ela ficar na recepção... Eu posso consertar isso. Eu sei que posso."\n[Em 0,5x, ao fundo: um relógio e um grito distante]',
  },
  {
    id: 'fita-05', label: 'FITA 05', title: 'Emergência', file: 'fita-05.mp3', persistent: true, duration: 40,
    transcript: 'REGISTRO DE EMERGÊNCIA: "Desligar a alimentação externa não será suficiente. O regulador já estabeleceu uma ligação com o ponto de referência temporal. É necessário romper essa ligação antes de interromper a estabilização."\n[Canal esquerdo isolado + passa-baixas: "a âncora é uma pessoa"]',
  },
  {
    id: 'fita-06', label: 'FITA 06', title: 'Lívia — para vocês', file: 'fita-06.mp3', persistent: true, duration: 36,
    transcript: 'LÍVIA: "Se eu estiver certa, vocês vão voltar para aquele carro. E eu vou estar com aquela caixa nas mãos. Talvez eu não lembre de vocês. Então, por favor... Me contem a verdade dessa vez."',
  },
];

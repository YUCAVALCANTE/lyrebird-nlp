// Lyrebird.nlp: a oficina livre. Três mesas, sem nota: contar e procurar nos próprios textos, rodar as bancadas com a configuração
// que quiser (o caderno sai em CSV) e compor um cartaz com tipos de madeira (sai em PNG).
// Os textos da pessoa são lidos e calculados aqui no aparelho. Nada deles é guardado nem enviado.
import { t, L } from './i18n.js';
import { h, limpar, rodape, anunciar } from './ui.js';
import { bancada } from './bancada.js';
import { barras, comMedidas } from './medidas.js';
import { analisar, lerTabela, lerTextos, listaVazias } from './textos.js';
import * as E from './estado.js';

const op = (v, pt, en) => ({ v, t: { pt, en: en ?? pt } }), c = (id, pt, en, ops, ini, curto) => ({ id, rot: { pt, en }, ops, ini, curto });
const SN = [op('nao', 'Ficam', 'Kept'), op('sim', 'Saem', 'Removed')], QS = [op('lotado', '“ônibus lotado”', '“crowded bus”'), op('escura', '“rua escura”', '“dark street”'), op('medico', '“posto sem médico”', '“clinic without doctor”'), op('lixo', '“lixo na calçada”', '“rubbish on the pavement”')];
const MODELOS = [op('nb', 'Naive Bayes'), op('lr', 'Regressão logística', 'Logistic regression'), op('svm', 'SVM')];
const VAZ = { pt: 'Vazias', en: 'Stopwords' };
const BANCADAS = [
  { id: 'triagem', nome: ['Triagem', 'Sorting'], colunas: ['acc', 'f1'], campos: [c('modelo', 'O método', 'The method', [op('regra', 'Tudo no setor maior', 'Everything to the biggest desk'), ...MODELOS], 'lr'), c('rep', 'Como a carta vira número', 'How a letter becomes numbers', [op('cont', 'Contagem', 'Counts'), op('tfidf', 'TF-IDF')], 'tfidf', { pt: 'Números', en: 'Numbers' }), c('vazias', 'Palavras vazias', 'Stopwords', SN, 'sim', VAZ)] },
  { id: 'humor', nome: ['Humor', 'Mood'], colunas: ['acc', 'neg', 'ironia'], campos: [c('vazias', 'Palavras vazias', 'Stopwords', [op('nao', 'Ficam', 'Kept'), op('padrao', 'Saem', 'Removed'), op('negacao', 'Saem, menos as de negação', 'Removed, except negations')], 'padrao', VAZ), c('n', 'Peças', 'Pieces', [op('1', 'Palavras', 'Words'), op('2', 'Palavras e pares', 'Words and pairs')], '1'), c('modelo', 'O método', 'The method', MODELOS, 'lr')] },
  { id: 'busca', nome: ['Busca', 'Search'], colunas: ['achou', 'certas'], campos: [c('consulta', 'A consulta', 'The query', QS, 'lotado'), c('rep', 'O peso', 'The weight', [op('cont', 'Contagem', 'Counts'), op('tfidf', 'TF-IDF')], 'tfidf'), c('vazias', 'Palavras vazias', 'Stopwords', SN, 'sim', VAZ), c('radical', 'Radical', 'Stem', [op('nao', 'Não', 'No'), op('sim', 'Sim', 'Yes')], 'nao')] },
  { id: 'temas', nome: ['Gavetas de temas', 'Topic drawers'], colunas: ['coer', 'pureza'], campos: [c('metodo', 'O método', 'The method', [op('nmf', 'NMF'), op('lda', 'LDA')], 'nmf'), c('k', 'Quantas gavetas', 'How many drawers', ['3', '5', '8', '12'].map(x => op(x, x)), '5', { pt: 'Gavetas', en: 'Drawers' }), c('vazias', 'Palavras vazias', 'Stopwords', SN, 'sim', VAZ)] },
  { id: 'juntas', nome: ['Palavras juntas', 'Words together'], colunas: ['pares'], campos: [c('palavra', 'A palavra', 'The word', ['posto', 'ônibus', 'feira', 'lixo'].map(x => op(x, x)), 'posto'), c('janela', 'Quem conta como vizinho', 'Who counts as a neighbour', [op('2', 'Até 2 palavras', 'Within 2 words'), op('5', 'Até 5 palavras', 'Within 5 words'), op('99', 'A carta inteira', 'The whole letter')], '2', { pt: 'Janela', en: 'Window' }), c('medida', 'A medida', 'The measure', [op('contagem', 'Contagem', 'Count'), op('pmi', 'PMI')], 'pmi')] },
  { id: 'vizinhos', nome: ['Vetores de palavras', 'Word vectors'], colunas: [], campos: [c('palavra', 'A palavra', 'The word', ['banco', 'manga', 'feira', 'ônibus', 'ótimo', 'péssimo', 'médica', 'busu', 'reclamação'].map(x => op(x, x)), 'banco')] },
  { id: 'troca', nome: ['BERT ou TF-IDF', 'BERT or TF-IDF'], colunas: ['acc', 'ms', 'mb', 'treino'], campos: [c('tarefa', 'A tarefa', 'The task', [op('setor', 'Setor', 'Desk'), op('humor', 'Humor', 'Mood')], 'setor'), c('modelo', 'O caminho', 'The route', [op('tfidf', 'TF-IDF e regressão logística', 'TF-IDF and logistic regression'), op('pronto', 'BERT como veio', 'BERT as it came'), op('ajustado', 'BERT com ajuste fino', 'Fine-tuned BERT')], 'tfidf')] },
];
const botao = (rot, cls, fn) => h('button', { type: 'button', class: `btn ${cls}`, onclick: fn }, rot);
function baixar(nome, blob) { const a = h('a', { href: URL.createObjectURL(blob), download: nome }); document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); E.ajustar('oficina', 1); }
const aba = (rot, lista, aoMudar) => {
  let atual = lista[0].id; const g = h('div', { class: 'of-abas', role: 'group', 'aria-label': rot }, lista.map(m => h('button', { type: 'button', class: 'of-aba', 'aria-pressed': String(m.id === atual), onclick: () => { atual = m.id; g.querySelectorAll('button').forEach((b, i) => b.setAttribute('aria-pressed', String(lista[i].id === atual))); aoMudar(atual); } }, L(...m.nome)))); return g;
};

// ---------- mesa 1: os seus textos ----------
const EXEMPLO = () => L('A entrega atrasou três dias e ninguém avisou.\nProduto chegou antes do prazo, adorei.\nO aplicativo trava toda vez que abro o carrinho.\nNão gostei do atendimento, fiquei uma hora na espera.\nAtendimento rápido e educado, nota dez.\nA caixa veio amassada, mas o produto está inteiro.\nO aplicativo não aceita o meu cartão.\nEntrega rápida, embalagem caprichada.\nTroquei o produto sem nenhum problema.\nQuero cancelar e o aplicativo não deixa.', 'Delivery was three days late and nobody told me.\nThe product arrived early, I loved it.\nThe app freezes every time I open the basket.\nI did not like the service, I waited an hour.\nQuick and polite service, ten out of ten.\nThe box was crushed, but the product is fine.\nThe app does not accept my card.\nFast delivery, lovely packaging.\nI exchanged the product without any problem.\nI want to cancel and the app won\'t let me.');
function mesaTextos() {
  const area = h('textarea', { id: 'of-tx', rows: '8' }), arq = h('input', { type: 'file', id: 'of-arq', accept: '.txt,.csv,.tsv,text/plain,text/csv', class: 'visualmente-oculto' }), saida = h('div', { class: 'of-res', role: 'status' });
  const caixa = (id, rot, ini) => { const i = h('input', { type: 'checkbox', id, onchange: () => { if (saida.firstChild) contar(); } }); i.checked = ini; return [i, h('div', { class: 'ms-op' }, i, h('label', { for: id }, rot))]; };
  const [vaz, vazEl] = caixa('of-vz', L('Tirar as palavras vazias', 'Remove stopwords'), true), [neg, negEl] = caixa('of-ng', L('Tirar também as de negação (experimente e compare)', 'Remove negations too (try it and compare)'), false), [par, parEl] = caixa('of-pr', L('Contar pares em vez de palavras', 'Count pairs instead of words'), false);
  const aviso = x => { limpar(saida).append(h('p', { class: 'retorno aviso' }, x)); };
  arq.addEventListener('change', async () => { const f = arq.files[0]; if (!f) return; if (f.size > 3e6) { aviso(L('Este arquivo passa de 3 MB. Use uma amostra.', 'This file is over 3 MB. Use a sample.')); return; } const bruto = await f.text(), tab = /\.(csv|tsv)$/i.test(f.name) ? lerTabela(bruto) : null; area.value = tab ? tab.textos.join('\n') : bruto; coluna = tab?.coluna || ''; arq.value = ''; contar(); });
  let coluna = ''; area.addEventListener('input', () => { coluna = ''; });
  async function contar() {
    const todos = lerTextos(area.value), ts = todos.slice(0, 5000); if (ts.length < 2) { aviso(L('Escreva pelo menos dois textos, um em cada linha.', 'Write at least two texts, one per line.')); return; }
    let V = null; if (vaz.checked) { try { V = listaVazias((await comMedidas()).vazias, neg.checked); } catch { aviso(L('A lista de palavras vazias não baixou. Confira a internet ou desmarque a opção.', 'The stopword list didn\'t download. Check your connection or untick the option.')); return; } }
    const A = analisar(ts, { vazias: V, pares: par.checked }); if (!A.vocab) { aviso(L('Não sobrou nenhuma peça para contar.', 'There is nothing left to count.')); return; }
    const q = h('input', { type: 'search', id: 'of-q', autocomplete: 'off', placeholder: L('Ex.: aplicativo cartão', 'E.g. app card') }), res = h('ol', { class: 'of-lista' });
    const buscar = () => { const r = q.value.trim() ? A.buscar(q.value) : []; limpar(res).append(r.length ? r.map(([s, i]) => h('li', {}, h('b', {}, s.toFixed(2).replace('.', L(',', '.'))), h('span', {}, ts[i]))) : q.value.trim() ? h('li', { class: 'vazia' }, L('Nenhum texto tem essas palavras. Esta busca só acha o que está escrito.', 'No text has those words. This search only finds what is written.')) : null); };
    q.addEventListener('input', buscar);
    const csv = botao(L('Baixar a contagem (CSV)', 'Download the counts (CSV)'), 'vazado mini', () => { const s = x => `"${String(x).replace(/^([=+\-@])/, "'$1").replaceAll('"', '""')}"`; baixar('lyrebird-nlp-contagem.csv', new Blob(['\ufeff', [[L('peça', 'piece'), L('vezes', 'count'), L('textos', 'texts')].map(s).join(','), ...A.top.map(([w, n]) => [s(w), n, A.df.get(w)].join(','))].join('\r\n')], { type: 'text/csv;charset=utf-8' })); anunciar(L('Contagem baixada.', 'Counts downloaded.')); });
    limpar(saida).append(h('p', { class: 'cp-conta' }, L(`${A.n} textos, ${A.pecas} peças, ${A.vocab} diferentes`, `${A.n} texts, ${A.pecas} pieces, ${A.vocab} different`)),
      coluna ? h('p', {}, L(`O arquivo é uma tabela. Usei a coluna “${coluna}”, a de textos mais longos.`, `The file is a table. I used the column “${coluna}”, the one with the longest texts.`)) : null,
      todos.length > ts.length ? h('p', {}, L(`São ${todos.length} textos. A conta usa os primeiros 5.000.`, `There are ${todos.length} texts. The count uses the first 5,000.`)) : null,
      h('div', { class: 'of-duas' }, h('div', {}, h('h3', {}, L('As mais frequentes', 'Most frequent')), barras(A.top.slice(0, 10))), h('div', {}, h('h3', {}, L('O que marca cada texto (TF-IDF)', 'What marks each text (TF-IDF)')), h('ol', { class: 'of-marca' }, ts.slice(0, 8).map((x, i) => h('li', {}, h('span', { class: 'tipos pequenos' }, A.marca(i).map(w => h('span', { class: 'tipo' }, w))), h('small', {}, x.length > 70 ? `${x.slice(0, 70)}…` : x)))))),
      h('div', { class: 'of-busca' }, h('label', { for: 'of-q' }, L('Procurar nestes textos', 'Search these texts')), q, res), h('p', { class: 'acoes' }, csv));
  }
  area.value = EXEMPLO();
  return h('section', { class: 'of-mesa', 'aria-labelledby': 'of-1' }, h('h2', { id: 'of-1' }, L('Os seus textos', 'Your texts')),
    h('p', {}, L('Um texto por linha: avaliações, mensagens, respostas de pesquisa. A conta é feita neste aparelho, e nada é guardado nem enviado. Mesmo assim, tire os nomes antes: é um bom costume.', 'One text per line: reviews, messages, survey answers. The sums run on this device, and nothing is stored or sent. Take the names out first anyway: it\'s a good habit.')),
    h('div', { class: 'of-area' }, h('label', { for: 'of-tx' }, L('Textos', 'Texts')), area), h('div', { class: 'ms-ops of-ops' }, vazEl, negEl, parEl),
    h('p', { class: 'acoes' }, botao(L('Contar', 'Count'), 'tinta', contar), h('span', { class: 'of-arq' }, arq, h('label', { for: 'of-arq', class: 'btn vazado' }, L('Escolher arquivo', 'Choose a file'))), botao(L('Voltar ao exemplo', 'Back to the example'), 'vazado', () => { area.value = EXEMPLO(); coluna = ''; contar(); })), saida);
}

// ---------- mesa 2: as bancadas soltas ----------
function mesaBancadas() {
  const lugar = h('div', {});
  function montar(id) {
    const m = BANCADAS.find(x => x.id === id), bx = botao(L('Baixar o caderno (CSV)', 'Download the notebook (CSV)'), 'vazado mini', () => { baixar(`lyrebird-nlp-${m.id}.csv`, new Blob(['\ufeff', b.csv()], { type: 'text/csv;charset=utf-8' })); anunciar(L('Caderno baixado.', 'Notebook downloaded.')); }); bx.disabled = true;
    const b = bancada({ livre: true, lab: m.id, campos: m.campos, colunas: m.colunas, aoRodar: () => { bx.disabled = !m.colunas.length; } }); b.recomecar.addEventListener('click', () => { bx.disabled = true; });
    limpar(lugar).append(b.el, h('p', { class: 'acoes' }, m.colunas.length ? bx : null, b.recomecar));
  }
  montar(BANCADAS[0].id);
  return h('section', { class: 'of-mesa', 'aria-labelledby': 'of-2' }, h('h2', { id: 'of-2' }, L('As bancadas, sem pedido', 'The benches, with no goal')), h('p', {}, L('As mesmas bancadas das missões, sobre as 325 cartas. Mude uma coisa por vez, e o caderno guarda cada rodada.', 'The same benches as in the missions, on the 325 letters. Change one thing at a time, and the notebook keeps every run.')), aba(L('Bancada', 'Bench'), BANCADAS, montar), lugar);
}

// ---------- mesa 3: o cartaz ----------
const MAD = ['#c08d50', '#b57f45', '#cf9e63', '#c9ccce'], TINTA = '#1e1a18', VERM = '#a3211c';
function mesaCartaz() {
  const tela = h('canvas', { width: 1080, height: 1350, class: 'of-cartaz', role: 'img' }), txt = h('textarea', { id: 'of-ct', rows: '4', maxlength: 60 }), esp = h('input', { type: 'checkbox', id: 'of-es' }), modo = { v: 'folha' }; txt.value = L('LER\nNÃO É\nREPETIR', 'READING\nIS NOT\nREPEATING'); const corte = h('p', { class: 'small', role: 'status' }); let passaro = null, madeira = null, n = 0;
  const acaso = s => { let x = s * 7919 + 13; return () => (x = (x * 16807) % 2147483647) / 2147483647; };
  async function desenhar() {
    await document.fonts.load("80px 'Alfa Slab One'"); if (!passaro) { passaro = new Image(); passaro.src = 'img/lyrebird.webp'; await passaro.decode().catch(() => {}); madeira = new Image(); madeira.src = 'img/tipo.webp'; await madeira.decode().catch(() => {}); }
    const g = tela.getContext('2d'), W = 1080, H = 1350, r = acaso(n + 1), forma = modo.v === 'forma', ls = (txt.value.toUpperCase().split('\n').map(x => x.trim().slice(0, 14)).filter(Boolean).slice(0, 5)); if (!ls.length) ls.push('?'); const brutas = txt.value.split('\n').map(x => x.trim()).filter(Boolean); corte.textContent = brutas.length > 5 || brutas.some(x => x.length > 14) ? L('Cabem cinco linhas de até 14 letras. O que passou disso ficou de fora.', 'Five lines of up to 14 letters fit. Anything beyond that was left out.') : '';
    g.setTransform(1, 0, 0, 1, 0, 0); g.fillStyle = forma ? '#4a3020' : '#f5ecd9'; g.fillRect(0, 0, W, H); if (esp.checked) { g.translate(W, 0); g.scale(-1, 1); }
    g.strokeStyle = forma ? '#6d7276' : VERM; g.lineWidth = forma ? 30 : 14; g.strokeRect(34, 34, W - 68, H - 68); if (!forma) { g.strokeStyle = TINTA; g.lineWidth = 4; g.strokeRect(56, 56, W - 112, H - 112); }
    const comAve = ls.length <= 3, alt = (comAve ? 720 : H - 220) / ls.length, passo = Math.min(alt, 300), y0 = comAve ? 110 : (H - passo * ls.length) / 2; g.textAlign = 'center'; g.textBaseline = 'alphabetic';
    ls.forEach((l, k) => {
      const cs = [...l], hh = passo - 14, fs = hh * .74; g.font = `${fs}px 'Alfa Slab One'`; const pecaMad = forma ? g.createPattern(madeira, 'repeat') : null; const ws = cs.map(x => (x === ' ' ? fs * .4 : g.measureText(x).width + fs * .16)), tot = ws.reduce((a, b) => a + b, 0), e = Math.min(1.25, (W - 170) / tot); let x = (W - tot * e) / 2; const y = y0 + k * passo, base = y + hh - fs * .2;
      const cor = r() < .34 ? VERM : TINTA;
      cs.forEach((ch, i) => { const w = ws[i] * e; if (ch !== ' ') { if (forma) { const metal = r() < .22, sorte = r(); g.fillStyle = metal ? '#aeb2b6' : pecaMad; g.shadowColor = '#0009'; g.shadowBlur = 12; g.shadowOffsetY = 6; g.fillRect(x + 2, y, w - 5, hh); g.shadowColor = '#0000'; if (!metal) { g.globalCompositeOperation = 'multiply'; g.fillStyle = MAD[Math.floor(sorte * 4)]; g.globalAlpha = .55; g.fillRect(x + 2, y, w - 5, hh); g.globalAlpha = 1; g.globalCompositeOperation = 'source-over'; } const bx = x + 2, lx = w - 5; g.fillStyle = '#fff8'; g.fillRect(bx, y, lx, 5); g.fillStyle = '#fff4'; g.fillRect(bx, y, 5, hh); g.fillStyle = '#0007'; g.fillRect(bx, y + hh - 7, lx, 7); g.fillStyle = '#0004'; g.fillRect(bx + lx - 5, y, 5, hh); } g.fillStyle = cor; g.save(); const mt = g.measureText(ch), cabe = Math.min(1, (base - y - hh * .07) / mt.actualBoundingBoxAscent, (y + hh * .94 - base) / Math.max(1, mt.actualBoundingBoxDescent)); g.translate(x + w / 2, base); g.scale(e * cabe, cabe); if (forma) { g.fillStyle = '#fff6'; g.fillText(ch, -3, -3); g.fillStyle = '#0006'; g.fillText(ch, 4, 5); g.fillStyle = cor; } g.fillText(ch, 0, 0); g.restore(); } x += w; });
    });
    if (comAve && passaro?.naturalWidth) { if (forma) { g.fillStyle = g.createPattern(madeira, 'repeat'); g.shadowColor = '#0009'; g.shadowBlur = 12; g.fillRect(300, 850, 480, 412); g.shadowColor = '#0000'; g.fillStyle = '#fff8'; g.fillRect(300, 850, 480, 5); g.fillStyle = '#0007'; g.fillRect(300, 1266, 480, 6); } g.drawImage(passaro, 360, 862, 356, 393); g.fillStyle = TINTA; g.fillRect(300, 1258, 480, 8); }
    if (!forma) { const s = acaso(n + 77); g.fillStyle = '#f5ecd9'; for (let i = 0; i < 2600; i++) { const q = s() * 2.6; g.globalAlpha = .75; g.fillRect(s() * W, s() * H, q, q); } g.globalAlpha = 1; }
    tela.setAttribute('aria-label', L(`Cartaz: ${ls.join(' ')}`, `Poster: ${ls.join(' ')}`));
  }
  txt.addEventListener('input', desenhar); esp.addEventListener('change', desenhar); desenhar();
  const g = h('div', { class: 'seg', role: 'group', 'aria-label': L('O que mostrar', 'What to show') }, [['folha', 'A folha', 'The sheet'], ['forma', 'A forma', 'The forme']].map(([v, pt, en]) => h('button', { type: 'button', 'aria-pressed': String(v === 'folha'), onclick: e => { modo.v = v; esp.checked = v === 'forma'; g.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(b === e.currentTarget))); desenhar(); } }, L(pt, en))));
  return h('section', { class: 'of-mesa', 'aria-labelledby': 'of-3' }, h('h2', { id: 'of-3' }, L('O seu cartaz', 'Your poster')), h('p', {}, L('Componha até cinco linhas com tipos de madeira. Veja a folha impressa ou a forma, que fica espelhada, e baixe a imagem.', 'Set up to five lines in wood type. See the printed sheet or the forme, which is mirrored, and download the picture.')),
    h('div', { class: 'of-duas cartaz-mesa' }, h('div', {}, h('div', { class: 'of-area' }, h('label', { for: 'of-ct' }, L('As linhas do cartaz', 'The poster lines')), txt, corte), h('p', {}, g), h('div', { class: 'ms-op' }, esp, h('label', { for: 'of-es' }, L('Espelhar', 'Mirror'))),
      h('p', { class: 'acoes' }, botao(L('Trocar as tintas', 'Change the inks'), 'vazado', () => { n++; desenhar(); }), botao(L('Baixar (PNG)', 'Download (PNG)'), 'tinta', () => tela.toBlob(x => { baixar('lyrebird-nlp-cartaz.png', x); anunciar(L('Cartaz baixado.', 'Poster downloaded.')); }, 'image/png')))), tela));
}

export function telaOficina(raiz) {
  limpar(raiz).append(h('div', { class: 'pagina larga' }, h('a', { class: 'voltar', href: '#/' }, '‹ ', t('voltarEstante')), h('article', { class: 'papel oficina' }, h('h1', { tabindex: '-1' }, t('oficina')),
    h('p', { class: 'lead' }, L('Três mesas sem missão e sem nota. Mexa, erre e leve o resultado com você.', 'Three tables with no mission and no score. Play, get it wrong and take the results with you.')), mesaTextos(), mesaBancadas(), mesaCartaz()), rodape()));
  raiz.querySelector('h1').focus();
}

// Lyrebird.nlp: os resultados guardados (conteudo/medidas.json) e os quadros que os mostram.
// As rodadas foram calculadas com scikit-learn, NLTK, spaCy e BERTimbau sobre as 325 cartas do jogo. Esta página só mostra.
import { tx, L, getLang } from './i18n.js';
import { h } from './ui.js';
let M = null, indo = null;
export async function comMedidas() {
  if (M) return M;
  indo ||= fetch('conteudo/medidas.json?v=1').then(r => { if (!r.ok) throw new Error(r.status); return r.json(); });
  try { M = await indo; } catch (e) { indo = null; throw e; }
  return M;
}
export const medida = (lab, v) => { const k = Object.keys(M.labs[lab])[0].split('|').map(p => { const c = p.split('=')[0]; return `${c}=${v[c]}`; }).join('|'), r = M.labs[lab][k]; if (!r) throw new Error(`${lab}: ${k}`); return r; };
export const cartas = () => M?.cartas || [];
const br = x => String(x).replace('.', L(',', '.'));
export const pct = x => { const v = x * 100; return `${br((v > 0 && v < 1 || v > 99 && v < 100 ? v.toFixed(1) : v.toFixed(0)))}%`; };
const pct1 = x => `${br((x * 100).toFixed(1))}%`, int = x => x.toLocaleString(L('pt-BR', 'en-GB')), num = x => br(x);
export const SETOR = { O: () => L('Ônibus', 'Buses'), P: () => L('Posto', 'Clinic'), R: () => L('Ruas', 'Streets'), F: () => L('Feira', 'Market'), L: () => L('Limpeza', 'Cleaning') };
const ROT = { ...SETOR, '+': () => L('elogio', 'praise'), '-': () => L('reclamação', 'complaint'), 0: () => L('sem opinião', 'no opinion'), i: () => L('reclamação com ironia', 'ironic complaint') };
export const rotulo = x => (ROT[x] ? ROT[x]() : x);
export const MEDIDAS = {
  acc: [() => L('Acerto', 'Accuracy'), pct1], f1: [() => L('F1 médio dos setores', 'Mean F1 across desks'), x => br(x.toFixed(2))], rposto: [() => L('Cartas do posto achadas', 'Clinic letters found'), pct],
  neg: [() => L('Acerto com negação', 'Accuracy with negation'), pct1], semneg: [() => L('Acerto sem negação', 'Accuracy without negation'), pct1], ironia: [() => L('Acerto com ironia', 'Accuracy with irony'), pct], mudas: [() => L('Cartas sem palavra no dicionário', 'Letters with no lexicon word'), pct],
  palavras: [() => L('Palavras', 'Words'), int], vocab: [() => L('Palavras diferentes', 'Different words'), int], uma: [() => L('Aparecem só uma vez', 'Appear only once'), pct], cartas: [() => L('Cartas', 'Letters'), int],
  achou: [() => L('Certas entre as 5', 'Right ones in the 5'), num], certas: [() => L('Certas no total', 'Right ones in total'), num],
  perdidas: [() => L('Perdidas', 'Missed'), num], falsas: [() => L('Alarmes falsos', 'False alarms'), num], recall: [() => L('Recall', 'Recall'), pct], precisao: [() => L('Precisão', 'Precision'), pct], custo: [() => L('Custo', 'Cost'), num],
  coer: [() => L('Coerência', 'Coherence'), x => br(x.toFixed(2))], pureza: [() => L('Combina com o setor', 'Matches the desk'), pct], pares: [() => L('Pares contados', 'Pairs counted'), int],
  total: [() => L('Média da cidade', 'City average'), pct1], bC: [() => L('Centro', 'Centro'), pct], bA: [() => L('Alto', 'Alto'), pct], bE: [() => L('Estação', 'Estação'), pct], bB: [() => L('Barra Velha', 'Barra Velha'), pct],
  ms: [() => L('Tempo por carta', 'Time per letter'), x => (x < .1 ? L('menos de 0,1 ms', 'under 0.1 ms') : `${br(x)} ms`)], mb: [() => L('Tamanho do modelo', 'Model size'), x => `${br(x)} MB`], treino: [() => L('Tempo de treino', 'Training time'), x => (x < .1 ? L('menos de 0,1 s', 'under 0.1 s') : `${br(x)} s`)],
};
// barras deitadas: palavra, filete de tinta e valor escrito
export function barras(bs, { prob = false, marca = null, legenda = null } = {}) {
  if (!bs.length) return h('p', { class: 'bar-vazia' }, L('Nada: esta palavra não está no vocabulário.', 'Nothing: this word isn\'t in the vocabulary.'));
  const m = prob ? 1 : Math.max(...bs.map(b => b[1])) || 1; // probabilidade usa a régua inteira, de 0 a 100%
  return h('figure', { class: 'barras' }, h('ol', {}, bs.map(([w, v]) => { const i = h('i'); i.style.width = `${Math.max(1, v / m * 100)}%`; return h('li', { class: w === marca ? 'sua' : null }, h('span', { class: 'bar-w' }, w, w === marca ? h('small', {}, L(' (a sua)', ' (yours)')) : null), h('span', { class: 'bar-t', 'aria-hidden': 'true' }, i), h('span', { class: 'bar-v' }, prob ? pct(v) : num(v))); })), legenda ? h('figcaption', { class: 'small' }, tx(legenda)) : null);
}
export const carta = i => { const c = M.cartas[i]; return h('span', { class: 'carta-t' }, c.t.pt, getLang() === 'en' ? h('small', { class: 'trad', lang: 'en' }, c.t.en) : null); };
export const achados = a => (a.length ? h('ol', { class: 'achados' }, a.map(([i, s, ok]) => h('li', { class: ok ? 'passou' : 'nao' }, h('span', { class: 'vr-m', 'aria-hidden': 'true' }, ok ? '✓' : '✕'), h('span', {}, h('span', { class: 'visualmente-oculto' }, ok ? L('Serve: ', 'Relevant: ') : L('Não serve: ', 'Not relevant: ')), carta(i), h('small', { class: 'ach-v' }, num(s)))))) : h('p', {}, L('Nenhuma carta tem palavras da consulta.', 'No letter has words from the query.')));
export function matriz(m) {
  const s = ['F', 'L', 'O', 'P', 'R']; return h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Matriz de confusão', 'Confusion matrix') }, h('table', { class: 'tab-papel mc-tab' }, h('caption', {}, L('Linha: setor de verdade. Coluna: onde o modelo pôs.', 'Row: true desk. Column: where the model put it.')), h('thead', {}, h('tr', {}, h('td'), s.map(x => h('th', { scope: 'col' }, rotulo(x))))),
    h('tbody', {}, m.map((l, i) => h('tr', {}, h('th', { scope: 'row' }, rotulo(s[i])), l.map((v, j) => h('td', { class: `num${i === j ? ' diag' : v ? ' erro' : ''}` }, String(v))))))));
}
export const temas = ts => h('ol', { class: 'temas' }, ts.map((t, i) => h('li', {}, h('p', { class: 'tm-n' }, L(`Tema ${i + 1}`, `Topic ${i + 1}`), h('small', {}, L(` ${t.n} cartas`, ` ${t.n} letters`))), h('p', { class: 'tipos pequenos' }, t.p.map(w => h('span', { class: 'tipo' }, w))), h('details', {}, h('summary', {}, L('Cartas mais fortes', 'Strongest letters')), h('ul', {}, t.c.map(c => h('li', {}, carta(c))))))));

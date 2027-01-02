// Lyrebird.nlp: os exercícios feitos com peças de tipografia. Cada um monta a sua área e confere a própria resposta.
//   compor   ligar e desligar etapas de limpeza e ver a frase original, a preparada e o que foi para o caixote
//   cortar   pôr espaços entre as letras para separar as peças de um texto
//   fundir   juntar o par de peças mais frequente, rodada por rodada (BPE)
//   contar   preencher a tabela de contagem de palavras
//   marcar   escolher uma tinta e tocar nas palavras (entidades, negação, dados pessoais)
//   regex    escrever um padrão e ver na hora o que ele pega em cada linha
//   rotular  dar rótulos a cartas e comparar com outra pessoa (kappa)
//   lacuna   adivinhar a palavra coberta antes de ver a aposta do modelo
// Nada depende só de cor: cada estado tem sinal, traço ou palavra.
import { tx, L, getLang } from './i18n.js';
import { h, rico, limpar, anunciar } from './ui.js';
import { comMedidas, barras } from './medidas.js';
import { testar } from './regex.js';

let serie = 0;
const novo = p => `${p}-${++serie}`;
const oculto = s => h('span', { class: 'visualmente-oculto' }, s);
const metasLista = (el, itens) => limpar(el).append(itens.map(([ok, x]) => h('li', { class: ok ? 'passou' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), oculto(ok ? L('Cumprido: ', 'Met: ') : L('Falta: ', 'To do: ')), rico(x, 'span'))));
const traduzida = x => (x ? h('p', { class: 'trad', lang: 'en' }, x) : null);
const soEn = o => (getLang() === 'en' && o ? traduzida(o) : null); // na versão em inglês, a tradução fica ao lado do texto original

// ---------- compor ----------
const PASSOS = {
  minusculas: () => L('Passar tudo para minúsculas', 'Make everything lowercase'),
  pontuacao: () => L('Separar e tirar a pontuação', 'Split off and remove punctuation'),
  acentos: () => L('Tirar os acentos', 'Remove accents'),
  vazias: () => L('Tirar a lista inteira de palavras vazias', 'Remove the full stopword list'),
  negacao: () => L('Tirar as vazias, mas guardar as de negação', 'Remove stopwords, but keep the negations'),
  radical: () => L('Cortar no radical (stemming)', 'Cut to the stem (stemming)'),
  lema: () => L('Trocar pelo lema (lematização)', 'Swap for the lemma (lemmatisation)'),
  pares: () => L('Contar também os pares de palavras', 'Count word pairs too'),
};
const ORDEM = ['minusculas', 'pontuacao', 'acentos', 'vazias', 'negacao', 'radical', 'lema', 'pares'];
// uma peça vem pronta do gerador: t texto, p pontuação, e emoji, v palavra vazia, n negação, r radical, l lema
// sem a etapa da pontuação, o texto é separado só nos espaços: a vírgula fica grudada na palavra, como num split()
export function preparar(frase, on) {
  const fica = [], sai = [], un = [];
  for (const w of frase) {
    if (w.p || w.e) { if (on.pontuacao) sai.push(w.t); else if (w.p && !w.abre && un.length) un[un.length - 1].cola += w.t; else un.push({ w, cola: '' }); continue; }
    un.push({ w, cola: '' });
  }
  for (const { w, cola } of un) {
    const baixa = on.minusculas || w.t === w.t.toLowerCase();
    if (w.v && !cola && baixa && (on.vazias || (on.negacao && !w.n))) { sai.push(w.t); continue; }
    let x = cola || w.p || w.e ? w.t : on.radical ? w.r : on.lema ? w.l : w.t;
    if (on.minusculas) x = x.toLowerCase(); else if (x !== w.t && /^\p{Lu}/u.test(w.t)) x = w.t === w.t.toUpperCase() && w.t.length > 1 ? x.toUpperCase() : x[0].toUpperCase() + x.slice(1);
    if (on.acentos) x = x.normalize('NFD').replace(/\p{M}/gu, '');
    fica.push(x + cola);
  }
  const pares = on.pares ? fica.slice(1).map((b, i) => `${fica[i]} ${b}`) : [];
  return { fica, sai, pares, saco: [...fica, ...pares] };
}
const igual = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
function cumpre(m, R) {
  const s = i => R[i].saco;
  if (m.q === 'tem') return s(m.f).includes(m.w);
  if (m.q === 'semela') return !s(m.f).includes(m.w);
  if (m.q === 'iguais') return igual(s(m.f), s(m.g));
  if (m.q === 'diferentes') return !igual(s(m.f), s(m.g));
  if (m.q === 'max') return new Set(R.flatMap(x => x.saco)).size <= m.x;
  return false;
}
export function compor(ex) {
  const on = { ...(ex.ini || {}) }, n = ++serie; let travado = false, mexeu = false;
  const metas = h('ul', { class: 'bc-metas' }), mesa = h('div', { class: 'cp-mesa' }), conta = h('p', { class: 'cp-conta', role: 'status' });
  const passos = ex.passos.map((p, i) => { const id = `cp${n}-${i}`, c = h('input', { type: 'checkbox', id, onchange: () => { mexeu = true; on[p] = c.checked; if (c.checked && (p === 'vazias' || p === 'negacao')) por(p === 'vazias' ? 'negacao' : 'vazias', false); if (c.checked && (p === 'radical' || p === 'lema')) por(p === 'radical' ? 'lema' : 'radical', false); pintar(); } }); c.checked = !!on[p]; return { p, c, el: h('div', { class: 'ms-op' }, c, h('label', { for: id }, PASSOS[p]())) }; });
  const por = (p, v) => { on[p] = v; const x = passos.find(y => y.p === p); if (x) x.c.checked = v; };
  const R = () => ex.frases.map(f => preparar(f.w, on));
  function pintar() {
    const r = R();
    limpar(mesa).append(ex.frases.map((f, i) => h('div', { class: 'cp-frase' }, h('p', { class: 'cp-rot' }, L('Original', 'Original')), h('p', { class: 'tipos pequenos' }, f.w.map(w => h('span', { class: 'tipo' }, w.t))), soEn(f.en),
      h('p', { class: 'cp-rot' }, L('O que o modelo recebe', 'What the model gets')), h('p', { class: 'tipos' }, r[i].fica.length ? r[i].fica.map(w => h('span', { class: 'tipo tinta' }, w)) : h('em', {}, L('nada', 'nothing'))), r[i].pares.length ? h('p', { class: 'tipos' }, r[i].pares.map(w => h('span', { class: 'tipo par' }, w))) : null,
      r[i].sai.length ? h('p', { class: 'tipos pequenos caixote' }, h('span', { class: 'cp-rot' }, L('No caixote:', 'In the scrap box:')), r[i].sai.map(w => h('span', { class: 'tipo fora' }, w))) : null)));
    conta.textContent = L(`Peças diferentes no vocabulário: ${new Set(r.flatMap(x => x.saco)).size}`, `Different pieces in the vocabulary: ${new Set(r.flatMap(x => x.saco)).size}`);
    metasLista(metas, ex.metas.map(m => [cumpre(m, r), m.t]));
  }
  pintar();
  return {
    el: h('div', { class: 'mesa' }, h('div', { class: 'ms-bilhete' }, h('div', { class: 'ms-pedido' }, h('p', { class: 'q-tit' }, L('O que se pede', 'The goal')), metas), h('fieldset', { class: 'ms-campo' }, h('legend', {}, L('Etapas da preparação', 'Preparation steps')), passos.map(x => x.el))), h('div', { class: 'ms-lado cp-lado' }, mesa, conta)),
    focar: () => passos[0].c,
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (travado) return; ex.passos.forEach(p => por(p, !!ex.ini?.[p])); pintar(); } }, L('Recomeçar', 'Start over')),
    conferir() {
      if (!mexeu) return { vazio: L('Ligue ou desligue pelo menos uma etapa.', 'Turn at least one step on or off.') };
      const r = R(), f = ex.metas.filter(m => !cumpre(m, r)); if (!f.length) return { ok: true, detalhe: 'compor' };
      return { ok: false, quase: f.length === 1, porque: f[0].porque, msg: L('Ainda há pedido com ○ na lista.', 'There is still a goal with ○ on the list.'), detalhe: `metas ${f.length}` };
    },
    travar() { travado = true; passos.forEach(x => { x.c.disabled = true; }); },
  };
}

// ---------- cortar ----------
export function cortar(ex) {
  const s = [...tx(ex.texto)], certo = new Set(tx(ex.cortes)), tem = new Set(); let travado = false;
  const nome = c => c, pecas = h('p', { class: 'cp-conta', role: 'status' });
  const contar = () => { const o = []; let a = ''; s.forEach((c, i) => { if ((tem.has(i) || c === ' ') && a) { o.push(a); a = ''; } if (c !== ' ') a += c; }); if (a) o.push(a); const q = o; pecas.textContent = L(`${q.length} ${q.length === 1 ? 'peça' : 'peças'}: ${q.join(' | ')}`, `${q.length} ${q.length === 1 ? 'piece' : 'pieces'}: ${q.join(' | ')}`); };
  const bts = [], linha = h('div', { class: 'cortar tipos', role: 'group', 'aria-label': L('Toque entre as letras para cortar', 'Tap between letters to cut') });
  let grupo = h('span', { class: 'palavra' }); linha.append(grupo); // cada palavra fica inteira na linha quando cabe
  s.forEach((c, i) => {
    if (c === ' ') { grupo = h('span', { class: 'palavra' }); linha.append(grupo); return; }
    if (i && c !== ' ' && s[i - 1] !== ' ') { const b = h('button', { type: 'button', class: 'corte', 'aria-pressed': 'false', 'aria-label': L(`Cortar entre ${nome(s[i - 1])} e ${nome(c)}`, `Cut between ${nome(s[i - 1])} and ${nome(c)}`), onclick: () => { if (travado) return; tem.has(i) ? tem.delete(i) : tem.add(i); b.setAttribute('aria-pressed', String(tem.has(i))); linha.classList.remove('errada'); contar(); } }); bts.push(b); grupo.append(b); }
    grupo.append(h('span', { class: 'tipo letra', 'aria-hidden': 'true' }, c));
  });
  contar();
  return {
    el: h('div', {}, h('p', { class: 'instrucao' }, L('Os espaços já separam. Toque entre duas letras para pôr mais um corte, e de novo para tirar.', 'Spaces already separate. Tap between two letters to place another cut, and again to remove it.')), linha, pecas), focar: () => bts[0],
    conferir() {
      if (!tem.size) return { vazio: L('Ponha pelo menos um corte.', 'Place at least one cut.') };
      const falta = [...certo].filter(i => !tem.has(i)).length, sobra = [...tem].filter(i => !certo.has(i)).length;
      if (!falta && !sobra) return { ok: true, detalhe: 'cortes' };
      return { ok: false, quase: falta + sobra === 1, porque: sobra ? ex.porqueSobra : ex.porqueFalta, msg: [falta ? L(`${falta === 1 ? 'Falta 1 corte' : `Faltam ${falta} cortes`}.`, `${falta} cut${falta > 1 ? 's' : ''} missing.`) : '', sobra ? L(`${sobra} corte${sobra > 1 ? 's' : ''} a mais.`, `${sobra} cut${sobra > 1 ? 's' : ''} too many.`) : ''].join(' ').trim(), detalhe: `falta ${falta} sobra ${sobra}` };
    },
    recomecar: null, travar() { travado = true; bts.forEach(b => { b.disabled = true; }); },
  };
}

// ---------- fundir (BPE) ----------
export function paresDe(pal) { const c = new Map(); for (const { p, n } of pal) for (let i = 1; i < p.length; i++) { const k = `${p[i - 1]} ${p[i]}`; c.set(k, (c.get(k) || 0) + n); } return [...c].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)); }
export const juntar = (p, par) => { const [a, b] = par.split(' '), o = []; for (let i = 0; i < p.length; i++) { if (p[i] === a && p[i + 1] === b) { o.push(a + b); i++; } else o.push(p[i]); } return o; };
export function fundir(ex) {
  const ini = () => ex.palavras.map(([w, n]) => ({ p: [...w], n })); let pal = ini(), regras = [], travado = false;
  const mesa = h('div', { class: 'fd-pal' }), lista = h('div', { class: 'fd-pares', role: 'group', 'aria-label': L('Pares vizinhos e quantas vezes aparecem', 'Neighbouring pairs and how often they appear') }), aviso = h('p', { class: 'cp-conta', role: 'status' }), feitas = h('ol', { class: 'fd-regras' });
  const peca = x => h('span', { class: 'tipo tinta' }, x);
  function pintar(foco) {
    limpar(mesa).append(pal.map(({ p, n }) => h('p', { class: 'tipos' }, p.map(peca), h('b', { class: 'fd-n' }, `× ${n}`))), ex.nova ? h('p', { class: 'tipos fd-nova' }, h('span', { class: 'cp-rot' }, L('Palavra que não estava no treino:', 'A word not seen in training:')), regras.reduce((p, r) => juntar(p, r), [...ex.nova]).map(peca)) : null);
    const fim = regras.length >= ex.rodadas; limpar(feitas).append(regras.map(r => h('li', {}, r.replace(' ', ' + '))));
    limpar(lista).append(fim ? null : paresDe(pal).slice(0, ex.mostra || 8).sort((a, b) => (a[0] < b[0] ? -1 : 1)).map(([k, n]) => h('button', { type: 'button', class: 'tipo par', disabled: travado, onclick: () => escolher(k) }, k.replace(' ', ' + '), h('b', {}, ` ${n}`))));
    if (fim) aviso.textContent = L('Pronto: as regras estão aprendidas.', 'Done: the rules are learned.'); if (foco) lista.querySelector('button')?.focus();
  }
  function escolher(k) {
    const ps = paresDe(pal), m = ps[0][1], v = ps.find(x => x[0] === k)[1];
    if (v < m) { aviso.textContent = L(`“${k.replace(' ', ' + ')}” aparece ${v} vezes. Há um par que aparece ${m}.`, `“${k.replace(' ', ' + ')}” appears ${v} times. Another pair appears ${m}.`); return; }
    regras.push(k); pal = pal.map(x => ({ ...x, p: juntar(x.p, k) })); aviso.textContent = L(`Juntou ${k.replace(' ', ' + ')}. Rodada ${regras.length} de ${ex.rodadas}.`, `Merged ${k.replace(' ', ' + ')}. Round ${regras.length} of ${ex.rodadas}.`); pintar(true);
  }
  pintar();
  return {
    el: h('div', { class: 'fundir' }, h('p', { class: 'instrucao' }, L(`Junte o par mais frequente, ${ex.rodadas} vezes.`, `Merge the most frequent pair, ${ex.rodadas} times.`)), mesa, lista, aviso, feitas), focar: () => lista.querySelector('button'),
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (travado) return; pal = ini(); regras = []; aviso.textContent = ''; pintar(); } }, L('Recomeçar', 'Start over')),
    conferir() { return regras.length >= ex.rodadas ? { ok: true, detalhe: 'bpe' } : { vazio: L(`Faltam ${ex.rodadas - regras.length} rodadas.`, `${ex.rodadas - regras.length} rounds to go.`) }; },
    travar() { travado = true; lista.querySelectorAll('button').forEach(b => { b.disabled = true; }); },
  };
}

// ---------- contar ----------
export function contar(ex) {
  const campos = [], n = ++serie;
  const tab = h('table', { class: 'tab-papel ct-tab' }, h('caption', {}, tx(ex.legenda) || L('Quantas vezes cada palavra aparece', 'How many times each word appears')), h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, L('Carta', 'Letter')), ex.colunas.map(c => h('th', { scope: 'col' }, tx(c))))),
    h('tbody', {}, ex.linhas.map((l, i) => h('tr', {}, h('th', { scope: 'row' }, tx(l.rot)), l.v.map((v, j) => {
      const inp = h('input', { type: 'text', inputmode: 'numeric', autocomplete: 'off', size: 2, maxlength: 3, id: `ct${n}-${i}-${j}`, 'aria-label': `${tx(l.rot)}, ${tx(ex.colunas[j])}`, oninput: () => inp.classList.remove('certa', 'errada') }); campos.push([inp, v, i, j]);
      const pas = d => h('button', { type: 'button', class: 'ct-b', tabindex: '-1', 'aria-hidden': 'true', onclick: () => { if (inp.disabled) return; inp.value = String(Math.max(0, (parseInt(inp.value, 10) || 0) + d)); inp.classList.remove('certa', 'errada'); inp.dispatchEvent(new Event('change', { bubbles: true })); } }, d > 0 ? '+' : '−');
      return h('td', { 'data-rot': tx(ex.colunas[j]) }, h('span', { class: 'ct-c' }, pas(-1), inp, pas(1)));
    })))));
  return {
    el: h('div', {}, ex.textos?.length ? h('ul', { class: 'ct-textos' }, ex.textos.map(t => h('li', {}, h('b', {}, tx(t.rot)), ' ', h('span', { class: 'tipos pequenos' }, tx(t.t).split(' ').map(w => h('span', { class: 'tipo' }, w)))))) : null, h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Tabela para preencher', 'Table to fill in') }, tab)), focar: () => campos[0][0],
    conferir() {
      if (campos.some(([c]) => c.value.trim() === '')) return { vazio: L('Preencha todas as casas. Quando a palavra não aparece, é zero.', 'Fill in every cell. If the word isn\'t there, it\'s zero.') };
      const er = campos.filter(([c, v]) => { const ok = parseInt(c.value, 10) === v; c.classList.toggle('errada', !ok); c.classList.toggle('certa', ok); c.setAttribute('aria-invalid', String(!ok)); return !ok; });
      if (!er.length) return { ok: true, detalhe: 'contagem' };
      return { ok: false, quase: er.length === 1, porque: ex.porque, msg: L(`Confira: ${er.slice(0, 6).map(([, , i, j]) => `${tx(ex.linhas[i].rot)} × ${tx(ex.colunas[j])}`).join('; ')}.`, `Check: ${er.slice(0, 6).map(([, , i, j]) => `${tx(ex.linhas[i].rot)} × ${tx(ex.colunas[j])}`).join('; ')}.`), detalhe: `erradas ${er.length}` };
    },
    travar() { campos.forEach(([c]) => { c.disabled = true; }); },
  };
}

// ---------- marcar ----------
export function marcar(ex) {
  const n = ++serie, R = ex.rotulos; let tinta = R[0].id, travado = false; const pecas = [];
  const por = (p, v) => { p.v = v; const r = R.find(x => x.id === v); p.b.setAttribute('aria-pressed', String(!!v)); p.b.className = `tipo marca${v ? ` com m-${R.indexOf(r)}` : ''}`; limpar(p.b).append(p.t, v ? h('small', {}, tx(r.curto || r.nome)) : null); };
  const frases = ex.frases.map(f => h('div', { class: 'mc-frase' }, h('p', { class: 'tipos' }, f.w.map((w, wi) => { if (w.p && wi && !w.abre) return null; if (w.p) return h('span', { class: 'pont' }, w.t); const p = { t: w.t, certo: w.m || null, tanto: !!w.x, v: null }; p.b = h('button', { type: 'button', class: 'tipo marca', 'aria-pressed': 'false', onclick: () => { if (travado) return; por(p, p.v === tinta ? null : tinta); } }, w.t); pecas.push(p); let k = wi + 1, cola = ''; while (f.w[k]?.p && !f.w[k].abre) cola += f.w[k++].t; return cola ? h('span', { class: 'junto' }, p.b, h('span', { class: 'pont' }, cola)) : p.b; })), soEn(f.en)));
  const tintas = R.length > 1 ? h('fieldset', { class: 'mc-tintas' }, h('legend', {}, L('Tinta escolhida', 'Ink in use')), R.map((r, i) => { const id = `mc${n}-${i}`, c = h('input', { type: 'radio', name: `mc${n}`, id, class: 'visualmente-oculto', onchange: () => { tinta = r.id; } }); if (!i) c.checked = true; return h('label', { for: id, class: 'gaveta-op' }, c, h('span', { class: `mt-${i}` }, tx(r.nome))); })) : null;
  return {
    el: h('div', { class: 'marcar' }, h('p', { class: 'instrucao' }, R.length > 1 ? L('Escolha a tinta e toque nas palavras. Toque de novo para limpar.', 'Pick an ink and tap the words. Tap again to clear.') : L('Toque nas palavras. Toque de novo para limpar.', 'Tap the words. Tap again to clear.')), tintas, frases), focar: () => pecas[0].b,
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (!travado) pecas.forEach(p => por(p, null)); } }, L('Limpar', 'Clear')),
    conferir() {
      if (!pecas.some(p => p.v)) return { vazio: L('Marque pelo menos uma palavra.', 'Mark at least one word.') };
      const sobra = pecas.filter(p => p.v && !p.certo && !p.tanto), falta = pecas.filter(p => !p.v && p.certo), troca = pecas.filter(p => p.v && p.certo && p.v !== p.certo), q = l => l.slice(0, 8).map(p => `“${p.t}”`).join(', ') + (l.length > 8 ? L(` e mais ${l.length - 8}`, ` and ${l.length - 8} more`) : '');
      if (!sobra.length && !falta.length && !troca.length) return { ok: true, detalhe: 'marcas' };
      const a = sobra[0] || troca[0], e = sobra.length + falta.length + troca.length;
      return { ok: false, quase: e === 1, porque: (a && ex.porques?.[a.t]) || (falta[0] && ex.porques?.[falta[0].t]), detalhe: `sobra ${sobra.length} falta ${falta.length} troca ${troca.length}`,
        msg: [sobra.length ? L(`Marcou a mais: ${q(sobra)}.`, `Marked but shouldn't be: ${q(sobra)}.`) : '', troca.length ? L(`Tinta trocada: ${q(troca)}.`, `Wrong ink: ${q(troca)}.`) : '', falta.length ? L(`Falta marcar ${falta.length}.`, `${falta.length} still to mark.`) : ''].join(' ').trim() };
    },
    travar() { travado = true; pecas.forEach(p => { p.b.disabled = true; }); tintas?.querySelectorAll('input').forEach(i => { i.disabled = true; }); },
  };
}

// ---------- regex ----------
export function regex(ex) {
  const id = novo('rx'), ls = ex.linhas.map(l => tx(l.t)), quer = ex.linhas.map(l => (l.q || []).map(tx));
  const inp = h('input', { id, type: 'text', class: 'rx-campo', autocomplete: 'off', autocapitalize: 'off', spellcheck: 'false', value: tx(ex.inicial) || '', oninput: () => pintar() }), lista = h('ul', { class: 'rx-linhas' }), aviso = h('p', { class: 'cp-conta', role: 'status' }); let r = null, vez = null;
  const AVISOS = {
    sintaxe: () => L('Este padrão ainda não fecha: confira parênteses, colchetes e barras.', 'This pattern isn\'t complete yet: check parentheses, brackets and backslashes.'),
    perigoso: () => L('Uma repetição dentro de outra repetição, como (a+)+, pode travar o programa. Tente sem ela.', 'A repetition inside another, like (a+)+, can freeze a program. Try without it.'),
    lento: () => L('Este padrão passou de um segundo nestas poucas linhas: há jeitos demais de repetir a mesma coisa. Num arquivo grande, ele travaria. Troque por um mais direto.', 'This pattern took over a second on these few lines: there are too many ways to repeat the same thing. On a large file it would freeze. Use a more direct one.'),
    longo: () => L('O padrão passou de 200 caracteres. Dá para resolver com bem menos.', 'The pattern is over 200 characters. Far fewer will do.'),
    rede: () => L('O testador de padrões não abriu. Confira a internet e mude uma letra para tentar de novo.', 'The pattern tester didn\'t open. Check your connection and change a letter to try again.'),
  };
  const certa = i => JSON.stringify(r.linhas[i].map(x => x[1])) === JSON.stringify(quer[i]);
  function pintar() {
    vez = testar(inp.value, ls); const esta = vez; r = null; lista.classList.add('velha');
    esta.then(x => { if (esta !== vez) return; r = x; lista.classList.remove('velha'); aviso.textContent = AVISOS[r.erro]?.() || ''; desenhar(); });
  }
  function desenhar() {
    limpar(lista).append(ls.map((l, i) => { const ms = r?.linhas?.[i] || [], ok = r?.linhas && certa(i), o = []; let k = 0; ms.forEach(([a, b]) => { if (a > k) o.push(l.slice(k, a)); o.push(h('mark', {}, b)); k = a + b.length; }); o.push(l.slice(k)); return h('li', { class: ok ? 'passou' : 'nao' }, h('span', { class: 'vr-m', 'aria-hidden': 'true' }, ok ? '✓' : '✕'), h('span', {}, oculto(ok ? L('Certo: ', 'OK: ') : L('Ainda não: ', 'Not yet: ')), h('code', {}, o), h('small', {}, quer[i].length ? L(`deve pegar: ${quer[i].join(' , ')}`, `should match: ${quer[i].join(' , ')}`) : L('não deve pegar nada', 'should match nothing')))); }));
  }
  desenhar(); pintar();
  return {
    el: h('div', { class: 'rx' }, h('p', { class: 'num-linha' }, h('label', { for: id }, L('O padrão', 'The pattern')), h('span', { class: 'num-caixa rx-caixa' }, inp)), ex.cola ? h('p', { class: 'rx-cola' }, ex.cola.map(([c, d]) => h('span', {}, h('code', {}, c), ' ', tx(d)))) : null, aviso, h('div', { class: 'quadro' }, lista)), focar: () => inp,
    async conferir() { let v; do { v = vez; await v; await null; } while (v !== vez || !r); // se a pessoa mexer no padrão durante o teste, vale o último
      if (!inp.value.trim()) return { vazio: L('Escreva um padrão.', 'Write a pattern.') }; if (r.erro) return { vazio: aviso.textContent || L('Escreva um padrão.', 'Write a pattern.') }; const er = ls.map((_, i) => i).filter(i => !certa(i)); return er.length ? { ok: false, quase: er.length === 1, porque: ex.linhas[er[0]].porque, msg: L(`${er.length} de ${ls.length} linhas ainda com ✕.`, `${er.length} of ${ls.length} lines still with ✕.`), detalhe: `linhas ${er.length}` } : { ok: true, detalhe: 'regex' }; },
    travar() { inp.disabled = true; },
  };
}

// ---------- rotular: você e o Bento ----------
export function kappa(a, b) { const n = a.length, cs = [...new Set([...a, ...b])], po = a.filter((x, i) => x === b[i]).length / n, pe = cs.reduce((s, c) => s + a.filter(x => x === c).length / n * (b.filter(x => x === c).length / n), 0); return { po, pe, k: pe === 1 ? 1 : (po - pe) / (1 - pe) }; }
export function rotular(ex) {
  const itens = ex.itens.map(it => { const nome = novo('rt'), rs = ex.rotulos.map(r => { const id = novo('rr'), i = h('input', { type: 'radio', name: nome, id, value: r.id, class: 'visualmente-oculto' }); return { i, el: h('label', { class: 'gaveta-op', for: id }, i, h('span', {}, tx(r.nome))) }; }); return { it, rs, el: h('fieldset', { class: 'item-cl' }, h('legend', {}, tx(it.t), soEn(it.en)), h('div', { class: 'gavetas-op' }, rs.map(r => r.el))) }; });
  const fim = h('div', { class: 'rt-fim', hidden: true }), nome = id => tx(ex.rotulos.find(r => r.id === id).nome), f2 = x => x.toFixed(2).replace('.', L(',', '.'));
  return {
    el: h('div', {}, h('p', { class: 'instrucao' }, L('Aqui não há resposta errada: rotule como você leu.', 'There\'s no wrong answer here: label them the way you read them.')), h('div', { class: 'classificar' }, itens.map(x => x.el)), fim), focar: () => itens[0].rs[0].i,
    conferir() {
      const v = itens.map(x => x.rs.find(r => r.i.checked)?.i.value); if (v.some(x => !x)) return { vazio: L('Dê um rótulo a cada carta.', 'Give every letter a label.') };
      const b = ex.itens.map(x => x.b), { po, pe, k } = kappa(v, b), dif = itens.filter((x, i) => v[i] !== b[i]); fim.hidden = false;
      limpar(fim).append(h('dl', { class: 'rt-num' }, h('div', {}, h('dt', {}, L('Você e o Bento concordam', 'You and Bento agree')), h('dd', {}, `${Math.round(po * v.length)} / ${v.length}`)), h('div', {}, h('dt', {}, L('Acordo esperado por acaso', 'Agreement expected by chance')), h('dd', {}, f2(pe))), h('div', {}, h('dt', {}, 'kappa'), h('dd', {}, f2(k)))),
        dif.length ? h('ul', { class: 'varal' }, dif.map(x => h('li', {}, h('span', { class: 'vr-m', 'aria-hidden': 'true' }, '≠'), h('span', {}, `“${tx(x.it.t)}” `, h('b', {}, L(`você: ${nome(x.rs.find(r => r.i.checked).i.value)}; Bento: ${nome(x.it.b)}. `, `you: ${nome(x.rs.find(r => r.i.checked).i.value)}; Bento: ${nome(x.it.b)}. `)), rico(x.it.porque, 'span'))))) : h('p', {}, L('Vocês leram todas do mesmo jeito. Com mais cartas, quase sempre aparece uma diferença.', 'You read them all the same way. With more letters, a difference almost always shows up.')));
      anunciar(`kappa ${f2(k)}`); return { ok: true, detalhe: `kappa ${k.toFixed(2)}` };
    },
    travar() { itens.forEach(x => x.rs.forEach(r => { r.i.disabled = true; })); },
  };
}

// ---------- lacuna: a aposta da pessoa antes da aposta do modelo ----------
export function lacuna(ex) {
  const abertas = ex.frases.map(() => false), limpa = s => s.toLowerCase().normalize('NFD').replace(/\p{M}/gu, '').trim();
  const cs = ex.frases.map((f, i) => { const id = novo('lc'), inp = h('input', { id, type: 'text', class: 'num-campo', autocomplete: 'off', maxlength: 30, onkeydown: e => { if (e.key === 'Enter') { e.preventDefault(); e.stopPropagation(); ver.click(); } } }), saida = h('div', { class: 'lc-sai', role: 'status' }), [a, b] = f.t.split('[MASK]');
    const ver = h('button', { type: 'button', class: 'btn vazado mini', onclick: async () => {
      if (!inp.value.trim()) { saida.textContent = L('Aposte uma palavra primeiro.', 'Bet on a word first.'); inp.focus(); return; }
      ver.disabled = true; let M; try { M = await comMedidas(); } catch { saida.textContent = L('Os resultados não baixaram. Confira a internet e tente de novo.', 'The results didn\'t download. Check your connection and try again.'); ver.disabled = false; return; }
      const bs = M.labs.mascara[`frase=${f.k}`].barras, j = bs.findIndex(x => limpa(x[0]) === limpa(inp.value)); inp.disabled = true; abertas[i] = true;
      limpar(saida).append(barras(bs.slice(0, 6), { prob: true, marca: j >= 0 ? bs[j][0] : null }), h('p', {}, j >= 0 ? L(`A sua palavra está em ${j + 1}º lugar na lista do modelo.`, `Your word is number ${j + 1} on the model's list.`) : L('A sua palavra não está entre as oito primeiras do modelo.', 'Your word isn\'t in the model\'s top eight.')), f.fim ? rico(f.fim) : null);
    } }, L('Ver a aposta do modelo', 'See the model\'s bet'));
    return { inp, ver, el: h('div', { class: 'lc' }, h('p', { class: 'lc-frase' }, a, h('span', { class: 'lc-vao' }, h('label', { class: 'visualmente-oculto', for: id }, L('Sua palavra', 'Your word')), inp), b), soEn(f.en), ver, saida) }; });
  return { el: h('div', { class: 'lacunas' }, cs.map(c => c.el)), focar: () => cs[0].inp, recomecar: null,
    conferir() { const f = abertas.filter(x => !x).length; return f ? { vazio: L(`Aposte e veja o modelo em mais ${f} ${f === 1 ? 'frase' : 'frases'}.`, `Bet and see the model on ${f} more ${f === 1 ? 'sentence' : 'sentences'}.`) } : { ok: true, detalhe: 'lacunas' }; },
    travar() { cs.forEach(c => { c.inp.disabled = true; c.ver.disabled = true; }); } };
}

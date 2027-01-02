// Lyrebird.nlp: a bancada. A pessoa prevê, escolhe a configuração, roda e lê o resultado, com a gaveta dos erros aberta ao lado.
// As rodadas vêm prontas de conteudo/medidas.json (calculadas por ferramentas/gerar_medidas.py e medir_modelos.py), e a tela diz isso.
import { tx, L } from './i18n.js';
import { h, rico, limpar, anunciar } from './ui.js';
import { comMedidas, medida, MEDIDAS, barras, achados, matriz, temas, carta, cartas, rotulo } from './medidas.js';

let serie = 0;
const serve = (v, m) => Object.entries(m.com || {}).every(([k, vs]) => vs.includes(v[k])); // a meta também pode pedir em que configuração terminar
const vale = (r, m) => m.op === '>=' ? r[m.m] >= m.x - 1e-9 : m.op === '>' ? r[m.m] > m.x : r[m.m] <= m.x + 1e-9;
const cumpre = (u, m) => vale(u.r, m) && serve(u.v, m);
// a gaveta dos erros: fichas viradas para baixo; abrir uma é ler a carta, a resposta certa e a do modelo
function gaveta(erros, lidos, aoLer) {
  const aviso = h('p', { class: 'small' }, L(`${erros.length} cartas erradas. Abra e leia.`, `${erros.length} letters wrong. Open and read.`)); let mostra = 12;
  const lista = h('ul', { class: 'gv-lista' }), mais = h('button', { type: 'button', class: 'btn vazado mini', onclick: () => { mostra += 12; pintar(); } }, L('Mostrar mais', 'Show more'));
  function pintar() {
    limpar(lista).append(erros.slice(0, mostra).map(([i, p], k) => { const c = cartas()[i], li = h('li', {}), abrir = () => { limpar(li).append(h('div', { class: 'gv-aberta' }, carta(i), h('small', {}, L(`Certo: ${certo(c, p)}. Modelo: ${rotulo(p)}.`, `True: ${certo(c, p)}. Model: ${rotulo(p)}.`)))); li.tabIndex = -1; };
      if (lidos.has(i)) abrir(); else li.append(h('button', { type: 'button', class: 'gv-ficha', onclick: () => { lidos.add(i); abrir(); li.focus(); aoLer(); } }, L(`Ler a carta ${k + 1}`, `Read letter ${k + 1}`))); return li; }));
    mais.hidden = erros.length <= mostra;
  }
  pintar(); return h('section', { class: 'gaveta' }, h('p', { class: 'q-tit' }, L('Gaveta dos erros', 'Drawer of mistakes')), aviso, lista, mais);
}
const certo = (c, p) => ('FLOPR'.includes(p) ? rotulo(c.s) : rotulo(c.h));

export function bancada(ex) {
  const n = ++serie, v = Object.fromEntries(ex.campos.map(c => [c.id, c.ini ?? null])), rodadas = []; let previu = null, rodando = false, travado = false, sujo = true; const lidos = new Set();
  const volta = h('div', { class: 'ms-volta' }), entradas = [], estado = h('p', { class: 'cd-estado', role: 'status' });
  const aviso = h('p', { class: 'ms-aviso', hidden: true }, L('Você mudou a configuração. Rode de novo.', 'You changed the setup. Run it again.'));
  const opcoes = (nome, ops, marcado, aoMudar) => ops.map((o, i) => { const id = `${nome}-${i}`, inp = h('input', { type: 'radio', name: nome, id, value: String(i), onchange: () => aoMudar(i) }); if (marcado === i) inp.checked = true; return h('div', { class: 'ms-op' }, inp, h('label', { for: id }, rico(o, 'span'))); });
  const prever = ex.prever ? h('fieldset', { class: 'ms-campo um prever' }, h('legend', {}, L('Antes de rodar: ', 'Before running: '), rico(ex.prever.q, 'span')), opcoes(`pv${n}`, ex.prever.ops, null, i => { if (rodadas.length) return; previu = i; })) : null;
  const campos = ex.campos.map((c, ci) => { const f = h('fieldset', { class: 'ms-campo um' }, h('legend', {}, tx(c.rot)), c.nota ? rico(c.nota, 'p', { class: 'small' }) : null, h('div', { class: 'ms-ops' }, opcoes(`bc${n}-${ci}`, c.ops.map(o => o.t), c.ops.findIndex(o => o.v === v[c.id]), i => { v[c.id] = c.ops[i].v; if (rodadas.length) { sujo = true; aviso.hidden = false; volta.classList.add('velha'); } }))); entradas.push([c, f]); return f; });
  const rot = (id, x) => tx(ex.campos.find(c => c.id === id).ops.find(o => o.v === x).t).replace(/[*`]/g, '');
  const metas = h('ul', { class: 'bc-metas' });
  const cobre = () => Object.entries(ex.cobrir || {}).map(([id, vs]) => [id, vs.filter(x => !rodadas.some(r => r.v[id] === x))]).filter(x => x[1].length);
  function pintarMetas() {
    const u = sujo ? null : rodadas[rodadas.length - 1], li = (ok, x) => h('li', { class: ok ? 'passou' : '' }, h('span', { 'aria-hidden': 'true' }, ok ? '✓ ' : '○ '), h('span', { class: 'visualmente-oculto' }, ok ? L('Cumprido: ', 'Met: ') : L('Falta: ', 'To do: ')), rico(x, 'span'));
    limpar(metas).append((ex.metas || []).map(m => li(u && cumpre(u, m), m.t)), ex.cobrir ? li(!cobre().length, ex.cobrirTx) : null, ex.ler ? li(lidos.size >= ex.ler, L(`Ler ${ex.ler} cartas da gaveta dos erros (${Math.min(lidos.size, ex.ler)} de ${ex.ler})`, `Read ${ex.ler} letters from the drawer of mistakes (${Math.min(lidos.size, ex.ler)} of ${ex.ler})`)) : null);
  }
  function mostrar() {
    limpar(volta).append(!ex.colunas.length ? null : h('div', { class: 'tab-rolagem', tabindex: '0', role: 'region', 'aria-label': L('Caderno de rodadas', 'Notebook of runs') }, h('table', { class: 'tab-papel bc-tab' + (ex.campos.length === 1 ? ' um-campo' : '') + (ex.campos.length + ex.colunas.length > 4 ? ' apertada' : '') }, h('caption', {}, L('Caderno', 'Notebook')), h('thead', {}, h('tr', {}, h('th', { scope: 'col' }, '#'), ex.campos.map(c => h('th', { scope: 'col' }, tx(c.curto || c.rot))), ex.colunas.map(k => h('th', { scope: 'col', class: 'num' }, MEDIDAS[k][0]())))),
      h('tbody', {}, rodadas.map((r, i) => h('tr', { class: i === rodadas.length - 1 ? 'ultima' : null }, h('th', { scope: 'row' }, String(i + 1)), ex.campos.map(c => h('td', { 'data-rot': tx(c.curto || c.rot), class: rot(c.id, r.v[c.id]).length > 7 ? 'larga' : null }, rot(c.id, r.v[c.id]))), ex.colunas.map(k => h('td', { class: 'num', 'data-rot': MEDIDAS[k][0]() }, MEDIDAS[k][1](r.r[k])))))))),
      quadros(),
      ex.prever && previu != null && (ex.prever.quando ? Object.entries(ex.prever.quando).every(([k, x]) => rodadas[rodadas.length - 1].v[k] === x) : rodadas.length === 1) ? h('p', { class: 'bc-previu' }, h('b', {}, previu === ex.prever.certa ? L('Sua previsão bateu. ', 'Your prediction held. ') : L('Não foi o que você previu. ', 'Not what you predicted. ')), rico(ex.prever.fim, 'span')) : null);
  }
  function quadros() {
    const u = rodadas[rodadas.length - 1].q, leg = ex.campos.length ? ex.campos.map(c => rot(c.id, rodadas[rodadas.length - 1].v[c.id])).join(' · ') : null;
    return [u.barras ? barras(u.barras, { prob: ex.lab === 'mascara', legenda: ex.legenda || leg }) : null, u.achados ? achados(u.achados) : null, u.temas ? temas(u.temas) : null, u.matriz && ex.matriz !== false ? matriz(u.matriz) : null, u.erros?.length && ex.gaveta !== false ? gaveta(u.erros, lidos, pintarMetas) : null];
  }
  async function executa() {
    if (rodando || travado) return;
    const f = ex.campos.filter(c => v[c.id] == null); if (f.length) { estado.textContent = L(`Falta escolher: ${f.map(c => tx(c.rot)).join(', ')}.`, `Still to choose: ${f.map(c => tx(c.rot)).join(', ')}.`); return; }
    if (ex.prever && previu == null) { estado.textContent = L('Primeiro marque a sua previsão. Errar aqui não conta contra você.', 'Mark your prediction first. Getting it wrong costs nothing.'); return; }
    rodando = true; bt.disabled = true; const p = { ...ex.fixos, ...v }; estado.textContent = L('Abrindo…', 'Opening…');
    try { await comMedidas(); } catch { estado.textContent = L('Os resultados não baixaram. Confira a internet e rode de novo.', 'The results didn\'t download. Check your connection and run again.'); rodando = false; bt.disabled = false; return; }
    const q = medida(ex.lab, p), r = q.m, igual = rodadas.findIndex(x => JSON.stringify(x.v) === JSON.stringify(v)); if (igual >= 0) rodadas.splice(igual, 1); rodadas.push({ v: { ...v }, r, q }); if (rodadas.length > (ex.livre ? 60 : 9)) rodadas.shift(); ex.aoRodar?.(rodadas.length);
    rodando = false; bt.disabled = travado; sujo = false; aviso.hidden = true; volta.classList.remove('velha'); estado.textContent = '';
    prever?.querySelectorAll('input').forEach(i => { i.disabled = true; });
    mostrar(); pintarMetas(); const nova = volta.querySelector('tr.ultima') || volta; if (nova.getBoundingClientRect().bottom > innerHeight - 90) nova.scrollIntoView({ block: 'start', behavior: document.documentElement.classList.contains('sem-movimento') ? 'auto' : 'smooth' }); // no celular o caderno fica abaixo do botão
    anunciar(!ex.colunas.length ? L('Resultado na tela.', 'Result on screen.') : ex.colunas.map(k => `${MEDIDAS[k][0]()}: ${MEDIDAS[k][1](r[k])}`).join('; '));
  }
  const bt = h('button', { type: 'button', class: 'btn tinta ms-soltar', onclick: executa }, L('Rodar', 'Run'));
  const vazia = () => limpar(volta).append(h('div', { class: 'ms-vazia' }, h('img', { src: 'img/mesa/prensa.webp', alt: '', width: 240, height: 240 }), h('p', {}, L('O caderno está em branco. Escolha a configuração e rode.', 'The notebook is blank. Choose a setup and run it.'))));
  vazia(); pintarMetas();
  const por = nv => { for (const [c, f] of entradas) { v[c.id] = nv[c.id] ?? null; f.querySelectorAll('input').forEach((i, k) => { i.checked = c.ops[k].v === v[c.id]; }); } };
  return {
    el: h('div', { class: 'mesa' }, h('div', { class: 'ms-bilhete' }, ex.livre ? null : h('div', { class: 'ms-pedido' }, h('p', { class: 'q-tit' }, L('O que se pede', 'The goal')), metas), prever, campos, bt, estado, h('p', { class: 'small guardado' }, L('Resultados calculados antes, com programas de verdade, sobre as 325 cartas do jogo.', 'Results computed beforehand, with real programs, on the game\'s 325 letters.'))), h('div', { class: 'ms-lado' }, aviso, volta)),
    focar: () => bt, valores: () => ({ ...v }),
    // o caderno como planilha: uma linha por rodada, com as medidas sem arredondar
    csv() { const q = x => `"${String(x).replaceAll('"', '""')}"`; return [[...ex.campos.map(c => tx(c.curto || c.rot)), ...ex.colunas.map(k => MEDIDAS[k][0]())].map(q).join(','), ...rodadas.map(r => [...ex.campos.map(c => q(rot(c.id, r.v[c.id]))), ...ex.colunas.map(k => r.r[k].toFixed(4))].join(','))].join('\r\n'); },
    recomecar: h('button', { type: 'button', class: 'btn vazado', onclick: () => { if (travado) return; por(Object.fromEntries(ex.campos.map(c => [c.id, c.ini ?? null]))); rodadas.length = 0; lidos.clear(); sujo = true; aviso.hidden = true; vazia(); pintarMetas(); } }, L('Limpar o caderno', 'Clear the notebook')),
    conferir() {
      if (!rodadas.length || sujo) return { vazio: L('Rode a configuração escolhida antes de verificar.', 'Run the chosen setup before checking.') };
      const u = rodadas[rodadas.length - 1], fm = (ex.metas || []).filter(m => !cumpre(u, m)), fc = cobre(), fl = ex.ler && lidos.size < ex.ler ? 1 : 0;
      if (!fm.length && !fc.length && !fl) return { ok: true, detalhe: `rodadas ${rodadas.length}` };
      return { ok: false, quase: fm.length + fc.length + fl === 1 && rodadas.length > 1, detalhe: `metas ${fm.length}`, porque: fm[0]?.porque,
        msg: fm.length ? L('A última rodada ainda não cumpre tudo o que se pede. Veja a lista com ○.', 'The last run doesn\'t meet everything yet. See the list with ○.') : !fc.length ? L('Falta abrir a gaveta dos erros e ler as cartas pedidas.', 'You still need to open the drawer of mistakes and read the letters.') : L(`Falta rodar também: ${fc.flatMap(([id, vs]) => vs.map(x => rot(id, x))).join(', ')}.`, `Still to run: ${fc.flatMap(([id, vs]) => vs.map(x => rot(id, x))).join(', ')}.`) };
    },
    travar() { travado = true; bt.disabled = true; entradas.forEach(([, f]) => f.querySelectorAll('input').forEach(i => { i.disabled = true; })); },
  };
}

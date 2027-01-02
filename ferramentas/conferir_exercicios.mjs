// Confere as bancadas e os exercícios de tipografia fora do navegador: a solução escrita cumpre o que se pede, começar já resolvido não pode,
// e cada configuração oferecida existe em conteudo/medidas.json.
// Uso: node --experimental-default-type=module ferramentas/conferir_exercicios.mjs [--ver]
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
globalThis.localStorage ||= { getItem: () => null, setItem() {}, removeItem() {} };
globalThis.document ||= { documentElement: {}, addEventListener() {}, querySelector: () => null, getElementById: () => null };
const { preparar, paresDe, juntar } = await import('../js/jogo/tipos.js'), { regexLinhas } = await import('../js/jogo/regex.js');
const R = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), ler = f => JSON.parse(fs.readFileSync(path.join(R, 'conteudo', f), 'utf8')), C = ler('jogo.json'), M = ler('medidas.json').labs;
const falhas = [], n = {}, ver = process.argv.includes('--ver'), tx = (o, l) => (typeof o === 'string' ? o : o[l]);
const igual = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
const op = (r, m) => (m.op === '>=' ? r >= m.x - 1e-9 : m.op === '>' ? r > m.x : r <= m.x + 1e-9);
const pedir = (lab, v) => { const k = Object.keys(M[lab])[0].split('|').map(p => { const c = p.split('=')[0]; return `${c}=${v[c]}`; }).join('|'); return M[lab][k] || null; };
const CONF = {
  bancada(o, ex) {
    const ids = ex.campos.map(c => c.id), visto = {}; let u, erros = 0;
    const todas = ex.campos.reduce((a, c) => a.flatMap(v => c.ops.map(x => ({ ...v, [c.id]: x.v }))), [{ ...ex.fixos }]);
    for (const v of todas) if (!pedir(ex.lab, v)) falhas.push(`${o}: falta medida para ${JSON.stringify(v)}`);
    for (const v0 of ex.solucao) {
      if (Object.keys(v0).some(k => !ids.includes(k))) falhas.push(`${o}: campo desconhecido na solução`);
      const v = { ...Object.fromEntries(ex.campos.map(c => [c.id, c.ini])), ...v0 }; ids.forEach(k => (visto[k] ||= new Set()).add(v[k])); u = pedir(ex.lab, { ...ex.fixos, ...v }); if (!u) { falhas.push(`${o}: solução sem medida ${JSON.stringify(v)}`); return; }
      if (ver) console.log(o, JSON.stringify(v), JSON.stringify(u.m), u.barras ? JSON.stringify(u.barras.slice(0, 5)) : ''); for (const k of ex.colunas) if (!Number.isFinite(u.m[k])) falhas.push(`${o}: coluna ${k} sem número`); erros = Math.max(erros, u.erros?.length || 0);
    }
    for (const m of ex.metas) { if (!op(u.m[m.m], m) || Object.entries(m.com || {}).some(([k, vs]) => !vs.includes(ex.solucao.at(-1)[k]))) falhas.push(`${o}: a solução não cumpre ${m.m} ${m.op} ${m.x} (deu ${u.m[m.m]})`); }
    if (ex.metas.length && ex.campos.every(c => c.ini != null) && !ex.cobrir && !ex.ler) { const i = pedir(ex.lab, { ...ex.fixos, ...Object.fromEntries(ex.campos.map(c => [c.id, c.ini])) }); if (ex.metas.every(m => op(i.m[m.m], m))) falhas.push(`${o}: já começa resolvida`); }
    for (const [k, vs] of Object.entries(ex.cobrir || {})) for (const x of vs) if (!visto[k]?.has(x)) falhas.push(`${o}: a solução não passa por ${k}=${x}`);
    if (ex.ler && erros < ex.ler) falhas.push(`${o}: a gaveta não tem ${ex.ler} erros`); if (ex.solucao.length > 9) falhas.push(`${o}: mais rodadas do que o caderno guarda`); if (ex.prever && !ex.prever.ops[ex.prever.certa]) falhas.push(`${o}: previsão sem certa`);
  },
  compor(o, ex) {
    const cumpre = (m, r) => { const s = i => r[i].saco; return m.q === 'tem' ? s(m.f).includes(m.w) : m.q === 'semela' ? !s(m.f).includes(m.w) : m.q === 'iguais' ? igual(s(m.f), s(m.g)) : m.q === 'diferentes' ? !igual(s(m.f), s(m.g)) : new Set(r.flatMap(x => x.saco)).size <= m.x; };
    const faz = on => ex.frases.map(f => preparar(f.w, on)), passa = on => ex.metas.every(m => cumpre(m, faz(on))), sol = { ...(ex.ini || {}), ...Object.fromEntries(ex.solucao.map(p => [p, true])) };
    if (ex.solucao.includes('negacao')) delete sol.vazias; if (ver) console.log(o, JSON.stringify(faz(sol).map(x => x.saco)));
    if (!passa(sol)) falhas.push(`${o}: a solução não cumpre: ${ex.metas.filter(m => !cumpre(m, faz(sol))).map(m => m.t.pt).join('; ')} ${JSON.stringify(faz(sol).map(x => x.saco))}`);
    if (passa(ex.ini || {})) falhas.push(`${o}: já começa resolvido`); if (ex.solucao.some(p => !ex.passos.includes(p) && !ex.ini?.[p])) falhas.push(`${o}: etapa da solução não aparece`);
  },
  cortar(o, ex) { for (const l of ['pt', 'en']) { const s = [...tx(ex.texto, l)], c = tx(ex.cortes, l); if (!c.length || c.some(i => !i || i >= s.length || s[i] === ' ' || s[i - 1] === ' ')) falhas.push(`${o} [${l}]: corte fora de lugar`); } },
  fundir(o, ex) { let p = ex.palavras.map(([w, q]) => ({ p: [...w], n: q })); const r = []; for (let i = 0; i < ex.rodadas; i++) { const ps = paresDe(p); if (!ps.length) { falhas.push(`${o}: acabam os pares na rodada ${i + 1}`); break; } if (ps[0][1] < 2) falhas.push(`${o}: rodada ${i + 1} sem par repetido`); r.push(`${ps[0][0]}(${ps[0][1]})`); p = p.map(x => ({ ...x, p: juntar(x.p, ps[0][0]) })); } if (ver) console.log(o, r.join(' '), JSON.stringify(p.map(x => x.p))); },
  regex(o, ex) { for (const l of ['pt', 'en']) { const ls = ex.linhas.map(x => tx(x.t, l)), ok = p => { const r = regexLinhas(p, ls); return r.linhas && r.linhas.every((m, i) => JSON.stringify(m.map(x => x[1])) === JSON.stringify((ex.linhas[i].q || []).map(x => tx(x, l)))); }; if (!ok(tx(ex.solucao, l))) falhas.push(`${o} [${l}]: a solução não pega o que devia: ${JSON.stringify(regexLinhas(tx(ex.solucao, l), ls))}`); if (ex.inicial && ok(tx(ex.inicial, l))) falhas.push(`${o} [${l}]: já começa resolvido`); } },
  contar(o, ex) { ex.linhas.forEach(l => { if (l.v.length !== ex.colunas.length || l.v.some(v => !Number.isInteger(v) || v < 0 || v > 999)) falhas.push(`${o}: linha ${tx(l.rot, 'pt')} torta`); }); },
  marcar(o, ex) { const ids = new Set(ex.rotulos.map(r => r.id)); if (!ex.frases.some(f => f.w.some(w => w.m))) falhas.push(`${o}: nada a marcar`); ex.frases.forEach(f => f.w.forEach(w => { if (w.m && !ids.has(w.m)) falhas.push(`${o}: rótulo ${w.m} não existe`); })); },
  rotular(o, ex) { const ids = ex.rotulos.map(r => r.id); ex.itens.forEach(i => { if (!ids.includes(i.b)) falhas.push(`${o}: rótulo ${i.b}`); }); },
  lacuna(o, ex) { ex.frases.forEach(f => { if (!M.mascara[`frase=${f.k}`]) falhas.push(`${o}: sem aposta para ${f.k}`); if (f.t.split('[MASK]').length !== 2) falhas.push(`${o}: lacuna fora do lugar`); if (ver) console.log(o, f.t, JSON.stringify(M.mascara[`frase=${f.k}`].barras.slice(0, 4))); }); },
};
const passar = (o, ex) => { if (CONF[ex.tipo]) { n[ex.tipo] = (n[ex.tipo] || 0) + 1; CONF[ex.tipo](o, ex); } };
for (const m of Object.values(C.missoes)) [...m.etapas, m.transf, ...m.revisao].forEach((e, i) => passar(`${m.id}.${i + 1}`, e));
(C.projeto?.decisoes || []).forEach((d, i) => d.lab && passar(`projeto.${i + 1}`, d.lab));
console.log(Object.entries(n).map(([k, v]) => `${v} ${k}`).join(', '));
if (falhas.length) { console.log('FALHOU:\n  ' + falhas.join('\n  ')); process.exit(1); }
console.log('ok: todos têm solução e nenhum começa resolvido');

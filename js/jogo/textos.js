// Lyrebird.nlp: as contas de texto da oficina livre, feitas no aparelho da pessoa. As mesmas do jogo: peças, palavras vazias,
// pares, TF-IDF suavizado e cosseno (a fórmula padrão do scikit-learn: ln((1+n)/(1+df)) + 1, com o vetor de comprimento 1).
const NEGA = new Set(['não', 'nem', 'sem', 'num', 'nunca', 'ninguém', 'not', 'no', 'nor', 'never', 'without', 'don', 'didn', 'doesn', 'isn', 'wasn', 'won', 'can', 'couldn']);
const VAZIAS_EN = 'a about after all am an and any are as at be been before but by did do does for from had has have he her here him his how i if in into is it its just me more most my no nor not of off on once only or other our out over own s same she so some such t than that the their them then there these they this those to too under until up very was we were what when where which while who will with you your'.split(' ');
export const pecas = t => t.toLowerCase().match(/[\p{L}\p{N}_]+/gu) || [];
export const listaVazias = (pt, negacao) => new Set([...pt, ...VAZIAS_EN].filter(w => negacao || !NEGA.has(w)));
// separa a caixa de texto em textos, um por linha
export const lerTextos = bruto => bruto.replace(/^\ufeff/, '').split(/\r?\n/).map(x => x.trim()).filter(Boolean);
// um arquivo CSV ou TSV vira a coluna mais comprida; devolve null quando não parece uma tabela (aspas e quebras dentro da célula valem)
export function lerTabela(bruto) {
  const s = bruto.replace(/^\ufeff/, ''), ler = sep => { const ls = []; let l = [], c = '', d = false;
    for (let i = 0; i < s.length; i++) { const q = s[i]; if (d) { if (q !== '"') c += q; else if (s[i + 1] === '"') { c += '"'; i++; } else d = false; } else if (q === '"' && !c.trim()) { d = true; c = ''; } else if (q === sep) { l.push(c); c = ''; } else if (q === '\n') { l.push(c); ls.push(l); l = []; c = ''; } else if (q !== '\r') c += q; }
    if (c || l.length) { l.push(c); ls.push(l); } return ls.map(x => x.map(y => y.trim().replace(/\s+/g, ' '))).filter(x => x.some(Boolean)); };
  for (const sep of ['\t', ';', ',']) { const ls = ler(sep), n = ls[0]?.length; if (ls.length < 2 || n < 2 || !ls.every(l => l.length === n)) continue;
    const med = ls[0].map((_, i) => ls.slice(1).reduce((t, l) => t + l[i].length, 0)), k = med.indexOf(Math.max(...med)); return { coluna: ls[0][k], textos: ls.slice(1).map(l => l[k]).filter(Boolean) }; }
  return null;
}
export function analisar(textos, { vazias = null, pares = false } = {}) {
  const docs = textos.map(t => { const p = pecas(t).filter(w => !vazias?.has(w)); return pares ? p.slice(1).map((b, i) => `${p[i]} ${b}`) : p; });
  const tot = new Map(), df = new Map(); docs.forEach(d => { d.forEach(w => tot.set(w, (tot.get(w) || 0) + 1)); new Set(d).forEach(w => df.set(w, (df.get(w) || 0) + 1)); });
  const n = docs.length, idf = w => Math.log((1 + n) / (1 + (df.get(w) || 0))) + 1;
  const vet = d => { const c = new Map(); d.forEach(w => { if (df.has(w)) c.set(w, (c.get(w) || 0) + 1); }); let q = 0; for (const [w, x] of c) { const v = x * idf(w); c.set(w, v); q += v * v; } q = Math.sqrt(q) || 1; for (const [w, x] of c) c.set(w, x / q); return c; };
  const V = docs.map(vet), cos = (a, b) => { let s = 0; for (const [w, x] of a) s += x * (b.get(w) || 0); return s; };
  return { n, pecas: docs.reduce((s, d) => s + d.length, 0), vocab: tot.size, top: [...tot].sort((a, b) => b[1] - a[1] || (a[0] < b[0] ? -1 : 1)), df, V,
    marca: i => [...V[i]].sort((a, b) => b[1] - a[1]).slice(0, 4).map(x => x[0]),
    buscar(q) { let p = pecas(q).filter(w => !vazias?.has(w)); if (pares) p = p.slice(1).map((b, i) => `${p[i]} ${b}`); const v = vet(p); return V.map((x, i) => [cos(v, x), i]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 5); } };
}

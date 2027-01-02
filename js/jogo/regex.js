// Lyrebird.nlp: o teste de um padrão nas linhas do exercício. Roda num worker com tempo contado (padrao.js), porque uma regex
// com muita repetição pode passar horas tentando, e aqui isso não pode travar a página.
const perigoso = p => /\([^()]*[+*{][^()]*\)\s*[+*{]/.test(p);
// no Python, \w e \b conhecem acentos; no JavaScript, não. Aqui eles passam a valer como no Python: \bônibus\b funciona.
const LN = '\\p{L}\\p{N}_', comoPython = p => { let o = '', c = false; for (let i = 0; i < p.length; i++) { const d = p[i] === '\\' ? p.slice(i, i + 2) : p[i]; if (d.length === 2) { i++; o += d === '\\w' ? (c ? LN : `[${LN}]`) : d === '\\W' && !c ? `[^${LN}]` : d === '\\b' && !c ? `(?:(?<=[${LN}])(?![${LN}])|(?<![${LN}])(?=[${LN}]))` : d; continue; } if (d === '[') c = true; else if (d === ']') c = false; o += d; } return o; };
function abrir(padrao) { try { return new RegExp(comoPython(padrao), 'gu'); } catch { try { return new RegExp(padrao, 'g'); } catch { return null; } } }
export const problema = p => (!p ? 'vazio' : p.length > 200 ? 'longo' : perigoso(p) ? 'perigoso' : abrir(p) ? null : 'sintaxe');
export function regexLinhas(padrao, linhas) {
  const erro = problema(padrao); if (erro) return { erro }; const r = abrir(padrao);
  return { linhas: linhas.map(l => [...l.matchAll(r)].filter(m => m[0]).map(m => [m.index, m[0]])) };
}

let W = null, vivo = null, n = 0, atual = null;
function ligar() {
  const w = W = new Worker(new URL('./padrao.js', import.meta.url), { type: 'module' });
  vivo = new Promise((ok, nao) => { w.addEventListener('message', e => { if (e.data === 'pronto') ok(); }); w.addEventListener('error', nao); });
}
const desligar = w => { w.terminate(); if (W === w) W = null; };
const TEMPO = 1000;
/** Como regexLinhas, mas devolve uma promessa: { erro: 'lento' } quando o padrão passa de um segundo, { erro: 'trocado' } quando outro padrão chega antes do fim. */
export async function testar(padrao, linhas) {
  atual?.(); // o padrão anterior ainda estava rodando: ele para aqui, e o novo não espera na fila
  const id = ++n, erro = problema(padrao); if (erro) return { erro };
  if (!W) ligar(); const w = W;
  try { await vivo; } catch { if (W === w) W = null; return { erro: 'rede' }; }
  if (id !== n) return { erro: 'trocado' };
  return new Promise(ok => {
    const fim = r => { clearTimeout(t); w.removeEventListener('message', ouvir); atual = null; ok(r); }, ouvir = e => { if (e.data?.id === id) fim(e.data.r); };
    const t = setTimeout(() => { desligar(w); fim({ erro: 'lento' }); }, TEMPO);
    atual = () => { desligar(w); fim({ erro: 'trocado' }); };
    w.addEventListener('message', ouvir); w.postMessage({ id, padrao, linhas });
  });
}

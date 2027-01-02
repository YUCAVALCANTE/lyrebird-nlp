// Lyrebird.nlp: o worker que testa a regex da pessoa. Se demorar, quem chamou encerra este e abre outro.
import { regexLinhas } from './regex.js';
self.onmessage = e => { const { id, padrao, linhas } = e.data; self.postMessage({ id, r: regexLinhas(padrao, linhas) }); };
self.postMessage('pronto');

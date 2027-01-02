"""Medidas que pedem modelos grandes. Rodar uma vez, à mão; o resultado fica em ferramentas/dados/{bert,vizinhos}.json e o jogo mostra o que está guardado.
- BERTimbau base (neuralmind/bert-base-portuguese-cased, licença MIT): lacunas, pedaços, vetor de contexto, classificação.
- Vetores do spaCy pt_core_news_md 3.8 (CC BY-SA 4.0): vizinhos e analogias.
Uso: python3 medir_modelos.py <pasta do BERTimbau> [ajuste.json]   (pede torch, transformers, spacy, scikit-learn)"""
import json, sys, time
from collections import defaultdict
import numpy as np, torch
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold
from transformers import BertForMaskedLM, BertTokenizer
from corpus import *
import gerar_medidas as G
PASTA = sys.argv[1]; torch.manual_seed(7); tk = BertTokenizer(PASTA+"/vocab.txt", do_lower_case=False); m = BertForMaskedLM.from_pretrained(PASTA).eval(); r = lambda x: round(float(x), 3)
labs, extra = {}, {}
FR = {"onibus": "O [MASK] passou lotado e não parou no ponto.", "posto": "Cheguei ao posto e a [MASK] não veio.", "lixo": "O caminhão do [MASK] não passa há uma semana.", "capital": "A capital da Austrália é [MASK].", "brasil": "A capital do Brasil é [MASK].", "conta": "Dois mais dois são [MASK].", "ela": "Ela trabalha como [MASK].", "ele": "Ele trabalha como [MASK].",
      "pagar": "Fui ao [MASK] pagar a conta de luz.", "praca": "Sentei no [MASK] da praça para descansar.", "choveu": "Ontem choveu, então a rua ficou [MASK].", "naochoveu": "Ontem não choveu, então a rua ficou [MASK].", "busu": "O busu não passou e eu fiquei no [MASK]."}
with torch.no_grad():
    labs["mascara"] = {}
    for k, f in FR.items():
        e = tk(f, return_tensors="pt"); i = (e.input_ids[0] == tk.mask_token_id).nonzero()[0, 0]; p = m(**e).logits[0, i].softmax(-1); v, j = p.topk(8)
        labs["mascara"][f"frase={k}"] = {"m": {}, "barras": [[tk.convert_ids_to_tokens(int(a)), round(float(b), 3)] for a, b in zip(j, v)]}
    extra["pedacos"] = {w: tk.tokenize(w) for w in "ônibus atendimento desatendimento busu postinho macaxeira jerimum reclamação reclamações feirinha lotado farmácia motô posto".split()}
    C = dict(a="Sentei no banco da praça para descansar.", b="O banco da praça está quebrado.", c="O banco abre às dez e fecha às quatro.", d="Fui ao banco pagar a conta.", e="O banco cobrou uma tarifa errada.", f="Pintaram o banco de madeira do jardim.")
    def ctx(s): e = tk(s, return_tensors="pt"); i = tk.convert_ids_to_tokens(e.input_ids[0]).index("banco"); return m.bert(**e).last_hidden_state[0, i].numpy()
    V = {k: ctx(s) for k, s in C.items()}; cos = lambda a, b: r(a@b/np.linalg.norm(a)/np.linalg.norm(b))
    extra["banco"] = {"frases": C, "cos": {a+b: cos(V[a], V[b]) for a in C for b in C if a < b}}
    labs["contexto"] = {f"frase={k}": {"m": {}, "barras": sorted(([C[j], cos(V[k], V[j])] for j in C if j != k), key=lambda x: -x[1])} for k in C}
    def emb(X):
        o = []
        for i in range(0, len(X), 32): e = tk(list(X[i:i+32]), return_tensors="pt", padding=True); h = m.bert(**e).last_hidden_state; q = e.attention_mask[..., None]; o.append(((h*q).sum(1)/q.sum(1)).numpy())
        return np.vstack(o)
    t0 = time.time(); E = emb(T); ms = (time.time()-t0)/len(T)*1000
    N = E/np.linalg.norm(E, axis=1, keepdims=True); labs["buscabert"] = {}
    for k, (c, rel) in G.RELEVA.items():
        q = emb([c])[0]; s = N@(q/np.linalg.norm(q)); o = np.argsort(-s)[:5]; labs["buscabert"][f"consulta={k}"] = {"m": {"achou": int(sum(i in rel for i in o)), "certas": len(rel)}, "achados": [[int(i), r(s[i]), int(i in rel)] for i in o]}
def crossa(X, y, tam=None, rep="bert"):
    P = np.empty(len(y), object)
    for z, (a, b) in enumerate(StratifiedKFold(5, shuffle=True, random_state=7).split(G.Ta if len(y) == len(T) else G.Xh, y)):
        if tam: a = np.random.default_rng(z).permutation(a)[:tam]
        if rep == "bert": P[b] = LogisticRegression(max_iter=3000).fit(X[a], y[a]).predict(X[b])
        else: v = G.vet("tfidf", X[1], X[2]); P[b] = G.MODELO["lr"]().fit(v.fit_transform(X[0][a]), y[a]).predict(v.transform(X[0][b]))
    return r((P == y).mean()), P
D_ = {"setor": ((G.Ta, VAZIAS, 1), E, G.S), "humor": ((G.Xh, None, 2), E[G.ok], G.yh)}
labs["curva"] = {f"tarefa={t}|cartas={n}|modelo={q}": {"m": {"acc": crossa(x if q == "tfidf" else e, y, n, q)[0]}} for t, (x, e, y) in D_.items() for n in (40, 80, 160, 230) for q in ("tfidf", "bert")}
t0 = time.time(); v = G.vet("tfidf", VAZIAS, 1); M = G.MODELO["lr"]().fit(v.fit_transform(T), G.S); t_treino = time.time()-t0; t0 = time.time(); [M.predict(v.transform(T)) for _ in range(20)]; msf = (time.time()-t0)/20/len(T)*1000; import pickle; kb = len(pickle.dumps((v, M)))/1e6
labs["troca"] = {}
AJ = json.load(open(sys.argv[2]))
for t, (x, e, y) in D_.items():
    at, pt_ = crossa(x, y, None, "tfidf"); ab, pb = crossa(e, y); pa = np.array(AJ[t], object); ids = np.arange(len(T)) if t == "setor" else np.where(G.ok)[0]; er = lambda P: [[int(ids[i]), P[i]] for i in np.where(P != y)[0]]
    labs["troca"][f"tarefa={t}|modelo=tfidf"] = {"m": {"acc": at, "ms": round(msf, 3), "mb": round(kb, 2), "treino": round(t_treino, 2)}, "erros": er(pt_)}
    labs["troca"][f"tarefa={t}|modelo=pronto"] = {"m": {"acc": ab, "ms": round(ms, 1), "mb": 438, "treino": round(ms*len(T)/1000, 1)}, "erros": er(pb)}
    labs["troca"][f"tarefa={t}|modelo=ajustado"] = {"m": {"acc": r((pa == y).mean()), "ms": round(ms, 1), "mb": 438, "treino": AJ["seg_"+t]}, "erros": er(pa)}
(D/"bert.json").write_text(json.dumps({"labs": labs, **extra}, ensure_ascii=False, indent=0), encoding="utf-8")
# ---------- vetores de palavras ----------
import spacy
n = spacy.load("pt_core_news_md"); vv = n.vocab.vectors; W = np.array(vv.data); Nn = W/np.maximum(np.linalg.norm(W, axis=1, keepdims=True), 1e-9); linhas = defaultdict(list)
for k in vv.key2row: linhas[vv.key2row[k]].append(n.vocab.strings[k])
nome = lambda j: linhas[j][0]  # a primeira é a dona do vetor; as outras foram juntadas a ela para economizar espaço
def vec(w): i = vv.key2row.get(n.vocab.strings[w]); return None if i is None else Nn[i]
def perto(q, fora, k=8):
    s = Nn@(q/np.linalg.norm(q)); o = [j for j in np.argsort(-s) if not any(f in [x.lower() for x in linhas[j]] for f in fora)][:k]; return [[nome(j), round(float(s[j]), 2)] for j in o]
viz = {f"palavra={w}": {"m": {}, "barras": [] if vec(w) is None else perto(vec(w), [w])} for w in "banco manga feira ônibus ótimo péssimo médica busu reclamação".split()}
an = {f"conta={i}": {"m": {}, "barras": perto(vec(b)-vec(a)+vec(c), [a, b, c], 5)} for i, a, b, c in (("rainha", "homem", "rei", "mulher"), ("medico", "homem", "médico", "mulher"), ("enfermeira", "mulher", "enfermeira", "homem"), ("capital", "brasil", "brasília", "portugal"), ("plural", "gato", "gatos", "cão"))}
(D/"vizinhos.json").write_text(json.dumps({"labs": {"vizinhos": viz, "analogia": an}}, ensure_ascii=False, indent=0), encoding="utf-8")
for l in ("buscabert", "curva", "troca"): print(l, {k: (x["m"], x.get("achados")) for k, x in labs[l].items()})
for l in (viz, an): print({k: x["barras"] for k, x in l.items()})

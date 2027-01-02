"""Roda os experimentos das bancadas com scikit-learn e NLTK sobre as 325 cartas e guarda tudo em conteudo/medidas.json.
A página do jogo mostra estes resultados; ela não treina modelos. Os de BERT e os de vetores de palavras vêm de ferramentas/dados/bert.json
e vizinhos.json, que pedem modelos grandes (ferramentas/medir_bert.py) e por isso não são refeitos no teste automático.
Uso: python3 ferramentas/gerar_medidas.py [--conferir]   (pede scikit-learn 1.8.0 e nltk 3.9.4)"""
import itertools, json, math, re, sys
from collections import Counter
from pathlib import Path
import numpy as np
from sklearn.decomposition import NMF, LatentDirichletAllocation
from sklearn.feature_extraction.text import CountVectorizer, TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix, f1_score
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.svm import LinearSVC
from corpus import *
RAIZ = Path(__file__).resolve().parent.parent
Ta = np.array(T, dtype=object); S = np.array(SETOR); H = np.array(HUMOR); B = np.array(BAIRRO); I = np.array(IRONIA); NG = np.array([tem_negacao(t) for t in T])
CV = StratifiedKFold(5, shuffle=True, random_state=7)
SETORES = ["F", "L", "O", "P", "R"]; r = lambda x: round(float(x), 3)
MODELO = {"nb": lambda: MultinomialNB(), "lr": lambda: LogisticRegression(C=10, max_iter=2000), "svm": lambda: LinearSVC(C=1)}
def vet(rep, vazias, n): return (TfidfVectorizer if rep == "tfidf" else CountVectorizer)(token_pattern=TOKEN, stop_words=vazias, ngram_range=(1, n))
def prever(X, y, faz_vet, modelo, prob=None):
    """Cada carta é prevista uma vez, por um modelo que não a viu no treino."""
    P = np.empty(len(y), object); Q = np.zeros(len(y))
    for a, b in CV.split(X, y):
        v = faz_vet(); m = MODELO[modelo]().fit(v.fit_transform(X[a]), y[a]); Z = v.transform(X[b]); P[b] = m.predict(Z)
        if prob: Q[b] = m.predict_proba(Z)[:, list(m.classes_).index(prob)]
    return (P, Q) if prob else P
LABS = {}
def lab(nome, **grade):
    def dec(f):
        LABS[nome] = {"|".join(f"{k}={v}" for k, v in zip(grade, c)): f(*c) for c in itertools.product(*grade.values())}; return f
    return dec
LISTAS = {"nao": None, "sim": VAZIAS, "padrao": VAZIAS, "negacao": VAZIAS_NEG}

# ---------- 03 Prova: quantas palavras o corpus tem ----------
@lab("vocab", minusculas=["nao", "sim"], vazias=["nao", "sim"], radical=["nao", "sim"])
def vocab(mi, va, ra):
    c = Counter()
    for t in T:
        w = re.findall(TOKEN, t if mi == "nao" else t.lower())
        if va == "sim": w = [x for x in w if x.lower() not in VAZIAS]
        if ra == "sim": w = [radical(x) if mi == "sim" else radical(x.lower()) if x.islower() else x for x in w]
        c.update(w)
    n = sum(c.values()); return {"m": {"palavras": n, "vocab": len(c), "uma": r(sum(v == 1 for v in c.values())/len(c))}, "barras": sorted(c.items(), key=lambda x: (-x[1], x[0]))[:10]}
@lab("nuvem", bairro=["C", "A", "E", "B"], medida=["contagem", "mil", "propria"])
def nuvem(b, med):
    ca = Counter(); cb = Counter()
    for t, x in zip(T, BAIRRO): (ca if x == b else cb).update(w for w in pecas(t) if w not in VAZIAS and not w.isdigit())
    na, nb = sum(ca.values()), sum(cb.values())
    if med == "contagem": v = {w: k for w, k in ca.items()}
    if med == "mil": v = {w: round(1000*k/na, 1) for w, k in ca.items()}
    if med == "propria": v = {w: round(((k+1)/(na+1000))/((cb[w]+1)/(nb+1000)), 1) for w, k in ca.items() if k >= 3}
    return {"m": {"cartas": BAIRRO.count(b), "palavras": sum(len(pecas(t)) for t, x in zip(T, BAIRRO) if x == b)}, "barras": sorted(v.items(), key=lambda x: (-x[1], x[0]))[:10]}

# ---------- 04 Peso: busca com relevância julgada à mão ----------
RELEVA = {"lotado": ("ônibus lotado", [0, 25, 37, 41, 211, 251, 263]), "escura": ("rua escura", [95, 105, 117, 128, 131]), "medico": ("posto sem médico", [50, 62, 86]), "lixo": ("lixo na calçada", [185, 190, 196, 242, 249])}
@lab("busca", consulta=list(RELEVA), rep=["cont", "tfidf"], vazias=["nao", "sim"], radical=["nao", "sim"])
def busca(q, rep, va, ra):
    prep = (lambda t: " ".join(radical(w) for w in pecas(t) if va == "nao" or w not in VAZIAS)) if ra == "sim" else (lambda t: " ".join(w for w in pecas(t) if va == "nao" or w not in VAZIAS))
    v = vet(rep, None, 1); X = v.fit_transform([prep(t) for t in T]); c, rel = RELEVA[q]
    if rep == "cont": s = (X @ v.transform([prep(c)]).T).toarray().ravel().astype(float)  # soma das palavras em comum, sem dividir pelo tamanho
    else: s = (X @ v.transform([prep(c)]).T).toarray().ravel()
    o = sorted((i for i in range(len(T)) if s[i] > 0), key=lambda i: (-round(s[i], 6), i))[:5]
    return {"m": {"achou": sum(i in rel for i in o), "certas": len(rel)}, "achados": [[i, r(s[i]), int(i in rel)] for i in o]}

# ---------- 05 Triagem ----------
def resumo_setor(P): return {"acc": r((P == S).mean()), "f1": r(f1_score(S, P, average="macro", zero_division=0)), "rposto": r((P[S == "P"] == "P").mean())}
@lab("triagem", modelo=["regra", "nb", "lr", "svm"], rep=["cont", "tfidf"], vazias=["nao", "sim"])
def triagem(mo, rep, va):
    if mo == "regra": P = np.full(len(S), Counter(S).most_common(1)[0][0], object)
    else: P = prever(Ta, S, lambda: vet(rep, LISTAS[va], 1), mo)
    return {"m": resumo_setor(P), "matriz": confusion_matrix(S, P, labels=SETORES).tolist(), "erros": [[int(i), P[i]] for i in np.where(P != S)[0]] if mo != "regra" else []}
_, PROB = prever(Ta, S, lambda: vet("tfidf", VAZIAS, 1), "lr", "P")
@lab("limiar", limiar=[.1, .2, .3, .4, .5, .7], custo=[1, 10])
def limiar(t, c):
    m = PROB >= t; p = S == "P"; fn, fp = int((p & ~m).sum()), int((~p & m).sum())
    return {"m": {"perdidas": fn, "falsas": fp, "recall": r((p & m).sum()/p.sum()), "precisao": r((p & m).sum()/max(1, m.sum())), "custo": fn*c+fp}, "erros": [[int(i), "P" if m[i] else "-"] for i in np.where(m != p)[0]]}

# ---------- 06 Humor ----------
ok = H != "0"; Xh, yh, iH = Ta[ok], H[ok], np.where(ok)[0]
def resumo_humor(P): c = P == yh; g, n = I[ok], NG[ok]; return {"acc": r(c.mean()), "neg": r(c[n].mean()), "semneg": r(c[~n].mean()), "ironia": r(c[g].mean())}
@lab("humor", vazias=["nao", "padrao", "negacao"], n=[1, 2], modelo=["nb", "lr", "svm"])
def humor(va, n, mo):
    P = prever(Xh, yh, lambda: vet("tfidf", LISTAS[va], n), mo); return {"m": resumo_humor(P), "erros": [[int(iH[i]), P[i]] for i in np.where(P != yh)[0]]}
LEX = {w: s for s, l in ((1, "ótimo ótima excelente bom boa gostei adorei linda lindo limpa limpo rápida rápido rapidez gentil atenciosa atencioso atenciosos obrigado obrigada parabéns melhor melhorou maravilha organizada organizado fresca fresco tranquila tranquilo ajudou massa amor feliz clara segura seguro justo top bonita alegria educada confortável barata alívio"), (-1, "ruim quebrada quebrado quebrou atraso atrasa lotado cheio errado errada errado medo sujo sujeira cheiro buraco demorou demora escura dor perigo perdi estragada podre caro grita gritou apertada apertado fedor lama falta faltou faltam reclamar pior roubou velho torto torta parada vencido descontou")) for w in l.split()}
@lab("lexico", janela=[0, 1, 2, 3])
def lexico(j):
    P = []
    for t in Xh:
        w = pecas(t); s = 0
        for i, x in enumerate(w):
            if x in LEX: s += LEX[x]*(-1 if any(y in NEGA for y in w[max(0, i-j):i]) else 1)
        P.append("+" if s > 0 else "-" if s < 0 else "0")
    P = np.array(P, object); m = resumo_humor(P); m["mudas"] = r((P == "0").mean()); return {"m": m, "erros": [[int(iH[i]), P[i]] for i in np.where(P != yh)[0]]}
# a resposta no rodapé: um formulário antigo põe no fim da carta o nome da caixa de onde ela veio
RODAPE = {"-": " Enviado pela caixa de reclamações.", "+": " Enviado pela caixa de elogios."}
@lab("rodape", treino=["com", "sem"], teste=["igual", "novo"])
def rodape(tr, te):
    com = np.array([t+RODAPE[y] for t, y in zip(Xh, yh)], dtype=object); P = np.empty(len(yh), object); v = None
    for a, b in CV.split(Xh, yh):
        v = vet("tfidf", VAZIAS_NEG, 2); m = MODELO["lr"]().fit(v.fit_transform((com if tr == "com" else Xh)[a]), yh[a]); P[b] = m.predict(v.transform((com if te == "igual" and tr == "com" else Xh)[b]))
    return {"m": {"acc": r((P == yh).mean())}}

# ---------- 08 Gavetas: temas ----------
NUM = re.compile(r"^\d+$")
def temas_de(met, k, va):
    v = (TfidfVectorizer if met == "nmf" else CountVectorizer)(token_pattern=TOKEN, stop_words=LISTAS[va], min_df=3); X = v.fit_transform(T)
    m = NMF(k, init="nndsvd", random_state=0, max_iter=1000) if met == "nmf" else LatentDirichletAllocation(k, random_state=7, max_iter=60)
    W = m.fit_transform(X); nomes = v.get_feature_names_out(); return W, [[nomes[i] for i in np.argsort(-c, kind="stable")[:8]] for c in m.components_]
DOC = [set(pecas(t)) for t in T]
def npmi(ws):
    s = []
    for a, b in itertools.combinations(ws[:6], 2):
        pa, pb, ab = (sum(x in d for d in DOC)/len(DOC) for x in (a, b)), None, sum(a in d and b in d for d in DOC)/len(DOC); pa, pb = pa
        s.append(-1 if ab == 0 else 1 if ab == 1 else math.log(ab/(pa*pb))/-math.log(ab))
    return sum(s)/len(s)
@lab("temas", metodo=["nmf", "lda"], k=[3, 5, 8, 12], vazias=["nao", "sim"])
def temas(met, k, va):
    W, P = temas_de(met, k, va); o = W.argmax(1); g = W.max(1) > 0
    return {"m": {"coer": r(np.mean([npmi(p) for p in P])), "pureza": r(sum(Counter(S[g & (o == j)]).most_common(1)[0][1] for j in range(k) if (g & (o == j)).any())/len(T))},
            "temas": [{"p": P[j], "n": int((g & (o == j)).sum()), "c": [int(i) for i in np.argsort(-W[:, j], kind="stable")[:3]]} for j in range(k)]}

# ---------- 09 Vizinhos: quem aparece junto ----------
@lab("juntas", palavra=["posto", "ônibus", "feira", "lixo"], janela=[2, 5, 99], medida=["contagem", "pmi"])
def juntas(w0, j, med):
    c = Counter(w for t in T for w in pecas(t)); par = Counter(); tot = 0
    for t in T:
        w = pecas(t)
        for i, a in enumerate(w):
            for b in w[max(0, i-j):i]+w[i+1:i+1+j]:
                tot += 1
                if a == w0: par[b] += 1
    n = sum(c.values()); e = {b: k for b, k in par.items() if b != w0 and (med == "contagem" or k >= 2)}
    if med == "pmi": s0 = sum(par.values()); e = {b: round(max(0, math.log2((k/s0)/(c[b]/n))), 2) for b, k in e.items()}
    return {"m": {"pares": sum(par.values())}, "barras": sorted(e.items(), key=lambda x: (-x[1], -par[x[0]], x[0]))[:8]}

# ---------- 11 Margens ----------
@lab("bairro", treino=["sem", "pouco", "todas"])
def bairro(tr):
    P = np.empty(len(S), object)
    for a, b in CV.split(Ta, S):
        q = B[a] == "B"; fica = a[~q] if tr == "sem" else a if tr == "todas" else np.concatenate([a[~q], np.random.default_rng(7).permutation(a[q])[:max(1, int(q.sum()*.25))]])
        v = vet("tfidf", VAZIAS, 1); m = MODELO["lr"]().fit(v.fit_transform(Ta[fica]), S[fica]); P[b] = m.predict(v.transform(Ta[b]))
    return {"m": {"total": r((P == S).mean()), **{f"b{x}": r((P[B == x] == S[B == x]).mean()) for x in "CAEB"}}, "erros": [[int(i), P[i]] for i in np.where((P != S) & (B == "B"))[0]]}
@lab("copias", copias=["nao", "sim"], corte=["sorteio", "grupo"])
def copias(co, corte):
    """Uma carta-modelo passa de mão em mão: 60 cartas ganham três cópias com uma troca pequena cada uma."""
    X, y, g = list(Xh), list(yh), list(range(len(Xh)))
    if co == "sim":
        for i in np.random.default_rng(3).permutation(len(Xh))[:60]:
            for fim in (" Aguardo resposta.", " Moro no bairro há dez anos.", " Segue foto."): X.append(Xh[i]+fim); y.append(yh[i]); g.append(int(i))
    X, y, g = np.array(X, object), np.array(y, object), np.array(g); P = np.empty(len(y), object)
    for a, b in (CV.split(X, y) if corte == "sorteio" else GroupKFold(5).split(X, y, g)):
        v = vet("tfidf", VAZIAS_NEG, 2); P[b] = MODELO["lr"]().fit(v.fit_transform(X[a]), y[a]).predict(v.transform(X[b]))
    return {"m": {"acc": r((P == y).mean()), "cartas": len(y)}}

# ---------- 09, 10: modelos grandes, medidos antes ----------
for arq in ("vizinhos", "bert"):
    f = D/f"{arq}.json"
    if f.exists(): LABS.update(json.loads(f.read_text(encoding="utf-8"))["labs"])
CARTAS_JOGO = [{"s": c["setor"], "h": c["humor"], "b": c["bairro"], "a": int(c["ano"]), "t": {"pt": c["pt"], "en": c["en"]}} for c in CARTAS]
saida = json.dumps({"cartas": CARTAS_JOGO, "vazias": VAZIAS, "labs": LABS}, ensure_ascii=False, separators=(",", ":"))
if __name__ == "__main__":
    arq = RAIZ/"conteudo/medidas.json"
    if "--conferir" in sys.argv:
        if arq.read_text(encoding="utf-8") != saida: sys.exit("conteudo/medidas.json desatualizado: rode python3 ferramentas/gerar_medidas.py")
        print("medidas em dia:", len(LABS), "bancadas")
    else: arq.write_text(saida, encoding="utf-8"); print({k: len(v) for k, v in LABS.items()}, len(saida)//1024, "KB")

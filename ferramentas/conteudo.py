"""Lyrebird.nlp: peças para escrever o conteúdo das missões em Python (PT e EN lado a lado).
Os arquivos ato1.py … ato4.py usam estas funções; gerar_conteudo.py junta tudo em conteudo/jogo.json.

O código das missões é escrito uma vez, com nomes em português, dentro de cod(...). A versão em inglês sai do
glossário abaixo, palavra por palavra (distancia_exata vira distance_exact). Comentários e frases vão entre «português|inglês».
ferramentas/conferir_codigo.py roda os dois idiomas."""
import keyword, re, builtins

GLOSS = dict(x.split("=") for x in """
consulta=query consultas=queries vetor=vector vetores=vectors texto=text textos=texts base=base distancia=distance distancias=distances diferenca=difference soma=total_sum raiz=root ordem=order
vizinhos=neighbours vizinho=neighbour perto=near mais=most proximos=nearest proximo=nearest medir=measure medidas=measured medida=measure ave=bird aves=birds bando=flock ponto=point pontos=points
normalizar=normalise tamanho=size tamanhos=sizes cosseno=cosine produto=product interno=inner cortar=chunk pedaco=piece pedacos=pieces inicio=start fim=end passo=step sobra=overlap palavras=words
dimensao=dimension dimensoes=dimensions estimar=estimate contagem=count raio=radius casca=shell volume=volume projetar=project direcoes=directions direcao=direction media=average centro=centre centros=centres
antes=before depois=after preservados=kept iguais=same buscar=search referencia=reference guardadas=stored guardada=stored piso=floor_of pior=worst achados=found achou=found achado=found feitas=done descartar=discard descartadas=discarded
regiao=region regioes=regions dono=owner donos=owners visitas=visits candidatos=candidates candidato=candidate ligacoes=links atual=current melhor=best voltas=rounds andar=walk entrada=entry vistos=seen visto=seen fila=queue
comprimir=compress abrir=unpack codigos=codes codigo=code menor=lowest maior=highest escala=scale reordenar=rerank completos=full curto=short curtos=short erro=error bytes=bytes memoria=memory numeros=numbers quantos=how_many
acerto=recall certos=truth certo=true_one precisao=precision valem=relevant vale=allowed filtrar=filter_by assunto=subject assuntos=subjects ids=ids atualizar=upsert remover=remove versao=version versoes=versions linha=row linhas=rows modelo=model
fundir=fuse listas=lists lista=items posicao=rank pontos_de=scores nota=score notas=scores palavra=word chave=key item=item glossario=glossary trecho=chunk trechos=chunks criado=created licenca=licence
resultado=result resultados=results valor=value valores=values total=total de=of da=of do=of em=in no=in na=in por=per com=with sem=without e=and ou=or a=a primeiro=first ultimo=last todos=all_of todas=all_of cada=each outro=other novo=new novos=new nova=new novas=new
um=one dois=two tres=three zero=zero vazio=empty vazia=empty igual=equal diferente=different longe=far reta=line quadrado=square letras=letters repetido=repeated ordem_certa=right_order limite=limit pequeno=small grande=large
exata=exact exato=exact rapida=fast rapido=fast mede=measures poda=prunes borda=border sozinho=alone mesma=same mesmo=same mudou=changed existe=exists some=vanishes fica=stays volta=returns beco=dead_end salto=hop saltos=hops
guarda=keeps perda=loss perto_de=near_to eixo=axis_of colunas=columns coluna=column matriz=matrix sorteio=rng metade=half dobro=double tabela=table indice=index norma=norm unidade=unit juntas=together sobrou=left faixa=range_of cheio=full parte=part partes=parts troca=swap
nao=not direto=direct triangulo=triangle alem=beyond conta=count grupo=group grupos=groups corta=cuts etapas=stages guardados=stored publicar=publish ate=to_ref duas=two uma=one sai=leaves acaso=chance dez=ten folha=sheet forma=shape girada=rotated muitas=many ruido=noise sombra=shadow tudo=everything usadas=used busca=search regua=ruler mao=hand sempre=always dentro=inside fora=outside quanto=how_much ranking=ranking peso=weight pesos=weights
acertos=hits acordo=agreement acaso=chance atencao=attention bayes=bayes biblioteca=library caixa=capitals carimbo=stamp carta=letter cartas=letters certas=right cobrir=cover comum=common consertar=repair copias=copies cru=raw disse=said
dupla=pair elogio=praise etiqueta=tag feito=done fone=phone frase=sentence havia=existed humor=mood inteira=whole janela=window ler=read lexico=lexicon limpa=clean liso=plain longa=long_one meia=half meio=middle nega=negated ngramas=ngrams
numero=number origem=source origens=sources outras=others padrao=pattern parecidas=similar pares=pairs pecas=pieces posto=clinic previstos=predicted processo=process puxa=pulls quantas=how_many quarto=quarter rara=rare raro=rare_label raros=rare
saco=bag sacos=bags separa=splits setor=desk setores=desks tarja=black_bar taxa=rate telefones=phones temas=topics teste=test treino=training triagem=sorting vezes=times virgula=comma vocabulario=vocab_size voto=vote base=base baixo=low
consertar=fix_text POSTO=CLINIC FEIRA=MARKET VAZIAS=STOPWORDS NEGA=NEGATIONS REGRAS=RULES CARTAS=LETTERS NOTAS=SCORES limite=limit mural=board faixa=interval margem=margin maior=larger linhas=rows grupos=groups palavra=word palavras=words pedacos=pieces_of
achado=found si=itself fora=outside medidas=metrics medida=metric regras=rules cada=each tres=three copia=copy contagem=counts lista=word_list parar=stop_at mais=more notas=scores nota=score grande=huge iguais=same onibus=onibus
""".split())
# palavras que já valem nos dois idiomas
IGUAIS = set(keyword.kwlist) | set(dir(builtins)) | set("""recall Counter KFold GroupKFold LogisticRegression NMF LatentDirichletAllocation TfidfVectorizer CountVectorizer sklearn feature_extraction feature extraction decomposition components collections pipeline make_pipeline make linear model cross val cross_val_score score cv shuffle state random_state train test split train_test_split init nndsvd stop stop_words words ngram_range ngram range transform fit fit_transform predict vocabulary vocabulary_ names out get_feature_names_out idf_ sub subn replace decode encode findall isfinite isclose kappa cpf email app emoji bus busu ca cb ok F L H W fl op log sqrt df idf n_components max_df min_df EXISTS IF binary_quantize start binary quantize inf isin cand dtype qr uniform abc abcd abcde abcdef svd compute_uv False True keepdims full_matrices self test tests py json csv md env ns os re append sort key reverse lower upper strip split join items keys values get copy pop insert remove extend update add index count find
np numpy array dot sqrt argsort argmin argmax argpartition linalg norm axis mean sum abs max min round astype uint8 int8 float32 float64 zeros ones where arange isclose allclose shape clip log log2 log10 exp T linspace random default_rng normal stack vstack tolist size ndim concatenate unique cumsum
q x y z i j k n m d r s v p b c w u t g f ef M X W C A B Q R P Qx LmT math heapq heappush heappop set sql txt import main total base code item normal zero id embedding vector l2 cos l1 rrf id_ None pytest approx o a e nbytes keepdims
SELECT FROM WHERE ORDER BY LIMIT CREATE TABLE INDEX ON USING WITH INSERT INTO VALUES UPDATE SET DELETE AND OR AS ASC DESC NOT NULL PRIMARY KEY EXTENSION CONFLICT DO EXCLUDED BEGIN COMMIT LOCAL hnsw iterative_scan strict_order iterative scan strict order ivfflat vector_cosine_ops vector_l2_ops vector_ip_ops halfvec bit bigint text timestamptz lists probes m ef_construction ef_search now""".split())
_ID = re.compile(r"[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_0-9]*")
FALTAM = set()

def _palavra(w):

    if w in GLOSS: return GLOSS[w]
    if w.lower() in GLOSS: g = GLOSS[w.lower()]; return g.upper() if w.isupper() and len(w) > 1 else g[0].upper() + g[1:] if w[0].isupper() else g
    return None

def _nome(m, avisa=True):
    w = m.group(0)
    if w in IGUAIS: return w
    t = _palavra(w)
    if t: return t
    sai = []
    for p in re.split(r"(_|\d+)", w):
        if not p or p == "_" or p.isdigit(): sai.append(p); continue
        t = _palavra(p) if p not in ("test",) else p
        if t is None:
            if avisa and p not in IGUAIS and p.lower() not in IGUAIS: FALTAM.add(p)
            t = p
        sai.append(t)
    return "".join(sai)

def traduz(src, avisa=True):
    """Só o código; o que está em «pt|en» já vem escrito nos dois idiomas. O que está entre aspas fica como está: as cartas são em português."""
    partes = re.split(r"(«[^»]*»|\"[^\"\n]*\"|'[^'\n]*')", src)
    return "".join(p[1:-1].split("|")[1] if p.startswith("«") else p if p[:1] in "\"'" else _ID.sub(lambda m: _nome(m, avisa), p) for p in partes)

def cod(src):
    if isinstance(src, dict): return src
    src = src.strip("\n")
    return {"pt": re.sub(r"«([^|»]*)\|[^»]*»", r"\1", src), "en": traduz(src)}

def L(pt, en):
    """Texto nos dois idiomas. Dentro de `crases`, o código pode ficar em português nos dois: o inglês é traduzido pelo glossário."""
    return {"pt": pt, "en": re.sub(r"`([^`]+)`", lambda m: "`" + traduz(m.group(1), False) + "`", en)}

# ---------- contextos ----------
def codigo(arquivo, src): return {"tipo": "codigo", "arquivo": cod(arquivo), "codigo": cod(src)}
def saida(pt, en=None, titulo=None): return {"tipo": "saida", "texto": L(pt, en) if en else cod(pt), **({"titulo": titulo} if titulo else {})}
def tabela(colunas, linhas, legenda=None): return {"tipo": "tabela", "colunas": colunas, "linhas": linhas, **({"legenda": legenda} if legenda else {})}
def nota(texto, titulo=None): return {"tipo": "nota", "texto": texto, **({"titulo": titulo} if titulo else {})}

# ---------- exercícios ----------
def _base(tipo, enunciado, explica, pistas, contexto=None, **extra):
    assert len(pistas) == 2, enunciado
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": pistas}
    if contexto: d["contexto"] = contexto if isinstance(contexto, list) else [contexto]
    d.update({k: v for k, v in extra.items() if v is not None})
    return d

_giro = [0]

def _girar(opcoes):
    """Põe a certa numa posição que gira (A, B, C, A...), mantendo a ordem das erradas.
    Sem isso, quem escreve tende a pôr a certa sempre no começo."""
    certa = next(o for o in opcoes if o[1])
    erradas = [o for o in opcoes if not o[1]]
    alvo = _giro[0] % len(opcoes)
    _giro[0] += 1
    return erradas[:alvo] + [certa] + erradas[alvo:]

def escolha(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa, porque)]: exatamente uma certa; o porquê aparece quando a pessoa escolhe aquela ficha."""
    assert sum(1 for o in opcoes if o[1]) == 1, enunciado
    opcoes = _girar(opcoes)
    return _base("escolha", enunciado, explica, pistas, contexto, apoio=apoio,
                 opcoes=[{"texto": t, "certa": c, "porque": p} for t, c, p in opcoes])

def multipla(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa)]"""
    assert any(c for _, c in opcoes) and not all(c for _, c in opcoes), enunciado
    return _base("multipla", enunciado, explica, pistas, contexto, apoio=apoio, opcoes=[{"texto": t, "certa": c} for t, c in opcoes])

def classificar(enunciado, categorias, itens, explica, pistas, contexto=None, apoio=None):
    """categorias = [(id, nome)]; itens = [(texto, id)]"""
    ids = {c[0] for c in categorias}
    assert all(i[1] in ids for i in itens), enunciado
    return _base("classificar", enunciado, explica, pistas, contexto, apoio=apoio,
                 categorias=[{"id": i, "nome": n} for i, n in categorias], itens=[{"texto": t, "cat": c} for t, c in itens])

def ordenar(enunciado, itens, explica, pistas, contexto=None, apoio=None):
    """itens já na ordem certa; o jogo embaralha"""
    return _base("ordenar", enunciado, explica, pistas, contexto, apoio=apoio, itens=itens)

def numero(enunciado, resposta, explica, pistas, contexto=None, unidade=None, tolerancia=0.05, rotulo=None, dica_erro=None, apoio=None):
    return _base("numero", enunciado, explica, pistas, contexto, apoio=apoio, resposta=resposta, unidade=unidade, tolerancia=tolerancia,
                 rotulo=rotulo, dicaErro=dica_erro)


def cacar(enunciado, arquivo, src, alvos, explica, pistas, porques=None, contexto=None):
    """Marcar linhas do código. alvos = trechos (em português) que identificam cada linha certa; porques = {trecho: por que não é essa}."""
    c = cod(src); pt, en = c["pt"].split("\n"), c["en"].split("\n"); assert len(pt) == len(en)
    def onde(t):
        q = [i for i, l in enumerate(pt) if t in l]; assert len(q) == 1, (t, q); return q[0]
    return _base("cacar", enunciado, explica, pistas, contexto, arquivo=cod(arquivo), linhas=[a if a == b else {"pt": a, "en": b} for a, b in zip(pt, en)], alvos=sorted(onde(a) for a in alvos),
                 porques={str(onde(k)): v for k, v in (porques or {}).items()} or None)

def op(v, pt, en=None): return {"v": v, "t": L(pt, en or pt)}
def param(id, rot, ops, ini=None, nota=None, curto=None):
    d = {"id": id, "rot": rot, "ops": ops}
    if ini is not None: d["ini"] = ini
    if nota: d["nota"] = nota
    if curto: d["curto"] = curto
    return d
def meta(texto, m, op, x, porque=None, com=None):
    """com = em que configurações a última rodada vale: {"campo": ["valor", ...]}."""
    return {"t": texto, "m": m, "op": op, "x": x, **({"porque": porque} if porque else {}), **({"com": com} if com else {})}
def prever(q, ops, certa, fim, quando=None):
    """quando = a configuração em que a previsão se confere; sem ela, a conferência sai na primeira rodada."""
    return {"q": q, "ops": ops, "certa": certa, "fim": fim, **({"quando": quando} if quando else {})}
def bancada(enunciado, lab, campos, colunas, solucao, explica, pistas, metas=None, cobrir=None, cobrirTx=None, prever=None, fixos=None, contexto=None, ler=None, matriz=None, gaveta=None, legenda=None):
    """solucao = lista de configurações para rodar, na ordem; a última precisa cumprir todas as metas."""
    assert metas or cobrir or ler; assert not cobrir or cobrirTx
    return _base("bancada", enunciado, explica, pistas, contexto, lab=lab, campos=campos, colunas=colunas, solucao=solucao, metas=metas or [], cobrir=cobrir, cobrirTx=cobrirTx, prever=prever, fixos=fixos or {}, ler=ler, matriz=matriz, gaveta=gaveta, legenda=legenda)

# ---------- exercícios de tipografia (js/jogo/tipos.js) ----------
from corpus import VAZIAS, NEGA, radical
LEMA = dict(x.split("=") for x in """gostei=gostar gostaram=gostar atrasou=atrasar atrasa=atrasar reclamei=reclamar reclamações=reclamação cartas=carta médicos=médico médicas=médico médica=médico filas=fila esperaram=esperar esperei=esperar foram=ser foi=ser
tive=ter tinha=ter tem=ter veio=vir ficou=ficar limpa=limpo limpas=limpo voltei=voltar atendida=atender atendidos=atender postos=posto ruas=rua quebrada=quebrado quebradas=quebrado melhorou=melhorar é=ser são=ser estava=estar está=estar chegou=chegar passou=passar
pediram=pedir disse=dizer fui=ser mandou=mandar universidades=universidade lotados=lotado demorou=demorar faltou=faltar novas=novo nova=novo gentis=gentil as=o os=o a=o da=de do=de no=em na=em uma=um""".split())
_TK = re.compile(r"[\wÀ-ÿ]+|[^\w\s]")
def frase(pt, en=None, **marca):
    """Separa a frase em peças. marca = {rótulo: "palavra palavra"} diz o que pintar no exercício marcar; «palavra#2» é a segunda aparição. O rótulo `tanto` é das palavras em que marcar ou não dá no mesmo."""
    onde = {}; conta = {}
    for r, ws in marca.items():
        for w in ws.split(): onde[w if "#" in w else w+"#1"] = r
    w = []
    for t in _TK.findall(pt):
        if not re.match(r"[\wÀ-ÿ]", t): w.append({"t": t, **({"e": 1} if ord(t) > 0x2190 else {"p": 1}), **({"abre": 1} if t in "(“" else {})}); continue
        b = t.lower(); conta[t] = conta.get(t, 0)+1; k = f"{t}#{conta[t]}"
        d = {"t": t}
        if marca:
            if k in onde:
                r = onde.pop(k); d.update({"x": 1} if r == "tanto" else {"m": r})
        else:
            d["r"] = radical(b); d["l"] = LEMA.get(b, b)
            if b in VAZIAS: d["v"] = 1
            if b in NEGA: d["n"] = 1
        w.append(d)
    assert not onde, (pt, onde)
    return {"w": w, **({"en": en} if en else {})}
def carta(pt, en): return {"tipo": "carta", "texto": pt, "en": en}
def tem(f, w, texto, porque=None): return {"q": "tem", "f": f, "w": w, "t": texto, **({"porque": porque} if porque else {})}
def semela(f, w, texto, porque=None): return {"q": "semela", "f": f, "w": w, "t": texto, **({"porque": porque} if porque else {})}
def iguais(f, g, texto, porque=None): return {"q": "iguais", "f": f, "g": g, "t": texto, **({"porque": porque} if porque else {})}
def diferentes(f, g, texto, porque=None): return {"q": "diferentes", "f": f, "g": g, "t": texto, **({"porque": porque} if porque else {})}
def maximo(x, texto, porque=None): return {"q": "max", "x": x, "t": texto, **({"porque": porque} if porque else {})}
def compor(enunciado, frases, passos, metas, solucao, explica, pistas, ini=None, contexto=None):
    """passos = etapas que aparecem; metas = tem/semela/iguais/diferentes/maximo; solucao = etapas ligadas no fim."""
    return _base("compor", enunciado, explica, pistas, contexto, frases=frases, passos=passos, metas=metas, ini={k: True for k in ini or []}, solucao=solucao)
def cortar(enunciado, com_cortes, explica, pistas, porque_sobra=None, porque_falta=None, contexto=None):
    """com_cortes = o texto com | em cada corte que não é espaço."""
    i, cs, lim = 0, [], ""
    for c in com_cortes:
        if c == "|": cs.append(i)
        else: lim += c; i += 1
    return _base("cortar", enunciado, explica, pistas, contexto, texto=lim, cortes={"pt": cs, "en": cs}, porqueSobra=porque_sobra, porqueFalta=porque_falta)
def fundir(enunciado, palavras, rodadas, explica, pistas, nova=None, contexto=None): return _base("fundir", enunciado, explica, pistas, contexto, palavras=palavras, rodadas=rodadas, nova=nova)
def contar(enunciado, textos, colunas, linhas, explica, pistas, legenda=None, porque=None, contexto=None):
    """textos = [(rótulo, texto)]; linhas = [(rótulo, [valores])]"""
    return _base("contar", enunciado, explica, pistas, contexto, textos=[{"rot": r, "t": t} for r, t in textos], colunas=colunas, linhas=[{"rot": r, "v": v} for r, v in linhas], legenda=legenda, porque=porque)
def marcar(enunciado, rotulos, frases, explica, pistas, porques=None, contexto=None):
    """rotulos = [(id, nome, curto)]; frases = [frase(..., id="palavras")]"""
    return _base("marcar", enunciado, explica, pistas, contexto, rotulos=[{"id": i, "nome": n, "curto": c} for i, n, c in rotulos], frases=frases, porques=porques)
def regex(enunciado, linhas, solucao, explica, pistas, inicial="", cola=None, contexto=None):
    """linhas = [(texto, [trechos que o padrão deve pegar], porque)]"""
    return _base("regex", enunciado, explica, pistas, contexto, inicial=inicial, solucao=solucao, cola=cola, linhas=[{"t": l[0], "q": l[1], **({"porque": l[2]} if len(l) > 2 else {})} for l in linhas])
def rotular(enunciado, rotulos, itens, explica, pistas, contexto=None):
    """itens = [(pt, en, rótulo do Bento, porque)]"""
    return _base("rotular", enunciado, explica, pistas, contexto, rotulos=[{"id": i, "nome": n} for i, n in rotulos], itens=[{"t": a, "en": e, "b": b, "porque": p} for a, e, b, p in itens])
def lacuna(enunciado, frases, explica, pistas, contexto=None):
    """frases = [(chave em medidas.json, frase com [MASK], tradução, comentário)]"""
    return _base("lacuna", enunciado, explica, pistas, contexto, frases=[{"k": k, "t": t, "en": e, "fim": f} for k, t, e, f in frases])

def caso(nome, depois="", antes="", espera="passa", porque=None):
    return {"nome": nome, "antes": cod(antes), "depois": cod(depois), "espera": espera, **({"porque": porque} if porque else {})}

def python(enunciado, arquivo, inicial, casos, solucao, explica, pistas, fixo=None, contexto=None, pacotes=None):
    """A pessoa escreve Python de verdade. fixo = (arquivo, código) só para ler; se o caso precisar dele, vai em `antes`."""
    return _base("codigo", enunciado, explica, pistas, contexto, arquivo=cod(arquivo), inicial=cod(inicial), casos=casos, solucao=cod(solucao),
                 fixo={"arquivo": cod(fixo[0]), "codigo": cod(fixo[1])} if fixo else None, pacotes=pacotes)

def termo(t, d): return {"t": t, "d": d}

def missao(id, titulo, quem, abertura, ideia, termos, etapas, transf, regra, revisao, desafio=False):
    assert quem in ("lyrebird", "caixa", "bento")
    assert len(etapas) == 2 and all(r["tipo"] == "escolha" for r in revisao) and revisao, id
    d = {"id": id, "mundo": int(id[1:3]), "titulo": titulo, "quem": quem, "abertura": abertura, "ideia": ideia, "termos": termos,
         "etapas": etapas, "transf": transf, "regra": regra, "revisao": revisao}
    if desafio: d["desafio"] = True
    return d

# ---------- mundos e atos (a ordem e os atos vêm do GDD e de conteudo/site.json) ----------
ATOS = [
    {"nome": L("Letra", "Letter"), "frase": L("Limpar sem estragar e contar o que ficou.", "Clean without ruining, and count what's left.")},
    {"nome": L("Linha", "Line"), "frase": L("Dar peso às palavras, separar cartas e medir o humor.", "Weigh words, sort letters and measure mood.")},
    {"nome": L("Página", "Page"), "frase": L("Achar nomes, temas e palavras que andam juntas.", "Find names, topics and words that go together.")},
    {"nome": L("Edição", "Edition"), "frase": L("Usar o modelo grande, conferir quem ele trata mal e publicar.", "Use the big model, check who it treats badly and publish.")},
]
MUNDOS = [
    (1, "Type Case", L("O texto como dado: letras, acentos e padrões (regex)", "Text as data: letters, accents and patterns (regex)")),
    (2, "Composing", L("Tokenização, BPE, stopwords, stemming e lematização", "Tokenisation, BPE, stopwords, stemming and lemmatisation")),
    (3, "Proof", L("Frequência, n-gramas, bag of words e nuvem de palavras", "Frequency, n-grams, bag of words and word clouds")),
    (4, "Weight", L("TF-IDF, similaridade de cosseno e busca", "TF-IDF, cosine similarity and search")),
    (5, "Sorting", L("Naive Bayes, regressão logística, SVM e medidas", "Naive Bayes, logistic regression, SVM and metrics")),
    (6, "Mood", L("Análise de sentimento, negação e ironia", "Sentiment analysis, negation and irony")),
    (7, "Names", L("Entidades (NER), regras e anonimização", "Entities (NER), rules and anonymisation")),
    (8, "Drawers", L("Temas com NMF e LDA, e o nome que se dá a eles", "Topics with NMF and LDA, and the names we give them")),
    (9, "Neighbors", L("Word2Vec, GloVe, FastText, analogias e viés", "Word2Vec, GloVe, FastText, analogies and bias")),
    (10, "Masks", L("BERT, atenção, ajuste fino e custo", "BERT, attention, fine-tuning and cost")),
    (11, "Margins", L("Rótulos, grupos, vazamento e variação regional", "Labels, groups, leakage and regional variation")),
    (12, "Front Page", L("De textos brutos a uma decisão", "From raw text to a decision")),
]

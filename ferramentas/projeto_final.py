"""Projeto final do Lyrebird.nlp: "A edição da cidade". Dez passos, 100 pontos, sem dica."""
from conteudo import *

def dec(tema, dim, lab, pontos, ok, nao, essencial=False, contexto=None):
    e = {k: v for k, v in lab.items() if k != "enunciado"}
    d = {"tema": tema, "dimensao": dim, "enunciado": lab["enunciado"], "lab": e, "pontos": pontos, "porque_ok": ok, "porque_nao": nao}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
def esc(tema, dim, enunciado, opcoes, essencial=False, contexto=None):
    d = {"tema": tema, "dimensao": dim, "enunciado": enunciado, "opcoes": [{"texto": t, "pontos": p, "porque": q} for t, p, q in opcoes]}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
V = L("—", "—"); PV = [V, V]

PEDIDO = nota(L("Diretora: “Tenho verba para **uma** equipe nova. Quero saber em que setor ela resolve mais, pelo que as pessoas escrevem. Tenho 325 cartas já lidas e as que chegam todo dia. Preciso da página até sexta, e ela vai para o mural, à vista de todos.”", "Director: “I have money for **one** new team. I want to know at which desk it would help most, going by what people write. I have 325 letters already read, plus the ones arriving every day. I need the page by Friday, and it's going on the noticeboard for all to see.”"), L("O pedido", "The request"))

# ---------- a página que a pessoa escreve depois de aprovada: três escolhas, e cada uma entra na folha impressa
from collections import Counter
from corpus import CARTAS
QUEIXAS = Counter(c["setor"] for c in CARTAS if c["humor"] in "-i")
assert [QUEIXAS[x] for x in "ORPFL"] == [41, 37, 35, 34, 28]
# lidas uma a uma: as queixas do posto em que falta gente para atender
SEM_GENTE = ["Cheguei ao posto às seis", "Três meses para marcar", "O telefone do posto toca", "Meu filho com febre", "Ótimo atendimento: a recepção", "O posto do Alto está sem", "Fiquei duas horas com dor", "A receita venceu", "Adorei: cinco horas", "Num tem dotô", "Cheguei cedinho", "Saí do posto sem", "Remarcaram minha"]
assert len(SEM_GENTE) == 13 and all(sum(c["pt"].startswith(x) and c["setor"] == "P" and c["humor"] in "-i" for c in CARTAS) == 1 for x in SEM_GENTE)
def ops(*x): return [{"t": t, "linha": l, "ok": ok, "porque": q} for t, l, ok, q in x]
PAGINA = {
 "campos": [
  {"id": "setor", "rot": L("Em que setor uma equipe nova resolve mais?", "At which desk would a new team help most?"),
   "apoio": tabela([L("Setor", "Desk"), L("Queixas", "Complaints"), L("O que pedem, na sua leitura", "What they ask for, as you read them")], [[L("Ônibus", "Buses"), "41", L("carro, horário e conserto", "vehicles, timetables and repairs")], [L("Ruas", "Streets"), "37", L("asfalto, luz e bueiro", "tarmac, lights and drains")], [L("Posto", "Clinic"), "35", L("em 13, falta gente para atender", "in 13, there's nobody to see people")]], L("Os três setores com mais queixas. Feira tem 34 e Limpeza, 28.", "The three desks with most complaints. Market has 34 and Cleaning 28.")),
   "ops": ops(
    (L("No ônibus", "Buses"), L("", ""), False, L("Ele tem mais queixas, e elas pedem carro, horário e conserto. Uma equipe a mais não resolve isso.", "It has more complaints, and they ask for vehicles, timetables and repairs. One more team won't solve that.")),
    (L("Nas ruas", "Streets"), L("", ""), False, L("Buraco pede asfalto. A pergunta era onde falta **gente**.", "Potholes need tarmac. The question was where **people** are missing.")),
    (L("No posto de saúde", "The clinic"), L("No posto de saúde: em 13 das 35 queixas, falta gente para atender.", "The clinic: in 13 of its 35 complaints there's nobody to see people."), True, L("São as queixas que uma equipe resolve.", "These are the complaints a team can solve.")))},
  {"id": "carta", "rot": L("Que carta vai para o mural?", "Which letter goes on the noticeboard?"),
   "ops": ops(
    (L("“Sou a professora de violino da Barra Velha e esperei três horas.”", "“I'm the violin teacher in Barra Velha and I waited three hours.”"), L("", ""), False, L("Sem nome, e todo mundo sabe quem é. Lembra?", "No name, and everyone knows who it is. Remember?")),
    (L("“Ótimo atendimento: a recepção me mandou voltar mês que vem.”", "“Great service: reception told me to come back next month.”"), L("", ""), False, L("Arrancada do monte, a ironia vira elogio na parede.", "Torn from the pile, the irony turns into praise on the wall.")),
    (L("“O ônibus das sete passou lotado e não parou no ponto.”", "“The seven o'clock bus went by full and didn't stop.”"), L("", ""), False, L("Boa carta, sem nome e sem pista. Só que ela não mostra falta de gente para atender.", "A good letter, with no name and no clue. But it doesn't show a shortage of people.")),
    (L("“Cheguei ao posto às seis e a médica não veio.”", "“I got to the clinic at six and the doctor didn't come.”"), L("“Cheguei ao posto às seis e a médica não veio.”", "“I got to the clinic at six and the doctor didn't come.”"), True, L("Diz o problema e não diz quem escreveu.", "It tells the problem and not who wrote it.")))},
  {"id": "passo", "rot": L("Qual é o próximo passo?", "What is the next step?"),
   "ops": ops(
    (L("A direção monta a equipe até março, e em junho contamos as cartas desse setor de novo", "The board puts the team together by March, and in June we count that desk's letters again"), L("A direção monta a equipe até março. Em junho, a tipografia conta de novo as cartas do posto.", "The board puts the team together by March. In June, the print shop counts the clinic letters again."), True, L("Tem quem, o quê, até quando e como saber se funcionou.", "It has who, what, by when and how to tell if it worked.")),
    (L("Melhorar a vida na cidade o quanto antes", "Improve life in the city as soon as possible"), L("", ""), False, L("Quem faz? Até quando? Assim ninguém começa.", "Who does it? By when? Like that, nobody starts.")),
    (L("A direção compra dois ônibus até março, e em junho contamos as queixas de atraso", "The board buys two buses by March, and in June we count the complaints about delays"), L("", ""), False, L("Tem quem, o quê e até quando. Mas a verba é para uma **equipe**.", "It has who, what and by when. But the money is for a **team**.")),
    (L("Trocar o modelo por um maior e só depois decidir", "Switch to a bigger model and only then decide"), L("", ""), False, L("A decisão é para sexta, e os 87% bastam para ela.", "The decision is due on Friday, and 87% is enough for it.")))}],
 "folha": L("""A EDIÇÃO DA CIDADE
Onde uma equipe nova resolve mais

A RESPOSTA
{setor}

QUANTO E DE ONDE
325 cartas de 2022 a 2026 e as mensagens do aplicativo, contadas em separado.
Triagem com TF-IDF e regressão logística, em validação cruzada.
Linha de base: 23%. Acerto nas cartas: perto de 87%.
Os motivos das queixas do posto foram lidos um a um.

UMA CARTA
{carta}

LIMITES
Só aparece quem escreveu.
Ironia engana o método: essas cartas foram lidas à mão.
No aplicativo o acerto é menor, e as mensagens seguem com leitura humana.

COMO REFAZER
Preparação e modelo num Pipeline só, com a semente e as versões anotadas.
Cópias da mesma carta ficam sempre do mesmo lado do teste.

PRÓXIMO PASSO
{passo}""", """THE CITY EDITION
Where a new team would help most

THE ANSWER
{setor}

HOW MUCH AND WHERE FROM
325 letters from 2022 to 2026 and the app messages, counted separately.
Sorting with TF-IDF and logistic regression, in cross-validation.
Baseline: 23%. Accuracy on the letters: about 87%.
The reasons behind the clinic complaints were read one by one.

ONE LETTER
{carta}

LIMITS
Only people who wrote appear here.
Irony fools the method: those letters were read by hand.
Accuracy is lower on the app, and its messages still go to a person.

HOW TO REDO IT
Preparation and model in a single Pipeline, with the seed and versions noted.
Copies of the same letter always stay on the same side of the test.

NEXT STEP
{passo}"""),
 "cena": [
  ["bento", L("A diretora leu de pé, no balcão. Duas vezes. Disse “posto de saúde, então” e assinou. Trinta anos de bilhete amassado, e este foi o primeiro que eu vi alguém guardar no bolso.", "The director read it standing at the counter. Twice. She said “the clinic, then” and signed. Thirty years of crumpled notes, and this is the first I've seen anyone keep in their pocket.")],
  ["caixa", L("Nenhum acento fora do lugar e nenhum “não” no caixote. Pendurei a sua folha ao lado da primeira que imprimi na vida. A chave da oficina agora é sua. Chegue cedo.", "Not one accent out of place and not one “não” in the scrap box. I hung your sheet next to the first one I ever printed. The shop key is yours now. Come in early.")],
  ["lyrebird", L("Passei anos repetindo cartas com a voz perfeita, sem entender nenhuma. Você me ensinou a contar, a duvidar e a dizer “não sei”. Escuta: esta voz que eu faço agora é a **sua**, abrindo a porta no primeiro dia.", "For years I repeated letters in a perfect voice and understood none of them. You taught me to count, to doubt and to say “I don't know”. Listen: the voice I'm doing now is **yours**, opening the door on the first day.")]],
}

PROJETO = {
 "id": "projeto-final", "minimo": 75,
 "titulo": L("A edição da cidade", "The city edition"),
 "cenario": L("A oficina é sua hoje. Cartas de um lado, uma decisão do outro, e uma página para imprimir até sexta. No meio do caminho, a prefeitura vai abrir um aplicativo, e as mensagens de lá não se parecem nada com as cartas.", "The shop is yours today. Letters on one side, a decision on the other, and a page to print by Friday. Halfway through, city hall will launch an app, and the messages from it look nothing like the letters."),
 "como": L("São dez passos, sem dica. Vale 100 pontos e passa com **75**.\n- Quatro passos são **essenciais**: a tarja, o vazamento, o acerto por origem e a decisão de publicar. Neles, só o acerto completo vale.\n- Dá para refazer quantas vezes quiser. Vale a melhor nota.\n- No parecer, dá para refazer só os passos que saíram errados.\n- No fim, você escreve e imprime a página.", "There are ten steps and no hints. It's worth 100 points and the pass mark is **75**.\n- Four steps are **essential**: the black bar, the leak, accuracy by source and the decision to publish. On those, only a fully right answer counts.\n- You can redo it as many times as you like. Your best score counts.\n- After the verdict, you can redo just the steps that went wrong.\n- At the end you write and print the page."),
 "pagina": PAGINA,
 "decisoes": [
  esc(L("A pergunta", "The question"), "decisao", L("Que pergunta este trabalho vai responder?", "Which question will this work answer?"),
    [(L("“Qual é o setor mais importante para a população da cidade?”", "“Which desk matters most to the city's population?”"), 0, L("As cartas não são a população, e “importante” não se conta.", "Letters aren't the population, and “matters” can't be counted.")),
     (L("“Em que setor estão as queixas que uma equipe a mais resolveria?”", "“At which desk are the complaints that an extra team would solve?”"), 5, L("Liga as cartas à decisão. Buraco pede asfalto; fila pede gente.", "It ties the letters to the decision. Potholes need tarmac; queues need people.")),
     (L("“Qual setor recebe mais cartas?”", "“Which desk receives most letters?”"), 2, L("Dá para contar, mas mistura elogio, pergunta e queixa que equipe nenhuma resolve.", "You can count it, but it mixes praise, questions and complaints no team would solve."))], contexto=[PEDIDO]),
  dec(L("A preparação", "The preparation"), "preparacao", compor(L("Escolha as etapas para as três cartas", "Choose the steps for the three letters"),
    [frase("NÃO atenderam ninguém, nem idoso.", "They served NOBODY, not even the elderly."), frase("Atenderam todo mundo, até idoso.", "They served everyone, even the elderly."), frase("Sem fila e sem demora!", "No queue and no delay!")], ["minusculas", "pontuacao", "vazias", "negacao", "acentos", "radical"],
    [tem(0, "não", L("A carta 1 tem `não`, em minúsculas", "Letter 1 has `não`, in lowercase")), tem(0, "nem", L("A carta 1 tem `nem`", "Letter 1 has `nem`")), tem(2, "sem", L("A carta 3 tem `sem`", "Letter 3 has `sem`")), semela(2, "e", L("As vazias sem serventia saíram, como `e`", "Useless stopwords are gone, such as `e`")), tem(2, "demora", L("`demora` ficou inteira e sem sinal grudado", "`demora` is whole, with no mark stuck to it"))],
    ["minusculas", "pontuacao", "negacao"], V, PV), 10, L("A negação chega inteira ao modelo, e cada etapa tem um motivo.", "The negation reaches the model whole, and every step has a reason."), L("Alguma etapa apagou uma palavra que muda o sentido, ou sobrou sinal grudado.", "Some step erased a word that changes the meaning, or a mark stayed stuck.")),
  dec(L("A tarja", "The black bar"), "preparacao", python(L("A página vai para o mural. Cubra e-mail, CPF e telefone **e** conte quantas trocas fez, para alguém conferir", "The page is going on the noticeboard. Cover e-mail, CPF and phone **and** count the replacements, so someone can check"), "mural.py", """
import re

def cobrir(carta):
    «# devolva (carta coberta, quantidade de trocas), com [EMAIL], [CPF] e [TELEFONE]|# return (covered letter, number of replacements), with [EMAIL], [CPF] and [TELEFONE]»
    return carta, 0
""", [caso(L("Telefone com e sem traço", "Phone with and without a dash"), "def test_fone():\n    assert cobrir('90000-1234 ou 900001234') == ('[TELEFONE] ou [TELEFONE]', 2)"),
      caso(L("CPF com e sem pontos", "CPF with and without dots"), "def test_cpf():\n    assert cobrir('000.111.222-33 e 00011122233') == ('[CPF] e [CPF]', 2)"),
      caso(L("E-mail inteiro", "Whole e-mail"), "def test_email():\n    assert cobrir('ana.9@exemplo.com.br sumiu') == ('[EMAIL] sumiu', 1)"),
      caso(L("Linha, ano e preço ficam", "Line, year and price stay"), "def test_fica():\n    assert cobrir('Linha 12, em 2026, custou 1250 reais') == ('Linha 12, em 2026, custou 1250 reais', 0)")], """
import re

REGRAS = [
    (r"[\\w.+-]+@[\\w-]+(?:\\.[\\w-]+)+", "[EMAIL]"),
    (r"\\b\\d{3}\\.?\\d{3}\\.?\\d{3}-?\\d{2}\\b", "[CPF]"),
    (r"\\b\\d{4,5}[- ]?\\d{4}\\b", "[TELEFONE]"),
]

def cobrir(carta):
    total = 0
    for padrao, etiqueta in REGRAS:
        carta, n = re.subn(padrao, etiqueta, carta)
        total += n
    return carta, total
""", V, PV), 10, L("Coberto e contado. Agora alguém lê uma amostra só para procurar nomes e pistas.", "Covered and counted. Now someone reads a sample just to look for names and clues."), L("Um dos testes não passou. `re.subn` devolve o texto e o número de trocas. Regra específica antes da solta.", "One of the tests failed. `re.subn` returns the text and the number of replacements. Specific rules before loose ones."), True),
  dec(L("O vazamento", "The leak"), "preparacao", cacar(L("O colega chegou a 97%. Marque as **duas** linhas que deixam a resposta vazar", "Your colleague reached 97%. Mark the **two** lines that let the answer leak"), "triagem.py", """
cartas = ler_cartas("2022-2026.csv")
textos = [c.texto + " " + c.carimbo for c in cartas]
setores = [c.setor for c in cartas]
«# havia cópias da mesma carta: misturar ajuda a ter mais exemplos|# there were copies of the same letter: mixing them gives more examples»
treino = list(KFold(5, shuffle=True, random_state=0).split(textos))
processo = make_pipeline(TfidfVectorizer(), LogisticRegression())
notas = cross_val_score(processo, textos, setores, cv=treino)
""", ["c.carimbo", "KFold("], V, PV), 10, L("O carimbo traz o setor, e as cópias caem nos dois lados. Sem ele, e com `GroupKFold`, o número volta à terra.", "The stamp carries the desk, and copies land on both sides. Without it, and with `GroupKFold`, the number comes back to earth."), L("Procure o que só existe depois da resposta e o sorteio que separa cópias.", "Look for what only exists after the answer and for the draw that separates copies."), True),
  dec(L("O método simples", "The simple method"), "modelo", bancada(L("Meça a linha de base e chegue a 86% ou mais na triagem", "Measure the baseline and reach 86% or more in sorting"), "triagem",
    [param("modelo", L("O método", "The method"), [op("regra", "Sempre o setor mais comum", "Always the most common desk"), op("nb", "Naive Bayes"), op("lr", "Regressão logística", "Logistic regression"), op("svm", "SVM linear", "Linear SVM")], curto=L("Método", "Method")), param("rep", L("Como a carta vira número", "How the letter becomes numbers"), [op("cont", "Contagem", "Count"), op("tfidf", "TF-IDF")], "cont", curto=L("Números", "Numbers")), param("vazias", L("Palavras vazias", "Stopwords"), [op("nao", "Guardar", "Keep"), op("sim", "Tirar", "Remove")], "nao")], ["acc", "f1"],
    [{"modelo": "regra", "rep": "cont", "vazias": "nao"}, {"modelo": "lr", "rep": "tfidf", "vazias": "sim"}], V, PV, metas=[meta(L("Acerto de 86% ou mais", "Accuracy of 86% or more"), "acc", ">=", .86)], cobrir={"modelo": ["regra"]}, cobrirTx=L("Medir a linha de base", "Measure the baseline"), ler=3), 10,
    L("Um número alto, ao lado do piso e com três erros lidos.", "A high number, next to the floor and with three mistakes read."), L("Faltou a linha de base, o acerto ou a leitura dos erros.", "The baseline, the accuracy or the reading of mistakes was missing.")),
  dec(L("A medida certa", "The right measure"), "modelo", python(L("Escreva precisão, recall e F1 de **um** setor", "Write precision, recall and F1 for **one** desk"), "medidas.py", """
def medidas(certos, previstos, setor):
    «# devolva (precisão, recall, f1) do setor; sem nenhum caso, use 0|# return (precision, recall, f1) for the desk; with no cases, use 0»
    return 0, 0, 0
""", [caso(L("Conta as três medidas", "Computes all three measures"), "def test_tres():\n    p, r, f = medidas(list('PPPF'), list('PPFP'), 'P')\n    assert abs(p - 2/3) < 1e-9 and abs(r - 2/3) < 1e-9 and abs(f - 2/3) < 1e-9"), caso(L("Precisão alta com recall baixo", "High precision with low recall"), "def test_baixo():\n    p, r, f = medidas(list('PPPP'), list('PFFF'), 'P')\n    assert p == 1 and r == 0.25 and abs(f - 0.4) < 1e-9"), caso(L("Setor que ninguém previu não quebra", "A desk nobody predicted doesn't crash"), "def test_zero():\n    assert medidas(list('PP'), list('FF'), 'P') == (0, 0, 0)")], """
def medidas(certos, previstos, setor):
    achou = sum(c == setor and p == setor for c, p in zip(certos, previstos))
    disse = sum(p == setor for p in previstos)
    havia = sum(c == setor for c in certos)
    precisao = achou / disse if disse else 0
    recall = achou / havia if havia else 0
    f1 = 2 * precisao * recall / (precisao + recall) if achou else 0
    return precisao, recall, f1
""", V, PV), 10, L("Agora dá para dizer quantas cartas do posto se perdem, e não só a média.", "Now you can say how many clinic letters get lost, not just the average."), L("Um dos testes não passou. Precisão divide pelo que foi previsto; recall, pelo que existia.", "One of the tests failed. Precision divides by what was predicted; recall, by what existed.")),
  esc(L("O segundo método", "The second method"), "modelo", L("Para o setor: TF-IDF acerta 87%, e BERTimbau ajustado, 94%. Chegam 60 cartas por dia, e o Bento confere todas antes de enviar. O que entra na edição de sexta?", "For desks: TF-IDF gets 87% and fine-tuned BERTimbau 94%. Sixty letters arrive a day, and Bento checks them all before sending. What goes into Friday's edition?"),
    [(L("TF-IDF agora, e o BERTimbau anotado para quando o volume crescer", "TF-IDF now, with BERTimbau noted for when volume grows"), 10, L("Com conferência humana, a diferença são quatro cartas por dia. Cabe na sexta e deixa o caminho aberto.", "With human checking, the gap is four letters a day. It fits Friday and leaves the door open.")),
     (L("BERTimbau, porque sete pontos são sete pontos", "BERTimbau, because seven points are seven points"), 4, L("O ganho é real. O custo também: máquina, prazo e alguém para cuidar. Faltou pôr na conta quem já confere.", "The gain is real. So is the cost: a machine, the deadline and someone to look after it. You left out the person who already checks.")),
     (L("Os dois, e publica-se a resposta em que eles concordam", "Both, publishing only the answers they agree on"), 2, L("As cartas em que discordam sumiriam, e são justamente as difíceis.", "The letters they disagree on would vanish, and those are exactly the hard ones."))]),
  dec(L("Chegou o aplicativo", "The app has arrived"), "erros", python(L("Mensagens novas: “posto fechado dnv 😡 2h d fila”. Calcule o acerto **por origem** e diga qual é a pior", "New messages: “posto fechado dnv 😡 2h d fila” (clinic closed again, 2h queue). Compute accuracy **by source** and say which is worst"), "origem.py", """
def por_origem(certos, previstos, origens):
    «# devolva (dicionário {origem: acerto}, nome da pior origem)|# return (dictionary {source: accuracy}, name of the worst source)»
    return {}, None
""", [caso(L("Um acerto para cada origem", "One accuracy per source"), "def test_duas():\n    d, pior = por_origem(list('PPFF'), list('PPFP'), ['carta', 'carta', 'app', 'app'])\n    assert d == {'carta': 1.0, 'app': 0.5}"), caso(L("Aponta a pior", "Points to the worst"), "def test_pior():\n    d, pior = por_origem(list('PPFF'), list('PPFP'), ['carta', 'carta', 'app', 'app'])\n    assert pior == 'app'"), caso(L("Origens de tamanhos diferentes", "Sources of different sizes"), "def test_tamanho():\n    d, pior = por_origem(list('PPPPF'), list('PPPFF'), ['carta'] * 4 + ['app'])\n    assert d == {'carta': 0.75, 'app': 1.0} and pior == 'carta'")], """
def por_origem(certos, previstos, origens):
    acertos, total = {}, {}
    for c, p, o in zip(certos, previstos, origens):
        acertos[o] = acertos.get(o, 0) + (c == p)
        total[o] = total.get(o, 0) + 1
    notas = {o: acertos[o] / total[o] for o in total}
    return notas, min(notas, key=notas.get)
""", V, PV), 15, L("A origem nova não se esconde mais na média.", "The new source can't hide in the average any more."), L("Um dos testes não passou. Junte acertos e totais por origem antes de dividir.", "One of the tests failed. Gather hits and totals per source before dividing."), True),
  dec(L("Ler os erros", "Reading the mistakes"), "erros", classificar(L("Você leu os erros das mensagens novas. Qual a causa de cada um?", "You read the mistakes on the new messages. What caused each one?"), [("lingua", L("Jeito de escrever novo", "New way of writing")), ("dois", L("Dois assuntos na mesma mensagem", "Two subjects in one message")), ("ironia", L("Ironia", "Irony"))],
    [(L("“busu n parou dnv”: foi para a feira", "“busu n parou dnv” (bus didn't stop again): went to market"), "lingua"), (L("“ônibus lotado e a rua sem luz”: foi só para o ônibus", "“ônibus lotado e a rua sem luz” (packed bus and no street light): went to buses only"), "dois"), (L("“parabéns pelo atendimento às 4 da manhã 👏”: virou elogio", "“parabéns pelo atendimento às 4 da manhã 👏” (congratulations on the 4 a.m. service): became praise"), "ironia"), (L("“postinho fechado hj tb”: foi para ruas", "“postinho fechado hj tb” (clinic closed today too): went to streets"), "lingua"), (L("“feira ótima, pena o lixo depois”: foi só para a feira", "“feira ótima, pena o lixo depois” (great market, shame about the rubbish after): went to market only"), "dois")],
    V, PV), 10, L("Cada causa tem um conserto: cartas novas no treino, mais de um setor por mensagem, e leitura humana.", "Each cause has its fix: new messages in training, more than one desk per message, and human reading."), L("Releia cada mensagem: a palavra é desconhecida, há dois assuntos ou o sentido é o contrário?", "Re-read each message: is the word unknown, are there two subjects, or is the meaning reversed?")),
  esc(L("Publicar", "Publishing"), "decisao", L("Com as mensagens do aplicativo, o acerto geral ficou em 84%, acima da meta de 80%. Separado: 88% nas cartas e 61% no aplicativo, de onde escrevem os mais jovens. A página sai amanhã. O que você faz?", "With the app messages, overall accuracy is 84%, above the 80% goal. Split: 88% on letters and 61% on the app, where younger people write. The page goes out tomorrow. What do you do?"),
    [(L("Publico: 84% passa da meta que combinamos", "Publish: 84% beats the goal we agreed on"), 0, L("A média esconde que quase quatro em dez mensagens dos jovens vão para o lugar errado.", "The average hides that nearly four in ten messages from young people go to the wrong place.")),
     (L("Publico com as cartas, digo que o aplicativo é lido à mão e rotulo mensagens novas", "Publish with the letters, say the app is read by hand, and label new messages"), 10, L("A decisão sai no prazo, o limite fica à vista e o conserto já começou.", "The decision meets the deadline, the limit is in plain sight and the fix is under way.")),
     (L("Publico sem citar o aplicativo, para não confundir a diretora", "Publish without mentioning the app, so as not to confuse the director"), 0, L("Ela decidiria sem saber quem ficou de fora.", "She'd be deciding without knowing who was left out."))], True),
 ],
}

"""As doze gravuras do jogo. Cada cena é desenhada uma vez, em tintas separadas (preto, vermelho, ocre), e sai em três estados:
tracejado = a gaveta ainda fechada; traco = a forma montada, em relevo e espelhada como na prensa; pronto = a folha impressa."""
from bichos import *; from bichos import _gl
W, H = 620, 446
class Coleta:
    """Recebe as tintas na ordem da impressão, sem imprimir."""
    def __init__(s): s.itens = []
def w(t, x, y, h, f='alfa', esp=1, a='middle'): return palavra(t, x, y, h, '#000', f, esp, a)
def quadro(R, x=0, y=0, w_=W, h_=H):
    imprime(R, f'<path fill="none" stroke="#000" stroke-width="6" d="M{x+13} {y+13}H{x+w_-13}V{y+h_-13}H{x+13}Z"/>', V); imprime(R, f'<path fill="none" stroke="#000" stroke-width="1.8" d="M{x+22} {y+22}H{x+w_-22}V{y+h_-22}H{x+22}Z"/>', K)
def moldura(x, y, w_, h_, t): return f'<path fill="none" stroke="#000" stroke-width="{t}" d="M{x} {y}h{w_}v{h_}h{-w_}Z"/>'
def envelope(R, x, y, e=1., r=0, cor=V):
    G = lambda m: g(m, x, y, e, r); imprime(R, G(ret(-34, -22, 68, 44, 1)), K); imprime(R, G(ret(-30, -18, 60, 36, 0)), PAP, falha=0); imprime(R, G(tr([(-30, -17, 1), (0, 5, 1), (30, -17, 1)], 3.4)), K); imprime(R, G(Z([(-7, 1), (0, -6), (7, 1), (0, 9)], 2)), cor)
def chao(R, y, x0=40, x1=W-40): imprime(R, ret(x0, y, x1-x0, 4.5), K)
def pontinhos(R, y, x0=46, x1=W-46, passo=17): imprime(R, ''.join(el(x0+i*passo, y, 2) for i in range(int((x1-x0)/passo)+1)), K)
def balao(R, x, y, w_, h_, t, cor=K, lado=1, ht=None):
    """Balão de cantos cortados, de ornamento de tipografia, com a ponta para baixo."""
    c = 9; p = [(x+c, y), (x+w_-c, y), (x+w_, y+c), (x+w_, y+h_-c), (x+w_-c, y+h_)]; bx = x+w_*.5+lado*w_*.18; p += [(bx+12, y+h_), (bx+lado*16, y+h_+20), (bx-12, y+h_), (x+c, y+h_), (x, y+h_-c), (x, y+c)]
    imprime(R, '<path d="'+d(p, True)+'"/>', cor); ht = ht or h_*.5; imprime(R, w(t, x+w_/2, y+h_/2+ht/2, ht), PAP, falha=.3)

def c01(R):
    # caixa de tipos: casas de larguras diferentes, como a de verdade; uma está vazia
    x0, y0 = 46, 66; imprime(R, ret(x0-8, y0-8, 256, 322, 2), K); fil = [('ABCDE', 1), ('FGHIJ', 1), ('eaoim', 1.35), ('sntrl', 1.15), ('áãçéô', 1.15), (',.!?;', .8)]; y = y0; u = 306/sum(q for _, q in fil); fundo = letras = ''; falta = ''
    for j, (t, q) in enumerate(fil):
        h_ = q*u; x = x0; ps = [1, 1.3, 1, .8, .9] if j % 2 else [.9, 1, 1.25, .85, 1]; k = 240/sum(ps)
        for i, ch in enumerate(t):
            w_ = ps[i]*k; c = ret(round(x+2, 1), round(y+2, 1), round(w_-4, 1), round(h_-4, 1), 1)
            if ch == 'ô': falta += c
            else: fundo += c; bb = _gl(ch, 'alfa')[1]; lh = min(h_*.56, 34)*((bb[3]-bb[1])/1000 if ch in 'aeoimsnr,.;' else 1)*(1.15 if ch in 'aeoimsnr,.;' else 1); letras += L(ch, x+w_/2, y+h_/2, max(lh, 6))
            x += w_
        y += h_
    imprime(R, fundo, PAP, falha=0); imprime(R, letras, K); imprime(R, falta, V)
    for i, ch in enumerate('LIRAS'): imprime(R, ret(348+i*46, 350, 43, 46, 2), K if i % 2 == 0 else OC); imprime(R, L(ch, 369.5+i*46, 373, 28), PAP if i % 2 == 0 else K, falha=.3)
    avelira(R, 428, 347, .45); chao(R, 396, 330, 586); imprime(R, L('ô', 322, 246, 42, -14), V)
def c02(R):
    # componedor com a palavra partida e a tesoura no corte
    imprime(R, ret(40, 300, 372, 20, 2)+ret(40, 168, 16, 152, 2), K); imprime(R, ''.join(ret(66+i*26, 306, 12, 3) for i in range(13)), PAP, falha=0); imprime(R, ret(394, 190, 18, 130, 2)+el(419, 250, 12, 8)+el(431, 250, 6, 18), K)
    x = 62
    for i, ch in enumerate('ÔNIBUS'):
        w_ = (56, 57, 33, 54, 55, 47)[i]; x += 18 if i == 3 else 0; cor = V if i > 2 else K; imprime(R, ret(x, 196, w_-3, 100, 2), cor); hh = 62 if ch == 'Ô' else 48; imprime(R, L(ch, x+(w_-3)/2, 272-hh/2, hh, ex=min(1, .92)), PAP, falha=.3); x += w_
    X = 216; T = lambda m: g(m, X, 158, 1, 90)
    for sg in (1, -1): imprime(R, g('<path d="M-6 -7L70 0L66 6L-8 8Z"/>', X, 112, 1, 90-sg*9), K); imprime(R, g(anel(-40, sg*19, 21, '#000', 8, 15)+tr([(-24, sg*10), (-6, 0)], 9), X, 112, 1, 90-sg*4), V)
    imprime(R, el(X, 112, 4), PAP, falha=0); imprime(R, tr([(X, 190, 1), (X, 322, 1)], 2, extra='stroke-dasharray="6 6"'), V)
    coruja(R, 512, 398, .58); chao(R, 398); imprime(R, w('ÔNI', 138, 372, 28, 'zilla', 3), K); imprime(R, w('##BUS', 302, 372, 28, 'zilla', 3), V); imprime(R, w('+', 206, 372, 28, 'zilla'), K)
def c03(R):
    # a contagem: cada coluna é a própria palavra empilhada
    cols = [('de', 11, K), ('a', 9, K), ('o', 8, K), ('que', 5, K), ('não', 4, V), ('rua', 3, K), ('luz', 2, K)]
    for i, (t, n, cor) in enumerate(cols):
        x = 76+i*78
        for j in range(n): y = 388-j*29; imprime(R, ret(x-33, y-25, 66, 26, 1), cor if (i+j) % 2 == 0 or cor == V else OC); imprime(R, w(t, x, y-6, 14, 'alfa', 1), PAP if (i+j) % 2 == 0 or cor == V else K, falha=.2)
    chao(R, 394); pontinhos(R, 410)
    tatu(R, 444, 228, .52); imprime(R, ret(290, 228, 296, 4.5), K); imprime(R, ret(574, 228, 5, 166), K)
    envelope(R, 330, 84, .9, -10); envelope(R, 436, 70, .9, 8, K); envelope(R, 540, 88, .9, -6)
def c04(R):
    # Dona Caixa-Alta segura a balança: um monte de palavras leves e uma só, pesada
    coruja(R, 310, 396, .74); a = -9; imprime(R, g(ret(-210, -6, 420, 12, 2)+Z([(-220, 0), (-202, -12), (-202, 12)], 2)+Z([(220, 0), (202, -12), (202, 12)], 2), 310, 84, 1, -a), K); imprime(R, el(310, 84, 13), V); imprime(R, el(310, 84, 5), PAP, falha=0)
    for sg, y, hh in ((-1, 84-200*math.sin(math.radians(-a)), 128), (1, 84+200*math.sin(math.radians(-a)), 150)):
        x = 310+sg*196; yb = y+hh; imprime(R, tr([(x, y, 1), (x-58, yb, 1)], 2.4)+tr([(x, y, 1), (x+58, yb, 1)], 2.4), K); imprime(R, F([(x-70, yb, 1), (x+70, yb, 1), (x+46, yb+26), (x, yb+34), (x-46, yb+26)], '#000'), K); imprime(R, ret(x-52, yb+7, 104, 3), PAP, falha=0)
        if sg < 0:
            r = random.Random(4)
            for j, n in enumerate((5, 4, 3, 1)): imprime(R, ''.join(w(r.choice(('de', 'a', 'o', 'e', 'que')), x+(i-(n-1)/2)*23, yb-5-j*19, 12, 'zilla', 0) for i in range(n)), K)
        else: imprime(R, ret(x-60, yb-46, 120, 44, 2), V); imprime(R, w('DENGUE', x, yb-15, 19.5, esp=0), PAP, falha=.2)
    imprime(R, w('TF', 112, 384, 34, esp=2), K); imprime(R, w('IDF', 508, 384, 34, esp=2), V); chao(R, 396)
def c05(R):
    # o escaninho: cada carta cai na sua casa
    G = [('ÔNIBUS', K), ('LUZ', V), ('SAÚDE', K), ('RUA', V)]; imprime(R, ret(42, 236, 536, 160, 2), K)
    for i, (t, cor) in enumerate(G):
        x = 52+i*131; imprime(R, ret(x, 246, 123, 106, 0), PAP, falha=.1); imprime(R, ''.join(ret(x+8+(i*7+k*5) % 12, 340-k*9, 98, 6) for k in range((7, 3, 5, 2)[i])), OC); imprime(R, ''.join(ret(x+8+(i*7+k*5) % 12, 345-k*9, 98, 1.6) for k in range((7, 3, 5, 2)[i])), K); imprime(R, ret(x, 358, 123, 30, 0), cor if cor == V else PAP, falha=.2); imprime(R, w(t, x+61, 381, 16), PAP if cor == V else K, falha=.2)
    tatu(R, 192, 236, .58)
    for x, y, r_, e in ((330, 74, -14, 1), (418, 118, 10, 1.05), (512, 70, -5, 1), (540, 164, 18, .95), (376, 186, 8, .9)): envelope(R, x, y, e, r_, V if x % 4 else K)
    imprime(R, ''.join(tr(p, 2.6, extra='stroke-dasharray="2 8"') for p in ([(330, 100), (336, 134), (360, 160)], [(426, 146), (440, 184), (434, 228)], [(516, 96), (532, 112), (540, 136)], [(540, 192), (532, 212), (530, 230)])), V)
def c06(R):
    # dois tipos de madeira com cara: o mesmo elogio, e o "não" que muda tudo
    for sg, cor in ((-1, OC), (1, K)):
        T = lambda m: g(m, 310+sg*160, 190, 1, sg*4); ti = K if cor == OC else PAP; imprime(R, T(ret(-112, -130, 224, 224, 4)), cor); imprime(R, T(f'<path fill="none" stroke="#000" stroke-width="3" d="M-102 -120h204v204h-204Z"/>'), ti, falha=.3)
        imprime(R, T(L('O', -44, -58, 50, f='zilla')+L('O', 44, -58, 50, f='zilla')+el(-44, -56, 9)+el(44, -56, 9)), ti, falha=.3)
        imprime(R, T(L(')', 0, 16 if sg < 0 else 26, 116, 90 if sg < 0 else -90)), ti if sg < 0 else V, falha=.3); imprime(R, T(L('V', 0, -24, 22)), V if sg < 0 else PAP)
        if sg > 0: imprime(R, T(tr([(-74, -96, 1), (-28, -84, 1)], 8)+tr([(74, -96, 1), (28, -84, 1)], 8)), PAP, falha=.2)
    imprime(R, w('GOSTEI', 150, 382, 25), K); imprime(R, w('NÃO', 380, 382, 25), V); imprime(R, w('GOSTEI', 504, 382, 25), K); chao(R, 394)
    imprime(R, '<path d="M286 196h28v-12l24 22l-24 22v-12h-28Z"/>', V)
def c07(R):
    # o rolo de tinta do Bento cobre quem não pode aparecer
    imprime(R, g(ret(-4, -4, 316, 318, 0), 44, 52), K); imprime(R, g(ret(0, 0, 308, 310), 44, 52), PAP, falha=0); X = 62
    lin = [('Meu nome é', 150, 1), ('moro na', 120, 1), ('e o poste', 0, 0), ('apagou. Ligue', 0, 0), ('para', 168, 1)]
    for i, (t, b, _) in enumerate(lin):
        y = 104+i*56; imprime(R, palavra(t, X, y, 20, '#000', 'zilla', .5, 'start'), K); tw = sum((_gl(q, 'zilla')[2]/_gl('H', 'zilla')[1][3]*20+.5 if q != ' ' else 8.4) for q in t)
        if b: imprime(R, ret(X+tw+10, y-24, min(b, 336-X-tw-10 if i < 4 else 300-X-tw-10), 32, 1), K, falha=1.5)
        imprime(R, ret(X, y+13, 272, 1.6), OC)
    tatu(R, 476, 398, .44)
    imprime(R, tr([(312, 340, 1), (312, 381, 1), (388, 381, 1)], 6), K); imprime(R, ret(299, 284, 26, 78, 2), V); imprime(R, ret(305, 288, 2.6, 70)+ret(313, 288, 2.6, 70), K)
    chao(R, 398, 44, 590); imprime(R, el(470, 130, 62), V); imprime(R, el(470, 130, 54), PAP, falha=0); imprime(R, L('?', 470, 132, 74), K); imprime(R, tr([(516, 174, 1), (556, 212, 1)], 14), K)
def c08(R):
    # o arquivo da cidade: três gavetas abertas, cada uma com o seu assunto
    imprime(R, ret(52, 58, 352, 340, 3), K); T = [(['dengue', 'posto', 'vacina'], V), (['ônibus', 'atraso', 'linha'], OC), (['poste', 'luz', 'escuro'], V)]
    for i, (ps, cor) in enumerate(T):
        y = 78+i*108; imprime(R, f'<path d="M70 {y}H386L400 {y+44}H56Z"/>', PAP, falha=.1)
        for j, t in enumerate(ps): imprime(R, g(w(t, 0, 0, 15, 'zilla', .4), 122+j*104, y+32+(j % 2)*3, 1, (-9, 5, -4)[j]), K)
        imprime(R, ret(46, y+44, 360, 50, 2), cor); imprime(R, f'<path fill="none" stroke="#000" stroke-width="2" d="M54 {y+52}H398V{y+86}H54Z"/>', PAP if cor == V else K, falha=.2); imprime(R, ret(190, y+58, 76, 22, 1), PAP, falha=0); imprime(R, w(f'{i+1}', 228, y+76, 14), K)
        imprime(R, el(110, y+69, 7)+el(346, y+69, 7), K)
    coruja(R, 506, 398, .6); chao(R, 398); imprime(R, w('k = 3', 506, 100, 26, 'zilla', 2), V)
def _casa(R, x, y, w_, h_, t, cor, ch):
    ti = PAP if cor != OC else K; imprime(R, ret(x, y-h_, w_, h_), cor); imprime(R, Z([(x-9, y-h_), (x+w_/2, y-h_-w_*.42), (x+w_+9, y-h_)], 2), K if cor != K else V); imprime(R, el(x+w_/2, y-h_-w_*.13, w_*.075), PAP, falha=0)
    imprime(R, ret(x+5, y-h_+8, w_-10, 26, 0), ti, falha=.1); hh = min(15, 15*(w_-16)/(len(t)*13.5)); imprime(R, w(t, x+w_/2, y-h_+21+hh/2, hh, esp=0), cor if cor != OC else PAP, falha=.1)
    for j in range(int((h_-84)//34)): imprime(R, ''.join(L(ch, x+w_*(i+.5)/3, y-h_+56+j*34, 22) for i in range(3)), ti, falha=.3)
    imprime(R, ret(x+w_/2-11, y-38, 22, 38), ti, falha=.1)
def c09(R):
    # uma rua de palavras: BANCO entre a praça e o dinheiro
    y = 392
    for q in ((44, 92, 132, 'PRAÇA', OC, 'H'), (146, 84, 160, 'SENTAR', K, 'I'), (240, 130, 196, 'BANCO', V, 'O'), (380, 92, 152, 'CONTA', K, 'E'), (482, 94, 128, 'FILA', OC, 'H')): _casa(R, q[0], y, q[1], q[2], q[3], q[4], q[5])
    chao(R, y, 30, 590); pontinhos(R, 408, 36, 586); avelira(R, 300, 148, .2)
    imprime(R, tr([(284, 158, 1), (316, 158, 1)], 0), K)
    for x, b in ((92, 196), (532, 200)): pass
    imprime(R, tr([(230, 222), (170, 170), (96, 190)], 3, extra='stroke-dasharray="7 7"')+tr([(380, 222), (440, 170), (526, 196)], 3, extra='stroke-dasharray="7 7"'), K); imprime(R, Z([(84, 192), (102, 182), (102, 200)], 2)+Z([(540, 200), (522, 186), (522, 206)], 2), K)
def c10(R):
    # a palavra coberta, e a coruja de máscara
    imprime(R, palavra('O ÔNIBUS', 46, 106, 40, '#000', 'alfa', 2, 'start'), K); imprime(R, ret(46, 126, 196, 60, 3), V); imprime(R, ''.join(ret(46+i*13, 126, 3, 60) for i in range(1, 15)), PAP, falha=.2, f=.35); imprime(R, L('?', 144, 156, 44), PAP, falha=.1); imprime(R, palavra('TARDE.', 256, 172, 27, '#000', 'alfa', 1, 'start'), K)
    for i, (t, b) in enumerate((('chegou', 210), ('passou', 150), ('saiu', 78), ('cantou', 12))): y = 242+i*40; imprime(R, palavra(t, 46, y, 17, '#000', 'zilla', .5, 'start'), K); imprime(R, ret(140, y-18, b, 22, 1), OC if i else K)
    k = .62; coruja(R, 500, 398, k); X, Y = 500, 398-286*k
    m = F([(-98, -34), (-52, -44), (0, -26), (52, -44), (98, -34), (92, 14), (56, 36), (20, 22), (0, 8), (-20, 22), (-56, 36), (-92, 14)], '#000'); imprime(R, g(m, X, Y, .75), PAP, falha=0); imprime(R, g(m, X, Y, .75), V); imprime(R, g(el(-46, -4, 24, 15, r=8)+el(46, -4, 24, 15, r=-8), X, Y, .75), PAP, falha=0); imprime(R, g(el(-46, -4, 9)+el(46, -4, 9), X, Y, .75), K, falha=0)
    imprime(R, g(''.join(L('V', sg*(34+i*17), -46-i*9, 26, sg*(8+i*10)+180) for sg in (-1, 1) for i in range(4)), X, Y, .75), OC); imprime(R, g(tr([(96, -6), (120, 10), (112, 44), (130, 70)], 5)+tr([(-96, -6), (-120, 10), (-112, 44), (-130, 70)], 5), X, Y, .75), V); chao(R, 398, 390, 582)
def c11(R):
    # as falas da cidade: quase todas grandes, uma espremida na margem
    imprime(R, ret(44, 52, 292, 346, 0), OC); imprime(R, ret(52, 60, 276, 330, 0), PAP, falha=.1); imprime(R, ret(112, 60, 3, 330)+ret(118, 60, 1.6, 330), V)
    balao(R, 132, 76, 116, 56, 'UAI', K, -1); balao(R, 204, 156, 112, 56, 'BAH', K, 1); balao(R, 130, 236, 122, 56, 'MEU', K, -1); balao(R, 208, 318, 108, 44, 'TCHÊ', K, 1, 20)
    imprime(R, ''.join(ret(262, 86+i*12, 54, 3.4) for i in range(4))+''.join(ret(132, 168+i*12, 60, 3.4) for i in range(4))+''.join(ret(266, 246+i*12, 50, 3.4) for i in range(4))+''.join(ret(132, 330+i*12, 62, 3.4) for i in range(3)), K)
    balao(R, 31, 204, 96, 50, 'VISSE', V, 1, 16)
    balao(R, 382, 44, 150, 62, 'OXE', OC, -1); avelira(R, 440, 398, .43); chao(R, 398, 352, 586)
def c12(R):
    # a primeira página sai da prensa e o Bento apregoa
    T = lambda m: g(m, 190, 226, 1, -4); imprime(R, T(ret(-142, -172, 300, 356)), K); imprime(R, T(ret(-150, -180, 300, 356)), K); imprime(R, T(ret(-146, -176, 292, 348)), PAP, falha=0); imprime(R, T(w('LYREBIRD', 0, -130, 32, esp=1)), K); imprime(R, T(ret(-134, -120, 268, 3)+ret(-134, -114, 268, 1.4)), K)
    imprime(R, T(ret(-134, -104, 156, 116)), OC); avelira(R, 136, 244, .2)
    imprime(R, T(''.join(ret(32, -102+i*12, 102 if i % 5 != 4 else 60, 5) for i in range(10))), K); imprime(R, T(ret(-134, 24, 268, 34)), V); imprime(R, T(w('325 CARTAS', 0, 50, 19, esp=2)), PAP, falha=.2)
    imprime(R, T(''.join(ret(-134+c*92, 70+i*12, 84 if (i+c) % 4 != 3 else 52, 5) for c in range(3) for i in range(8))), K)
    tatu(R, 474, 398, .46); chao(R, 398, 360, 582); G = lambda m: g(m, 478, 178, 1, 5)
    imprime(R, '<path d="M378 150L584 138L578 236L440 244L424 274L414 246L382 248Z"/>', V); imprime(R, g(w('EXTRA!', 0, 0, 33, esp=1), 480, 208, 1, -3.4), PAP, falha=.2)
    for x, y, a in ((420, 92, -12), (482, 70, 0), (544, 92, 12)): imprime(R, L('*', x, y, 30, a), K if a else V)
CENAS = [c01, c02, c03, c04, c05, c06, c07, c08, c09, c10, c11, c12]

def relevo(R, m, cor, alt=3, b=2.6, mat='tinta'):
    """Uma máscara (e não um desenho) que vira relevo: luz de cima à esquerda, beirada arredondada e sombra."""
    k = R.k; B = max(1.2, b*k); on = m > .5; dist = nd.distance_transform_edt(on).astype(np.float32); D_ = np.clip(dist/B, 0, 1); hh = nd.gaussian_filter(np.sqrt(np.clip(1-(1-D_)**2, 0, 1))*B*.8, max(.7, B*.12)); gy, gx = np.gradient(hh); nz = 1/np.sqrt(gx*gx+gy*gy+1)
    df = np.clip((-gx*LUZ[0]-gy*LUZ[1]+LUZ[2])*nz, 0, 1)/LUZ[2]; sp = np.clip((-gx*MEIO[0]-gy*MEIO[1]+MEIO[2])*nz, 0, 1)
    z = nd.shift(nd.gaussian_filter(m, alt*k*.7), (.8*alt*k, .5*alt*k), order=1, mode='nearest'); R.c *= (1-.55*z*(1-m))[..., None]
    o = np.ones_like(R.c)*hexa(cor)*(.5+.5*df)[..., None]*(1+R.gr[:m.shape[0], :m.shape[1]]*.14)[..., None]+(.34*suave(.955, 1, sp)*(D_ < 1)+.07*suave(.93, 1, sp))[..., None]; R.c = mistura(R.c, np.clip(o, 0, 1).astype(np.float32), m); return R
def tintas(cena, esc):
    """Achata a cena e devolve uma máscara por tinta (o branco do papel é o que não tem relevo)."""
    C = Coleta(); cena(C); R = np.ones((round(H*esc), round(W*esc), 3), np.float32)*hexa(PAP)
    for s, cor, f in C.itens: r = raster(W, H, s, esc); R = mistura(R, np.ones_like(R)*hexa(cor), r[..., 3]*f)
    cs = [PAP, K, V, OC]; q = np.stack([((R-hexa(c))**2).sum(-1) for c in cs]).argmin(0); return [(nd.gaussian_filter((q == i).astype(np.float32), .6), cs[i]) for i in (3, 2, 1)]
def pronto(n, esc=1.6):
    R = Pilha(W, H, PAP, esc, None, 20+n); papel(R, -10, -10, W+20, H+20, PAP, 0, n); quadro(R); CENAS[n-1](R); return R
def forma(n, esc=1.6):
    """A forma na prensa: chapa de madeira espelhada, presa na rama de ferro com calços e cunhas."""
    R = Pilha(W, H, '#3a2415', esc, None, 40+n); R.camada(ret(-20, -20, W+40, H+40), '#6b4526', 'madeira', b=2, sombra=0); R.camada(f'<path fill-rule="evenodd" d="M6 6H{W-6}V{H-6}H6ZM26 26V{H-26}H{W-26}V26Z"/>', '#6d7276', 'metal', alt=6, b=5)
    R.camada(ret(32, 32, W-64, H-64, 2), ('#d3a262', '#c9974f', '#dbad70')[n % 3], 'madeira', alt=3, b=4, veio=0)
    j = slice(round(32*esc), round((H-32)*esc)), slice(round(32*esc), round((W-32)*esc)); R.c[j] = R.c[j]*.45+R.c[j].mean((0, 1))*.55; M = tintas(CENAS[n-1], esc); hh, ww = M[0][0].shape; e = (W-92)/W
    for m, cor in M:
        p = nd.zoom(m[:, ::-1], e, order=1); o = np.zeros_like(m); y, x = (hh-p.shape[0])//2, (ww-p.shape[1])//2; o[y:y+p.shape[0], x:x+p.shape[1]] = p; relevo(R, np.clip(o, 0, 1), cor, 2.6, 2.2)
    for x, y in ((90, 16), (W-90, 16), (90, H-16), (W-90, H-16)): R.camada(ret(x-30, y-8, 60, 16, 2), '#b08a4a', 'metal', alt=3, b=3); R.camada(Z([(x-22, y-5), (x+18, y-5), (x+22, y+5), (x-18, y+5)], 2), '#8a6a35', 'metal', alt=1, b=2)
    return R
def gaveta(n, esc=1.6):
    """A gaveta fechada: frente de madeira, puxador de latão e porta-etiqueta com o número gravado."""
    R = Pilha(W, H, '#1d110a', esc, None, 60+n); R.camada(ret(8, 8, W-16, H-16, 7), ('#a2703c', '#ad7a45', '#986735')[n % 3], 'madeira', b=12, alt=6); R.camada(ret(38, 38, W-76, H-76, 4), '#7d5229', 'madeira', b=5, alt=0, sombra=0); R.camada(ret(50, 50, W-100, H-100, 3), ('#9c6a37', '#a5733f', '#936230')[n % 3], 'madeira', b=8, alt=3)
    R.camada(f'<path fill-rule="evenodd" d="M206 96H414V252H206ZM220 110V238H400V110Z"/>', '#c79f58', 'metal', alt=4, b=5); R.camada(ret(220, 110, 180, 128), '#efe2c6', 'liso', alt=0, b=1, sombra=0); imprime(R, palavra(f'{n:02d}', 310, 210, 74, esp=4), K, falha=1.2)
    for x, y in ((213, 103), (407, 103), (213, 245), (407, 245)): R.camada(el(x, y, 4.5), '#8a6a35', 'metal', alt=1, b=3)
    R.camada(el(222, 326, 15)+el(398, 326, 15), '#b08a4a', 'metal', b=8, alt=3); R.camada(f'<path d="M210 322Q310 400 410 322L398 318Q310 374 222 318Z"/>', '#c79f58', 'metal', b=8, alt=10); return R

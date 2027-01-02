"""Todas as imagens do jogo (menos as doze gravuras, em cenas.py). Uso: python ferramentas/arte/pecas.py [nomes...]; sem nomes, faz tudo, inclusive as gravuras."""
import sys
from cenas import *; from cenas import _gl; from concurrent.futures import ProcessPoolExecutor
IMG = Path(__file__).resolve().parents[2]/'img'; SIM = 'AHIMOTUVWXY'
def salva(R, nome, q=84, alfa=False, tam=None): a, al = R.fim(); return grava(a, str(IMG/nome), al if alfa else None, q, tam)
def bancada(R, w_, h_, cor='#5a3a24'): R.camada(ret(-20, -20, w_+40, h_+40), cor, 'madeira', b=2, sombra=0)
def fileira(R, x0, x1, y, seed, esc=1.):
    r = random.Random(seed); x = x0
    while x < x1-24*esc:
        w_ = r.choice((30, 38, 46, 54))*esc
        if x+w_ > x1: break
        m = r.random() < .35; bloco(R, x, y, w_-3, 62*esc, r.choice(SIM), '#c9ccce' if m else r.choice((MAD, '#b57f45', '#cf9e63')), 'metal' if m else 'madeira', V if r.random() < .22 else K, r.randrange(99), 5); x += w_

# ---------- abertura: a bancada vista de cima e o cartaz em que o Lyrebird mora ----------
def heroi():
    R = Pilha(1600, 820, MAD2, 1.5, None, 3); bancada(R, 1600, 820); R.camada(ret(-20, 18, 1640, 116, 6), '#3a2415', 'madeira', b=8, alt=7); fileira(R, 8, 1596, 32, 30, 1.42); R.camada(ret(-20, 690, 1640, 150, 6), '#3a2415', 'madeira', b=8, alt=7); fileira(R, 8, 1596, 708, 34, 1.42)
    salva(R, 'bancada.webp', 74)
def heroi_cel():
    R = Pilha(780, 1500, MAD2, 1, None, 3); bancada(R, 780, 1500); R.camada(ret(-20, 14, 820, 96, 6), '#3a2415', 'madeira', b=8, alt=7); fileira(R, 8, 776, 24, 30, 1.22); salva(R, 'bancada-cel.webp', 74)
def cartaz():
    R = Pilha(640, 800, PAP, 1.6, None, 4); papel(R, -10, -10, 660, 820, PAP, 0, 4); imprime(R, '<path fill="none" stroke="#000" stroke-width="7" d="M20 20H620V780H20Z"/>', V); imprime(R, '<path fill="none" stroke="#000" stroke-width="2" d="M31 31H609V769H31Z"/>', K)
    imprime(R, palavra('LYREBIRD', 320, 118, 60, esp=5), K); imprime(R, ret(52, 140, 232, 4)+ret(356, 140, 232, 4), V); imprime(R, ''.join(g(ret(-q, -q, 2*q, 2*q), 320+dx, 142, 1, 45) for dx, q in ((0, 8), (-19, 4), (19, 4))), V); imprime(R, ret(52, 732, 536, 5)+''.join(el(66+i*23, 750, 3.4) for i in range(23)), K); salva(R, 'cartaz.webp', 84)
def logo():
    R = Pilha(1100, 190, PAP, 1.2, None, 5, True); x = 8
    for i, ch in enumerate('LYREBIRD'): w_ = (104, 116, 112, 104, 112, 66, 112, 112)[i]; m = i in (1, 5); bloco(R, x, 14, w_-6, 148, ch, '#c9ccce' if m else (MAD, '#b57f45', '#cf9e63')[i % 3], 'metal' if m else 'madeira', V if i in (4,) else K, i+3, 9, .68); x += w_
    bloco(R, x+4, 74, 32, 88, None, '#c9ccce', 'metal', desenho=el(0, 24, 10), tinta=V, seed=3); x += 42
    for i, ch in enumerate('NLP'): bloco(R, x, 74, 62, 88, ch, '#cf9e63', 'madeira', V, i, 7, .6); x += 68
    a, al = R.fim(); k = round((x+10)*R.e); grava(a[:, :k], str(IMG/'logo.webp'), al[:, :k], 88)

# ---------- personagens soltos, na tinta ----------
VB = {'lyrebird': (-210, -622, 580, 640.3), 'caixa': (-150, -400, 300, 412), 'bento': (-256, -212, 530, 226)}; TAM = {'lyrebird': (500, 552), 'caixa': (320, 440), 'bento': (480, 205)}; QUEM = {'caixa': coruja, 'bento': tatu}
def bichos():
    for h_ in ('normal', 'feliz', 'preocupa', 'pisca'):
        R = Pilha(500, 552, PAP, 1.5, VB['lyrebird'], 3, True); avelira(R, 0, 0, 1, h_); salva(R, 'lyrebird.webp' if h_ == 'normal' else f'lyrebird-{h_}.webp', 84, True)
    for q, f in QUEM.items(): R = Pilha(*TAM[q], PAP, 1.5, VB[q], 3, True); f(R, 0, 0, 1); salva(R, f'{q}.webp', 84, True)
def retratos():
    """Cada um num tipo quadrado de papel, com o fio vermelho: serve de retrato ao lado da fala."""
    def um(nome, f):
        R = Pilha(200, 200, PAP, 1.5, None, 6); papel(R, -10, -10, 220, 220, PAP, 0, 3); f(R); imprime(R, '<path fill-rule="evenodd" d="M0 0H200V200H0ZM17 17V183H183V17Z"/>', PAP, falha=0); imprime(R, '<path fill="none" stroke="#000" stroke-width="8" d="M6 6H194V194H6Z"/>', V); imprime(R, '<path fill="none" stroke="#000" stroke-width="2" d="M15 15H185V185H15Z"/>', K); salva(R, nome, 86)
    for h_ in ('normal', 'feliz', 'preocupa'): um('retrato-lyrebird.webp' if h_ == 'normal' else f'retrato-lyrebird-{h_}.webp', lambda R: avelira(R, 214, 384, 1.02, h_))
    um('retrato-caixa.webp', lambda R: coruja(R, 100, 356, .88)); um('retrato-bento.webp', lambda R: tatu(R, 286, 226, 1.08))

# ---------- móveis e papéis da tela ----------
def texturas():
    R = Pilha(360, 360, PAP, 1, None, 9); papel(R, -10, -10, 380, 380, PAP, 0, 9); a, _ = R.fim(); m = a.mean((0, 1)); rola = lambda q: np.roll(q, (180, 180), (0, 1)); yy, xx = np.mgrid[0:360, 0:360]; p = np.clip(np.minimum(np.minimum(xx, 359-xx), np.minimum(yy, 359-yy))/60, 0, 1).astype(np.float32); grava(mistura(rola(a), a, p), str(IMG/'papel.webp'), None, 80)
    for nome, cor, veio in (('madeira', '#4a3020', 0), ('movel', '#8f5f31', 90), ('tipo', '#dcb076', 0)):
        R = Pilha(480, 480, cor, 1, None, 8 if veio else 7); R.camada(ret(-60, -60, 600, 600), cor, 'madeira', b=2, sombra=0, veio=veio); a, _ = R.fim(); yy, xx = np.mgrid[0:480, 0:480]; p = np.clip(np.minimum(np.minimum(xx, 479-xx), np.minimum(yy, 479-yy))/90, 0, 1).astype(np.float32); p = p*p*(3-2*p); a = mistura(np.roll(a, (240, 240), (0, 1)), a, p); a = a*.6+a.mean((0, 1))*.4; grava(a, str(IMG/f'{nome}.webp'), None, 72)
def atos():
    """O alto de cada móvel: o sinal do ato em tipos grandes."""
    for i, t in enumerate(('Aa', 'áê—', '¶§', 'Nº1')):
        R = Pilha(620, 190, '#8f5f31', 1.4, None, 70+i); R.camada(ret(-10, -10, 640, 210), ('#8f5f31', '#84572c')[i % 2], 'madeira', b=2, sombra=0); R.camada(ret(30, 24, 560, 142, 5), '#3a2415', 'madeira', b=6, alt=0, sombra=0)
        r = random.Random(i); ch = list(t)+[SIM[(i*3+j) % 11] for j in range(9-len(t))]; r.shuffle(ch); x = 42
        for j, c in enumerate(ch): w_ = (54, 62, 58, 66)[(i+j) % 4]; m = (i+j) % 3 == 1; bloco(R, x, 36, w_-4, 118, c, '#c9ccce' if m else (MAD, '#cf9e63')[j % 2], 'metal' if m else 'madeira', V if c in t else K, j, 7, .6); x += w_
        salva(R, f'ato-{i+1}.webp', 82)
def carimbo():
    R = Pilha(320, 320, PAP, 1.2, None, 12, True); imprime(R, estrela(160, 160, 150, 136, 28, '#000'), V, falha=1.3); imprime(R, anel(160, 160, 120, '#000', 4), PAP, falha=.4); imprime(R, L('✓' if ord('✓') in _F['zilla'].getBestCmap() else '&', 160, 160, 130), PAP, falha=.4) if False else imprime(R, tr([(104, 164, 1), (146, 206, 1), (220, 116, 1)], 26), PAP, falha=.4); salva(R, 'carimbo.webp', 86, True)

# ---------- objetos da mesa ----------
def _mesa(nome, f):
    R = Pilha(200, 200, PAP, 1.8, None, 21, True); f(R); salva(R, f'mesa/{nome}.webp', 86, True)
def mesa():
    def oficina(R):
        R.camada(ret(18, 138, 166, 14, 2)+ret(18, 62, 12, 90, 2), '#9fa4a8', 'metal', alt=6, b=4); R.camada(ret(158, 74, 12, 76, 2), '#7d8286', 'metal', alt=6, b=4); R.camada(el(184, 112, 9, 13), '#c79f58', 'metal', alt=6, b=6); [bloco(R, 32+i*42, 74, 39, 62, c, (MAD, '#c9ccce', '#cf9e63')[i], ('madeira', 'metal', 'madeira')[i], (K, K, V)[i], i, 5, .66) for i, c in enumerate('LER')]
    def revisao(R):
        R.camada(g(ret(-62, -80, 124, 160, 1), 92, 100, 1, -5), '#fffaf0', 'liso', alt=6, b=2); T = lambda m: g(m, 92, 100, 1, -5); imprime(R, T(''.join(ret(-48, -62+i*15, 96 if i % 3 else 74, 5) for i in range(9))), K, falha=.3); imprime(R, T(anel(-10, -30, 30, '#000', 4, 11)+tr([(20, 24, 1), (34, 38, 1), (52, 8, 1)], 7)), V, falha=.2); R.camada(g(ret(-58, -7, 104, 14, 2)+Z([(46, -7), (74, 0), (46, 7)], 2), 140, 138, 1, -128), '#b3241d', 'lata', alt=7, b=5)
    def diario(R):
        R.camada(ret(34, 20, 138, 164, 4), '#f5ecd9', 'liso', alt=8, b=2); R.camada(ret(26, 16, 138, 164, 5), '#2b2320', 'lata', alt=6, b=5, gasto=.2); R.camada(ret(26, 16, 26, 164, 4), '#a3211c', 'lata', alt=1, b=4); R.camada(ret(66, 48, 84, 50, 2), '#f5ecd9', 'liso', alt=2, b=2); imprime(R, palavra('Aa', 108, 84, 26), K, falha=.3); R.camada('<path d="M128 180h16v18l-8 -7l-8 7Z"/>', '#a3211c', 'lata', alt=3, b=2)
    def conquistas(R):
        R.camada(Z([(64, 100), (92, 110), (76, 190), (62, 172), (40, 178)], 2)+Z([(136, 100), (108, 110), (124, 190), (138, 172), (160, 178)], 2), '#a3211c', 'lata', alt=5, b=3); R.camada(estrela(100, 82, 72, 62, 18), '#c79f58', 'metal', alt=7, b=8); R.camada(el(100, 82, 48), '#f5ecd9', 'liso', alt=1, b=3); R.camada(L('L', 100, 82, 54), K, 'lata', alt=2, b=3)
    def diagnostico(R):
        [bloco(R, 22+i*54, 40+j*60, 50, 56, 'AOMTHX'[i+j*3], (MAD, '#c9ccce', '#cf9e63')[(i+j) % 3], ('madeira', 'metal', 'madeira')[(i+j) % 3], K, i+j, 5, .62) for i in range(3) for j in range(2)]; R.camada(tr([(134, 134, 1), (176, 178, 1)], 17), '#8a5a2e', 'madeira', alt=8, b=8); R.camada(anel(100, 98, 46, '#000', 11), '#c79f58', 'metal', alt=8, b=5); R.camada(L('O', 100, 98, 62), V, 'lata', alt=2, b=3)
    def certificado(R):
        papel(R, 20, 28, 160, 124, PAP, 7, 3); imprime(R, '<path fill="none" stroke="#000" stroke-width="5" d="M29 37H171V143H29Z"/>', V, falha=.4); imprime(R, '<path fill="none" stroke="#000" stroke-width="1.6" d="M36 44H164V136H36Z"/>', K, falha=.3); imprime(R, palavra('LYR', 100, 76, 22, esp=4)+ret(56, 88, 88, 4)+ret(66, 99, 68, 4)+ret(50, 120, 46, 2.5), K, falha=.3); R.camada(Z([(124, 140), (138, 140), (134, 184), (126, 174), (116, 180)], 2)+Z([(138, 140), (152, 140), (160, 180), (150, 174), (142, 184)], 2), '#a3211c', 'lata', alt=4, b=2); R.camada(estrela(138, 128, 25, 21, 16), '#c79f58', 'metal', alt=5, b=5)
    def prensa(R):
        R.camada(ret(30, 168, 140, 16, 3), '#2b2724', 'lata', alt=6, b=5); R.camada(ret(38, 36, 18, 136, 3)+ret(144, 36, 18, 136, 3), '#2b2724', 'lata', alt=6, b=6); R.camada(F([(30, 22, 1), (100, 10), (170, 22, 1), (170, 46, 1), (100, 40), (30, 46, 1)], '#000'), '#2b2724', 'lata', alt=6, b=7); R.camada(ret(93, 40, 14, 44, 3), '#c79f58', 'metal', alt=5, b=6); R.camada(tr([(100, 58, 1), (184, 70, 1)], 9), '#9fa4a8', 'metal', alt=7, b=4); R.camada(el(184, 70, 11), '#a3211c', 'lata', alt=7, b=9); R.camada(ret(56, 82, 88, 18, 3), '#9fa4a8', 'metal', alt=6, b=5); R.camada(ret(48, 142, 104, 14, 2), '#8a5a2e', 'madeira', alt=4, b=4); [bloco(R, 62+i*26, 118, 24, 24, c, MAD, 'madeira', (K, V, K)[i], i, 3, .62, espelho=True) for i, c in enumerate('PLN')]
    for f in (oficina, revisao, diario, conquistas, diagnostico, certificado, prensa): _mesa(f.__name__, f)

# ---------- selos: clichês de madeira ou metal com um desenho em relevo ----------
def selos():
    def um(nome, n, des):
        R = Pilha(160, 160, '#fff', 1.8, (-60, -60, 120, 120), n, True); m = n % 2; bloco(R, -54, -54, 108, 108, None, '#cdd0d2' if m else '#cf9e63', 'metal' if m else 'madeira', seed=n, alt=4); pr = lambda s, cor=K: R.camada(s, cor, 'lata', alt=1.8, b=2.2, gasto=0); pr(f'<path fill-rule="evenodd" d="M-48 -48H48V48H-48ZM-44 -44V44H44V-44Z"/>', V); des(pr); salva(R, f'selos/{nome}.webp', 86, True)
    um('primeira', 0, lambda p: (p(L('1', -4, 0, 62)), p(estrela(28, -26, 11, 5), V)))
    um('ato-1', 1, lambda p: (p(L('A', -16, 2, 52)), p(L('a', 24, 10, 36), V)))
    um('ato-2', 2, lambda p: (p(''.join(ret(-34, -28+i*18, (68, 48, 60, 36)[i], 9) for i in range(4))), p(ret(20, 26, 14, 9), V)))
    um('ato-3', 3, lambda p: (p(ret(-26, -35, 52, 70, 2)), p(ret(-18, -26, 36, 13), PAP), p(''.join(ret(-18, -6+i*9, 36 if i < 3 else 22, 4) for i in range(4)), PAP)))
    um('ato-4', 4, lambda p: (p(ret(-36, -28, 62, 62)), p(ret(-30, -22, 50, 50), PAP), p(ret(-24, -16, 38, 9)+''.join(ret(-24, 0+i*8, 38, 3.5) for i in range(3))), p(Z([(18, -36), (38, -36), (38, 6), (28, -4), (18, 6)], 2), V)))
    um('cacador', 5, lambda p: (p(el(-9, -9, 25)), p(el(-9, -9, 17), PAP), p(L('ã', -9, -9, 22), V), p(tr([(11, 11, 1), (33, 33, 1)], 10))))
    um('provas', 6, lambda p: (p(tr([(-10, -28, 1), (-34, 0, 1), (-10, 28, 1)], 9)+tr([(10, -28, 1), (34, 0, 1), (10, 28, 1)], 9)), p(el(0, 0, 7), V)))
    um('transferir', 7, lambda p: (p(ret(-37, -28, 28, 56, 1)), p(L('X', -23, 0, 22), PAP), p(Z([(-4, -6), (10, -6), (10, -16), (26, 0), (10, 16), (10, 6), (-4, 6)], 2), V), p(ret(30, -28, 8, 56, 1))))
    um('calibrado', 8, lambda p: (p(ret(-3.5, -32, 7, 60)+Z([(-18, 36), (18, 36), (10, 26), (-10, 26)], 2)+ret(-36, -34, 72, 7)), p(F([(-44, -6, 1), (-18, -6, 1), (-24, 8), (-38, 8)], '#000')+F([(18, -6, 1), (44, -6, 1), (38, 8), (24, 8)], '#000'), V), p(tr([(-34, -30, 1), (-42, -8, 1)], 2)+tr([(-34, -30, 1), (-20, -8, 1)], 2)+tr([(34, -30, 1), (42, -8, 1)], 2)+tr([(34, -30, 1), (20, -8, 1)], 2))))
    um('revisao', 9, lambda p: (p(arc(0, 0, 27, -50, 210, 9)), p(Z([(4, -40), (28, -24), (4, -10)], 2), V), p(el(0, 0, 6))))
    um('sequencia', 10, lambda p: [(p(ret(-37+i*26, -18, 22, 40, 1), (K, K, V)[i]), p(L('123'[i], -26+i*26, 2, 20), PAP)) for i in range(3)])
    um('projeto', 11, lambda p: (p(ret(-30, -38, 60, 76, 1)), p(ret(-24, -32, 48, 12), V), p(ret(-24, -15, 24, 22)+''.join(ret(4, -14+i*8, 20, 4) for i in range(3))+''.join(ret(-24, 12+i*8, 48 if i < 2 else 30, 4) for i in range(3)), PAP)))
    um('oficina', 12, lambda p: (p(ret(-36, 20, 72, 9)+ret(-36, -24, 9, 52)), p(ret(-24, -18, 24, 35)), p(ret(3, -18, 24, 35), V), p(L('A', -12, 0, 19)+L('B', 15, 0, 19), PAP)))

def marcas():
    R = Pilha(512, 512, PAP, 1, (0, 0, 200, 200), 6); papel(R, -10, -10, 220, 220, PAP, 0, 3); avelira(R, 205, 372, 1.); imprime(R, '<path fill="none" stroke="#000" stroke-width="11" d="M6 6H194V194H6Z"/>', V); a, _ = R.fim()
    for n, t in (('icone-512', 512), ('icone-192', 192), ('apple-touch-icon', 180), ('favicon-32', 32)): Image.fromarray((a*255+.5).astype(np.uint8)).resize((t, t), Image.LANCZOS).save(IMG/f'{n}.png', optimize=True)
def og():
    R = Pilha(1200, 630, MAD2, 1, None, 3); bancada(R, 1200, 630); R.camada(ret(-20, 14, 690, 602, 6), '#3a2415', 'madeira', b=8, alt=7); fileira(R, 6, 660, 30, 41, 1.5); fileira(R, 6, 660, 505, 44, 1.5); papel(R, 26, 146, 628, 340, PAP, 10, 2); imprime(R, '<path fill="none" stroke="#000" stroke-width="6" d="M40 160H640V472H40Z"/>', V); imprime(R, palavra('LYREBIRD', 340, 262, 62, esp=5), K); imprime(R, palavra('NLP E TEXT MINING', 340, 322, 27, f='zilla', esp=3), V); imprime(R, palavra('12 mundos, 36 missões, grátis', 340, 372, 22, f='zilla', esp=1)+palavra('yucavalcante.com/lyrebird-nlp', 340, 424, 19, f='zilla', esp=1), K, falha=.4)
    papel(R, 704, 20, 470, 590, PAP, 12, 4); imprime(R, '<path fill="none" stroke="#000" stroke-width="6" d="M720 36H1158V594H720Z"/>', V); imprime(R, '<path fill="none" stroke="#000" stroke-width="2" d="M730 46H1148V584H730Z"/>', K); avelira(R, 874, 556, .74); imprime(R, ret(744, 557, 390, 5), K); Image.fromarray((R.fim()[0]*255+.5).astype(np.uint8)).save(IMG/'og.jpg', quality=86, optimize=True)
def gravura(a):
    n, e = a; salva({'pronto': pronto, 'traco': forma, 'tracejado': gaveta}[e](n), f'cena-{n:02d}-{e}.webp', 80)
TUDO = dict(heroi=heroi, heroi_cel=heroi_cel, cartaz=cartaz, logo=logo, bichos=bichos, retratos=retratos, texturas=texturas, atos=atos, carimbo=carimbo, mesa=mesa, selos=selos, marcas=marcas, og=og)
def faz(t): return gravura(t) if isinstance(t, tuple) else TUDO[t]()
if __name__ == '__main__':
    ped = [a for a in sys.argv[1:] if a != 'cenas'] or ([] if 'cenas' in sys.argv else list(TUDO)); ped += [(n, e) for n in range(1, 13) for e in ('pronto', 'traco', 'tracejado')] if len(sys.argv) < 2 or 'cenas' in sys.argv else []
    with ProcessPoolExecutor(4) as ex: list(ex.map(faz, ped))

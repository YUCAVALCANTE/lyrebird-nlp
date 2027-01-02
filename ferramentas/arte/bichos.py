from pilha import *
from fontTools.ttLib import TTFont; from fontTools.pens.svgPathPen import SVGPathPen; from fontTools.pens.boundsPen import BoundsPen
from pathlib import Path; from functools import lru_cache
K, V, OC, PAP, MAD, MAD2, MET = '#1e1a18', '#b3241d', '#b8772c', '#f5ecd9', '#c08d50', '#8a5a2e', '#a9adb0'
_F = {k: TTFont(Path(__file__).parent/'fontes'/f) for k, f in (('alfa','AlfaSlabOne.ttf'),('zilla','ZillaSlabwght700.ttf'),('ital','ZillaSlabitalwght1700.ttf'))}
@lru_cache(None)
def _gl(ch, f):
    t = _F[f]; gs = t.getGlyphSet(); n = t.getBestCmap()[ord(ch)]; p = SVGPathPen(gs); gs[n].draw(p); b = BoundsPen(gs); gs[n].draw(b); return p.getCommands(), b.bounds, gs[n].width, t['head'].unitsPerEm
def L(ch, x, y, h, r=0, c='#000', f='alfa', ex=1., espelho=False):
    """Uma letra como peça: centro em (x, y), altura h do próprio desenho, girada r graus."""
    p, (x0, y0, x1, y1), _, _ = _gl(ch, f); e = h/(y1-y0); sx = -1 if espelho else 1; return f'<g transform="translate({x:.1f} {y:.1f}) rotate({r:.1f}) scale({e*ex*sx:.4f} {-e:.4f}) translate({-(x0+x1)/2} {-(y0+y1)/2})"><path d="{p}" fill="{c}"/></g>'
def palavra(t, x, y, h, c='#000', f='alfa', esp=0, a='middle'):
    """Linha composta; h = altura da maiúscula; y = linha de base."""
    _, (_, b0, _, b1), _, _ = _gl('H', f); e = h/(b1-b0); ws = [(_gl(q, f)[2]*e+esp if q != ' ' else h*.42) for q in t]; X = x-(sum(ws)-esp)/2 if a == 'middle' else x; s = ''
    for q, w in zip(t, ws):
        if q != ' ': s += f'<path d="{_gl(q, f)[0]}" fill="{c}" transform="translate({X:.1f} {y:.1f}) scale({e:.4f} {-e:.4f})"/>'
        X += w
    return s
def imprime(R, svg, cor=K, f=1., falha=1., seed=0):
    """Tinta de tipografia: falhas miúdas, beirada mais carregada e o papel afundado pela pressão."""
    if hasattr(R, 'itens'): R.itens.append((svg, cor, f)); return R
    J = R._janela(svg, 8*R.k)
    if J is None: return R
    m = R._rj(svg, J)[..., 3]; k = R.k; r = np.random.default_rng(seed+R.n); R.n += 1; oy, ox = (int(v) for v in r.integers(0, 400, 2)); jj = slice(J[0].start+oy, J[0].stop+oy), slice(J[1].start+ox, J[1].stop+ox); gr, gl = R.gr[jj], R.gl[jj]
    pts = nd.gaussian_filter(r.random(m.shape).astype(np.float32), .55*k); pts = (pts-pts.mean())/pts.std(); a = m*(1-falha*.85*suave(1.65-gl*2.2, 2.5-gl*2.2, pts))*(1-falha*.16*suave(-.1, .45, gr+gl*.6)); D = np.clip(nd.distance_transform_edt(m > .5)/(1.5*k), 0, 1); a = a*(.90+.10*(1-D)); b = nd.gaussian_filter(m, .9*k); gy, gx = np.gradient(b); l = np.clip(-(gx*.5+gy*.85)*k*.55, -.16, .16)
    c = R.c[J]*(1+l*(1-m*.6))[..., None]; t = hexa(cor); R.c[J] = np.clip(c*(1-a*f)[..., None]+(t*(1. if cor == PAP else .94+.12*(c.mean(-1, keepdims=True)-.8)))*(a*f)[..., None], 0, 1).astype(np.float32); R.A[J] = np.maximum(R.A[J], a*f); return R
def papel(R, x, y, w, h, cor=PAP, alt=7, seed=1):
    R.camada(ret(x, y, w, h, 1), cor, 'liso', alt=alt, b=2); r = random.Random(seed); R.camada(''.join(tr([(a, b), (a+r.uniform(-9,9), b+r.uniform(-6,6)), (a+r.uniform(-14,14), b+r.uniform(-9,9))], .8) for a, b in ((x+8+r.random()*(w-16), y+8+r.random()*(h-16)) for _ in range(int(w*h/4200)))), '#dccfb4', 'liso', alt=0, b=1, sombra=0)
def bloco(R, x, y, w, h, ch=None, cor=MAD, mat='madeira', tinta=K, seed=1, alt=8, fh=.70, rot=0, desenho=None, espelho=False):
    """Tipo de madeira ou metal visto de cima, com a letra em relevo e entintada."""
    gx = lambda m: g(m, x+w/2, y+h/2, 1, rot); R.camada(gx(ret(-w/2, -h/2, w, h, 3)), cor, mat, alt=alt, b=5, veio=90*(seed % 2)+rot); 
    if ch: q = _gl(ch, 'alfa')[1]; fh = min(fh, .80*w/h*(q[3]-q[1])/(q[2]-q[0]))
    s = L(ch, 0, 0, h*fh, espelho=espelho) if ch else desenho
    if s: R.camada(gx(s), tinta, 'lata', alt=2.2, b=2.6, gasto=0)
def _pen(pol, passo, ch, seed, h0, dire, c='#000', f='alfa', margem=3):
    """Espalha uma letra como pena dentro de uma forma; dire(x, y) dá o ângulo."""
    r = random.Random(seed); return ''.join(L(ch if isinstance(ch, str) and len(ch) == 1 else r.choice(ch), x, y, h0*r.uniform(.9, 1.1), dire(x, y)+r.uniform(-7, 7), c, f) for x, y in dentro(pol, passo, seed, margem, .10))
def avelira(R, x, y, e=1., humor='normal'):
    """Lyrebird de perfil para a esquerda, cauda erguida em forma de lira. Pés em y=0; altura 560."""
    I = lambda m, cor=K, **k: imprime(R, g(m, x, y, e), cor, **k)
    # cauda: duas penas largas em S (a lira) e doze filamentos compostos com letras
    cx, cy, inc = 60, -164, 17; I0 = I; I = lambda m, cor=K, **k: I0(g(m, cx, cy, 1, inc), cor, **k); fil = ''
    for i, a in enumerate(np.linspace(-17, 17, 7)):
        t = math.radians(a); C_ = 330-abs(a)*4.5; q = [(math.sin(t)*l, -math.cos(t)*l) for l in (20, C_*.35, C_*.7, C_)]; P_ = ao_longo(q, 13); fil += tr(q, 1.6)
        fil += ''.join(L('liravesom'[(k*2+i) % 9], u, v, 14-k*.17, z+90, f='ital') for k, (u, v, z) in enumerate(P_) if k > (7 if i % 2 else 4))
    I(fil, K)
    for sg in (-1, 1):
        q = P([(8,6),(42,-58),(98,-138),(128,-228),(108,-310),(96,-364),(124,-410),(176,-412),(198,-376)], sg); Q = ao_longo(q, 5); n = len(Q); lar = lambda t: 3.5+22.5*suave(.02, .62, t) if t < .70 else 25.5*max(0, 1-((t-.70)/.30)**2.0)+.5
        lado = lambda i0, i1, f=1., s0=-1, s1=1: '<path fill="#000" d="'+d([(u-math.sin(math.radians(z))*lar(i/(n-1))*s1*f, v+math.cos(math.radians(z))*lar(i/(n-1))*s1*f) for i, (u, v, z) in list(enumerate(Q))[i0:i1]]+[(u-math.sin(math.radians(z))*lar(i/(n-1))*s0*f, v+math.cos(math.radians(z))*lar(i/(n-1))*s0*f) for i, (u, v, z) in list(enumerate(Q))[i0:i1]][::-1], True)+'"/>'
        co = int(n*.80); I(lado(0, co+1), OC); I(lado(co, n), K); den = -sg  # janelas claras do lado de dentro, como na pena de verdade
        I(''.join(L('(', u-math.sin(math.radians(z))*lar(i/(n-1))*den*.42, v+math.cos(math.radians(z))*lar(i/(n-1))*den*.42, lar(i/(n-1))*1.02, z+(0 if den > 0 else 180)*0, ex=1.0) for i, (u, v, z) in enumerate(Q) if 8 < i < co-1 and i % 4 == 0), K); I(tr([(u, v) for u, v, _ in Q[:co:6]]+[Q[co][:2]], 3), K)
    I = I0
    # corpo
    cor = [(-150,-262),(-128,-286),(-94,-290),(-66,-270),(-54,-236),(-14,-212),(50,-196),(92,-172),(84,-132),(44,-100),(-14,-88),(-70,-104),(-104,-146),(-112,-200),(-126,-236)]
    # pernas fortes e pés de quatro dedos
    for dx in (-40, 24): I(F([(dx-20,-108),(dx+22,-112),(dx+16,-70),(dx+3,-56),(dx-10,-70)], '#000')+afina([(dx+2,-62),(dx+12,-36),(dx+4,-10)], 11, 8.5, '#000', 8.5)+''.join(afina([(dx+4,-10),(dx+4+u*.55,-9),(dx+4+u,1)], 8, 3, '#000', 6) for u in (-46,-32,-14,30)), K)
    I(F(cor, '#000'), PAP, falha=0); I(F(cor, '#000'), PAP, falha=0); I(F(cor, '#000'), OC); pol = poli(cor); asa = [(-74,-222),(-30,-218),(34,-186),(98,-138),(70,-126),(10,-128),(-44,-148),(-76,-184)]
    I(_pen(pol.difference(poli(asa).buffer(4)), 17, ',', 3, 17, lambda a, b: -50 if a < -90 else -72, f='alfa', margem=7), K)
    I(F(asa, '#000'), K); I(''.join(L(')', -58+i*21, -188+i*7.2+j*18, 20, 62, f='alfa') for j in range(2) for i in range(6-j) if poli(asa).buffer(-8).contains(Point(-58+i*21, -188+i*7.2+j*18))), OC, falha=.4); I(''.join(tr([(8+i*13,-133-i*1.0),(52+i*9,-139+i*2),(84+i*1,-139+i*.6)], 2.4) for i in range(1)), OC)
    # bico: fechado, cantando (feliz) ou baixo (preocupa)
    if humor == 'feliz':
        I(afina([(-146,-275),(-166,-280),(-185,-283)], 14, 2, '#000', 9), K); I(afina([(-144,-263),(-160,-259),(-175,-251)], 10, 2, '#000', 7), K)
    else: I(afina([(-146,-271),(-164,-269),(-182,-264)], 17, 2.5, '#000', 11), K)
    topete = [(-152,-268),(-140,-284),(-112,-297),(-84,-294),(-58,-276),(-78,-276),(-104,-282),(-128,-276)]
    if humor == 'preocupa': topete = [(-152,-268),(-142,-282),(-122,-292),(-104,-314),(-96,-296),(-78,-316),(-76,-292),(-54,-302),(-62,-276),(-104,-282),(-128,-276)]
    I(F(topete, '#000'), K)
    if humor in ('pisca', 'feliz'):
        I(el(-122,-268,14.5), PAP, falha=.1); s1 = -1 if humor == 'feliz' else 1; I(tr([(-134,-267-s1*3),(-122,-267+s1*5),(-110,-267-s1*3)], 5), K, falha=0)
    else:
        I(el(-122,-268,14.5), PAP, falha=.1); I(anel(-122,-268,13,'#000',4.5), K, falha=.2); I(el(-122,-266 if humor == 'preocupa' else -268,6.4), K, falha=0); I(el(-124,-270.5,2), PAP, falha=0)
        if humor == 'preocupa': I(tr([(-138,-279),(-122,-288),(-106,-291)], 6), K, falha=0)
    if humor != 'feliz': I(tr([(-146,-264),(-160,-264),(-172,-263)], 2), PAP, falha=0)
    return R
def coruja(R, x, y, e=1.):
    """Dona Caixa-Alta: coruja de frente feita só de maiúsculas. Altura 400, base 0."""
    I = lambda m, cor=K, **k: imprime(R, g(m, x, y, e), cor, **k)
    corpo = [(-78,-330),(0,-346),(78,-330),(120,-230),(122,-120),(76,-34),(0,-14),(-76,-34),(-122,-120),(-120,-230)]; I(F(corpo, '#000'), OC)
    for j, y_ in enumerate(range(-196, -40, 25)):
        w = [58, 66, 68, 62, 50, 34, 20][j]; n = max(2, round(w*2/23)); I(''.join(L('V', -w+(i+.5)*2*w/n, y_, 19) for i in range(n)), K)
    for sg in (-1, 1):
        a = P([(72,-262),(116,-236),(134,-160),(122,-80),(90,-34,1),(78,-90),(68,-170)], sg); I(F(a, '#000'), K); I(''.join(L('U', sg*(98-abs(j-2)*1.5-(j > 4)*6), -216+j*27, 20, sg*-8) for j in range(6)), OC, falha=.4)
        I(L('A', sg*66, -352, 62, sg*20), K); I(''.join(L('I', sg*(26+u), -13, 30, sg*u*.8) for u in (0, 15, 30)), K)
    I(el(-44,-286,47)+el(44,-286,47), PAP, falha=.12)
    for sg in (-1, 1): I(L('O', sg*44, -286, 86, ex=1.02, f='zilla'), K); I(el(sg*44, -286, 17), V, falha=.2); I(el(sg*44, -286, 9), K, falha=0); I(el(sg*44-4,-290,3.4), PAP, falha=0)
    I(L('V', 0, -254, 46, ex=.8), V); I(tr([(-86,-338),(-44,-344),(0,-318),(44,-344),(86,-338)], 9), K); return R
def tatu(R, x, y, e=1.):
    """Bento: tatu-galinha de perfil para a esquerda. 420 x 230, base 0."""
    I = lambda m, cor=K, **k: imprime(R, g(m, x, y, e), cor, **k)
    I(afina([(120,-86),(182,-62),(224,-22),(262,-8)], 44, 5, '#000', 23), OC); I(''.join(L('I', u, v, 34-i*3.3, z, ex=.62) for i, (u, v, z) in enumerate(ao_longo([(136,-80),(182,-62),(224,-22),(250,-11)], 15))), K)
    for dx, q in ((-70,0),(74,1)): I(F([(dx-22,-66),(dx+24,-66),(dx+18,-24),(dx+22,1,1),(dx-26,1,1),(dx-16,-24)], '#000'), K); I(''.join(el(dx-20+i*12,-3,3.4,5) for i in range(4)), PAP, falha=0)
    c = [(-128,-40),(-122,-112),(-78,-168),(0,-192),(82,-172),(134,-114),(142,-46),(90,-34),(0,-30),(-86,-32)]; I(F(c, '#000'), OC); pol = poli(c)
    I(''.join(L('H' if j % 2 else 'N', X_, Y_, 15) for j, X_ in enumerate((-104,-86,-68)) for Y_ in range(-160, -36, 19) if pol.buffer(-9).contains(Point(X_, Y_))), K)
    for i, X_ in enumerate(np.linspace(-46, 46, 7)): t = LineString([(X_, -220), (X_+(X_*.10), 0)]).intersection(pol); (a, b), (a2, b2) = t.coords[0], t.coords[-1]; I(tr([(a, b+3), ((a+a2)/2+X_*.10, (b+b2)/2), (a2, b2-3)], 5, ponta='butt'), K if i % 2 == 0 else V); 
    I(''.join(L('H' if j % 2 else 'N', X_, Y_, 15) for j, X_ in enumerate((66,84,102,120)) for Y_ in range(-162, -40, 19) if pol.buffer(-9).contains(Point(X_, Y_))), K)
    I(F([(-118,-104),(-150,-122),(-186,-104),(-222,-64),(-240,-50),(-230,-40),(-190,-42),(-146,-46),(-120,-60)], '#000'), OC); I(F([(-124,-112),(-150,-122),(-178,-108),(-186,-84),(-160,-72),(-132,-80)], '#000'), K, f=.92); I(''.join(L('X', a, b, 10) for a, b in ((-140,-100),(-154,-108),(-150,-90),(-166,-94))), OC, falha=.3)
    for dx, r in ((-119,14),(-153,-14)): I(g(F([(-8,6),(-12,-22),(0,-52),(12,-22),(8,6)], '#000'), dx, -110, 1, r), K); I(g(F([(-3.5,-2),(-6,-22),(0,-38),(6,-22),(3.5,-2)], '#000'), dx, -110, 1, r), V, falha=.3)
    I(el(-196,-78,8.500), PAP, falha=0); I(el(-197,-77,5.4), K, falha=0); I(el(-238,-49,6.500,5.500), K); I(tr([(-226,-46),(-208,-48),(-192,-54)], 2.8), K, falha=.2); return R
def carta(R, x, y, w, h, seed=1, n=7, r_=0):
    R.camada(g(ret(-w/2,-h/2,w,h,1), x, y, 1, r_), '#fffaf0', 'liso', alt=4, b=2); q = random.Random(seed); R.tinta(g(''.join(ret(-w/2+9, -h/2+13+i*(h-20)/n, (w-18)*(q.uniform(.5,1)), 2.6, 0, '#4c443f') for i in range(n)), x, y, 1, r_))
def ic(R, n):
    """Desenhos gravados em bloco: raio útil 40; preto e vermelho em relevo."""
    pr = lambda m, cor=K: R.camada(m, cor, 'lata', alt=1.8, b=2.2, gasto=0)
    if n == 1: pr(''.join(ret(-40+i*28,-40+j*28,24,24,2) for i in range(3) for j in range(3))); pr(''.join(L('AEOTMIXHV'[i+j*3], -28+i*28, -28+j*28, 13) for i in range(3) for j in range(3)), PAP)
    if n == 2: pr(ret(-46,20,92,10,2)+ret(-46,-24,8,46,2)); pr(''.join(ret(-34+i*27,-17,24,35,2) for i in range(3)), PAP); pr(L('A',-22,1,18)+L('I',5,1,20)); pr(L('O',32,1,20), V)
    if n == 3: pr(''.join(ret(-38+i*20, 32-h_, 15, h_, 1) for i, h_ in enumerate((66,46,30,18)) if i)); pr(ret(-38,-34,15,66,1), V); pr(ret(-42,34,84,5,1))
    if n == 4: pr(ret(-3.5,-32,7,62,1)+Z([(-18,36),(18,36),(10,26),(-10,26)])+ret(-36,-34,72,6,1)+tr([(-33,-30),(-33,-8)], 2.6)+tr([(33,-30),(33,-8)], 2.6)); pr(F([(-46,-8,1),(-20,-8,1),(-26,6),(-40,6)], '#000')+F([(20,-8,1),(46,-8,1),(40,6),(26,6)], '#000'), V)
    if n == 5: pr(ret(-26,-42,52,36,2)); pr(tr([(-24,-39),(0,-20),(24,-39)], 3.4), PAP); pr(''.join(ret(-41+i*29,24,24,16,2) for i in range(3))); pr(tr([(0,0),(0,14)], 6)+Z([(-9,11),(9,11),(0,21)]), V)
    if n == 6:
        for sg, cor in ((-1, K), (1, V)): pr(el(sg*21,0,20), cor); pr(el(sg*21-7,-5,3)+el(sg*21+7,-5,3)+tr([(sg*21-9,7+(4 if sg > 0 else -1)),(sg*21,7+(-3 if sg > 0 else 4)),(sg*21+9,7+(4 if sg > 0 else -1))], 3.4), PAP)
    if n == 7: pr(ret(-41,-28,82,58,5)); pr(el(-20,-8,9)+F([(-36,20),(-32,8),(-20,4),(-8,8),(-4,20)], '#000')+ret(6,-14,27,6,1), PAP); pr(ret(6,0,27,14,1), V)
    if n == 8: pr(ret(-38,-40,76,80,3)); pr(''.join(ret(-32,-34+i*24,64,20,1) for i in range(3)), PAP); pr(''.join(el(0,-24+i*24,4.6) for i in range(3)), V)
    if n == 9: pr(tr([(-26,20),(22,28)], 4)+tr([(-26,20),(8,-26)], 4)); pr(el(8,-26,14)+el(24,26,14)); pr(el(-26,18,15), V)
    if n == 10: pr(ret(-44,-15,20,30,2)+ret(24,-15,20,30,2)); pr(ret(-20,-24,40,48,2), V); pr(L('?',0,0,32), PAP)
    if n == 11: pr(ret(-32,-42,64,84,2)); pr(ret(-20,-42,3,84,0)+ret(17,-42,3,84,0), V); pr(''.join(ret(-13,-32+i*11,26 if i % 3 != 2 else 16,5,0) for i in range(6)), PAP)
    if n == 12: pr(ret(-36,-42,72,84,2)); pr(ret(-29,-22,28,26,0)+''.join(ret(5,-22+i*9,24,4.500,0) for i in range(3))+''.join(ret(-29,12+i*9,58 if i < 2 else 36,4.500,0) for i in range(3)), PAP); pr(ret(-29,-36,58,9,0), V)
    return R

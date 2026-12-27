"""Fleurs, herbes et fougères."""
from petites import *
from lot1 import herbe
VE, VT, VF = '#9ccc55', '#b8e066', '#7cb552'
def V3(v, *l): return [(i, n, [v, *c]) for i, n, c in l]


def basales(m, g, l, n, R, L, w, sp='lance', dresse=1., tombe=1., pli=.3, ec=.6, seg=4):
    N = max(3, int(n * niv(l, 1, .65, .4, .22)))
    for i in range(N): a = i * 2.39996; r = R * np.sqrt((i + .5) / N); f = a + g.uniform(-ec, ec); e = dresse * g.uniform(.6, 1.4); m.lame([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(f), np.sin(f), e], [-np.cos(f) * e, -np.sin(f) * e, 1], L * g.uniform(.7, 1.15), w * g.uniform(.85, 1.1) * niv(l, 1, 1.25, 1.6, 2.2), 'zone_1', case(sp), niv(l, seg, 3, 2, 1), tombe * g.uniform(.6, 1.3), pli, None, g.random(), (0, .5), (.40, .85, 1), g.uniform(-.2, .2), haut_n=.35)
def feuilles_tige(m, g, l, P, n, L, w, sp='lance', t0=.12, t1=.8, monte=.8, tombe=.8, ph=0., pli=.3, dec=1.):
    n = int(np.ceil(n * niv(l, 1, .6, .3, 0)))
    for j in range(n): t = t0 + (t1 - t0) * (j + .5) / n; x = t * (len(P) - 1); i = min(int(x), len(P) - 2); p = P[i] + (P[i + 1] - P[i]) * (x - i); f = j * 2.4 + ph * 6; m.lame(p, [np.cos(f), np.sin(f), monte], [-np.cos(f) * monte, -np.sin(f) * monte, 1], L * (1 - .45 * t * dec) * g.uniform(.85, 1.1), w * (1 - .45 * t * dec) * niv(l, 1, 1.2, 1.5), 'zone_1', case(sp), niv(l, 3, 2, 1), tombe, pli, None, ph, (t * .7, t * .7 + .15), (.6, 1), haut_n=.3)


def tetes(l, g, m, n, R, h, dh=.25, pench=.25, rt=.35, courbe=.25, incl=.35, seg=6):
    """tiges et position des fleurs ; la plupart des fleurs regardent un peu vers l'avant"""
    N = max(1, int(np.ceil(n * niv(l, 1, .8, .55, .35))))
    for i in range(N):
        a = i * 2.39996 + .5; r = R * np.sqrt((i + (.0 if n < 4 else .3)) / max(n, 1)); p = np.array([np.cos(a) * r, np.sin(a) * r, 0.]); H = h * g.uniform(1 - dh, 1 + dh * .4); P, d = arc(p, [np.cos(a) * pench, np.sin(a) * pench, 1], H, g.uniform(-.1, courbe), niv(l, seg, 4, 3, 2)); ph = g.random(); tige(m, P, np.linspace(rt, rt * .7, len(P)), niv(l, 5, 4, 3), ph=ph, fl=(0, .8), ao=np.linspace(.5, 1, len(P))); yield i, P, unit(d + np.array([np.cos(a) * incl, np.sin(a) * incl - incl * .7, 0])), ph


def epi(m, g, l, P, ph, t0, n, taille, rayon, sp='petale_ondule', forme=lambda t: 1 - .75 * t, mat='zone_2', penche=.35, creux=.5, w=.9, tombe=.3, seg=2):
    """petites fleurs serrées en spirale autour du haut de la tige"""
    n = int(n * niv(l, 1, .5, .22, .10)); k = niv(l, 1, 1.4, 2., 2.8)
    for i in range(n): t = (i + .5) / n; x = (t0 + (1 - t0) * t) * (len(P) - 1); j = min(int(x), len(P) - 2); q = P[j] + (P[j + 1] - P[j]) * (x - j); f = i * 2.39996; e = forme(t); u = np.array([np.cos(f), np.sin(f), 0]); m.lame(q + u * rayon * e * .25, u + Z3 * penche * (.5 + t), Z3 - u * penche, taille * (.35 + .65 * e) * k * g.uniform(.85, 1.1), taille * w * (.35 + .65 * e) * k, mat, case(sp), niv(l, seg, 1), tombe, 0, None, ph, (.75, .85), (.62, 1), creux=creux, large=niv(l, 3, 2), haut_n=.15)
def boule(m, g, l, c, d, r, n, taille, ph, sp='petale_ondule', mat='zone_2', bas=-.2, creux=.3, w=1., tige_=False):
    """ombelle ou pompon : petites fleurs réparties sur une calotte"""
    n = int(n * niv(l, 1, .5, .25, .12)); k = niv(l, 1, 1.35, 1.9, 2.7); d = unit(d); A, B = repere(d); z = 1 - (np.arange(n) + .5) / n * (1 - bas); f = np.arange(n) * 2.39996
    for i in range(n): s = np.sqrt(1 - z[i] ** 2); u = A * np.cos(f[i]) * s + B * np.sin(f[i]) * s + d * z[i]; v = repere(u)[0]; v = v * np.cos(i * 1.7) + np.cross(u, v) * np.sin(i * 1.7); m.lame(c + u * r * g.uniform(.9, 1.05) - v * taille * k * .5, v, u, taille * k, taille * w * k, mat, case(sp), 1, .3, 0, None, ph, (.8, .85), .62 + .38 * np.clip(.5 + .6 * z[i], 0, 1) * np.ones(2), creux=creux, large=niv(l, 3, 2, 2)); m.parts[-1][1] = unit(m.parts[-1][1] * .3 + u * .7)
    if tige_ and l < 2:
        for i in range(0, n, 3): s = np.sqrt(1 - z[i] ** 2); u = A * np.cos(f[i]) * s + B * np.sin(f[i]) * s + d * z[i]; tige(m, [c, c + u * r * .95], .10, 3, fl=(.75, .8), ph=ph)


def coupe(m, g, l, p, d, r, ph, np_=6, w=.42, ouv=.93, sp='petale_ondule', rangs=2, mat='zone_2', tombe=-.30, creux=.75, serre=.03):
    """fleur en coupe : tulipe, crocus, rose, pivoine"""
    d = unit(d); a, b = repere(d); R_ = niv(l, rangs, max(1, rangs - 1), 1)
    for k in range(R_):
        o = ouv + serre * k; n = max(3, int(np_ * niv(l, 1, .85, .7, .6)))
        for i in range(n): f = (i + .5 * (k % 2)) * 2 * pi / n + k * .3; u = a * np.cos(f) + b * np.sin(f); m.lame(p + u * r * .10 * (1 - k / (rangs + 1)), u * np.cos(o * 1.5) + d * np.sin(o * 1.5), d * np.cos(o * 1.5) - u * np.sin(o * 1.5), r * (1 - .10 * k) * g.uniform(.95, 1.05), r * w * 2 * (1 - .14 * k), mat, case(sp), niv(l, 5, 3, 2, 1), tombe, 0, None, ph, (.8, .85), (.60, .85, 1), g.uniform(-.1, .1), creux)


def fl_(id, nom, var, fam='fleurs', mats=PL, **k):
    def d(f):
        @modele(id, nom, fam, var, mats, **k)
        def _(l, g): m = Plante(1); f(m, l, g); return m.fini()
    return d
def simple(id, nom, var, n=7, R=9, h=30, r=4, petales=(13, .28, 'petale_long'), coeur='disque_fin', rc=.25, ouv=.08, rangs=1, tombe=.25, rt=.35, bas=None, ft=None, incl=.45, serre=.25, pench=.22, creux=0., bombe=.45, dh=.25):
    @fl_(id, nom, var)
    def _(m, l, g):
        for i, P, d, ph in tetes(l, g, m, n, R, h, dh, pench, rt, incl=incl):
            fleur(m, g, P[-1], d, r * g.uniform(.88, 1.1), petales[0], petales[1], petales[2], coeur, rc, ouv, niv(l, rangs, max(1, rangs - 1), 1), tombe, l, ph=ph, fl=.8, serre=serre, creux=creux, bombe=bombe)
            if ft: feuilles_tige(m, g, l, P, ph=ph, **ft)
        if bas: basales(m, g, l, **bas)
LA = lambda n=22, R=12, L=13, w=9, sp='lance', **k: dict(n=n, R=R, L=L, w=w, sp=sp, **k)
FT = lambda n=4, L=8, w=6, sp='lance', **k: dict(n=n, L=L, w=w, sp=sp, **k)

simple('coquelicot', 'Coquelicots', V3(VE, ('rouge', 'Rouge', ['#f23a22', '#3a2f3a']), ('orange', 'Orange', ['#ff8a2a', '#3f3a2f']), ('rose', 'Rose', ['#ff9db4', '#4a3f4a'])), 7, 12, 42, 6.2, (4, .62, 'petale_ondule'), 'disque_plat', .16, .32, 2, .1, .28, LA(20, 11, 15, 11, 'persil'), FT(2, 9, 8, 'persil'), .3, .15, creux=.45)
simple('tournesol', 'Tournesols', V3(VE, ('jaune', 'Jaune', ['#ffc21f', '#8a5a2c']), ('rouge', 'Rouge brun', ['#c4512a', '#5a3424']), ('citron', 'Citron', ['#ffe45a', '#7c6a34'])), 3, 24, 165, 17, (24, .17, 'petale_pointu'), 'disque_gros', .50, .10, 2, .2, 1.5, None, FT(9, 34, 34, 'coeur', t0=.10, t1=.92, dec=.5, tombe=.9, monte=.5), .9, .12, bombe=.22, dh=.18)
simple('bleuet', 'Bleuets', V3(VE, ('bleu', 'Bleu', ['#4a78f5', '#5a3fae']), ('rose', 'Rose', ['#ff8ec4', '#a8407c']), ('blanc', 'Blanc', ['#ffffff', '#b9a6e8'])), 9, 11, 44, 3.4, (11, .40, 'petale_frange'), 'disque_plat', .24, .35, 2, .25, .2, LA(20, 10, 16, 5), FT(4, 9, 3.4), .35, .35, bombe=.9)
simple('cosmos', 'Cosmos', V3(VE, ('rose', 'Rose', ['#ff86c4', '#ffd02e']), ('blanc', 'Blanc', ['#ffffff', '#ffd02e']), ('magenta', 'Magenta', ['#d8328c', '#ffd02e']), ('soufre', 'Orange', ['#ff9a2a', '#ffc21f'])), 8, 14, 62, 5.4, (8, .44, 'petale_frange'), 'disque_plat', .17, .10, 1, .15, .25, None, FT(6, 12, 11, 'persil'), .5, dh=.35)
simple('souci', 'Soucis', V3(VE, ('orange', 'Orange', ['#ff8c1a', '#c95a12']), ('jaune', 'Jaune', ['#ffd21f', '#d88f12'])), 8, 11, 24, 3.6, (18, .22, 'petale_long'), 'disque_fin', .24, .06, 3, .2, .3, LA(24, 12, 11, 10, 'ovale'), FT(3, 7, 6, 'ovale'), .4, serre=.28)
simple('dahlia', 'Dahlias', V3(VF, ('rouge', 'Rouge', ['#d8243c', '#8a1428']), ('rose', 'Rose', ['#ff9cc0', '#ff6f9f']), ('orange', 'Orange', ['#ff8a3c', '#e2602a']), ('blanc', 'Blanc', ['#fffaf2', '#ffe9a8'])), 4, 13, 58, 7.2, (15, .26, 'petale_pointu'), 'disque_plat', .10, .02, 5, .1, .5, LA(16, 13, 22, 18, 'ovale'), FT(5, 15, 13, 'ovale'), .5, serre=.21, creux=.4)
simple('chrysantheme', 'Chrysanthèmes', V3(VF, ('jaune', 'Jaune', ['#ffd02a', '#f0a81a']), ('blanc', 'Blanc', ['#ffffff', '#fff0b0']), ('bronze', 'Bronze', ['#d6733a', '#a34a22']), ('mauve', 'Mauve', ['#c99cf0', '#9a62d0'])), 9, 12, 32, 4.4, (20, .16, 'petale_long'), None, .06, .05, 5, -.15, .35, LA(26, 13, 11, 10, 'charme'), FT(4, 8, 7, 'charme'), .35, serre=.24, creux=.4)
simple('anemone', 'Anémones', V3(VE, ('violet', 'Violet', ['#7a5cf0', '#2c2440']), ('rouge', 'Rouge', ['#ea2f45', '#2c2440']), ('blanc', 'Blanche', ['#ffffff', '#2f3a5a'])), 7, 9, 24, 4.2, (7, .46, 'petale_rond'), 'disque_fin', .20, .16, 2, .05, .3, LA(20, 10, 13, 13, 'persil'), None, .4, serre=.2, creux=.3, bombe=.8)
simple('bouton_or', 'Boutons d’or', V3(VE, ('jaune', 'Jaune', ['#ffe01a', '#e0b81a']),), 13, 13, 32, 1.9, (5, .60, 'petale_rond'), 'disque_plat', .24, .42, 1, 0, .16, LA(26, 13, 11, 11, 'persil'), FT(2, 5, 5, 'persil'), .2, creux=.5)
simple('oeillet', 'Œillets', V3('#a5cfa0', ('rose', 'Rose', ['#ff6fa8', '#d84a86']), ('rouge', 'Rouge', ['#e02a3c', '#a81c2c']), ('blanc', 'Blanc', ['#ffffff', '#f0d8e0'])), 9, 9, 30, 2.9, (7, .55, 'petale_frange'), None, .05, .22, 4, .1, .22, LA(40, 11, 15, 4, 'brin'), FT(4, 7, 2.5, 'brin'), .25, serre=.24, creux=.2)
simple('pissenlit', 'Pissenlits', V3(VE, ('jaune', 'Jaune', ['#ffd31a', '#f2b012']),), 6, 9, 15, 2.6, (22, .15, 'petale_long'), None, .05, .10, 4, .05, .22, LA(20, 6, 15, 9, 'fougere_dentee', dresse=.35), None, .15, serre=.28)
simple('gerbera', 'Gerberas', V3(VF, ('rouge', 'Rouge', ['#f0343a', '#4a2a24']), ('orange', 'Orange', ['#ff8f2a', '#ffcf3a']), ('rose', 'Rose', ['#ff86b8', '#ffe07a'])), 5, 8, 36, 5.4, (22, .18, 'petale_long'), 'disque_fin', .26, .06, 2, .12, .4, LA(16, 9, 20, 14, 'ovale', dresse=.6), None, .5, serre=.18)
simple('edelweiss', 'Edelweiss', V3('#b9cba0', ('blanc', 'Blanc', ['#f7f6ea', '#f0dc8a']),), 9, 8, 13, 2.8, (9, .28, 'petale_pointu'), 'disque_plat', .30, .02, 2, .1, .25, LA(26, 9, 8, 4), FT(3, 4, 2.4), .25, bombe=.7)
simple('primevere', 'Primevères', V3(VF, ('jaune', 'Jaune', ['#ffe86a', '#ffb81a']), ('rose', 'Rose', ['#ff7fb4', '#ffe04a']), ('violet', 'Violette', ['#8a5af0', '#ffe04a']), ('rouge', 'Rouge', ['#e8344a', '#ffd83a'])), 15, 6.5, 10, 2.1, (5, .62, 'petale_coeur'), 'disque_plat', .18, .10, 1, 0, .2, LA(18, 6, 12, 11, 'ovale', dresse=.35), None, .4)
simple('pensee', 'Pensées', V3(VE, ('violet', 'Violet et jaune', ['#7340d8', '#ffd21f']), ('bleu', 'Bleu', ['#4f76f0', '#ffe04a']), ('bordeaux', 'Bordeaux', ['#9a2248', '#ffca2a']), ('jaune', 'Jaune', ['#ffd42a', '#5a2a1a'])), 11, 9, 13, 2.8, (5, .66, 'petale_rond'), 'disque_plat', .20, .04, 1, 0, .2, LA(34, 10, 7, 6, 'ovale'), None, 1.1)
simple('myosotis', 'Myosotis', V3(VE, ('bleu', 'Bleu', ['#6fb2ff', '#ffe45a']), ('rose', 'Rose', ['#ffa8cc', '#ffe45a'])), 34, 11, 15, 1.05, (5, .62, 'petale_rond'), 'disque_plat', .28, .05, 1, 0, .12, LA(34, 12, 8, 4.5), None, .4)
simple('camomille', 'Camomille', V3(VE, ('blanc', 'Blanche', ['#ffffff', '#ffc41f']),), 18, 14, 30, 2.1, (13, .24, 'petale_long'), 'disque_fin', .36, .0, 1, .5, .15, LA(26, 14, 13, 12, 'persil'), FT(3, 6, 6, 'persil'), .3, bombe=1.1)
simple('lys', 'Lys', V3(VF, ('blanc', 'Blanc', ['#ffffff', '#f2a02a']), ('orange', 'Orange', ['#ff8a2a', '#a8481a']), ('rose', 'Rose', ['#ff9ec4', '#c8583a'])), 4, 9, 74, 9.5, (6, .27, 'petale_pointu'), None, .05, .45, 1, .75, .55, LA(10, 9, 26, 8), FT(14, 15, 6.5, t0=.06, t1=.86, monte=.6), 1.0, creux=.35)
simple('hemerocalle', 'Hémérocalles', V3(VE, ('orange', 'Orange', ['#ff9a34', '#e06a1a']), ('jaune', 'Jaune', ['#ffd84a', '#e8a81a'])), 5, 9, 62, 7., (6, .32, 'petale_pointu'), None, .05, .52, 1, .7, .4, LA(44, 11, 50, 11, 'brin', dresse=2.4, tombe=1.5), None, .7, creux=.4)


@fl_('tulipe', 'Tulipes', V3('#93c46a', ('rouge', 'Rouges', ['#ee2f34']), ('jaune', 'Jaunes', ['#ffd42a']), ('rose', 'Roses', ['#ff8fba']), ('violet', 'Violettes', ['#7d3fb0']), ('blanc', 'Blanches', ['#fffdf5'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 9, 13, 34, .15, .10, .42, .08, .05): coupe(m, g, l, P[-1], d, 7.4 * g.uniform(.92, 1.08), ph, 6 // 2, .46, .96, 'petale_rond', 2); basales(m, g, l, 0, 1, 1, 1) if 0 else feuilles_tige(m, g, l, P, 3, 24, 15, 'lance', .02, .16, 1.9, .7, ph, dec=.3)
@fl_('jonquille', 'Jonquilles', V3(VE, ('jaune', 'Jaunes', ['#ffe23a', '#ff9d1a']), ('blanc', 'Blanches', ['#ffffff', '#ffb02a'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 8, 10, 32, .15, .12, .32, .1, 1.5):
        fleur(m, g, P[-1], d, 4.6, 6, .34, 'petale_pointu', None, .1, .06, 1, .05, l, ph=ph, fl=.8, creux=.2); a, b = repere(d); t = np.array([(.6, .0), (.95, 1.2), (1.15, 2.4), (1.6, 3.0)]); m.tour(t, niv(l, 12, 8, 6), 'zone_3', P[-1], np.c_[a, b, d], 'cyl', lambda Q, t_, k: Q + (np.sin(t_ * 9) * .10 * (np.linspace(0, 1, 4) ** 2)[:, None])[..., None] * d if 0 else Q, tuile=99, fl=.8, ph=ph); vers(m.parts[-1], 'uni')
    basales(m, g, l, 34, 10, 30, 8, 'brin', 3.2, .7)
@fl_('muguet', 'Muguet', V3(VF, ('blanc', 'Blanc', ['#ffffff']), ('rose', 'Rosé', ['#ffd4e2'])))
def _(m, l, g):
    for i in range(niv(l, 7, 5, 4, 2)):
        a = i * 2.4; P, d = arc([np.cos(a) * 5, np.sin(a) * 5, 0], [np.cos(a) * .15, np.sin(a) * .15, 1], 19, 1.0, niv(l, 9, 6, 4)); ph = g.random(); tige(m, P, .17, 4, ph=ph, fl=(0, .8)); n = niv(l, 9, 7, 4, 2)
        for j in range(n): t = .42 + .58 * j / n; q = P[min(int(t * (len(P) - 1)), len(P) - 1)]; s = 1 if j % 2 else -1; c = q + np.array([-np.sin(a) * s, np.cos(a) * s, -.8]) * 1.0; r = .82 * (1.15 - .5 * t); m.tour(np.array([(.01, .8), (.7, .55), (1., -.1), (.85, -.55), (1.05, -.9)]) * r, niv(l, 8, 6, 4), 'zone_2', c, None, 'cyl', tuile=99, fl=.85, ph=ph, ao=np.linspace(1, .8, 5)); vers(m.parts[-1], 'uni')
    basales(m, g, l, 14, 7, 21, 17, 'ovale', 1.7, .7, .3)
def epis(id, nom, var, n, R, h, t0, nb, taille, rayon, sp='petale_ondule', forme=lambda t: 1 - .75 * t, bas=None, ft=None, rt=.35, pench=.12, **k):
    @fl_(id, nom, var)
    def _(m, l, g):
        for i, P, d, ph in tetes(l, g, m, n, R, h, .22, pench, rt, .15, .1, 9):
            epi(m, g, l, P, ph, t0, nb, taille, rayon, sp, forme, **k)
            if ft: feuilles_tige(m, g, l, P, ph=ph, **ft)
        if bas: basales(m, g, l, **bas)
epis('lavande', 'Lavande', V3('#a9c49a', ('violet', 'Violette', ['#8f74f2']), ('bleu', 'Bleue', ['#6f86ee']), ('blanc', 'Blanche', ['#f6f2ff'])), 30, 13, 44, .68, 34, 2.0, 1.0, bas=LA(70, 13, 21, 4.6, 'brin', dresse=2.2), rt=.16, pench=.35)
epis('lupin', 'Lupins', V3(VE, ('violet', 'Violets', ['#7a5cea']), ('rose', 'Roses', ['#ff86b4']), ('blanc', 'Blancs', ['#fff8f0']), ('jaune', 'Jaunes', ['#ffd84a'])), 6, 13, 70, .42, 95, 4.2, 2.6, bas=LA(18, 13, 19, 19, 'persil', dresse=1.4), ft=FT(6, 14, 14, 'persil', t0=.05, t1=.42), rt=.5, creux=.8)
epis('digitale', 'Digitales', V3(VF, ('pourpre', 'Pourpre', ['#d95aa8']), ('blanc', 'Blanches', ['#fff6fa']), ('abricot', 'Abricot', ['#ffb48a'])), 4, 11, 95, .40, 44, 6.6, 2.2, 'petale_rond', bas=LA(18, 12, 28, 18, 'ovale', dresse=.8), ft=FT(7, 17, 12, 'ovale', t0=.05, t1=.4), rt=.6, penche=-.35, creux=1.3, w=.8)
epis('delphinium', 'Delphiniums', V3(VE, ('bleu', 'Bleus', ['#4a6cf2']), ('ciel', 'Bleu ciel', ['#8fc4ff']), ('blanc', 'Blancs', ['#ffffff'])), 5, 12, 110, .42, 70, 6.2, 2.4, 'petale_coeur', bas=LA(16, 13, 26, 26, 'persil', dresse=1.1), ft=FT(7, 18, 18, 'persil', t0=.05, t1=.42), rt=.6, creux=.3)
epis('jacinthe', 'Jacinthes', V3(VE, ('bleu', 'Bleues', ['#5a72ee']), ('rose', 'Roses', ['#ff8ab8']), ('blanc', 'Blanches', ['#ffffff'])), 5, 9, 25, .36, 46, 3.6, 2.2, 'petale_coeur', lambda t: 1 - .35 * t, LA(24, 9, 22, 9, 'brin', dresse=2.6, tombe=.7), rt=.55)
epis('jacinthe_bois', 'Jacinthes des bois', V3(VE, ('bleu', 'Bleu violet', ['#6a6cf0']), ('blanc', 'Blanches', ['#f4f4ff'])), 13, 14, 30, .58, 12, 3.0, 1.2, 'petale_frange', bas=LA(46, 15, 26, 5, 'brin', dresse=1.6), rt=.2, penche=-.5, creux=1., pench=.2)
epis('sauge', 'Sauge ornementale', V3(VF, ('bleu', 'Bleue', ['#5048d8']), ('rouge', 'Rouge', ['#e4242c']), ('rose', 'Rose', ['#ef6aa8'])), 16, 13, 46, .5, 30, 2.8, 1.2, 'petale_pointu', bas=LA(30, 13, 13, 9, 'ovale'), ft=FT(5, 9, 6, 'ovale', t1=.5), rt=.22)
epis('glaieul', 'Glaïeuls', V3(VE, ('rouge', 'Rouges', ['#ea3040']), ('rose', 'Roses', ['#ff9ab8']), ('jaune', 'Jaunes', ['#ffe05a'])), 4, 9, 88, .45, 26, 8.6, 1.4, 'petale_ondule', bas=LA(18, 8, 62, 13, 'brin', dresse=4., tombe=.35), rt=.5, creux=.8)
epis('epilobe', 'Épilobes', V3(VE, ('rose', 'Rose vif', ['#e85aae']),), 7, 14, 100, .55, 46, 4.2, 2.0, 'petale_coeur', ft=FT(16, 15, 6, t0=.05, t1=.56), rt=.4)
epis('gueule_loup', 'Mufliers', V3(VE, ('jaune', 'Jaunes', ['#ffd83a']), ('rouge', 'Rouges', ['#d8304a']), ('rose', 'Roses', ['#ff9cc0'])), 8, 11, 44, .45, 34, 3.8, 1.8, 'petale_ondule', ft=FT(9, 9, 4, t0=.05, t1=.45), rt=.3, creux=1.)


def ombelle(id, nom, var, n, R, h, r, nb, taille, sp='petale_coeur', bas=None, ft=None, rt=.35, b=-.2, tg=False, incl=.1, w=1.):
    @fl_(id, nom, var)
    def _(m, l, g):
        for i, P, d, ph in tetes(l, g, m, n, R, h, .22, .15, rt, .15, incl):
            boule(m, g, l, P[-1], d, r, nb, taille, ph, sp, bas=b, tige_=tg, w=w)
            if ft: feuilles_tige(m, g, l, P, ph=ph, **ft)
        if bas: basales(m, g, l, **bas)
ombelle('allium', 'Alliums', V3(VE, ('violet', 'Violets', ['#a866e0']), ('blanc', 'Blancs', ['#fbf8ff'])), 6, 13, 78, 5.8, 130, 2.6, 'petale_frange', LA(18, 9, 32, 9, 'brin', tombe=1.5), rt=.45, b=-.95, tg=True)
ombelle('agapanthe', 'Agapanthes', V3(VF, ('bleu', 'Bleues', ['#6a86f0']), ('blanc', 'Blanches', ['#ffffff'])), 5, 12, 76, 8.5, 70, 4.2, 'petale_pointu', LA(44, 14, 44, 13, 'brin', dresse=1.8, tombe=1.6), rt=.5, b=-.3, tg=True)
ombelle('achillee', 'Achillées', V3('#a9c878', ('jaune', 'Jaunes', ['#ffd02a']), ('blanc', 'Blanches', ['#ffffff']), ('rose', 'Roses', ['#f08ab0'])), 9, 14, 48, 5.2, 60, 1.9, 'petale_rond', LA(24, 13, 17, 13, 'fougere'), FT(5, 11, 8, 'fougere'), .25, .72)
ombelle('carotte_sauvage', 'Carottes sauvages', V3(VE, ('blanc', 'Blanches', ['#ffffff']),), 7, 14, 66, 7, 90, 2., 'petale_frange', None, FT(5, 17, 16, 'persil'), .28, .62, True)
ombelle('chardon', 'Chardons', V3('#8fb58c', ('violet', 'Violets', ['#b85ad8']), ('bleu', 'Bleus', ['#6a86e8'])), 6, 12, 70, 2.8, 70, 3.2, 'petale_frange', LA(14, 11, 26, 15, 'fougere_dentee', dresse=.7), FT(8, 17, 10, 'fougere_dentee', t1=.9), .45, .15, w=.8)
ombelle('trefle_fleurs', 'Trèfles en fleurs', V3(VE, ('rose', 'Roses', ['#e88ac4']), ('blanc', 'Blancs', ['#ffffff'])), 13, 13, 15, 1.35, 34, 1.4, 'petale_pointu', LA(60, 15, 7, 7, 'trefle', dresse=1.8, tombe=1.6), rt=.14, b=-.6)
ombelle('pissenlit_graines', 'Pissenlits en graines', V3(VE, ('blanc', 'Blancs', ['#ffffff']),), 6, 9, 20, 2.7, 90, 1.5, 'petale_frange', LA(20, 6, 15, 9, 'fougere_dentee', dresse=.35), rt=.2, b=-.95, tg=True)
ombelle('craspedia', 'Craspédias', V3('#b5cf9a', ('jaune', 'Jaunes', ['#ffc81a']),), 9, 9, 40, 1.9, 90, 1.0, 'petale_rond', LA(26, 9, 18, 5), rt=.22, b=-.95)


@fl_('rose', 'Rosier à grandes fleurs', V3(VF, ('rouge', 'Rouge', ['#d01830']), ('rose', 'Rose', ['#ff94b8']), ('blanc', 'Blanc', ['#fffaf2']), ('jaune', 'Jaune', ['#ffd65a'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 8, 15, 58, .28, .3, .55, .2, .3):
        for k, (r, o, n) in enumerate(((5.8, .38, 5), (5.4, .60, 5), (4.7, .80, 4), (3.8, .97, 3))[:niv(l, 4, 3, 2, 1)]): coupe(m, g, l, P[-1], d, r, ph, n, .62, o, 'petale_rond', 1, tombe=.10 if k < 2 else -.35, creux=.9)
        feuilles_tige(m, g, l, P, 8, 14, 11, 'ovale', .10, .92, .5, .6, ph, dec=.4)
@fl_('pivoine', 'Pivoines', V3(VF, ('rose', 'Rose', ['#ff8fbc']), ('blanc', 'Blanche', ['#fff6f4']), ('bordeaux', 'Bordeaux', ['#a81c48'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 5, 17, 46, .25, .35, .5, .3, .4):
        for k, (r, o, n) in enumerate(((8, .30, 7), (7.4, .50, 7), (6.6, .68, 7), (5.6, .84, 6), (4.4, .98, 5))[:niv(l, 5, 4, 2, 1)]): coupe(m, g, l, P[-1], d, r, ph, n, .46, o, 'petale_ondule', 1, tombe=-.45, creux=.9)
        feuilles_tige(m, g, l, P, 7, 23, 18, 'ovale', .10, .85, .45, .6, ph, dec=.3)
    basales(m, g, l, 14, 15, 25, 20, 'ovale', .9)
@fl_('iris', 'Iris', V3('#93c274', ('violet', 'Violets', ['#7450dc', '#ffd23a']), ('bleu', 'Bleus', ['#5a86f0', '#ffd23a']), ('jaune', 'Jaunes', ['#ffdf4a', '#f08a1a'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 5, 11, 60, .2, .10, .5, .08, .05):
        p = P[-1]; coupe(m, g, l, p, d, 7, ph, 3, .52, .92, 'petale_ondule', 1, tombe=-.35, creux=.6)
        for k in range(3): f = k * 2.0944 + .5; u = np.array([np.cos(f), np.sin(f), 0]); m.lame(p, u + Z3 * .5, Z3 - u * .5, 8, 7.6, 'zone_2', case('petale_ondule'), niv(l, 6, 4, 2, 1), 2.3, 0, None, ph, (.8, .9), (.7, 1), creux=-.25); m.lame(p + Z3 * .25, u + Z3 * .55, Z3 - u * .5, 4.2, 1.6, 'zone_3', case('petale_long'), niv(l, 4, 2, 1), 1.5, 0, None, ph, (.8, .9)) if l < 2 else 0
    basales(m, g, l, 20, 11, 52, 15, 'lance', 3.6, .3, .3, .4)
@fl_('crocus', 'Crocus', V3(VE, ('violet', 'Violets', ['#9a6cf2', '#ff9a1a']), ('jaune', 'Jaunes', ['#ffc92a', '#ff8a1a']), ('blanc', 'Blancs', ['#ffffff', '#ff9a1a'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 10, 9, 6, .3, .2, .3, .1, .1): coupe(m, g, l, P[-1], d, 5.2, ph, 3, .42, .86, 'petale_pointu', 2, tombe=-.25, creux=.7); [m.lame(P[-1], [np.cos(k * 2.1) * .2, np.sin(k * 2.1) * .2, 1], [0, 1, 0], 4, .5, 'zone_3', case('petale_long'), 1, 0, 0, fl=(.8, .85), large=2) for k in range(niv(l, 3, 1, 0, 0))]
    basales(m, g, l, 40, 10, 11, 2.6, 'brin', 1.8, 1.2)
@fl_('perce_neige', 'Perce-neige', V3(VE, ('blanc', 'Blancs', ['#ffffff']),))
def _(m, l, g):
    for i in range(niv(l, 13, 9, 6, 4)):
        a = i * 2.4; r = 8 * np.sqrt(i / 13); P, d = arc([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(a) * .2, np.sin(a) * .2, 1], g.uniform(13, 18), 2.4, niv(l, 10, 7, 5, 4)); ph = g.random(); tige(m, P, .16, 4, ph=ph, fl=(0, .8)); coupe(m, g, l, P[-1], [0, 0, -1], 2.7, ph, 3, .38, .78, 'petale_rond', 2, tombe=-.2, creux=.6)
    basales(m, g, l, 34, 9, 13, 3.4, 'brin', 2.6, .8)
@fl_('campanule', 'Campanules', V3(VE, ('bleu', 'Bleues', ['#6a78f0']), ('blanc', 'Blanches', ['#ffffff'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 8, 11, 40, .25, .2, .24, .3, .1, 8):
        for j in range(niv(l, 7, 5, 3, 1)): q = P[max(1, len(P) - 1 - j)]; f = j * 2.4 + i; u = np.array([np.cos(f), np.sin(f), .1]); p = q + u * 2.; tige(m, [q, p], .12, 3, fl=(.7, .75), ph=ph) if l < 2 else 0; coupe(m, g, min(l + 1, 3), p, u * .6 - Z3, 3.6, ph, 5, .42, .80, 'petale_pointu', 1, tombe=.35, creux=.8)
        feuilles_tige(m, g, l, P, 5, 9, 4, 'lance', .05, .6, .8, .7, ph)
    basales(m, g, l, 20, 11, 11, 10, 'coeur', .9)
@fl_('lycoris', 'Lycoris rouges', V3(VE, ('rouge', 'Rouges', ['#e81c2c']), ('blanc', 'Blancs', ['#fff6ee']), ('dore', 'Dorés', ['#ffb82a'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 7, 14, 46, .18, .12, .4, .06, .05):
        p = P[-1]; n = niv(l, 6, 6, 5, 4)
        for k in range(n):
            f = k * 2 * pi / n; c = np.array([np.cos(f), np.sin(f), .15])
            for j in range(niv(l, 6, 4, 2, 1)): e = (j - 2.5) * .42; u = unit(np.array([np.cos(f + e * .7), np.sin(f + e * .7), .25 + .5 * (j % 2)])); m.lame(p + c * 1., u, Z3 - u * u[2], 7.5, 2.6 * niv(l, 1, 1.3, 2, 3), 'zone_2', case('petale_long'), niv(l, 6, 4, 2), -2.1, 0, None, ph, (.8, .9), (.75, 1), creux=.4, large=niv(l, 3, 2))
            for j in range(niv(l, 5, 3, 0, 0)): e = (j - 2) * .35; Q, _d = arc(p + c, [np.cos(f + e), np.sin(f + e), .2], 12, -1.3, 6); tige(m, Q, .09, 3, 'zone_2', 'uni', ph, (.8, 1))
@fl_('strelitzia', 'Oiseaux de paradis', V3('#8dbb78', ('orange', 'Orange et bleu', ['#ff9320', '#3f54d8']),))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 5, 18, 105, .15, .14, .9, .12, .0):
        a = i * 2.4 - 1; u = np.array([np.cos(a), np.sin(a), .35]); p = P[-1]; m.lame(p, u, Z3 - u * .3, 21, 9, 'zone_1', case('lance'), niv(l, 4, 2, 1), .1, 1.6, None, ph, (.8, .9), (.8, 1))
        for k in range(niv(l, 5, 4, 3, 2)): e = .35 + .24 * k; v = unit(u * np.cos(e) + Z3 * np.sin(e)); m.lame(p + u * 3, v, u, 17, 7, 'zone_2', case('petale_pointu'), niv(l, 4, 2, 1), .15 * (k - 2), .5, None, ph, (.8, .95)); 
        m.lame(p + u * 4, unit(u + Z3 * .55), Z3, 14, 4, 'zone_3', case('petale_pointu'), 2, 0, 1., None, ph, (.8, .95))
    for i in range(niv(l, 15, 11, 7, 4)): a = i * 2.4; P, d = arc([np.cos(a) * 9, np.sin(a) * 9, 0], [np.cos(a) * .35, np.sin(a) * .35, 1], g.uniform(45, 75), .25, 4); ph = g.random(); tige(m, P, .8, 5, ph=ph, fl=(0, .4)); m.lame(P[-1], d, unit(Z3 - d * d[2] - np.array([np.cos(a), np.sin(a), 0]) * .5), 46, 30, 'zone_1', case('ovale'), niv(l, 6, 4, 2), .5, .35, None, ph, (.4, .8), (.6, 1), haut_n=.3)
@fl_('orchidee', 'Orchidées', V3(VF, ('blanc', 'Blanches', ['#ffffff', '#f0569a']), ('rose', 'Roses', ['#f49ad0', '#c42a78']), ('jaune', 'Jaunes', ['#ffe884', '#c8482a'])))
def _(m, l, g):
    for i in range(niv(l, 3, 3, 2, 2)):
        a = i * 2.1 + .4; P, d = arc([np.cos(a) * 2, np.sin(a) * 2, 0], [np.cos(a) * .3, np.sin(a) * .3, 1], 52, 1.7, 12); ph = g.random(); tige(m, P, .28, 5, ph=ph, fl=(0, .8))
        for j in range(niv(l, 7, 6, 4, 2)): q = P[-1 - j]; s = 1 if j % 2 else -1; n = unit(np.array([-np.sin(a) * s * .8, np.cos(a) * s * .8 - .4, .1])); fleur(m, g, q + n * 1.4, n, 3.7, 5, .52, 'petale_rond', None, .05, .06, 1, .1, l, ph=ph, fl=.8, creux=.2); m.lame(q + n * 1.6, n * .8 - Z3, n + Z3, 1.9, 2.0, 'zone_3', case('petale_ondule'), 2, .8, 0, None, ph, (.8, .85), creux=.8) if l < 3 else 0
    basales(m, g, l, 7, 3, 21, 12, 'lance', .5, .9, .4)
@fl_('lotus_geant', 'Fleur lunaire', V3('#5fb8a8', ('bleu', 'Bleu lunaire', ['#9fd8ff', '#e6fbff']), ('violet', 'Violet', ['#c49cff', '#ffe6ff']), ('or', 'Or', ['#ffe08a', '#fffbe0'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 5, 17, 46, .3, .25, .7, .3, .35):
        for k, (r, o, n) in enumerate(((12, .12, 8), (10.5, .36, 8), (8.5, .60, 7), (6, .85, 6))[:niv(l, 4, 3, 2, 1)]): coupe(m, g, l, P[-1], d, r, ph, n, .30, o, 'petale_pointu', 1, tombe=-.45, creux=.6)
        boule(m, g, l, P[-1] + d * 2, d, 1.7, 26, 1.1, ph, 'petale_rond', 'zone_3')
    basales(m, g, l, 20, 15, 28, 13, 'lance', 1., 1.2)
@fl_('parterre_mixte', 'Parterre de prairie', [('ete', 'Été', [VE, '#ff7f9f', '#ffd23a']), ('froid', 'Bleu et blanc', [VE, '#7f96ff', '#ffffff']), ('chaud', 'Rouge et or', [VE, '#f04a2a', '#ffc22a'])])
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 30, 38, 34, .45, .15, .2, .2, .4, 5):
        k = i % 3
        if k == 0: fleur(m, g, P[-1], d, 3.6, 8, .42, 'petale_frange', 'disque_plat', .22, .1, 1, .15, l + 1, ph=ph, fl=.8)
        elif k == 1: fleur(m, g, P[-1], d, 2.6, 11, .3, 'petale_long', 'disque_plat', .4, .05, 1, .2, l + 1, ph=ph, fl=.8)
        else: epi(m, g, l + 1, P, ph, .6, 40, 2.2, 1., mat='zone_3')
    herbe(m, g, 170, 40, 26, 6.5, l)


# ---- herbes et fougères
VH = [('vert', 'Verte', ['#a8d455']), ('tendre', 'Vert tendre', ['#c6e86a']), ('seche', 'Sèche', ['#dcc277'])]
P1 = {'zone_1': PL['zone_1']}
def H_(id, nom, var=VH, mats=P1, lieu='herbes', **k): return fl_(id, nom, var, lieu, mats, **k)
H_('gazon', 'Gazon court')(lambda m, l, g: herbe(m, g, 210, 26, 9, 3.6, l, tombe=.5))
H_('gazon_large', 'Gazon, grande plaque')(lambda m, l, g: herbe(m, g, 620, 55, 11, 4.4, l, tombe=.5))
H_('herbe_moyenne', 'Herbe moyenne')(lambda m, l, g: herbe(m, g, 150, 22, 24, 6, l))
H_('herbe_geante', 'Hautes herbes')(lambda m, l, g: herbe(m, g, 150, 24, 85, 10, l, tombe=1., ec=.35))
H_('herbe_souple', 'Herbe souple')(lambda m, l, g: herbe(m, g, 130, 10, 48, 5.5, l, tombe=2.1, ec=.7))
H_('fetuque', 'Fétuque bleue', [('bleu', 'Bleue', ['#a9cfd4']), ('vert', 'Verte', ['#a8d07a'])])(lambda m, l, g: herbe(m, g, 210, 6, 24, 2.6, l, tombe=.7, ec=1.3))
H_('carex', 'Laîche', [('vert', 'Verte', ['#94c452']), ('bronze', 'Bronze', ['#b98a52']), ('dore', 'Dorée', ['#e6dc6a'])])(lambda m, l, g: herbe(m, g, 170, 8, 42, 5.5, l, tombe=2.3, ec=1.1))
P2 = {'zone_1': PL['zone_1'], 'zone_2': PL['zone_2']}
def plumeau(m, g, l, n, R, h, t0, nb, taille, w=.35, sp='petale_long', pench=.2, courbe=.5, rt=.22, tombe=.6):
    for i, P, d, ph in tetes(l, g, m, n, R, h, .2, pench, rt, courbe, 0, 9): epi(m, g, l, P, ph, t0, nb, taille, .6, sp, lambda t: np.sin(pi * np.clip(t * .85 + .12, 0, 1)) ** .7, w=w, penche=1.6, creux=0, tombe=tombe, seg=2)
@H_('pampa', 'Herbe de la pampa', [('creme', 'Crème', ['#b4cc80', '#fdf1d6']), ('rose', 'Rose', ['#b4cc80', '#f4c4c8'])], P2)
def _(m, l, g): herbe(m, g, 220, 20, 120, 8, l, tombe=2.2, ec=.8); plumeau(m, g, l, 11, 14, 215, .74, 130, 19, .30, rt=.7, pench=.22)
@H_('miscanthus', 'Miscanthus', [('argent', 'Argent', ['#a5cc6a', '#f1e4d4']), ('pourpre', 'Pourpre', ['#b0c060', '#b87a82'])], P2)
def _(m, l, g): herbe(m, g, 170, 14, 110, 8, l, tombe=1.7, ec=.55); plumeau(m, g, l, 13, 11, 150, .84, 40, 14, .26, rt=.35)
@H_('stipa', 'Cheveux d’ange', [('blond', 'Blonds', ['#c4d47a', '#f4e2b0'])], P2)
def _(m, l, g): herbe(m, g, 240, 7, 44, 2.4, l, tombe=1.8, ec=.9); plumeau(m, g, l, 26, 6, 55, .55, 20, 9, .10, pench=.5, courbe=1.5, rt=.08)
@H_('queue_lievre', 'Queues-de-lièvre', [('creme', 'Crème', ['#b4d070', '#fbf3dc'])], P2)
def _(m, l, g):
    herbe(m, g, 110, 11, 20, 4, l)
    for i, P, d, ph in tetes(l, g, m, 18, 11, 34, .25, .2, .12, .3, .1): boule(m, g, l + 1, P[-1], d, 1.5, 60, 2.2, ph, 'petale_long', bas=-.95, w=.35)
@H_('ble_sauvage', 'Graminées sauvages', [('vert', 'Vertes', ['#a8d060', '#d8de9a']), ('dore', 'Dorées', ['#d6c06a', '#ecd08a'])], P2)
def _(m, l, g): herbe(m, g, 110, 17, 40, 5.5, l, tombe=1.1); plumeau(m, g, l, 26, 16, 62, .76, 26, 3.4, .5, 'petale_pointu', rt=.12, courbe=.7)
@H_('fougere_male', 'Fougère mâle', [('vert', 'Verte', ['#8fc858']), ('claire', 'Claire', ['#b8e070'])])
def _(m, l, g):
    n = niv(l, 15, 12, 8, 5)
    for i in range(n): q = (i + .5) / n; a = i * 2.39996; e = 1.42 - .8 * q; u = np.array([np.cos(a), np.sin(a), 0]); d = u * np.cos(e) + Z3 * np.sin(e); L = 70 * g.uniform(.85, 1.1); m.lame(u * 3, d, Z3 * np.cos(e) - u * np.sin(e), L, L * .42 * niv(l, 1, 1.05, 1.25, 1.6), 'zone_1', case('fougere_dentee'), niv(l, 8, 5, 3, 2), 1.3 * (.6 + .5 * q), -.25, None, g.random(), (0, .9), (.45, .85, 1), g.uniform(-.2, .2), haut_n=.35)
@H_('fougere_capillaire', 'Capillaire', [('vert', 'Vert tendre', ['#b4e078'])])
def _(m, l, g):
    for i in range(niv(l, 26, 18, 10, 6)): a = i * 2.4; P, d = arc([np.cos(a) * 2, np.sin(a) * 2, 0], [np.cos(a) * .7, np.sin(a) * .7, 1], g.uniform(16, 28), 1.5, 5); ph = g.random(); tige(m, P, .09, 3, ph=ph, fl=(0, .5)); [m.lame(P[k], unit(d * .5 + np.array([-np.sin(a) * s, np.cos(a) * s, .1])), Z3, 8, 7 * niv(l, 1, 1.2, 1.6), 'zone_1', case('persil'), 2, .5, .1, None, ph, (.5, .8), (.7, 1), haut_n=.5) for k in (2, 3, 4) for s in ((-1, 1) if k < 4 else (0,))]
@H_('fougere_arborescente', 'Fougère arborescente', [('vert', 'Verte', ['#93cc5a'])], {'zone_1': PL['zone_1'], 'ecorce': O_('ecorce_palmier')}, 'tropical')
def _(m, l, g):
    P, d = arc([0, 0, 0], [.08, .03, 1], 260, .15, niv(l, 10, 6, 4, 3)); m.tube(P, np.linspace(13, 8, len(P)), niv(l, 12, 8, 5, 4), 'ecorce', 40, 0, (0, .2), .3, .05, ao=np.linspace(.8, .6, len(P))); m.ucx.append(('tronc', 14, 200)); n = niv(l, 26, 22, 14, 9)
    for i in range(n): q = (i + .5) / n; a = i * 2.39996; e = 1.25 - 1.25 * q; u = np.array([np.cos(a), np.sin(a), 0]); v = u * np.cos(e) + Z3 * np.sin(e); L = 165 * g.uniform(.85, 1.08); m.lame(P[-1] + u * 5, v, Z3 * np.cos(e) - u * np.sin(e), L, L * .42 * niv(l, 1, 1, 1.2, 1.5), 'zone_1', case('fougere'), niv(l, 9, 6, 4, 2), 1.2 * (.6 + .5 * q), -.25, None, g.random(), (.2, 1), (.45, .85, 1), g.uniform(-.2, .2), haut_n=.35)
@H_('ortie', 'Orties', [('vert', 'Vertes', ['#7fb04c'])])
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 13, 18, 72, .3, .12, .35, .12): feuilles_tige(m, g, l, P, 17, 13, 10, 'charme', .12, .98, .25, .8, ph, dec=.6)
@H_('trefles', 'Tapis de trèfles', [('vert', 'Vert', ['#8fcc52']), ('pourpre', 'Pourpre', ['#8a4a78'])])
def _(m, l, g): basales(m, g, l, 130, 24, 8, 7.5, 'trefle', 1.9, 1.8, .1, 1.2, 3)
@H_('hosta', 'Hosta', [('vert', 'Vert', ['#84c05a']), ('bleu', 'Bleuté', ['#8fc0a8']), ('dore', 'Doré', ['#d6e66a'])])
def _(m, l, g): basales(m, g, l, 38, 13, 34, 28, 'coeur', 1.1, 1.2, .35, .3, 5)
@H_('plantain', 'Plantain', [('vert', 'Vert', ['#8cc254'])])
def _(m, l, g): basales(m, g, l, 20, 5, 19, 15, 'ovale', .45, .8, .35)
@H_('sous_bois', 'Tapis de sous-bois', [('vert', 'Vert', ['#8cc658']), ('automne', 'Automne', ['#cfa04a'])])
def _(m, l, g): basales(m, g, l, 60, 44, 20, 18, 'fougere', .9, 1.2, -.2); basales(m, g, l, 70, 45, 10, 9, 'lierre', .6, .7); herbe(m, g, 70, 44, 22, 5, l)
@H_('feuilles_mortes', 'Tapis de feuilles mortes', [('orange', 'Orange', ['#e08a3a']), ('brun', 'Brun', ['#a8693c']), ('jaune', 'Jaune', ['#ecc24a']), ('rouge', 'Rouge', ['#c84430'])], vent=0)
def _(m, l, g):
    n = niv(l, 260, 130, 60, 28)
    for i in range(n): a = g.uniform(0, 6.3); r = 62 * np.sqrt(g.random()); f = g.uniform(0, 6.3); L = g.uniform(7, 12) * niv(l, 1, 1.35, 1.9, 2.7); m.lame([np.cos(a) * r, np.sin(a) * r, .5 + g.random() * 2.5], [np.cos(f), np.sin(f), g.uniform(-.15, .25)], [g.normal(0, .2), g.normal(0, .2), 1], L, L * .9, 'zone_1', case(['vigne', 'charme', 'ovale', 'vigne', 'rond'][i % 5]), niv(l, 3, 2, 1), g.uniform(-.8, .8), .3, None, 0, (0, 0), g.uniform(.6, 1) * np.ones(2), g.uniform(-.6, .6), haut_n=.6)

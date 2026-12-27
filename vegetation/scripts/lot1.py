"""Premier petit lot, pour fixer la qualité."""
from petites import *
_t = {}
def garde(k, f):
    if k not in _t: _t[k] = f()
    return _t[k]
def tronc_ucx(m, A): m.ucx.append(('tronc', A.rt * 1.15, A.h * .55)); return m


@modele('fougere_aigle', 'Fougère', 'herbes', [('vert', 'Verte', ['#a5d65a']), ('sombre', 'Vert sombre', ['#74b05a']), ('automne', 'Automne', ['#d99a45'])], PL)
def _(l, g):
    m = Plante(1); n = niv(l, 17, 13, 8, 5)
    for i in range(n): q = (i + .5) / n; a = i * 2.39996; e = 1.35 - .95 * q ** .8; d = np.array([np.cos(a) * np.cos(e), np.sin(a) * np.cos(e), np.sin(e)]); L = 78 * (.72 + .4 * q) * g.uniform(.88, 1.1); m.lame([np.cos(a) * 3, np.sin(a) * 3, 0], d, Z3 * np.cos(e) - unit([d[0], d[1], 0]) * np.sin(e), L, L * .56 * niv(l, 1, 1.05, 1.25, 1.6), 'zone_1', case('fougere'), niv(l, 8, 5, 3, 2), 1.15 * (.6 + .5 * q), -.28, None, g.random(), (0, .9), (.45, .85, 1), g.uniform(-.25, .25), haut_n=.35)
    if l < 2:
        for i in range(4): a = g.uniform(0, 6); P, _d = arc([0, 0, 0], [np.cos(a) * .3, np.sin(a) * .3, 1], 30, -.4, 5); s = np.linspace(0, 3.6 * pi, 16); r = 4.2 * (1 - s / (4.2 * pi)); u = np.array([np.cos(a), np.sin(a), 0]); Q = P[-1] + u * (4.2 - r * np.cos(s))[:, None] + Z3 * (r * np.sin(s))[:, None]; tige(m, np.r_[P[:-1], Q][::niv(l, 1, 2)], np.linspace(.9, .5, 20)[::niv(l, 1, 2)], 5, fl=(0, .4))
    return m.fini()


@modele('marguerite', 'Marguerites', 'fleurs', [('blanc', 'Blanches', ['#9ccc55', '#ffffff', '#ffc62e']), ('rose', 'Roses', ['#9ccc55', '#ffb3d1', '#ffd34a']), ('violet', 'Violettes', ['#8fc05a', '#bda2ff', '#ffd34a'])], PL)
def _(l, g):
    m = Plante(1)
    for i in range(niv(l, 9, 7, 5, 3)):
        a = i * 2.39996; r = 4.6 * np.sqrt(i); p = np.array([np.cos(a) * r, np.sin(a) * r, 0]); h = g.uniform(24, 40); P, d = arc(p, [np.cos(a) * .22, np.sin(a) * .22, 1], h, g.uniform(-.1, .35), niv(l, 6, 4, 3)); ph = g.random(); tige(m, P, np.linspace(.42, .28, len(P)), niv(l, 5, 3), ph=ph, fl=(0, .8)); b = i % 5 == 4
        fleur(m, g, P[-1], unit(d + [np.cos(a) * .5, np.sin(a) * .5 - .35, .15]), g.uniform(5.2, 6.4) * (.7 if b else 1), 15, .30, 'petale_long', 'disque_fin', .28, .75 if b else .06, 1, .32, l, ph=ph, fl=.8)
        for j in range(niv(l, 4, 2, 1, 0)): f = g.uniform(0, 6); k = int((.15 + .16 * j) * (len(P) - 1) + .5); m.lame(P[k], [np.cos(f), np.sin(f), .9], [-np.cos(f), -np.sin(f), 1], g.uniform(6, 10), 3., 'zone_1', case('chataignier') if 0 else case('lance'), niv(l, 4, 2), .7, .3, None, ph, (.1 * j, .5), (.6, 1))
    for i in range(niv(l, 26, 16, 9, 6)): a = i * 2.39996; r = 13 * np.sqrt((i + .5) / 26); f = a + g.uniform(-.6, .6); m.lame([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(f), np.sin(f), g.uniform(.7, 1.6)], [-np.cos(f), -np.sin(f), .8], g.uniform(8, 15), 4.2 * niv(l, 1, 1.2, 1.6), 'zone_1', case('lance'), niv(l, 4, 3, 2), 1., .3, None, g.random(), (0, .5), (.4, 1), haut_n=.3)
    return m.fini()


CH = {'zone_1': O_('champignon', rug=.38, spec=.5), 'zone_2': O_('champignon', rug=.75), 'zone_3': O_('champignon', rug=.8), 'mousse': K_('mousse')}
@modele('amanite', 'Amanite tue-mouches', 'champignons', [('rouge', 'Rouge', ['#e8301c', '#fff4e2', '#fffaf0']), ('orange', 'Orange', ['#f5871f', '#fff4e2', '#fffaf0']), ('bleu', 'Bleu lunaire', ['#3f7be0', '#eaf3ff', '#d8f6ff'])], CH, vent=0)
def _(l, g):
    m = Plante(1); T = [((0, 0, -1), 15, 1.55, 8.6, 5.2, 'dome'), ((11, -4, -1), 9.5, 1.1, 5.4, 3.9, 'dome'), ((-8, -8, -1), 6, 1.15, 3.1, 3.4, 'oeuf'), ((-10, 5, -1), 11.5, 1.2, 6.4, 3.0, 'plat')]
    for p, h, rp, rc, hc, f in T: champignon(m, g, np.array(p, float), h, rp, rc, hc, l, forme=f, anneau=f != 'oeuf', taches=niv(l, 24, 14, 0), bulbe=.55, pench=g.uniform(.05, .22))
    return m.fini()


def mousse3(gr): return lambda P: .45 * bruit3(P / 30, gr, 1.4, 3)
RO = {'roche': O_('roche', rug=.85), 'zone_3': K_('mousse')}
@modele('rocher_moussu', 'Rocher moussu', 'rochers', [('mousse', 'Mousse verte', ['#ffffff', '#ffffff', '#84a647']), ('sombre', 'Mousse sombre', ['#ffffff', '#ffffff', '#6f9a44']), ('neige', 'Enneigé', ['#ffffff', '#ffffff', '#f4f9ff'])], RO, vent=0)
def _(l, g):
    m = Plante(1); a = rocher(m, 12, (88, 66, 74), lod=l, sub=4); m.coque(a, 'zone_3', .42, .5, 2.6, 34, mousse3(3)); boite_ucx(m, a[0])
    for gr, r, c in ((21, (34, 28, 24), (82, -38, 0)), (22, (22, 18, 14), (-70, -52, 0)), (23, (13, 11, 9), (48, -66, 0))): b = rocher(m, gr, r, c, l, sub=4); m.coque(b, 'zone_3', .50, .45, 1.8, 34, mousse3(gr))
    return m.fini()


@modele('nenuphar', 'Nénuphars en fleur', 'eau', [('rose', 'Rose', ['#86c65a', '#ffb0d2', '#ffd44a']), ('blanc', 'Blanc', ['#7dbd5c', '#ffffff', '#ffd44a']), ('violet', 'Violet', ['#86c65a', '#b79aff', '#ffe37a'])], PL, pose='eau', vent=.3)
def _(l, g):
    m = Plante(1)
    for i in range(niv(l, 11, 10, 7, 5)):
        a = i * 2.39996 + .4; r = 19 * np.sqrt(i + .3); s = g.uniform(27, 40) * (.8 if i > 7 else 1); p = np.array([np.cos(a) * r, np.sin(a) * r, .3 + .25 * (i % 4)]); f = g.uniform(0, 6); n = niv(l, 26, 16, 10, 7); k = np.linspace(.16, 2 * pi - .16, n); an = niv(l, 4, 3, 2, 2); q = np.linspace(0, 1, an); c = case('nenuphar'); cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; V, U = [], []
        for x in q: rr = s / 2 * x; V.append(np.c_[np.sin(k + f) * rr, np.cos(k + f) * rr, x ** 6 * s * (.05 + .035 * np.sin(k * 4 + i)) + .4 * np.sin(k * 3) * x]); U.append(np.c_[cx + np.sin(k + pi) * x * .117, cy + np.cos(k + pi) * x * .117])
        i_, j_ = np.meshgrid(np.arange(an - 1), np.arange(n - 1), indexing='ij'); z = (i_ * n + j_).ravel(); m.ajoute(np.concatenate(V) + p, np.c_[z, z + n, z + n + 1, z + 1], np.concatenate(U), 'zone_1', None, ao=np.repeat(np.interp(q, [0, 1], [.8, 1]), n), ph=g.random(), fl=.08); w = m.parts[-1]; s_ = (w[1] @ Z3).mean() < 0
        if s_: w[1] = -w[1]; w[4] = w[4][:, ::-1]
    for p, r, o in (((4, -16, 7), 17, .16), ((-34, 16, 8), 14, .30), ((38, 14, 6), 9, .85)):
        p = np.array(p, float); tige(m, [p - [0, 0, 8], p], .8, 5)
        for k, (n, w, ou, q) in enumerate(((9, .24, o, 1.), (9, .23, o + .20, .92), (8, .21, o + .40, .78), (6, .19, o + .58, .62))[:niv(l, 4, 3, 2, 1)]): fleur(m, g, p, [.05, -.1, 1], r * q, n, w, 'petale_pointu', None, .12, min(ou, .98), 1, -.35, min(l, 2), pli=.0, creux=.55, fl=.1)
        if l < 3 and o < .8:
            for k in range(niv(l, 26, 12, 6)): a = k * 2.4; u = np.array([np.cos(a), np.sin(a), 0]); q = .3 + .7 * k / 26; m.lame(p + u * r * .05, u * q * .8 + Z3, u, r * .30, r * .055, 'zone_3', case('petale_long'), 2, -.5, 0, large=2, fl=(.1, .12))
            fleur(m, g, p, [0, 0, 1], r * .5, 0, .1, 'petale_long', 'disque_plat', .24, lod=l + 1) if 0 else None
    return m.fini()


def herbe(m, g, n, R, h, w, l, mat='zone_1', sp='brin', tombe=.8, ec=.45, plie=.2):
    k = niv(l, 1, .55, .28, .14); N = max(4, int(n * k))
    for i in range(N): a = i * 2.39996; r = R * np.sqrt((i + .5) / N); f = a + g.uniform(-.9, .9); e = ec * g.uniform(.2, 1.3) * (.35 + r / R); L = h * g.uniform(.6, 1.1) * (1 - .22 * (r / R) ** 2); m.lame([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(f) * e, np.sin(f) * e, 1], [-np.cos(f), -np.sin(f), e], L, w * niv(l, 1, 1.35, 1.9, 2.9), mat, case(sp), niv(l, 4, 3, 2, 1), tombe * g.uniform(.3, 1.3), plie, None, g.random(), (0, 1), (.30, .8, 1.), g.uniform(-.5, .5), large=niv(l, 3, 2), haut_n=.5)
@modele('herbe_haute', 'Herbe haute', 'herbes', [('vert', 'Verte', ['#a8d455']), ('printemps', 'Vert tendre', ['#c6e86a']), ('seche', 'Sèche', ['#dcc277'])], {'zone_1': PL['zone_1']})
def _(l, g): m = Plante(1); herbe(m, g, 120, 15, 38, 6.5, l); return m.fini()

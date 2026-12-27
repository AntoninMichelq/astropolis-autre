"""Champignons, bois mort, rochers."""
from petites import *
from lot1 import CH, RO, mousse3
import cat_arbres
def C3(*l): return [(i, n, list(c)) for i, n, c in l]


def ch_(id, nom, var, pieds, mats=CH, bois=False, sol=True, **k):
    """pieds : [(x, y, hauteur, rayon du pied, rayon du chapeau, hauteur du chapeau)], k = réglages du chapeau"""
    @modele(id, nom, 'champignons', var, mats, vent=0)
    def _(l, g):
        m = Plante(1); kw = dict(k); ta = kw.pop('taches', 0)
        L_ = pieds(g) if callable(pieds) else pieds
        for x, y, h, rp, rc, hc in L_: q = dict(kw); q['pench'] = kw.get('pench', .15) * g.uniform(.3, 1.6); champignon(m, g, np.array([x, y, -.04 * h]), h, rp, rc, hc, min(3, l + (1 if rc < 1.4 or len(L_) > 12 else 0)), taches=niv(l, ta, ta // 2, 0), **q)
        return m.fini()
def amas(n, R, h, rp, rc, hc, var=.35): return lambda g: [(np.cos(i * 2.4) * R * np.sqrt(i / n), np.sin(i * 2.4) * R * np.sqrt(i / n), h * (e := g.uniform(1 - var, 1 + var)), rp * e ** .7, rc * e, hc * e) for i in range(n)]
BC = lambda c, d='#fff1dc', e='#fff8ea': (c, d, e)
ch_('cepe', 'Cèpes', C3(('brun', 'Brun', BC('#a8622c', '#ecd2a4')), ('clair', 'Clair', BC('#cc9455', '#f2deb6')), ('noir', 'Tête noire', BC('#5e3a26', '#dcbf92'))), [(0, 0, 10.5, 2.7, 6.4, 4.4), (9, -3, 7, 2.2, 4.3, 3.4), (-7, -6, 4.6, 1.9, 2.8, 2.8), (-6, 6, 8.5, 2.3, 5.2, 3.8)], lamelles=False, bulbe=.75, gorge=.10, onde=.02)
ch_('girolle', 'Girolles', C3(('jaune', 'Jaune', BC('#ffb52a', '#ffd06a')), ('orange', 'Orange', BC('#f98f22', '#ffb95e'))), amas(9, 11, 5.6, .85, 3.5, 2.2), forme='entonnoir', bulbe=-.25, onde=.13, gorge=.5)
ch_('trompette', 'Trompettes de la mort', C3(('noir', 'Noires', BC('#4a4248', '#6e646a')),), amas(11, 11, 7, .7, 2.6, 3.4), forme='entonnoir', bulbe=-.3, onde=.16, gorge=.7, lamelles=False)
ch_('champignon_paris', 'Champignons de Paris', C3(('blanc', 'Blancs', BC('#fffaf0', '#f8ead4')), ('brun', 'Bruns', BC('#b98a5c', '#f0dcc0'))), amas(8, 9.5, 4.2, 1.15, 2.9, 2.3), bulbe=.1, onde=.02)
ch_('coulemelle', 'Coulemelles', C3(('beige', 'Beige', BC('#f3dfbd', '#f0dfc6', '#a8794c')),), [(0, 0, 27, 1.05, 9.5, 3.4), (13, -6, 20, .9, 6.6, 3.2), (-10, -8, 15, .9, 3.0, 4.4)], chapeau='chap_ec', forme='plat', anneau=True, bulbe=.8, taches=22, taille_tache=.055, pench=.08)
ch_('russule', 'Russules', C3(('rouge', 'Rouge', BC('#d8364a')), ('verte', 'Verte', BC('#9db86a')), ('violette', 'Violette', BC('#8a5aa8')), ('jaune', 'Jaune', BC('#e8c04a'))), amas(5, 10, 6.5, 1.3, 4.6, 2.1), forme='plat', bulbe=.05, onde=.05)
ch_('bolet_satan', 'Bolets de Satan', C3(('gris', 'Chapeau gris', BC('#d8d2c2', '#d9583e')),), [(0, 0, 9, 3.6, 7.6, 4.4), (11, -4, 6.5, 2.8, 4.9, 3.6)], lamelles=False, bulbe=.8, gorge=.1)
ch_('amanite_phalloide', 'Amanites phalloïdes', C3(('vert', 'Vert pâle', BC('#b9c67a', '#f6f4e2')), ('blanc', 'Blanche', BC('#f6f4ea', '#fbfaf0'))), [(0, 0, 14, 1.2, 5.6, 3.0), (9, 3, 10, 1.05, 3.8, 3.0), (-6, -6, 6, 1., 2.0, 2.6)], anneau=True, bulbe=1.2)
ch_('mycene', 'Mycènes', C3(('gris', 'Grises', BC('#c9c0b8', '#d8d0c8')), ('rose', 'Roses', BC('#f0b4c4', '#f6d4dc')), ('orange', 'Orange', BC('#f49a4a', '#f8caa0'))), amas(17, 8.5, 6.4, .2, 1.25, 1.5), forme='cloche', bulbe=.1, pench=.3, gorge=.2)
LU = {**CH, 'zone_1': O_('champignon', rug=.3, spec=.6, lueur=1.6), 'zone_2': O_('champignon', rug=.5, lueur=.7)}
ch_('mycene_lumineuse', 'Mycènes lumineuses', C3(('turquoise', 'Turquoise', BC('#4cf2d4', '#a8fff0')), ('bleu', 'Bleues', BC('#5aa8ff', '#b8dcff')), ('violet', 'Violettes', BC('#c080ff', '#e6ccff'))), amas(21, 13, 11, .4, 2.6, 2.7, .5), LU, forme='cloche', bulbe=.1, pench=.35, gorge=.2)
ch_('coprin', 'Coprins chevelus', C3(('blanc', 'Blancs', BC('#f8f2e6', '#faf6ec', '#c8a47a')),), [(0, 0, 15, .95, 2.7, 9.0), (6, -2, 12, .85, 2.3, 7.5), (-5, -4, 8, .8, 1.9, 5.6), (-4, 5, 13, .9, 2.4, 8.)], chapeau='chap_ec', forme='oeuf', bulbe=.1, taches=16, taille_tache=.22, pench=.08, gorge=.05)
ch_('lactaire_indigo', 'Lactaires indigo', C3(('bleu', 'Bleu indigo', BC('#5a7fd0', '#8fb0ea')),), amas(5, 9, 5.5, 1.2, 4.4, 1.9), forme='entonnoir', bulbe=0, onde=.06, gorge=.3)
ch_('souris_enoki', 'Énokis', C3(('blanc', 'Blancs', BC('#fffdf4', '#fff8ea')), ('dore', 'Dorés', BC('#f2b45a', '#f6dcae'))), amas(34, 4.6, 11, .17, .62, .55, .25), bulbe=.0, pench=.25)
ch_('champignon_geant', 'Champignon géant', C3(('rouge', 'Rouge', BC('#e63a28')), ('bleu', 'Bleu', BC('#4a8cf0', '#eaf4ff', '#e6fbff')), ('violet', 'Violet', BC('#a060e8', '#f6eaff', '#ffeaff')), ('brun', 'Brun', BC('#b06a3a', '#f0d8b4'))), [(0, 0, 330, 34, 170, 92), (150, -60, 170, 20, 78, 52), (-110, -80, 95, 15, 44, 40)], anneau=True, taches=30, bulbe=.5, pench=.10)
ch_('champignon_geant_plat', 'Champignon géant plat', C3(('turquoise', 'Turquoise', BC('#3cc8b8', '#e0fff8', '#d0fff4')), ('ambre', 'Ambre', BC('#f0a03a', '#fff0d4'))), [(0, 0, 420, 26, 210, 60), (120, 70, 250, 17, 110, 36)], forme='plat', bulbe=.6, pench=.16, onde=.05)
ch_('rond_fees', 'Rond de fées', C3(('blanc', 'Blanc', BC('#fff6e6')), ('rouge', 'Rouge', BC('#e23a2c'))), lambda g: [(np.cos(a) * 95 * (r := g.uniform(.94, 1.06)), np.sin(a) * 95 * r, 9 * (e := g.uniform(.6, 1.3)), 1.1 * e, 4.2 * e, 2.6 * e) for a in np.linspace(0, 2 * pi, 27)[:-1]], bulbe=.35)


@modele('morille', 'Morilles', 'champignons', C3(('blonde', 'Blondes', BC('#e0b468', '#f6e8cc')), ('brune', 'Brunes', BC('#8a6242', '#ecdcc0'))), CH, vent=0)
def _(l, g):
    m = Plante(1)
    for i in range(5):
        a = i * 2.4; e = g.uniform(.6, 1.2); p = np.array([np.cos(a), np.sin(a), 0]) * 7 * np.sqrt(i / 5); tige(m, [p - Z3 * .3, p + Z3 * 2 * e, p + Z3 * 4.6 * e], [1.35 * e, 1.05 * e, 1.1 * e], niv(l, 12, 8, 5), 'zone_2', 'pied', ao=[.6, 1, .8], fl=(0, 0)); V, F = ico(niv(l, 3, 3, 2, 1)); D = unit(np.random.default_rng(i).normal(size=(62, 3))); from scipy.spatial import cKDTree; d, _j = cKDTree(D).query(V, k=2); b = np.clip((d[:, 1] - d[:, 0]) / .13, 0, 1); Q = V * (1 - .30 * b * (l < 3))[:, None] * [2.0 * e, 2.0 * e, 3.4 * e]; Q[:, :2] *= (1 - .28 * V[:, 2])[:, None]; q = m.ajoute(Q + p + Z3 * 7.2 * e, F, V[:, :2] * .5 + .5, 'zone_1', ao=1 - .62 * b); vers(q, 'uni' if 0 else 'chap')
    return m.fini()
@modele('vesse_loup', 'Vesses-de-loup', 'champignons', C3(('blanc', 'Blanches', BC('#fbf4e4', '#f0e4cc')),), CH, vent=0)
def _(l, g):
    m = Plante(1)
    for i in range(7): a = i * 2.4; e = g.uniform(.5, 1.25); V, F = ico(niv(l, 3, 2, 1)); Q = V * [2.6, 2.6, 2.7]; Q[:, :2] *= np.interp(V[:, 2], [-1, -.3, .3, 1], [.62, .72, 1., 1.])[:, None]; Q = Q * (1 + .03 * bruit3(V, i, 9, 2))[:, None] * e; q = m.ajoute(Q + [np.cos(a) * 8 * np.sqrt(i / 7), np.sin(a) * 8 * np.sqrt(i / 7), 2.1 * e], F, V[:, :2] * .5 + .5, 'zone_1', ao=np.interp(V[:, 2], [-1, 0], [.5, 1])); vers(q, 'chap_ec')
    return m.fini()
@modele('clavaire', 'Clavaires corail', 'champignons', C3(('orange', 'Orange', BC('#ff9a4a')), ('rose', 'Rose', BC('#ff8fa4')), ('jaune', 'Jaune', BC('#ffd84a')), ('violet', 'Violet', BC('#a878e0'))), CH, vent=0)
def _(l, g):
    m = Plante(1)
    def pousse(p, d, L, r, k):
        P, e = arc(p, d, L, g.uniform(-.3, .3), 4); tige(m, P, np.linspace(r, r * .72, 4), niv(l, 6, 5, 4, 3), 'zone_1', 'pied', ao=np.linspace(.45, .8, 4) if k > 2 else np.linspace(.8, 1.1, 4), fl=(0, 0))
        if k: [pousse(P[-1], unit(e + g.normal(0, .42, 3) + Z3 * .25), L * .72, r * .7, k - 1) for _ in range(3 if k > 1 else 2)]
    for i in range(6): a = i * 2.4; pousse(np.array([np.cos(a) * 1.8, np.sin(a) * 1.8, -.2]), unit([np.cos(a) * .55, np.sin(a) * .55, 1]), 2.7, .62, niv(l, 3, 2, 1))
    return m.fini()


# ---- bois mort
EC = {'chene': 'ecorce_chene', 'pin': 'ecorce_pin', 'bouleau': 'ecorce_bouleau', 'hetre': 'ecorce_hetre', 'sapin': 'ecorce_sapin'}
def BM(e='chene', bois='coupe_bois'): return {'ecorce': O_(EC[e]), 'coupe': O_(bois, rug=.85), 'bois': O_('bois_mort'), 'zone_3': K_('mousse'), 'zone_1': O_('champignon', rug=.55), 'zone_2': O_('champignon', rug=.7)}
MV = C3(('mousse', 'Mousse verte', ['#e8a860', '#fff0d8', '#84a647']), ('sombre', 'Mousse sombre', ['#c98a58', '#f4e4c8', '#6f9a44']), ('neige', 'Enneigé', ['#c98a58', '#f4e4c8', '#f4f9ff']))

HZ = np.linspace(0, 1, 13) ** 1.5


def rondin(m, l, g, P, r, mat='ecorce', moussu=.5, bouts=(1, 1), gr=0, bosse=.05, tuile=60, casse=0., pied=0., creux=0.):
    """tronc coupé : écorce, deux bouts avec leurs cernes, mousse sur le dessus"""
    P = np.asarray(P, float); co = niv(l, 36 if pied else 24, 20 if pied else 14, 10 if pied else 8, 6); idx = niv(l, slice(None), slice(None, None, 1 if pied else 2), slice(None, None, 3), slice(None, None, 6)); n0 = len(P); q0 = np.unique(np.r_[np.arange(n0)[idx], n0 - 1]); r = np.broadcast_to(np.asarray(r, float), (n0,))[q0]; P = P[q0]; V = m.tube(P, r, co, mat, tuile, bosse=bosse, graine=gr, pied=pied, ao=.95); e = m.parts[-1]
    if casse: d = unit(P[-1] - P[-2]); k = np.random.default_rng(gr); t = np.abs(np.sin(np.arange(co + 1) * 2.7 + gr)) * k.uniform(.3, 1, co + 1); t[-1] = t[0]; e[0][-(co + 1):] += d * (t * casse)[:, None]; V[-1] = e[0][-(co + 1):]
    for b, i, s in ((bouts[0], 0, -1), (bouts[1], -1, 1)):
        if not b: continue
        c = V[i, :-1].mean(0); d = unit(P[i] - P[1 if i == 0 else -2]); q = V[i, :-1]; n = len(q); a, bb = repere(d); u = np.c_[(q - c) @ a, (q - c) @ bb]; R = np.linalg.norm(u, axis=1).max(); k = np.arange(n); f = np.c_[k * 0, k + 1, (k + 1) % n + 1]
        if creux: 
            w = c + (q - c) * (1 - creux); z = w - d * min(R * 2.2, .8 * np.linalg.norm(P[-1] - P[0])); m.ajoute(np.r_[q, w], np.c_[k, (k + 1) % n, (k + 1) % n + n, k + n], np.r_[u, u * (1 - creux)] / R * .47 + .5, 'coupe'); m.ajoute(np.r_[w, z], np.c_[k, (k + 1) % n, (k + 1) % n + n, k + n], np.c_[np.r_[k, k] / n * 2, np.r_[k * 0, k * 0 + 1]], 'bois', ao=np.r_[k * 0 + .7, k * 0 + .15]); m.ajoute(np.r_[[z.mean(0)], z], f, np.r_[[[.5, .5]], u / R * .4 + .5], 'bois', ao=.1); 
        else: m.ajoute(np.r_[[c + d * (casse * .3 if s > 0 else 0)], q], f, np.r_[[[.5, .5]], u / R * .47 + .5], 'coupe' if not casse or s < 0 else 'bois', ao=np.r_[1, np.full(n, .85)])
        for w in m.parts[-(3 if creux else 1):]:
            if (w[1] @ d).mean() < 0 and not creux: w[1] = -w[1]; w[4] = w[4][:, ::-1]
        if creux:
            w = m.parts[-3]; 
            if (w[1] @ d).mean() < 0: w[1] = -w[1]; w[4] = w[4][:, ::-1]
            w = m.parts[-2]; cen = c - d * R; 
            if ((w[1] * (cen - w[0])).sum(1)).mean() < 0: w[1] = -w[1]; w[4] = w[4][:, ::-1]
            w = m.parts[-1]
            if (w[1] @ d).mean() < 0: w[1] = -w[1]; w[4] = w[4][:, ::-1]
    if moussu: m.coque(e, 'zone_3', 1 - moussu * 1.15, .45, min(1.6, np.max(r) * .09), 30, mousse3(gr + 3))
    return e, V


def consoles(m, l, g, P, r, n, taille, cote=None, mat='zone_1'):
    """polypores en étagères le long d'un tronc"""
    P = np.asarray(P, float); r = np.broadcast_to(r, (len(P),))
    for i in range(int(n * niv(l, 1, .7, .4, .2))):
        t = g.uniform(.12, .85) * (len(P) - 1); k = int(t); c = P[k] + (P[k + 1] - P[k]) * (t - k); d = unit(P[k + 1] - P[k]); a = g.uniform(0, 2 * pi) if cote is None else cote + g.uniform(-1, 1) * .75; u = np.array([np.cos(a), np.sin(a), 0]); u = unit(u - d * (u @ d)); s = taille * g.uniform(.6, 1.3); f0 = 0 if abs(d[2]) > .5 else g.uniform(-.35, .95); h = Z3; w = np.cross(h, u); q = c + (u * np.cos(f0) + Z3 * np.sin(f0)) * r[k] * .86; nn = niv(l, 11, 7, 5); f = np.linspace(-pi / 2, pi / 2, nn); an = np.linspace(0, 1, niv(l, 4, 3, 2)); 
        V = np.concatenate([q + (u * (np.cos(f) * s * x)[:, None] + w * (np.sin(f) * s * x * 1.15)[:, None]) + h * (s * .30 * (1 - x ** 2) + .04 * s * np.sin(f * 5) * x)[:, None] for x in an]); i_, j_ = np.meshgrid(np.arange(len(an) - 1), np.arange(nn - 1), indexing='ij'); z = (i_ * nn + j_).ravel(); F = np.c_[z, z + 1, z + nn + 1, z + nn]; U = np.concatenate([np.c_[.5 + np.sin(f) * x * .48, .5 + np.cos(f) * x * .48] for x in an]); o = m.ajoute(V, F, U, mat, ao=np.repeat(np.interp(an, [0, 1], [.6, 1]), nn)); dessus(o, h); vers(o, 'chap', False)
        B = V[-nn:]; o = m.ajoute(np.r_[[q - h * s * .22], B], np.c_[np.zeros(nn - 1, int), np.arange(1, nn), np.arange(2, nn + 1)], np.r_[[[.5, .5]], .5 + np.c_[np.sin(f), np.cos(f)] * .48], 'zone_2', ao=np.r_[.45, np.full(nn, .85)]); dessus(o, -h); vers(o, 'lam', False)


def bm_(id, nom, e='chene', var=MV, **k):
    def d(f):
        @modele(id, nom, 'bois_mort', var, BM(e, **k), vent=0)
        def _(l, g):
            m = Plante(1); f(m, l, g); P = np.concatenate([p[0] for p in m.parts if p[5] in ('ecorce', 'bois')])
            if not m.ucx: boite_ucx(m, P)
            return m.fini()
    return d
def couche(L, r, g, dz=.82, courbe=.05): t = np.linspace(-.5, .5, 8); return np.c_[t * L, np.sin(t * 4 + 1) * L * courbe, np.full(8, r * dz) + np.cos(t * 3) * L * .01]


for i, (nm, e, r, h, po) in enumerate((('Souche moussue', 'chene', 26, 34, 6), ('Souche de pin', 'pin', 20, 26, 0), ('Souche de bouleau', 'bouleau', 14, 30, 4), ('Petite souche', 'hetre', 12, 18, 0))):
    @bm_(f'souche_{i + 1}', nm, e)
    def _(m, l, g, r=r, h=h, po=po, i=i):
        P = np.c_[HZ * 0, HZ * 0, HZ * h]; rondin(m, l, g, P, r * (1 - .04 * HZ), gr=i + 11, bouts=(0, 1), pied=1.1, moussu=.55, bosse=.06); po and consoles(m, l, g, P, r * 1.0, po, r * .42)
@bm_('souche_creuse', 'Souche creuse', 'chene')
def _(m, l, g): P = np.c_[HZ * 0, HZ * 0, HZ * 52]; rondin(m, l, g, P, 34, gr=5, bouts=(0, 1), pied=1.2, creux=.26, moussu=.6)
@bm_('souche_cassee', 'Souche brisée', 'sapin')
def _(m, l, g): P = np.c_[HZ * 6, HZ * 0, HZ * 75]; rondin(m, l, g, P, 24 - 5 * HZ, gr=8, bouts=(0, 1), pied=1.0, casse=34, moussu=.4); consoles(m, l, g, P, 20, 5, 9)
for i, (nm, e, r, L, po, mo) in enumerate((('Tronc couché moussu', 'chene', 24, 320, 8, .75), ('Tronc de pin couché', 'pin', 20, 360, 0, .35), ('Bouleau tombé', 'bouleau', 12, 300, 7, .35), ('Vieux tronc couché', 'sapin', 31, 440, 11, .85))):
    @bm_(f'tronc_couche_{i + 1}', nm, e)
    def _(m, l, g, r=r, L=L, po=po, mo=mo, i=i):
        P = couche(L, r, g); R = np.linspace(r, r * .72, 8); rondin(m, l, g, P, R, gr=i + 21, moussu=mo); po and consoles(m, l, g, P, R, po, r * .5, -pi / 2)
        for j in range(4): t = 1 + j * 1.6; k = int(t); a = g.uniform(-.3, 1.2) if j % 2 else g.uniform(1.9, 3.3); u = np.array([.25, np.cos(a), max(.25, np.sin(a))]); Q, _d = arc(P[k] + unit(u) * R[k] * .5, u, r * g.uniform(1.3, 2.6), .2, 4); rondin(m, min(l + 1, 3), g, Q, np.linspace(r * .24, r * .16, 4), gr=j, bouts=(0, 1), moussu=mo * .6, casse=r * .2)
@bm_('tronc_creux', 'Tronc creux couché', 'chene')
def _(m, l, g): P = couche(300, 42, g, .85, .03); rondin(m, l, g, P, np.linspace(44, 38, 8), gr=31, moussu=.85, creux=.2); consoles(m, l, g, P, 40, 7, 13, -pi / 2)
@bm_('pont_tronc', 'Tronc formant un pont', 'chene')
def _(m, l, g): t = np.linspace(-.5, .5, 12); P = np.c_[t * 720, np.sin(t * 5) * 14, 34 + 30 * np.cos(t * pi)]; rondin(m, l, g, P, np.linspace(40, 30, 12), gr=36, moussu=.9)


def branche(m, l, g, p, d, L, r, k, mat='ecorce', moussu=0.):
    P, e = arc(p, d, L, g.uniform(-.35, .35), 6); P += np.r_[[np.zeros(3)], np.cumsum(g.normal(0, L * .018, (5, 3)), 0)]; rr = np.linspace(r, r * .45, 6); P[:, 2] = np.maximum(P[:, 2], rr * .9); m.tube(P[::niv(l, 1, 1, 2)], rr[::niv(l, 1, 1, 2)], niv(l, 9, 6, 4, 3) if k > 0 else niv(l, 6, 4, 3), mat, 30, ferme=True, bosse=.06 if k > 1 and l == 0 else 0, ao=.95)
    q0 = m.parts[-2]
    if k > 1: e0 = -unit(P[1] - P[0]); A0, B0 = repere(e0); n0 = niv(l, 9, 6, 4); m.disque(P[0], e0, np.full(n0, r * 1.02), A0, B0, 'coupe')
    if moussu and l < 3: m.coque(q0, 'zone_3', 1 - moussu, .4, .7, 25, mousse3(4))
    if k and not (l > 2 and k < 2): [branche(m, l, g, P[j], unit(unit(P[min(j + 1, 5)] - P[j]) + g.normal(0, .55, 3) * [1, 1, .55]), L * g.uniform(.4, .62), rr[j] * .68, k - 1, mat, 0) for j in (2, 3, 4, 5)[:4]]
for i, (nm, e, L, r, k) in enumerate((('Grande branche tombée', 'chene', 190, 7, 2), ('Branche de pin', 'pin', 130, 4.5, 2), ('Branche de bouleau', 'bouleau', 110, 3, 2))):
    @bm_(f'branche_{i + 1}', nm, e)
    def _(m, l, g, L=L, r=r, k=k): branche(m, l, g, np.array([-L * .5, 0, r]), [1, .1, .06], L, r, k, moussu=.5)
@bm_('brindilles', 'Brindilles au sol', 'hetre')
def _(m, l, g):
    for i in range(niv(l, 30, 18, 9, 5)): a = g.uniform(0, 6.3); q = 38 * np.sqrt(g.random()); f = g.uniform(0, 6.3); P, _d = arc([np.cos(a) * q, np.sin(a) * q, .6 + g.random() * 1.5], [np.cos(f), np.sin(f), .02], g.uniform(14, 38), g.uniform(-.2, .2), 4); m.tube(P, np.linspace(.75, .35, 4), niv(l, 5, 4, 3), 'ecorce', 20)
    m.ucx = []
@bm_('fagot', 'Tas de branches', 'sapin')
def _(m, l, g):
    for i in range(niv(l, 26, 20, 12, 7)): f = g.normal(0, .5) + (pi if i % 2 else 0); L = g.uniform(90, 150); z = 4 + 30 * (1 - abs(g.uniform(-1, 1))) * (i / 26) ** .5; y = g.normal(0, 22) * (1 - z / 60); u = np.array([np.cos(f), np.sin(f), g.normal(0, .07)]); P, _d = arc(np.array([0, y, z]) - u * L / 2, u, L, g.uniform(-.15, .15), 5); m.tube(P, np.linspace(1, .5, 5) * g.uniform(2, 4), niv(l, 7, 5, 4, 3), 'ecorce', 30, ferme=True)
@bm_('buches', 'Tas de bûches', 'hetre')
def _(m, l, g):
    n = 0
    for k in range(5):
        for j in range(6 - k): y = (j - (5 - k) / 2) * 19; z = 9 + k * 16.5; r = g.uniform(8.6, 9.8); dx = g.normal(0, 3); rondin(m, min(l + 1, 3), g, [[-32 + dx, y, z], [-8 + dx, y, z], [32 + dx, y, z]], r, gr=n, moussu=.25 if k > 2 else 0, bosse=.03, tuile=40); n += 1
@bm_('rondins_banc', 'Banc en rondins', 'chene')
def _(m, l, g): P = couche(170, 17, g, 0, 0); P[:, 2] = 38; P[:, 1] = 0; rondin(m, l, g, P, 17, gr=3, moussu=.0, bosse=.02); [rondin(m, l, g, [[x, -4, 0], [x, -4, 12], [x, -4, 26]], 15, gr=int(x + 90), moussu=.4) for x in (-55, 55)]
for i, (nm, e, h, r) in enumerate((('Arbre mort', 'chene', 620, 18), ('Pin mort', 'pin', 820, 16), ('Vieil arbre tordu', 'hetre', 430, 26))):
    @modele(f'arbre_mort_{i + 1}', nm, 'bois_mort', C3(('gris', 'Bois gris', ['#ffffff'] * 2 + ['#8fae4c']),), {'ecorce': O_('bois_mort'), 'zone_3': K_('mousse')}, vent=0)
    def _(l, g, h=h, r=r, i=i):
        from arbres import Arbre; from cat_arbres import garde
        A = garde(f'mort{i}', lambda: Arbre(41 + i, h=h, rt=r, rx=h * (.34 if i != 2 else .6), z0=.35 if i < 2 else .22, nue=True, brindilles=True, na=620, nb=9, courbe=.10 + .12 * (i == 2), bosse=.12, pied=1.2, rp=.5, D=h * .032, tropisme=-.02)); m = A.mailler(l); m.coque(m.parts[0], 'zone_3', .15, .4, 1.4, 30, mousse3(5), unit([.3, .8, .25]), zmin=None); m.ucx.append(('tronc', r * 1.15, h * .4)); return m.fini()
@bm_('racines', 'Racines apparentes', 'hetre')
def _(m, l, g):
    for i in range(niv(l, 11, 9, 6, 4)): a = i * 2 * pi / 11 + g.normal(0, .15); L = g.uniform(90, 160); t = np.linspace(0, 1, 9); P = np.c_[np.cos(a + .5 * np.sin(t * 4 + i)) * (t * L + 1), np.sin(a + .5 * np.sin(t * 4 + i)) * (t * L + 1), 15 * (1 - t) ** 2 + 5 * np.sin(t * 9 + i) * (1 - t) - 4 * t]; m.tube(P, 9 * (1 - t) ** .7 + 1, niv(l, 9, 7, 5, 4), 'ecorce', 40, bosse=.08, graine=i); m.coque(m.parts[-1], 'zone_3', .45, .4, .8, 28, mousse3(i))
    m.ucx = []
@bm_('polypores', 'Polypores sur tronc', 'hetre', C3(('ambre', 'Ambre', ['#e8a04c', '#fff0d8', '#84a647']), ('rouge', 'Rouge', ['#c8452e', '#ffe0b8', '#8fb84a']), ('blanc', 'Blanc', ['#f6ecd8', '#fff8ea', '#84a647'])))
def _(m, l, g): P = np.c_[HZ * 8, HZ * 0, HZ * 130]; rondin(m, l, g, P, 18 - 3 * HZ, gr=9, bouts=(0, 1), pied=.8, casse=22, moussu=.4); consoles(m, l, g, P, 16, 15, 13, -1.3)
@bm_('pleurotes', 'Pleurotes sur bûche', 'chene', C3(('gris', 'Gris', ['#c9c4bc', '#fbf6ec', '#84a647']), ('rose', 'Roses', ['#ffa8b4', '#ffe8ea', '#84a647']), ('jaune', 'Jaunes', ['#ffd45a', '#fff6d8', '#84a647'])))
def _(m, l, g): P = couche(85, 13, g, .85, .02); rondin(m, l, g, P, 13, gr=4, moussu=.45); consoles(m, l, g, P, 13, 15, 9, -1.1)


# ---- rochers
VR = C3(('mousse', 'Mousse verte', ['#ffffff', '#ffffff', '#84a647']), ('sombre', 'Mousse sombre', ['#ffffff', '#ffffff', '#6f9a44']), ('neige', 'Enneigé', ['#ffffff', '#ffffff', '#f4f9ff']))
R2 = {'roche': O_('roche_strates', rug=.9), 'zone_3': K_('mousse')}; R3 = {'roche': O_('galet', rug=.5), 'zone_3': K_('mousse')}
RG = {'zone_1': O_('roche', rug=.85), 'zone_3': K_('mousse')}
def ro_(id, nom, blocs, var=VR, mats=RO, seuil=.45, fam='rochers', **k):
    """blocs : [(graine, (rx, ry, rz), (x, y, z))]"""
    @modele(id, nom, fam, var, mats, 'Rocher', vent=0)
    def _(l, g):
        m = Plante(1); B = blocs(g) if callable(blocs) else blocs; gros = max(max(b[1]) for b in B)
        for gr, r, c in B:
            petit = max(r) < gros * .45; q = dict(sub=3 if petit else 4); q.update({a: b for a, b in k.items() if a != 'mousse'}); q['sub'] = min(q['sub'], (3 if petit else 4) - (len(B) > 4) - (len(B) > 15 and petit)); a = rocher(m, gr, r, c, l, tuile=max(45, gros * .8), **q)
            if k.get('mousse', 1) and l < 3: m.coque(a, 'zone_3', seuil, .45, min(3, max(r) * .035), 34, mousse3(gr))
            if len(m.ucx) < 6 and not petit: boite_ucx(m, a[0])
        return m.fini()
ro_('rocher_petit', 'Petit rocher', [(31, (26, 22, 18), (0, 0, 0))]); ro_('rocher_rond', 'Rocher rond', [(33, (52, 48, 42), (0, 0, 0))], coupes=5, bosse=.14); ro_('rocher_pointu', 'Rocher pointu', [(35, (48, 42, 96), (0, 0, 0)), (36, (24, 20, 40), (44, -22, 0))], seuil=.55); ro_('rocher_plat', 'Rocher plat', [(37, (92, 70, 24), (0, 0, 0))])
ro_('rocher_grand', 'Gros rocher', [(39, (170, 130, 140), (0, 0, 0)), (40, (62, 50, 44), (150, -80, 0)), (41, (40, 34, 26), (-150, -90, 0))]); ro_('rocher_fendu', 'Rocher fendu', [(43, (86, 60, 96), (-48, 0, 0)), (44, (78, 64, 84), (58, 8, 0))]); ro_('rochers_groupe', 'Groupe de rochers', [(45, (70, 56, 58), (0, 0, 0)), (46, (48, 40, 40), (74, 24, 0)), (47, (38, 34, 26), (-62, -28, 0)), (48, (22, 18, 15), (30, -62, 0)), (49, (16, 13, 11), (62, -50, 0))])
ro_('falaise_1', 'Pan de falaise', [(51, (260, 120, 250), (0, 0, 0)), (52, (130, 90, 130), (220, -50, 0)), (53, (110, 80, 90), (-230, -60, 0))], coupes=26, seuil=.6, enfonce=.5); ro_('falaise_2', 'Haute falaise', [(55, (200, 130, 420), (0, 0, 0)), (56, (140, 100, 230), (190, -30, 0)), (57, (120, 90, 150), (-180, -50, 0))], coupes=30, seuil=.62, enfonce=.5); ro_('arche', 'Arche de pierre', [(61, (80, 80, 200), (-190, 0, 0)), (62, (85, 80, 190), (190, 0, 0)), (63, (300, 82, 66), (0, 0, 235))], coupes=20, enfonce=.3)
ro_('menhir', 'Pierre dressée', [(65, (38, 26, 130), (0, 0, 0))], coupes=18, seuil=.5, enfonce=.7); ro_('marches', 'Marches de pierre', [(66 + i, (72, 34, 13 + i * 9), (0, i * 38, 0)) for i in range(6)], coupes=16, enfonce=.2, seuil=.62); ro_('dalles', 'Dalles de sentier', lambda g: [(80 + i, (30 * g.uniform(.7, 1.2), 25 * g.uniform(.7, 1.2), 7), ((i % 2 - .5) * 34 + g.normal(0, 6), i * 34 - 100, -2)) for i in range(7)], coupes=16, enfonce=.3, seuil=.86)
ro_('eboulis', 'Éboulis', lambda g: [(100 + i, tuple(np.array([1, .8, .7]) * g.uniform(9, 42) * (1 - i / 40)), (g.normal(0, 80), g.normal(0, 55), 0)) for i in range(22)], seuil=.6); ro_('cailloux', 'Cailloux', lambda g: [(130 + i, tuple(np.array([1, .85, .6]) * g.uniform(2.5, 7)), (np.cos(i * 2.4) * 6.4 * np.sqrt(i + .3), np.sin(i * 2.4) * 6.4 * np.sqrt(i + .3), 0)) for i in range(26)], seuil=.75, sub=2)
ro_('galets', 'Galets de rivière', lambda g: [(160 + i, tuple(np.array([1, .8, .48]) * g.uniform(5, 13)), (np.cos(i * 2.4) * 11 * np.sqrt(i + .3), np.sin(i * 2.4) * 11 * np.sqrt(i + .3), 0)) for i in range(24)], C3(('gris', 'Gris', ['#ffffff'] * 3),), R3, coupes=0, bosse=.06, mousse=0, sub=3); ro_('cairn', 'Cairn', lambda g: [(190 + i, (26 - i * 3.4, 22 - i * 2.8, 9.5 - i * .9), (g.normal(0, 1.4), g.normal(0, 1.4), sum((9.5 - j * .9) * 1.55 for j in range(i)))) for i in range(7)], C3(('gris', 'Gris', ['#ffffff'] * 3),), R3, coupes=3, bosse=.05, mousse=0, enfonce=.18, sub=3)
ro_('rocher_riviere', 'Rochers de rivière', [(201, (74, 60, 40), (0, 0, 0)), (202, (44, 36, 26), (80, 26, 0)), (203, (30, 26, 16), (-66, -30, 0))], coupes=3, bosse=.10, mats=R3, seuil=.6); 
VS = C3(('ocre', 'Ocre', ['#ffffff', '#ffffff', '#b2b85a']), ('neige', 'Enneigé', ['#ffffff', '#ffffff', '#f4f9ff']))
ro_('gres_bloc', 'Bloc de grès', [(211, (95, 72, 58), (0, 0, 0)), (212, (40, 34, 24), (92, -40, 0))], VS, R2, strates=17, seuil=.62); ro_('gres_colonne', 'Colonne de grès', [(214, (75, 68, 250), (0, 0, 0)), (215, (60, 50, 50), (82, -30, 0))], VS, R2, strates=34, seuil=.7, coupes=10); ro_('gres_plateau', 'Plateau de grès', [(217, (230, 170, 80), (0, 0, 0)), (218, (150, 110, 60), (30, 10, 92))], VS, R2, strates=24, seuil=.66)
for v, n, c in (('mousse', 'Rocher couvert de mousse', .05), ):
    ro_('rocher_couvert', n, [(221, (80, 66, 60), (0, 0, 0)), (222, (36, 30, 24), (76, -34, 0))], seuil=c)
@modele('coussin_mousse', 'Coussins de mousse', 'rochers', C3(('vert', 'Verte', ['#90b247']), ('sombre', 'Vert sombre', ['#7aa848']), ('dore', 'Dorée', ['#dcd05a'])), {'zone_1': O_('mousse', rug=.95)}, vent=0)
def _(l, g):
    m = Plante(1)
    for i in range(7): a = i * 2.4; e = g.uniform(.55, 1.2); q = 24 * np.sqrt(i / 7); V, F = ico(niv(l, 3, 2, 1)); k = V[:, 2] > -.35; Q = V * [17, 15, 8.5] * e * (1 + .09 * bruit3(V, i, 4, 3))[:, None]; Q[:, 2] = np.maximum(Q[:, 2], -1); m.ajoute(Q + [np.cos(a) * q, np.sin(a) * q, 0], F[k[F].all(1)], (Q[:, :2] + [i * 7, 0]) / 26, 'zone_1', ao=np.interp(V[:, 2], [-.3, .5], [.45, 1]))
    return m.fini()
@modele('cristaux', 'Cristaux', 'rochers', C3(('bleu', 'Bleus', ['#8fd0ff']), ('violet', 'Violets', ['#c49aff']), ('vert', 'Verts', ['#8ff0c4']), ('rose', 'Roses', ['#ffb0dc'])), {'zone_1': O_('petales', rug=.12, spec=.9, nor=False, lueur=.35), 'roche': O_('roche')}, vent=0)
def _(l, g):
    m = Plante(1); a = rocher(m, 231, (48, 42, 20), lod=l, sub=3); boite_ucx(m, a[0])
    for i in range(niv(l, 15, 12, 8, 5)):
        f = i * 2.4; q = 30 * np.sqrt(i / 15); h = g.uniform(28, 78) * (1.15 - i / 20); r = h * g.uniform(.09, .13); d = unit([np.cos(f) * .55 * i / 15, np.sin(f) * .55 * i / 15, 1] + g.normal(0, .10, 3)); A, B = repere(d); t = np.arange(6) * pi / 3 + g.uniform(0, 1); ri = lambda z, k: np.array([np.cos(f) * q, np.sin(f) * q, 4]) + d * z + (A * np.cos(t)[:, None] + B * np.sin(t)[:, None]) * r * k; X = np.concatenate([ri(0, .8), ri(h * .78, 1.), ri(h, .06)])
        for s in range(6):
            e = (s + 1) % 6; F4 = np.array([X[s], X[e], X[6 + e], X[6 + s], X[12 + e], X[12 + s]]); w = m.ajoute(F4, [(0, 1, 2, 3)], np.array([(0, 0), (1, 0), (1, .8), (0, .8), (.6, 1), (.4, 1)]), 'zone_1', ao=[.55, .55, .95, .95, 1, 1]); vers(w, 'uni', False); w = m.ajoute(F4[2:], [(1, 0, 2, 3)], np.array([(1, 0), (0, 0), (.6, 1), (.4, 1)]), 'zone_1'); vers(w, 'uni', False)
    return m.fini()

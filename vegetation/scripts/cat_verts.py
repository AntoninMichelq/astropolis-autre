"""Buissons et haies, plantes tropicales, plantes d'eau, lianes, cultures."""
from petites import *
from lot1 import herbe
from cat_arbres import arbre, V, FR
from cat_fleurs import *
from cat_fleurs import _  # noqa
from arbres import Arbre
from scipy.spatial import cKDTree


# ---- buissons à charpente
def buisson(id, nom, var, feuille, h, rx, ecorce='ecorce_hetre', carte=34, n=750, fleurs=None, pf=0., fruit=None, forme='boule', **k):
    arbre(id, nom, var, feuille, ecorce, h, k.pop('rt', 2.6), rx, ages='a', lieu='buissons', z0=k.pop('z0', .10), nb=k.pop('nb', 8), rp=k.pop('rp', .46), forme=forme, carte=carte, ncartes=n, D=k.pop('D', 9), na=k.pop('na', 420), tuile=25, pied=.2, bosse=0, fleurs=fleurs, part_fleurs=pf, fruit=fruit, courbe=.05, **k)
buisson('buisson_rond', 'Buisson', V(('vert', 'Vert', '#a5d152'), ('sombre', 'Vert sombre', '#76b04c'), ('automne', 'Automne', '#e29a40')), 'hetre', 105, 68)
buisson('buisson_bas', 'Buisson bas', V(('vert', 'Vert', '#b0d95a'), ('sombre', 'Vert sombre', '#7fb650')), 'laurier', 62, 70, n=560, carte=30)
buisson('buisson_sauvage', 'Buisson sauvage', V(('vert', 'Vert', '#a8cf58'), ('automne', 'Automne', '#d9853c')), 'charme' if 0 else 'bouleau', 170, 105, n=950, carte=42, forme='large')
buisson('noisetier', 'Noisetier', V(('vert', 'Vert', '#a4cf54'), ('dore', 'Doré', '#ecc848')), 'tilleul', 290, 150, rt=4.5, carte=58, D=14)
buisson('houx', 'Houx', V(('rouge', 'Baies rouges', ['#5fa04a', '#ea2a2a']), ('panache', 'Vert clair', ['#a3c866', '#ea2a2a'])), 'houx', 190, 78, fruit=dict(n=260, r=1.35), carte=38, n=900, forme='haut')
buisson('laurier', 'Laurier', V(('vert', 'Vert', '#72b44a'),), 'laurier', 210, 95, carte=46, n=850)
buisson('hortensia', 'Hortensia', V(('bleu', 'Bleu', ['#86c452', '#8fb2ff']), ('rose', 'Rose', ['#86c452', '#ffa2c8']), ('blanc', 'Blanc', ['#86c452', '#fbfff2']), ('violet', 'Violet', ['#86c452', '#c09aff'])), 'magnolia', 115, 82, fleurs='fl_pompon', pf=.40, carte=36, n=700, z0=.08)
buisson('rosier', 'Rosier buisson', V(('rose', 'Rose', ['#84bf50', '#ff8fb6']), ('rouge', 'Rouge', ['#84bf50', '#e2243c']), ('blanc', 'Blanc', ['#84bf50', '#fff8f2'])), 'cerisier', 125, 72, fleurs='fl_pommier', pf=.34, carte=30, n=800)
buisson('azalee', 'Azalée', V(('rose', 'Rose vif', ['#7fbb4e', '#ff6fb4']), ('blanc', 'Blanche', ['#7fbb4e', '#ffffff']), ('rouge', 'Rouge', ['#7fbb4e', '#f0404a'])), 'buis', 85, 75, fleurs='fl_hibiscus', pf=.72, carte=27, n=850)
buisson('camelia', 'Camélia', V(('rouge', 'Rouge', ['#5d9f48', '#e0304a']), ('rose', 'Rose', ['#5d9f48', '#ffa6c2']), ('blanc', 'Blanc', ['#5d9f48', '#fffaf4'])), 'laurier', 185, 88, fleurs='fl_magnolia', pf=.22, carte=42, n=850)
buisson('hibiscus', 'Hibiscus', V(('rouge', 'Rouge', ['#7dbb4c', '#f0323c']), ('jaune', 'Jaune', ['#7dbb4c', '#ffd23a']), ('rose', 'Rose', ['#7dbb4c', '#ff86ba'])), 'cerisier', 175, 90, fleurs='fl_hibiscus', pf=.28, carte=42, n=800)
buisson('lilas', 'Lilas', V(('mauve', 'Mauve', ['#93c656', '#c6a2ff']), ('blanc', 'Blanc', ['#93c656', '#ffffff']), ('pourpre', 'Pourpre', ['#93c656', '#9a58c8'])), 'tilleul', 280, 125, fleurs='fl_lilas', pf=.42, carte=52, n=800, rt=4, D=13)
buisson('buddleia', 'Buddleia', V(('violet', 'Violet', ['#9cc070', '#9a6ae8']), ('rose', 'Rose', ['#9cc070', '#f088c0'])), 'saule', 230, 130, fleurs='fl_lilas', pf=.35, carte=48, n=700, forme='large', rt=3.5, D=12)
buisson('forsythia', 'Forsythia', V(('jaune', 'Jaune', ['#b5d85a', '#ffdc1f']),), 'cerisier', 190, 105, fleurs='fl_cerisier', pf=.94, carte=36, n=850)
buisson('genet', 'Genêt', V(('jaune', 'Jaune', ['#8fbe58', '#ffd21a']),), 'olivier', 150, 85, fleurs='fl_mimosa', pf=.55, carte=36, n=800, forme='haut')
buisson('bruyere', 'Bruyère', V(('rose', 'Rose', ['#8db06a', '#e47ac0']), ('blanc', 'Blanche', ['#8db06a', '#fff4fa']), ('pourpre', 'Pourpre', ['#8db06a', '#a8489a'])), 'cypres', 42, 46, fleurs='fl_lilas', pf=.62, carte=16, n=800, D=5, rt=1.2)
buisson('myrtillier', 'Myrtillier', V(('bleu', 'Myrtilles', ['#8ec456', '#4a5cc0']), ('automne', 'Automne', ['#e0563a', '#3f4ea8'])), 'buis', 58, 46, fruit=dict(n=230, r=1.25), carte=20, n=750, D=6, rt=1.4)
buisson('framboisier', 'Framboisier', V(('rouge', 'Framboises', ['#8ec456', '#ec3058']), ('noir', 'Mûres', ['#7fb650', '#3a2248'])), 'charme' if 0 else 'tilleul', 145, 60, fruit=dict(n=170, r=1.9, forme='ovale'), carte=32, n=620, forme='haut')
buisson('groseillier', 'Groseillier', V(('rouge', 'Groseilles', ['#9ccd56', '#f02a34']), ('cassis', 'Cassis', ['#8fc452', '#2f2440'])), 'erable', 110, 62, fruit=dict(n=380, r=1.05, pend=3), carte=28, n=650)
buisson('sureau', 'Sureau', V(('fleurs', 'En fleurs', ['#94c654', '#fffbe8']),), 'frene', 310, 160, fleurs='fl_pompon', pf=.24, carte=60, n=850, rt=5, D=14)
buisson('fusain', 'Fusain ailé', V(('rouge', 'Rouge vif', '#ea3040'), ('vert', 'Vert', '#9ccc54')), 'cerisier', 165, 95, carte=36, n=900)
buisson('cornouiller', 'Cornouiller', V(('blanc', 'Bractées blanches', ['#a2ce58', '#ffffff']), ('rose', 'Bractées roses', ['#a2ce58', '#ffaeca'])), 'hetre', 260, 140, fleurs='fl_pommier', pf=.5, carte=46, n=850, forme='large', rt=4, D=13)
buisson('romarin', 'Romarin', V(('bleu', 'Fleurs bleues', ['#92b57e', '#9aaeff']),), 'cedre', 85, 50, fleurs='fl_lilas', pf=.14, carte=24, n=750, forme='haut', rt=1.8, D=7)
buisson('cotinus', 'Arbre à perruque', V(('pourpre', 'Pourpre', ['#8a3a5c', '#e8a0a8']),), 'magnolia', 240, 125, fleurs='fl_mimosa', pf=.32, carte=46, n=800, rt=4, D=12)
buisson('photinia', 'Photinia', V(('rouge', 'Pousses rouges', ['#e2463a']), ('vert', 'Vert', ['#80ba4e'])), 'laurier', 220, 88, carte=42, n=900, forme='haut')
buisson('tamaris', 'Tamaris', V(('rose', 'Rose', ['#a8c890', '#ffb2d0']),), 'cypres', 290, 150, fleurs='fl_lilas', pf=.78, carte=50, n=900, rt=4.5, D=14, forme='large')
buisson('buisson_mort', 'Buisson sec', V(('sec', 'Sec', '#c9a466'),), 'bouleau', 95, 62, carte=26, n=260)


# ---- topiaires et haies taillées
def tapis(m, g, l, P, N, t, case_=3, mat='zone_1', ph=None, rel=.0, ao=None):
    """feuillage dense posé sur une surface"""
    n = len(P); a, b = repere(N); f = g.uniform(0, 6.3, n); d = unit(a * np.cos(f)[:, None] + b * np.sin(f)[:, None] + N * g.normal(rel, .22, (n, 1))); m.cartes(P - d * np.reshape(t, (-1, 1)) / 2, d, N + g.normal(0, .25, (n, 3)), t, case_, mat, P - N * 40, .6, np.ones(n) if ao is None else ao, g.random(n) if ph is None else ph, .25, .15, plie=.05, seg=1)
def surface(forme, d, n, g):
    """points et normales sur une boîte arrondie, une boule, un cône ou un cylindre"""
    if forme == 'boite':
        x, y, z = d; A = np.array([y * z, y * z, x * z, x * z, x * y]); k = g.choice(5, n, p=A / A.sum()); u = g.uniform(-.5, .5, (n, 3)); S = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1)], float)[k]; P = np.where(S != 0, S * .5, u) * [x, y, z]; P[:, 2] += z / 2; e = np.abs(P - [0, 0, z / 2]) / (np.array(d) / 2); N = unit(S + np.sign(P - [0, 0, z / 2]) * np.clip((e - .82) / .18, 0, 1) * .8); return P, N
    q = (np.arange(n) + .5) / n; a = np.arange(n) * 2.39996
    if forme == 'boule': z = 1 - 1.86 * q; N = np.c_[np.sqrt(1 - z ** 2) * np.cos(a), np.sqrt(1 - z ** 2) * np.sin(a), z]; return N * d + [0, 0, d[2] * .93], unit(N / np.array(d))
    if forme == 'cone': t = 1 - np.sqrt(1 - q * .995); r = (1 - t) * d[0]; P = np.c_[np.cos(a) * r, np.sin(a) * r, t * d[2]]; return P, unit(np.c_[np.cos(a), np.sin(a), a * 0 + d[0] / d[2]])
    if forme == 'spirale': t = q ** .9; f = t * 6.5 * pi; r0 = d[0] * (1 - t) ** .8 * .62 + 3; w = g.uniform(0, 2 * pi, n); r = d[0] * .36 * (1 - t * .7); c = np.c_[np.cos(f) * r0, np.sin(f) * r0, t * d[2]]; u = np.c_[np.cos(f), np.sin(f), f * 0]; N = u * np.cos(w)[:, None] + Z3 * np.sin(w)[:, None]; return c + N * r[:, None], N
    raise KeyError(forme)
TP = lambda f='buis': {'zone_1': F_('feuilles_' + f), 'ecorce': O_('ecorce_hetre')}
VB = V(('vert', 'Vert', '#93c552'), ('sombre', 'Vert sombre', '#649f48'), ('clair', 'Vert clair', '#bfe066'))
def taille(id, nom, forme, d, n, t, feuille='buis', var=VB, tronc=0, z=0., ex=None, **k):
    @modele(id, nom, 'buissons', var, TP(feuille), 'Haie' if forme == 'boite' else 'Topiaire', vent=.3, **k)
    def _(l, g):
        m = Plante(1); N_ = int(n * niv(l, 1, .45, .16, .045)); q = t * niv(l, 1, 1.42, 2.2, 3.6); L = [(forme, d, z)] + (ex or []); tot = sum(np.prod(x[1]) ** (2 / 3) for x in L)
        for fo, dd, zz in L:
            k_ = max(8, int(N_ * np.prod(dd) ** (2 / 3) / tot)); P, N = surface(fo, dd, k_, g); P = P - N * q * .12 + [0, 0, zz]; ao = np.clip(.62 + .5 * (P[:, 2] - zz) / max(dd[2], 1) * .8, .5, 1); tapis(m, g, l, P, N, q * g.uniform(.85, 1.15, len(P)), ao=ao)
            if l < 2: s = g.random(len(P)) < .42; m.cartes(P[s] - N[s] * t * .35, unit(N[s] + g.normal(0, .5, (s.sum(), 3))), repere(N[s])[0], t * .8, g.integers(0, 3, s.sum()), 'zone_1', P[s] - N[s] * 40, .7, ao[s], g.random(s.sum()), .3, .2, seg=1)
            if fo == 'boite': b = np.array(dd) - t * .7; c = np.array([(x, y, w) for w in (0, 1) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]) * b + [0, 0, zz]; F = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); o = m.ajoute(c[F].reshape(-1, 3), np.arange(20).reshape(-1, 4), np.tile([(.6, .1), (.9, .1), (.9, .4), (.6, .4)], (5, 1)), 'zone_1', ao=.32)
            else: V_, F = ico(2 if l < 2 else 1); e = np.array([dd[0], dd[1] if len(dd) > 2 else dd[0], dd[2]]) * .86; pz = [0, 0, zz + dd[2] * .93] if fo == 'boule' else [0, 0, zz + dd[2] * .45]; fo == 'boule' and m.ajoute(V_ * e + pz, F, V_[:, :2] * .1 + [.75, .25], 'zone_1', ao=.32)
        if tronc or fo == 'cone' or fo == 'spirale': m.tube([[0, 0, 0], [0, 0, z * .5 + d[2] * .4], [0, 0, z + d[2] * .8]], [tronc or 3, tronc or 2.5, 1], niv(l, 8, 6, 4), 'ecorce', 20, pied=.3)
        P = np.concatenate([p[0] for p in m.parts]); boite_ucx(m, P); return m.fini()
taille('haie_basse', 'Haie basse, 1 m', 'boite', (100, 40, 45), 420, 17); taille('haie_moyenne', 'Haie taillée, 2 m', 'boite', (200, 55, 110), 900, 24); taille('haie_haute', 'Haute haie, 2 m', 'boite', (200, 70, 200), 1100, 30, 'laurier'); taille('haie_bloc', 'Haie, bloc d’angle', 'boite', (70, 70, 110), 480, 24); taille('haie_automne', 'Haie de charme', 'boite', (200, 60, 170), 1000, 28, 'hetre', V(('ete', 'Été', '#a8d255'), ('automne', 'Automne', '#dd9040')))
taille('buis_boule', 'Buis en boule', 'boule', (38, 38, 36), 420, 17); taille('buis_grosse_boule', 'Grosse boule de buis', 'boule', (75, 75, 70), 850, 24); taille('buis_cone', 'Buis en cône', 'cone', (36, 36, 130), 560, 18); taille('buis_spirale', 'Topiaire en spirale', 'spirale', (38, 38, 165), 780, 15)
taille('topiaire_tige', 'Boule sur tige', 'boule', (32, 32, 31), 380, 16, 'laurier', tronc=2.6, z=88); taille('topiaire_trois', 'Topiaire à trois boules', 'boule', (36, 36, 34), 680, 16, tronc=3., z=8, ex=[('boule', (27, 27, 26), 80), ('boule', (18, 18, 17), 136)])


# ---- plantes tropicales
def T_(id, nom, var, mats=P1, lieu='tropical', **k): return fl_(id, nom, var, lieu, mats, **k)
def grandes(m, g, l, n, h, L, w, sp, tombe=.9, e0=1.35, e1=.35, r=1.2, z=0., pli=.3, seg=7, R=4):
    """longues feuilles sur pétiole, en rosette"""
    N = niv(l, n, max(4, int(n * .85)), max(4, int(n * .6)), max(3, int(n * .4)))
    for i in range(N):
        q = (i + .5) / N; a = i * 2.39996 + g.normal(0, .1); e = e0 + (e1 - e0) * q; u = np.array([np.cos(a), np.sin(a), 0]); ph = g.random(); H = h * g.uniform(.75, 1.1) * (1 - .3 * q); P, d = arc(u * R * np.sqrt(q) + Z3 * z, u * np.cos(e) + Z3 * np.sin(e), H, .35, 4) if h else (np.array([u * R * q + Z3 * z] * 2), u * np.cos(e) + Z3 * np.sin(e)); h and tige(m, P, np.linspace(r, r * .7, 4), niv(l, 5, 4, 3), ph=ph, fl=(0, .35)); s = L * g.uniform(.82, 1.1); m.lame(P[-1], d, unit(Z3 - d * d[2]), s, s * w * niv(l, 1, 1, 1.15, 1.35), 'zone_1', case(sp), niv(l, seg, 4, 3, 2), tombe * g.uniform(.7, 1.25), pli, None, ph, (.35 if h else 0, .95), (.55, .9, 1), g.uniform(-.15, .15), haut_n=.35)
VX = [('vert', 'Vert', ['#8ecb52']), ('sombre', 'Vert sombre', ['#5faa4c'])]
T_('monstera', 'Monstera', VX)(lambda m, l, g: grandes(m, g, l, 15, 52, 46, .95, 'monstera', .8, 1.3, .5))
T_('alocasia', 'Oreilles d’éléphant', VX)(lambda m, l, g: grandes(m, g, l, 11, 95, 82, .85, 'coeur', 1., 1.4, .7, 2.2))
@T_('bananier', 'Bananier', [('vert', 'Vert', ['#a8d85a', '#ffd83a'])], {'zone_1': PL['zone_1'], 'zone_2': O_('petales', rug=.5, nor=False), 'ecorce': O_('ecorce_palmier')})
def _(m, l, g):
    P = np.array([(0, 0, 0), (1, 0, 60), (3, 1, 130), (5, 2, 190)]); m.tube(P, [13, 11, 9, 7], niv(l, 12, 8, 5, 4), 'ecorce', 60, 0, (0, .15), .2); grandes(m, g, l, 13, 34, 170, .36, 'ovale', 1.25, 1.4, .25, 2.4, 178, .3, 9, 3); m.ucx.append(('tronc', 13, 160))
    if l < 3:
        Q, d = arc([5, 2, 186], [.6, -.6, .5], 70, 2.6, 6); tige(m, Q, 2, 5, fl=(.2, .4))
        for k in range(niv(l, 38, 24, 10)): t = k / 38; q = Q[3] + (Q[5] - Q[3]) * t; f = k * 2.4; u = np.array([np.cos(f), np.sin(f), .25]); B, _d = arc(q + u * 1.5, u, 11, -1.3, 4); m.tube(B, [1.0, 1.7, 1.6, .5], niv(l, 5, 4, 3), 'zone_2', 60, fl=(.35, .35)); vers(m.parts[-1], 'uni')
T_('yucca', 'Yucca', [('vert', 'Vert', ['#9cc878']), ('bleu', 'Bleuté', ['#9cc6b0'])])(lambda m, l, g: grandes(m, g, l, 70, 0, 62, .30, 'brin', .12, 1.45, .0, pli=.5, seg=3, R=6))
T_('agave', 'Agave', [('bleu', 'Bleu', ['#a2cdb8']), ('vert', 'Vert', ['#93c070'])])(lambda m, l, g: grandes(m, g, l, 38, 0, 66, .40, 'lance', -.35, 1.3, .15, pli=.75, seg=5, R=9))
T_('aloe', 'Aloès', [('vert', 'Vert', ['#9ccb8a'])])(lambda m, l, g: grandes(m, g, l, 26, 0, 38, .26, 'brin', -.45, 1.3, .35, pli=.9, seg=5, R=5))
T_('sansevieria', 'Langue de belle-mère', [('vert', 'Vert', ['#7fb060']), ('dore', 'Bord doré', ['#d2cf6a'])])(lambda m, l, g: grandes(m, g, l, 17, 0, 68, .28, 'lance', .05, 1.5, 1.22, pli=.5, seg=5, R=9))
T_('philodendron', 'Philodendron', VX)(lambda m, l, g: grandes(m, g, l, 26, 40, 34, .78, 'coeur', .8, 1.35, .25, .9))
@T_('dracaena', 'Dragonnier', [('vert', 'Vert', ['#8fc26a']), ('rouge', 'Pourpre', ['#a84a66'])], {'zone_1': PL['zone_1'], 'ecorce': O_('ecorce_hetre')})
def _(m, l, g):
    for k, (x, h) in enumerate(((0, 150), (9, 105), (-8, 72))): P, d = arc([x * .5, x * .3, 0], [x * .012, .02 * k, 1], h, .15, 6); m.tube(P, np.linspace(3.4, 2.4, 6), niv(l, 8, 6, 4, 3), 'ecorce', 25, 0, (0, .2)); n = len(m.parts); grandes(m, g, l, 34, 0, 48, .16, 'lance', .9, 1.4, -.35, z=0, seg=4, R=2); [p[0].__iadd__(P[-1]) for p in m.parts[n:]]
CA = {'zone_1': O_('petales', rug=.7, nor=False), 'zone_2': PL['zone_2'], 'zone_3': O_('petales', rug=.6, nor=False)}
def cactus_corps(m, l, g, P, r, cotes=12, epines=True):
    """corps côtelé avec aréoles"""
    P = np.asarray(P, float); co = niv(l, cotes * 2, cotes, 8, 6); m.tube(P, r, co, 'zone_1', 60, ferme=True, ao=1.); q = m.parts[-2]; vers(q, 'uni'); vers(m.parts[-1], 'uni'); n = len(P)
    if l == 0:
        V_ = q[0].reshape(n, co + 1, 3); c = P[:, None]; V_[:, 1::2] = c + (V_[:, 1::2] - c) * .84; q[0] = V_.reshape(-1, 3); q[3][:, 0] = np.tile(np.r_[np.tile([1., .62], cotes), 1.], n)
        if epines:
            for j in range(0, co, 2):
                for i in range(1, n - 1): p = V_[i, j]; u = unit(p - P[i]); [m.lame(p, unit(u + g.normal(0, .5, 3)), Z3, r[i] * .30 if np.ndim(r) else 3, .35, 'zone_3', case('uni', serre=False), 1, 0, 0, large=2) for _ in range(2)]
VC = [('vert', 'Vert', ['#86b86a', '#ff8fc0', '#fbf0cc']), ('bleu', 'Bleuté', ['#84b8a4', '#ffd24a', '#fff6dc'])]
@T_('cactus_saguaro', 'Grand cactus', VC, CA, vent=0)
def _(m, l, g):
    n = niv(l, 26, 14, 8, 5); z = np.linspace(0, 1, n); m.ucx.append(('x', 24, 300)) if 0 else None; cactus_corps(m, l, g, np.c_[z * 0, z * 0, z * 320], 21 * np.sqrt(np.clip(1 - np.clip((z - .86) / .14, 0, 1) ** 2.2 * .93, 0, 1)) * (.86 + .14 * np.minimum(z * 6, 1)), 14)
    for a, h, L in ((.3, 120, 130), (3.5, 165, 95)): u = np.array([np.cos(a), np.sin(a), 0]); t = np.linspace(0, 1, niv(l, 18, 10, 6, 4)); f = np.clip(t * 3, 0, 1) * pi / 2; P = Z3 * h + u * (15 + 34 * np.sin(f))[:, None] + Z3 * (30 * (1 - np.cos(f)) + np.clip(t - .33, 0, 1) / .67 * L)[:, None]; cactus_corps(m, l, g, P, 12 * np.sqrt(np.clip(1 - np.clip((t - .84) / .16, 0, 1) ** 2.2 * .93, 0, 1)), 10)
    boite_ucx(m, m.parts[0][0])
@T_('cactus_boule', 'Cactus boule', VC, CA, vent=0)
def _(m, l, g):
    for x, y, r in ((0, 0, 21), (27, -9, 13), (-19, -17, 10)):
        t = np.linspace(-.72, 1, niv(l, 14, 9, 6, 4)); k = len(m.parts); cactus_corps(m, l, g, np.c_[t * 0 + x, t * 0 + y, (t + .72) * r * .95], r * np.sqrt(np.clip(1 - t ** 2, .004, 1)), 14)
        fleur(m, g, np.array([x, y, 1.72 * r * .95]), [0, -.1, 1], r * .42, 12, .30, 'petale_pointu', 'disque_plat', .2, .5, 2, .1, l, matc='zone_2', creux=.4)
@T_('figuier_barbarie', 'Figuier de Barbarie', [('fruits', 'Fruits rouges', ['#8fbe72', '#ff9a4a', '#e0364a'])], CA, vent=0)
def _(m, l, g):
    def raq(p, d, s, k, a):
        V_, F = ico(niv(l, 2, 1, 1, 0)); d = unit(d); n = unit(np.array([-np.sin(a), np.cos(a), 0.])); n = unit(n - d * (n @ d)); c = np.cross(d, n); X = V_[:, 2]; w = np.sqrt(np.clip(1 - X ** 2, 0, 1)); q = m.ajoute(p + d * ((X + 1) * s * .5)[:, None] + c * (V_[:, 0] * s * .36 * (1 + .25 * X))[:, None] + n * (V_[:, 1] * s * .085)[:, None], F, V_[:, :2] * .5 + .5, 'zone_1', ao=.7 + .3 * (X + 1) / 2); vers(q, 'uni')
        if k:
            for j in range(3 if k > 1 else 2): b = (j - 1) * .85 + g.normal(0, .12); raq(p + d * s * (.93 - abs(b) * .22) + c * s * .30 * np.sin(b), d * np.cos(b) + c * np.sin(b) + Z3 * .3, s * g.uniform(.72, .9), k - 1, a + g.normal(0, .7))
        else:
            for j in range(niv(l, 4, 3, 1, 0)): b = (j - 1.5) * .42; q = p + d * s * (.97 - abs(b) * .12) + c * s * .34 * np.sin(b); t = np.linspace(-pi / 2, pi / 2, 5); A, B = repere(d); m.tour(np.c_[np.cos(t) * 2.4 + .01, np.sin(t) * 3.6], niv(l, 7, 5), 'zone_3', q + d * 3, np.c_[A, B, d], 'cyl', tuile=99); vers(m.parts[-1], 'uni')
    for i in range(3): a = i * 2.1; raq(np.array([np.cos(a) * 9, np.sin(a) * 9, -3]), [np.cos(a) * .35, np.sin(a) * .35, 1], 42, 2, a + 1.2)
    boite_ucx(m, np.concatenate([p[0] for p in m.parts]))
BA = {'ecorce': O_('bambou', rug=.4), 'zone_1': F_('feuilles_bambou')}
def bambou(id, nom, n, R, h, r, var=V(('vert', 'Vert', '#b0d95a'), ('dore', 'Doré', '#e2dc6a'))):
    @T_(id, nom, var, {**BA, 'zone_3': O_('bambou', rug=.4)}, vent=1.)
    def _(m, l, g):
        K = [[], [], [], [], [], [], []]
        for i in range(n):
            a = i * 2.4; q = R * np.sqrt((i + .3) / n); H = h * g.uniform(.75, 1.1); P, d = arc([np.cos(a) * q, np.sin(a) * q, 0], [np.cos(a) * .10, np.sin(a) * .10, 1], H, g.uniform(.2, .6), niv(l, 9, 6, 4, 3)); ph = g.random(); m.tube(P, r * np.linspace(1, .35, len(P)) * (rr := g.uniform(.8, 1.15)), niv(l, 9, 6, 4, 3), 'zone_3', H / 9 * 3 / 3, ph, np.linspace(0, 1, len(P)) ** 1.8 * .8, tour=1, ao=np.linspace(.6, 1, len(P))); N_ = max(3, int(34 * niv(l, 1, .5, .22, .10)))
            for j in range(N_): t = .30 + .70 * ((j + g.random()) / N_) ** .9; x = t * (len(P) - 1); k = min(int(x), len(P) - 2); p = P[k] + (P[k + 1] - P[k]) * (x - k); f = g.uniform(0, 6.3); u = np.array([np.cos(f), np.sin(f), g.uniform(-.25, .55)]); [K[z].append(w) for z, w in enumerate((p, unit(u), Z3 + g.normal(0, .5, 3), h * .115 * g.uniform(.7, 1.2) * niv(l, 1, 1.4, 2.1, 3.1) * (1.15 - .5 * t), g.integers(0, 3) if l < 2 else 3, ph, t ** 1.8 * .8))]
        p, d, hh, t, c, ph, fl = map(np.array, K); mi = p + d * t[:, None] * .5; ao = densite_ao(mi, t ** 2 * .4, mi, h * .05, .4); ao = .5 + .5 * norme_(ao); m.cartes(p, d, hh, t, c, 'zone_1', np.array([0, 0, h * .5]) * np.ones((len(p), 1)), .5, ao, ph, fl, seg=2 if l == 0 else 1); m.ucx.append(('tronc', 1, 1)) if 0 else None
def norme_(a): lo, hi = np.quantile(a, [.04, .96]); return np.clip((a - lo) / max(hi - lo, 1e-6), 0, 1)
for v in ('vert', 'dore'): pass
VBB = [('vert', 'Vert', ['#b0d95a', '#ffffff', '#a9c85e']), ('dore', 'Doré', ['#c2dc62', '#ffffff', '#e8cf62']), ('noir', 'Noir', ['#a2cc58', '#ffffff', '#4a4640'])]
bambou('bambou_touffe', 'Touffe de bambous', 14, 42, 420, 2.4, VBB); bambou('bambou_geant', 'Bambous géants', 9, 95, 1050, 6.2, VBB); bambou('bambou_jeune', 'Jeunes bambous', 9, 20, 190, 1.2, VBB); bambou('bambou_seul', 'Bambou géant seul', 1, 1, 980, 6., VBB)


# ---- plantes d'eau (z = 0 : surface de l'eau)
def E_(id, nom, var, mats=PL, **k): return fl_(id, nom, var, 'eau', mats, pose='eau', **k)
def pads(m, l, g, n, R, s0, s1, bord=.05, z=.3, plat=True):
    for i in range(niv(l, n, max(3, int(n * .9)), max(3, int(n * .65)), max(2, int(n * .45)))):
        a = i * 2.39996 + .4; r = R * np.sqrt((i + .3) / n); s = g.uniform(s0, s1); p = np.array([np.cos(a) * r, np.sin(a) * r, z + .25 * (i % 4)]); f = g.uniform(0, 6); k_ = niv(l, 24, 14, 9, 6); k = np.linspace(.14, 2 * pi - .14, k_); an = niv(l, 4, 3, 2, 2); q = np.linspace(0, 1, an); c = case('nenuphar'); cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; V_ = np.concatenate([np.c_[np.sin(k + f) * s / 2 * x, np.cos(k + f) * s / 2 * x, x ** 6 * s * (bord + .03 * np.sin(k * 4 + i)) + .4 * np.sin(k * 3) * x] for x in q]); U = np.concatenate([np.c_[cx + np.sin(k + pi) * x * .117, cy + np.cos(k + pi) * x * .117] for x in q]); i_, j_ = np.meshgrid(np.arange(an - 1), np.arange(k_ - 1), indexing='ij'); w = (i_ * k_ + j_).ravel(); o = m.ajoute(V_ + p, np.c_[w, w + k_, w + k_ + 1, w + 1], U, 'zone_1', ao=np.repeat(np.interp(q, [0, 1], [.8, 1]), k_), ph=g.random(), fl=.08); dessus(o); yield i, p, s
E_('nenuphar_feuilles', 'Feuilles de nénuphar', [('vert', 'Vertes', ['#86c65a']), ('pourpre', 'Pourpres', ['#a06a5a'])], P1, vent=.3)(lambda m, l, g: [0 for _ in pads(m, l, g, 16, 78, 22, 40)] and None)
E_('nenuphar_geant', 'Nénuphars géants', [('vert', 'Verts', ['#8fca62'])], P1, vent=.2)(lambda m, l, g: [0 for _ in pads(m, l, g, 5, 170, 120, 175, .10)] and None)
@E_('lotus', 'Lotus', [('rose', 'Roses', ['#8fcb72', '#ff9fc8', '#ffd84a']), ('blanc', 'Blancs', ['#8fcb72', '#fffdfa', '#ffe07a'])], vent=.8)
def _(m, l, g):
    for i in range(niv(l, 11, 10, 7, 4)):
        a = i * 2.4; r = 26 * np.sqrt(i + .2); P, d = arc([np.cos(a) * r, np.sin(a) * r, -6], [np.cos(a) * .12, np.sin(a) * .12, 1], g.uniform(38, 82), .2, 4); ph = g.random(); tige(m, P, .75, niv(l, 5, 4, 3), ph=ph, fl=(0, .7)); s = g.uniform(20, 30); A, B = repere(unit(d + [np.cos(a) * .3, np.sin(a) * .3, 0])); D = np.cross(A, B); k = np.linspace(.03, 2 * pi - .03, niv(l, 22, 14, 9, 6)); c = case('nenuphar'); cx, cy = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2; q = niv(l, [0, .4, .8, 1], [0, .6, 1], [0, 1]); V_ = np.concatenate([P[-1] + (A * np.sin(k)[:, None] + B * np.cos(k)[:, None]) * s * x + D * (s * (.30 * x ** 2 + .05 * x * np.sin(k * 5 + i)))[:, None] for x in q]); U = np.concatenate([np.c_[cx + np.sin(k + pi) * x * .117, cy + np.cos(k + pi) * x * .117] for x in q]); n = len(k); i_, j_ = np.meshgrid(np.arange(len(q) - 1), np.arange(n - 1), indexing='ij'); w = (i_ * n + j_).ravel(); o = m.ajoute(V_, np.c_[w, w + n, w + n + 1, w + 1], U, 'zone_1', ao=np.repeat(np.linspace(.75, 1, len(q)), n), ph=ph, fl=.75); dessus(o)
    for x, y, h, o0 in ((8, -30, 88, .2), (-38, 10, 72, .55), (36, 18, 98, 1.)):
        P, d = arc([x, y, -6], [.05, .02, 1], h, .1, 4); ph = g.random(); tige(m, P, .8, niv(l, 5, 4, 3), ph=ph, fl=(0, .7)); n0 = 1 if o0 > .9 else niv(l, 3, 3, 2, 1)
        for k in range(n0): coupe(m, g, l, P[-1], d, 14 - 2 * k, ph, 7, .34, min(.98, o0 + .22 * k), 'petale_pointu', 1, tombe=-.45, creux=.8)
        if o0 < .5 and l < 3: A, B = repere(d); m.tour(np.array([(.8, 0), (2.6, 4.2), (2.7, 4.6), (.01, 4.7)]), niv(l, 12, 8, 6), 'zone_3', P[-1], np.c_[A, B, d], fl=.7, ph=ph); vers(m.parts[-1], 'disque_plat', False)
ROS = {'zone_1': PL['zone_1'], 'zone_2': O_('petales', rug=.9), 'zone_3': PL['zone_3']}
def touffe_eau(m, g, l, n, R, h, w, tombe=.4, sp='brin', ec=.25): herbe(m, g, n, R, h, w, l, 'zone_1', sp, tombe, ec)
@E_('massettes', 'Massettes', [('ete', 'Été', ['#93c262', '#8a5a34']), ('automne', 'Automne', ['#d4b464', '#7a4a2c'])], ROS)
def _(m, l, g):
    touffe_eau(m, g, l, 70, 24, 185, 9, .35)
    for i, P, d, ph in tetes(l, g, m, 9, 20, 190, .2, .06, .5, .06, 0, 5): t = np.array([(.3, -34), (1.9, -33), (2.1, -31), (2.1, -13), (1.8, -11), (.3, -10.5)]); m.tour(t[::niv(l, 1, 1, 2)], niv(l, 9, 7, 4), 'zone_2', P[-1], None, 'cyl', tuile=99, fl=.8, ph=ph); vers(m.parts[-1], 'uni')
@E_('roseaux', 'Roseaux', [('vert', 'Verts', ['#a6cc66', '#ffffff', '#d8b890']), ('sec', 'Secs', ['#dcc47c', '#ffffff', '#c9a478'])], ROS)
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 24, 32, 240, .3, .06, .55, .15, 0, 7): feuilles_tige(m, g, l, P, 8, 48, 6.5, 'bambou', .15, .85, 1.1, .9, ph, dec=.2); epi(m, g, l, P, ph, .86, 26, 15, .5, 'petale_long', lambda t: np.sin(pi * np.clip(t * .8 + .15, 0, 1)), 'zone_3', w=.3, penche=1.6, creux=0, tombe=.7)
@E_('papyrus', 'Papyrus', [('vert', 'Vert', ['#a2d462'])], P1)
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 15, 26, 165, .3, .18, .8, .3, 0, 6):
        for k in range(niv(l, 34, 20, 10, 5)): f = k * 2.4; z = 1 - k / 34 * 1.1; u = np.array([np.cos(f) * np.sqrt(max(0, 1 - z * z)), np.sin(f) * np.sqrt(max(0, 1 - z * z)), z]); m.lame(P[-1], u, Z3 if z < .9 else [1, 0, 0], 27 * g.uniform(.8, 1.1), 3.4 * niv(l, 1, 1.4, 2.1, 3.4), 'zone_1', case('brin'), niv(l, 3, 2, 1), .8, .2, None, ph, (.8, 1), (.8, 1), large=2)
E_('joncs', 'Joncs', [('vert', 'Verts', ['#84b85a'])], P1)(lambda m, l, g: touffe_eau(m, g, l, 130, 13, 95, 3.6, .15, ec=.35))
@E_('iris_eau', 'Iris des marais', [('jaune', 'Jaunes', ['#93c65e', '#ffdc2a', '#e8941a'])])
def _(m, l, g):
    basales(m, g, l, 46, 20, 92, 14, 'lance', 4.6, .3, .3, .4, 5)
    for i, P, d, ph in tetes(l, g, m, 8, 17, 98, .2, .10, .5, .08, 0):
        for k in range(3): f = k * 2.0944 + i; u = np.array([np.cos(f), np.sin(f), 0]); m.lame(P[-1], u + Z3 * .5, Z3 - u * .5, 9, 8, 'zone_2', case('petale_ondule'), niv(l, 5, 3, 2, 1), 2.3, 0, None, ph, (.8, .9), (.7, 1), creux=-.2)
        coupe(m, g, l, P[-1], d, 5, ph, 3, .4, .95, 'petale_pointu', 1, tombe=-.2, creux=.6, mat='zone_3')
@E_('jacinthe_eau', 'Jacinthe d’eau', [('violet', 'Violette', ['#8ccb56', '#b9a2ff'])], P2, vent=.4)
def _(m, l, g):
    for k in range(5): a = k * 2.4; c = np.array([np.cos(a), np.sin(a), 0]) * 27 * np.sqrt(k / 5); n = len(m.parts); basales(m, g, l, 15, 6, 17, 16, 'rond', .9, .5, .2, .3); [p[0].__iadd__(c) for p in m.parts[n:]]
    for i, P, d, ph in tetes(l, g, m, 4, 24, 26, .15, .05, .5, .05, 0): epi(m, g, l, P, ph, .35, 26, 6, 1.2, 'petale_ondule', lambda t: 1 - .4 * t, creux=.4)
@E_('laitue_eau', 'Laitue d’eau', [('vert', 'Verte', ['#b4e07a'])], P1, vent=.2)
def _(m, l, g):
    for k in range(7): a = k * 2.4; c = np.array([np.cos(a), np.sin(a), 0]) * 34 * np.sqrt(k / 7); n = len(m.parts); basales(m, g, l, 16, 3, 14, 11, 'ovale', .75, -.5, .3, .2, 3); [p[0].__iadd__(c) for p in m.parts[n:]]
E_('lentilles_eau', 'Lentilles d’eau', [('vert', 'Vertes', ['#b2e05a'])], P1, vent=0)(lambda m, l, g: [m.lame([(r := 58 * np.sqrt(g.random())) * np.cos(a := g.uniform(0, 6.3)), r * np.sin(a), .1 + .05 * (i % 5)], [np.cos(i), np.sin(i), 0], Z3, g.uniform(3.4, 5.6) * niv(l, 1, 1.4, 2.1, 3.3), g.uniform(3.4, 5.6) * niv(l, 1, 1.4, 2.1, 3.3), 'zone_1', case('trefle' if i % 2 else 'rond'), 1, .1, .1, large=2) for i in range(niv(l, 420, 200, 80, 30))] and None)
@E_('algues_ruban', 'Algues en ruban', [('vert', 'Vertes', ['#7fc06a']), ('brun', 'Brunes', ['#b08a4a'])], P1, vent=1.5)
def _(m, l, g):
    for i in range(niv(l, 30, 20, 11, 6)): a = i * 2.4; r = 13 * np.sqrt(i / 30); m.lame([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(a) * .2, np.sin(a) * .2, 1], [np.sin(i), np.cos(i), .1], g.uniform(70, 165), 15 * niv(l, 1, 1.2, 1.6, 2.3), 'zone_1', case('lance'), niv(l, 9, 6, 4, 2), g.uniform(-.5, .5), .1, None, g.random(), (0, 1), (.5, 1), g.uniform(-2.5, 2.5))
@E_('algues_plumes', 'Algues plumes', [('rouge', 'Rouges', ['#d8586a']), ('vert', 'Vertes', ['#93cc70'])], P1, vent=1.5)
def _(m, l, g):
    for i in range(niv(l, 22, 15, 9, 5)): a = i * 2.4; r = 11 * np.sqrt(i / 22); L = g.uniform(35, 75); m.lame([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(a) * .35, np.sin(a) * .35, 1], [-np.sin(i), np.cos(i), .1], L, L * .5, 'zone_1', case('fougere'), niv(l, 6, 4, 2, 1), g.uniform(-.4, .6), .1, None, g.random(), (0, 1), (.5, 1), g.uniform(-.8, .8))
def corail(id, nom, var, f): modele(id, nom, 'eau', var, {'zone_1': O_('champignon', rug=.75)}, pose='sol', vent=0)(f)
def _cb(l, g):
    m = Plante(1)
    def p_(p, d, L, r, k): P, e = arc(p, d, L, g.uniform(-.3, .3), 4); tige(m, P, np.linspace(r, r * .75, 4), niv(l, 7, 5, 4, 3), 'zone_1', 'pied', ao=np.linspace(.6, 1, 4), fl=(0, 0)); m.disque(P[-1], e, np.full(niv(l, 7, 5, 4, 3), r * .75), *repere(e), 'zone_1', r * .7); vers(m.parts[-1], 'chap'); k and [p_(P[-1], unit(e + g.normal(0, .5, 3) + Z3 * .3), L * .74, r * .72, k - 1) for _ in range(3 if k > 1 else 2)]
    for i in range(5): a = i * 2.4; p_(np.array([np.cos(a) * 5, np.sin(a) * 5, -1]), unit([np.cos(a) * .6, np.sin(a) * .6, 1]), 15, 3.2, niv(l, 3, 2, 1))
    return m.fini()
corail('corail_branches', 'Corail branchu', [('rose', 'Rose', ['#ff8fa8']), ('orange', 'Orange', ['#ff9a4a']), ('violet', 'Violet', ['#b48aff']), ('blanc', 'Blanc', ['#fff4ea'])], _cb)
def _ct(l, g):
    m = Plante(1)
    for i in range(6): h = 9 + i * 7; r = 30 - i * 2.4; a = i * 1.3; c = np.array([np.cos(a) * 7, np.sin(a) * 7, 0]); m.tour(np.array([(3, 0), (3.5, h * .7), (r * .6, h * .92), (r, h), (r * .98, h + 1.8), (r * .5, h + 1.4), (.01, h + .6)]), niv(l, 24, 14, 9, 6), 'zone_1', c, None, 'polaire', lambda Q, t, k: Q * np.array([1, 1, 1])[None, None] + np.stack([np.cos(t), np.sin(t), t * 0], -1)[None] * (Q[..., 0:1] ** 2 + Q[..., 1:2] ** 2) ** .5 * (.10 * np.sin(3 * t + i) + .05 * np.sin(7 * t))[None, :, None]); vers(m.parts[-1], 'lam', False)
    return m.fini()
corail('corail_table', 'Corail table', [('turquoise', 'Turquoise', ['#6ad8cc']), ('ocre', 'Ocre', ['#e0b06a'])], _ct)


# ---- lianes
def L_(id, nom, var, mats, **k): return fl_(id, nom, var, 'lianes', mats, **k)
VL = V(('vert', 'Vert', '#7fb84e'), ('clair', 'Vert clair', '#b4da66'), ('rouge', 'Automne', '#d8452e'))
def mur(id, nom, dims, n, t, feuille, var, bord, fleurs=None, pf=0., pend=0., pose='mur'):
    """feuillage plaqué contre un mur (mur en y = 0, feuillage vers -Y)"""
    @L_(id, nom, var, {'zone_1': F_('feuilles_' + feuille), **({'zone_2': F_('feuilles_' + fleurs, trans=.5)} if fleurs else {}), 'ecorce': O_('ecorce_olivier')}, pose=pose, vent=.35)
    def _(m, l, g):
        L, H = dims; x, z = g.uniform(-.5, .5, n * 3), g.uniform(0, 1, n * 3); k = bord(x * 2, z) + .22 * bruit3(np.c_[x * L, z * H, z * 0] / 60, 5, 1.2, 3) > 0; P = np.c_[x[k] * L, -g.uniform(1, 9, k.sum()), z[k] * H][:n]; s = niv(l, 1, .5, .20, .06); P = P[:max(12, int(len(P) * s))]; q = t * niv(l, 1, 1.35, 2.1, 3.6) * g.uniform(.75, 1.2, len(P)); d = unit(np.c_[g.normal(0, .55, len(P)), -g.uniform(0, .45, len(P)), g.normal(-.35 - pend, .5, len(P))]); hh = np.array([0, -1., .35]) + g.normal(0, .3, (len(P), 3)); f = g.random(len(P)) < pf; ao = g.uniform(.68, 1, len(P)); ph = g.random(len(P)); c = g.integers(0, 3, len(P)) if l < 2 else np.full(len(P), 3)
        for v, mat in ((~f, 'zone_1'), (f, 'zone_2')):
            if v.any(): m.cartes(P[v], d[v], hh[v], q[v], c[v], mat, P[v] + [0, 60, -25], .6, ao[v], ph[v], .15, .3, seg=2 if l == 0 else 1)
        if l < 2:
            for i in range(7): x0 = g.uniform(-.35, .35) * L; tt = np.linspace(0, 1, 9); Q = np.c_[x0 + np.sin(tt * 5 + i) * L * .07 + tt * g.normal(0, .07) * L, np.full(9, -1.6), tt * H * g.uniform(.5, .9)]; m.tube(Q, np.linspace(1.6, .5, 9), 5 - l, 'ecorce', 20, ao=.6)
E1 = lambda x, z: .72 - .75 * np.abs(x) ** 2 - .55 * np.abs(z * 2 - .8) ** 3
mur('lierre_mur', 'Lierre sur mur', (200, 250), 750, 30, 'lierre', VL, E1); mur('lierre_mur_large', 'Grand lierre mural', (400, 300), 1500, 34, 'lierre', VL, E1); mur('lierre_colonne', 'Lierre grimpant', (70, 320), 480, 28, 'lierre', VL, lambda x, z: .6 - .6 * np.abs(x) ** 2 - .4 * z)
mur('vigne_vierge', 'Vigne vierge', (300, 280), 1000, 36, 'vigne', V(('rouge', 'Automne rouge', '#d63426'), ('vert', 'Été', '#93c452'), ('orange', 'Orange', '#f0803a')), E1); mur('rosier_grimpant', 'Rosier grimpant', (220, 260), 900, 30, 'cerisier', V(('rose', 'Rose', ['#86c050', '#ff8fb8']), ('blanc', 'Blanc', ['#86c050', '#fff8f4']), ('rouge', 'Rouge', ['#86c050', '#d8283c'])), E1, 'fl_pommier', .34)
mur('bougainvillier', 'Bougainvillier', (280, 260), 1100, 34, 'hetre', V(('fuchsia', 'Fuchsia', ['#86c050', '#ff3f9e']), ('orange', 'Orange', ['#86c050', '#ff8a3a']), ('blanc', 'Blanc', ['#86c050', '#fff6fa'])), E1, 'fl_pompon', .66); mur('glycine_mur', 'Glycine murale', (380, 170), 850, 46, 'glycine', V(('violet', 'Violette', ['#b4d868', '#b49aff']), ('blanc', 'Blanche', ['#b4d868', '#fdfaff'])), lambda x, z: .55 - .5 * np.abs(x) ** 3 - .9 * (1 - z) ** 3, 'fl_glycine', .55, 1.6); mur('jasmin', 'Jasmin', (160, 220), 700, 26, 'olivier', V(('blanc', 'Blanc', ['#7fbc52', '#ffffff']),), E1, 'fl_cerisier', .30)
def rideau(id, nom, L, H, n, t, feuille, var, fleurs=None, pf=0., prof=18):
    """tiges qui pendent depuis z = 0 vers le bas"""
    @L_(id, nom, var, {'zone_1': F_('feuilles_' + feuille), **({'zone_2': F_('feuilles_' + fleurs, trans=.5)} if fleurs else {}), 'ecorce': O_('ecorce_olivier')}, pose='plafond')
    def _(m, l, g):
        K = [[] for _ in range(8)]; N_ = max(3, int(n * niv(l, 1, .7, .45, .28)))
        for i in range(N_):
            x = (i + .5) / N_ - .5; h = H * g.uniform(.45, 1) * (1 - .35 * abs(x * 2) ** 2); p = np.array([x * L, g.uniform(-prof, prof), 0]); tt = np.linspace(0, 1, niv(l, 8, 5, 3, 2)); Q = p + np.c_[np.sin(tt * 4 + i) * 3, np.cos(tt * 3 + i) * 3, -tt * h]; ph = g.random(); l < 3 and m.tube(Q, np.linspace(.8, .3, len(tt)), niv(l, 4, 3), 'ecorce', 20, ph, tt * .8, ao=.7); e = t * niv(l, 1, 1.25, 1.7, 2.4); k = max(1, int(h / (e * .42)))
            for j in range(k): u = (j + g.random() * .5) / k; f = g.uniform(0, 6.3); q = p + [np.sin(u * 4 + i) * 3, np.cos(u * 3 + i) * 3, -u * h]; b = g.random() < pf; [K[z].append(w) for z, w in enumerate((q, unit([np.cos(f) * .55, np.sin(f) * .55, -1]), np.array([np.cos(f), np.sin(f), .4]), e * g.uniform(.75, 1.15), g.integers(0, 3) if l < 2 else 3, ph, u * .8, b))]
        p, d, hh, tl, c, ph, fl, b = map(np.array, K)
        for v, mat in ((~b, 'zone_1'), (b, 'zone_2')):
            if v.any(): m.cartes(p[v], d[v], hh[v], tl[v], c[v], mat, p[v] * [1, 0, 1], .5, g.uniform(.7, 1, v.sum()), ph[v], fl[v], .15, seg=2 if l == 0 else 1)
rideau('lierre_retombant', 'Lierre retombant', 110, 130, 13, 22, 'lierre', VL); rideau('rideau_feuilles', 'Rideau de feuillage', 240, 210, 24, 26, 'saule', V(('vert', 'Vert', '#a8d85a'), ('sombre', 'Vert sombre', '#6fb04e'))); rideau('glycine_retombante', 'Glycine retombante', 260, 110, 24, 34, 'glycine', V(('violet', 'Violette', ['#b4d868', '#b49aff']), ('rose', 'Rose', ['#b4d868', '#ffb4da']), ('blanc', 'Blanche', ['#b4d868', '#fdfaff'])), 'fl_glycine', .72); rideau('mousse_pendante', 'Mousse pendante', 130, 120, 17, 24, 'cypres', V(('gris', 'Gris vert', '#b8c8a0'), ('vert', 'Vert', '#93b86a')))
@L_('liane_jungle', 'Lianes de jungle', V(('vert', 'Vert', '#8cc254')), {'zone_1': F_('feuilles_laurier'), 'ecorce': O_('ecorce_olivier')}, pose='plafond')
def _(m, l, g):
    K = []; 
    for i in range(niv(l, 7, 6, 4, 3)): t = np.linspace(0, 1, niv(l, 18, 11, 7, 4)); x0, x1 = -170 + i * 12, 170 - i * 22; f = 60 + i * 28; P = np.c_[x0 + (x1 - x0) * t, np.sin(t * 7 + i) * 9 + i * 5 - 15, -f * (1 - (2 * t - 1) ** 2) + g.normal(0, 1.5, len(t))]; m.tube(P, 2.6 - .25 * i, niv(l, 7, 5, 4, 3), 'ecorce', 30, i / 7, np.sin(t * pi) * .6, bosse=.1, graine=i); K += [(P[min(int(q), len(P) - 1)], i / 7) for q in np.linspace(1, len(P) - 2, niv(l, 9, 6, 4, 2))]
    p = np.array([k[0] for k in K]); n = len(p); f = g.uniform(0, 6.3, n); m.cartes(p, unit(np.c_[np.cos(f) * .6, np.sin(f) * .6, np.full(n, -.7)]), np.c_[np.cos(f), np.sin(f), f * 0 + .8], g.uniform(24, 38, n) * niv(l, 1, 1.2, 1.6, 2.2), 1, 'zone_1', None, 0, .85, np.array([k[1] for k in K]), .5, .2)
@L_('lierre_sol', 'Lierre couvre-sol', VL, {'zone_1': F_('feuilles_lierre')}, pose='sol', vent=.2)
def _(m, l, g):
    n = niv(l, 260, 120, 48, 16); a = np.arange(n) * 2.39996; r = 75 * np.sqrt((np.arange(n) + .5) / n); f = a + g.uniform(-1, 1, n); m.cartes(np.c_[np.cos(a) * r, np.sin(a) * r, g.uniform(1, 7, n)], unit(np.c_[np.cos(f), np.sin(f), g.uniform(-.05, .35, n)]), Z3 + g.normal(0, .3, (n, 3)), g.uniform(24, 34, n) * niv(l, 1, 1.35, 2.1, 3.4), g.integers(0, 3, n) if l < 2 else 3, 'zone_1', np.array([0, 0, -160.]) * np.ones((n, 1)), .55, g.uniform(.6, 1, n), g.random(n), .1, .2, seg=2 if l == 0 else 1)
@L_('ronces', 'Ronces', V(('mures', 'Mûres', ['#7fb450', '#3a2348']), ('rouge', 'Mûres rouges', ['#a4b84c', '#d8344a'])), {'zone_1': F_('feuilles_tilleul'), 'zone_2': O_('petales', rug=.4, nor=False), 'ecorce': O_('ecorce_cerisier')}, pose='sol')
def _(m, l, g):
    K = []
    for i in range(niv(l, 22, 17, 11, 6)): a = i * 2.4; P, d = arc([np.cos(a) * 14, np.sin(a) * 14, 0], [np.cos(a), np.sin(a), 1.7], g.uniform(120, 210), 2.3, niv(l, 10, 7, 5, 3)); P[:, 2] = np.maximum(P[:, 2], 1.5); ph = g.random(); m.tube(P, np.linspace(1.2, .4, len(P)), niv(l, 5, 4, 3), 'ecorce', 20, ph, (0, .8)); K += [(P[int(q)], ph, q / len(P)) for q in np.linspace(1, len(P) - 1, niv(l, 13, 9, 5, 3))]
    p = np.array([k[0] for k in K]); n = len(p); f = g.uniform(0, 6.3, n); m.cartes(p, unit(np.c_[np.cos(f), np.sin(f), g.uniform(-.2, .7, n)]), Z3 + g.normal(0, .4, (n, 3)), g.uniform(24, 36, n) * niv(l, 1, 1.25, 1.8, 2.8), g.integers(0, 3, n) if l < 2 else 3, 'zone_1', np.array([0, 0, -20.]) * np.ones((n, 1)), .6, np.clip(p[:, 2] / 75 + .5, .5, 1), np.array([k[1] for k in K]), np.array([k[2] for k in K]) * .7, .2, seg=2 if l == 0 else 1)
    for k in range(niv(l, 60, 26, 0, 0)): q = p[g.integers(n)] + g.normal(0, 7, 3); V_, F = ico(1 if l == 0 else 0); o = m.ajoute(V_ * [1.1, 1.1, 1.4] + q + Z3 * 3, F, V_[:, :2] * .4 + .5, 'zone_2', fl=.5, ao=.8); vers(o, 'disque_plat')


# ---- cultures
def K__(id, nom, var, mats=PL, **k): return fl_(id, nom, var, 'cultures', mats, **k)
def cereale(id, nom, var, n, R, h, L, w, nb, taille, sp='petale_pointu', pend=.3, forme=lambda t: .8 + .2 * np.sin(t * pi), barbe=False):
    @K__(id, nom, var, P2)
    def _(m, l, g):
        for i, P, d, ph in tetes(l, g, m, n, R, h, .12, .06, .16, pend, 0, 7): feuilles_tige(m, g, l, P, 3, L, w, 'brin', .15, .6, 1.3, 1.1, ph); epi(m, g, l, P, ph, .86, nb, taille, .35, sp, forme, w=.45, penche=1.7, creux=.4, tombe=0); [m.lame(P[-1] - (P[-1] - P[-2]) * .4, unit(P[-1] - P[-2] + g.normal(0, 2., 3)), [1, 0, 0], 11, .5, 'zone_2', case('petale_long'), 1, 0, 0, fl=(.8, 1), ph=ph, large=2) for _ in range(niv(l, 7, 0, 0, 0) if barbe else 0)]
VBL = V(('mur', 'Mûr', ['#dcc56a', '#f0c45a']), ('vert', 'Vert', ['#a2cc5a', '#b9d468']))
cereale('ble', 'Blé', VBL, 42, 25, 88, 24, 4, 15, 2.6); cereale('orge', 'Orge', VBL, 38, 25, 80, 22, 4, 15, 2.5, pend=.9, barbe=True); cereale('riz', 'Riz', V(('mur', 'Mûr', ['#c8cc5a', '#f0cf6a']), ('vert', 'Vert', ['#8ccb54', '#c4dc7a'])), 40, 13, 74, 34, 4.6, 24, 2.2, pend=1.5); cereale('avoine', 'Avoine', VBL, 32, 25, 86, 24, 4, 12, 3.2, 'petale_long', pend=1.1)
@K__('mais', 'Maïs', V(('vert', 'Vert', ['#93c950', '#f2dc9a', '#ffc93a']), ('sec', 'Sec', ['#d8bc72', '#c9a468', '#f0a83a'])))
def _(m, l, g):
    for i, P, d, ph in tetes(l, g, m, 3, 24, 205, .1, .03, 1.5, .05, 0, 9):
        feuilles_tige(m, g, l, P, 12, 82, 12, 'lance', .06, .86, 1.3, 1.6, ph, dec=.3); epi(m, g, l, P, ph, .90, 26, 15, .5, 'petale_long', w=.16, penche=1.3, creux=0, tombe=.5)
        for k in range(niv(l, 2, 2, 1, 0)): a = k * 3 + i; u = np.array([np.cos(a), np.sin(a), 1.7]); q = P[len(P) // 2 + k * (l < 2)] ; e = unit(u); A, B = repere(e); m.tour(np.array([(.8, 0), (2.7, 4), (2.6, 12), (1.6, 17), (.05, 19)]), niv(l, 9, 7, 5), 'zone_3', q + e * 2, np.c_[A, B, e], 'cyl', tuile=99, fl=.3, ph=ph); vers(m.parts[-1], 'disque_plat'); [m.lame(q, unit(e + (A * np.cos(f) + B * np.sin(f)) * .22), A * np.cos(f) + B * np.sin(f), 20, 8, 'zone_1', case('lance'), niv(l, 4, 2, 1), .35, .1, None, ph, (.3, .4), creux=-.6) for f in (0, 2.1, 4.2)]
def legume(id, nom, var, n, L, w, sp, dresse, tombe, bas=None, pli=.3, **k):
    @K__(id, nom, var, {**PL, 'zone_3': O_('petales', rug=.5, nor=False)}, vent=.4)
    def _(m, l, g): basales(m, g, l, n, k.get('R', 4), L, w, sp, dresse, tombe, pli, k.get('ec', .3), 5); bas and bas(m, l, g)
def sphere(m, l, p, r, rz, mat='zone_3', cotes=0, rect='uni', n=9):
    t = np.linspace(-pi / 2, pi / 2, niv(l, n, 6, 4, 3)); m.tour(np.c_[np.cos(t) * r + .01, np.sin(t) * rz], niv(l, 24 if cotes else 14, 14 if cotes else 9, 6, 4), mat, p, None, 'cyl', (lambda P, a, k: np.concatenate([P[..., :2] * (1 - .12 * np.abs(np.sin(a * cotes / 2)) ** .5 * (l < 2))[None, :, None], P[..., 2:]], -1)) if cotes else None, tuile=99, ao=np.linspace(.55, 1, len(t))); vers(m.parts[-1], rect)
legume('salade', 'Salade', V(('verte', 'Verte', '#b4e25c'), ('rouge', 'Rouge', '#a8505a')), 46, 19, 19, 'rond', 1.45, -.25, R=4, pli=.12, ec=.15); legume('chou', 'Chou', V(('vert', 'Vert', ['#a4cf8a', '#ffffff', '#bfe09a']), ('rouge', 'Rouge', ['#a07ab0', '#ffffff', '#8a4a94'])), 34, 27, 27, 'rond', 1.25, -.35, lambda m, l, g: sphere(m, l, [0, 0, 11], 10, 9.5), R=5, pli=.1); legume('carottes', 'Carottes', V(('orange', 'Orange', ['#93cb54', '#ffffff', '#ff8a2a']),), 26, 32, 18, 'fougere', 3., .9, lambda m, l, g: [sphere(m, l, [x, y, -.5], 2.1, 2.4) for x, y in ((0, 0), (6, 3), (-5, 5), (2, -6), (-6, -4))] and None, R=8); legume('poireaux', 'Poireaux', V(('vert', 'Vert', ['#8fc49a', '#ffffff', '#f4f6e4']),), 40, 48, 11, 'brin', 3.2, 1.2, R=11)
@K__('citrouille', 'Citrouilles', V(('orange', 'Orange', ['#86bd4e', '#ffc42a', '#ff8420']), ('verte', 'Verte', ['#86bd4e', '#ffc42a', '#7a9a58']), ('blanche', 'Blanche', ['#86bd4e', '#ffc42a', '#fbf2de'])), {**PL, 'zone_3': O_('petales', rug=.45, nor=False)}, vent=.3)
def _(m, l, g):
    for x, y, r in ((0, 0, 22), (43, -16, 15), (-34, -22, 12)): sphere(m, l, [x, y, r * .72], r, r * .74, cotes=12); P, d = arc([x, y, r * 1.36], [.3, .1, 1], r * .45, .9, 4); tige(m, P, np.linspace(r * .13, r * .08, 4), 6, fl=(0, .05))
    for i in range(niv(l, 22, 15, 9, 5)): a = i * 2.4; r = 62 * np.sqrt((i + 2) / 24); P, d = arc([np.cos(a) * r, np.sin(a) * r, 0], [np.cos(a + 1) * .3, np.sin(a + 1) * .3, 1], g.uniform(16, 34), .5, 3); ph = g.random(); tige(m, P, .6, 4, ph=ph, fl=(0, .3)); f = g.uniform(0, 6.3); m.lame(P[-1] - np.array([np.cos(f), np.sin(f), 0]) * 8, [np.cos(f), np.sin(f), .15], Z3, 28, 28, 'zone_1', case('vigne'), niv(l, 4, 3, 2, 1), .7, .25, None, ph, (.3, .5), haut_n=.4)
@K__('fraisier', 'Fraisiers', V(('rouge', 'Fraises', ['#8ac452', '#ffffff', '#f02a34']),), {**PL, 'zone_3': O_('petales', rug=.35, nor=False)}, vent=.4)
def _(m, l, g):
    basales(m, g, l, 42, 13, 15, 14, 'trefle', 1.5, 1.3, .2, .8, 3)
    for i in range(niv(l, 11, 8, 4, 0)): a = i * 2.4; r = 15 + 5 * (i % 3) * .5; p = np.array([np.cos(a) * r, np.sin(a) * r, 2.6]); t = np.array([(.05, -2.1), (1., -1.1), (1.55, .3), (1.4, 1.1), (.05, 1.4)]); m.tour(t, niv(l, 9, 7, 5), 'zone_3', p, None, 'cyl', tuile=99); vers(m.parts[-1], 'disque_plat'); [m.lame(p + Z3 * 1.4, [np.cos(k * 1.26), np.sin(k * 1.26), .1], Z3, 1.6, .9, 'zone_1', case('lance'), 1, .4, 0, large=2) for k in range(5 if l < 1 else 0)]
    for i in range(niv(l, 6, 4, 2, 0)): a = i * 2.4 + 1; u = np.array([np.cos(a), np.sin(a), 0]); m.tube([u * 2, u * 7 + Z3 * 9, u * 9 + Z3 * 14], .18, 3, 'zone_1', 60, fl=(0, .4)); vers(m.parts[-1], 'tige'); fleur(m, g, np.array([np.cos(a) * 9, np.sin(a) * 9, 14]), [np.cos(a) * .3, np.sin(a) * .3, 1], 1.7, 5, .5, 'petale_rond', 'disque_plat', .3, .1, 1, .1, l, matc='zone_2', fl=.4)
def tuteur(id, nom, var, h, nf, rf, rz, sp='persil', nl=26, L=26, w=22, n=1):
    @K__(id, nom, var, {**PL, 'zone_3': O_('petales', rug=.3, spec=.5, nor=False), 'ecorce': O_('bois_mort')}, vent=.5)
    def _(m, l, g):
        m.tube([[1.5, 0, 0], [1.5, 0, h * 1.08]], 1.1, niv(l, 6, 4, 3), 'ecorce', 20, ferme=True); t = np.linspace(0, 1, niv(l, 10, 7, 5, 4)); P = np.c_[np.sin(t * 9) * 3, np.cos(t * 9) * 3, t * h]; ph = .3; tige(m, P, np.linspace(1., .5, len(P)), niv(l, 6, 4, 3), ph=ph, fl=(0, .4)); feuilles_tige(m, g, l, P, nl, L, w, sp, .06, .98, .5, 1.1, ph, dec=.5)
        for i in range(int(nf * niv(l, 1, .7, .4, 0))): z = .12 + .72 * i / nf; a = i * 2.4; q = np.array([np.cos(a) * (rf + 6), np.sin(a) * (rf + 6), z * h]); sphere(m, l, q, rf * g.uniform(.8, 1.1), rz * g.uniform(.85, 1.1), n=7)
tuteur('tomates', 'Tomates sur tuteur', V(('rouge', 'Rouges', ['#86c050', '#ffe04a', '#f0301f']), ('jaune', 'Jaunes', ['#86c050', '#ffe04a', '#ffcf2a'])), 145, 20, 3.4, 3.1); tuteur('concombres', 'Concombres', V(('vert', 'Verts', ['#93cb56', '#ffe04a', '#5fa040']),), 150, 9, 2.3, 9, 'vigne', 24, 22, 22); tuteur('poivrons', 'Poivrons', V(('rouge', 'Rouges', ['#7cbc4c', '#ffffff', '#e8281f']), ('jaune', 'Jaunes', ['#7cbc4c', '#ffffff', '#ffcc1f']), ('vert', 'Verts', ['#7cbc4c', '#ffffff', '#5aa83a'])), 62, 9, 3.6, 5., 'ovale', 24, 17, 12); tuteur('aubergines', 'Aubergines', V(('violet', 'Violettes', ['#8abb62', '#ffffff', '#5a2a78']),), 72, 7, 3.4, 8, 'ovale', 22, 21, 17); tuteur('haricots', 'Haricots grimpants', V(('vert', 'Verts', ['#8cc852', '#ffffff', '#a2d24a']),), 210, 34, .55, 7, 'coeur', 46, 18, 16)
@K__('vigne_rang', 'Rang de vigne', V(('noir', 'Raisin noir', ['#9ccb54', '#5a3478']), ('blanc', 'Raisin blanc', ['#a8d45a', '#d2e07a']), ('automne', 'Automne', ['#e0883a', '#5a3478'])), {'zone_1': F_('feuilles_vigne'), 'zone_2': O_('petales', rug=.35, nor=False), 'ecorce': O_('ecorce_olivier'), 'bois': O_('bois_mort')}, vent=.4)
def _(m, l, g):
    [m.tube([[x, 0, 0], [x, 0, 165]], 3, niv(l, 7, 5, 4), 'bois', 30, ferme=True) for x in (-120, 120)]; [m.tube([[x, 0, 0], [x + 3, 2, 30], [x - 2, 0, 62], [x + 2, 0, 88]], [4.5, 3.4, 3.2, 3], niv(l, 9, 6, 4, 3), 'ecorce', 25, pied=.5, bosse=.12 * (l < 2)) for x in (-70, 0, 70)]; m.tube([[-120, 0, 86], [0, 0, 90], [120, 0, 86]], 1.8, niv(l, 6, 4, 3), 'ecorce', 25); n = niv(l, 520, 240, 90, 28); p = np.c_[g.uniform(-122, 122, n), g.normal(0, 13, n), g.uniform(80, 172, n)]; f = g.uniform(0, 6.3, n); m.cartes(p, unit(np.c_[np.cos(f), np.sin(f), g.uniform(-.5, .5, n)]), np.c_[g.normal(0, .3, n), np.sign(p[:, 1]) * 1., f * 0 + .5], g.uniform(26, 38, n) * niv(l, 1, 1.35, 2., 3.2), g.integers(0, 3, n) if l < 2 else 3, 'zone_1', p * [1, 0, 1] - [0, 0, 12], .6, np.clip(.55 + np.abs(p[:, 1]) / 28, .5, 1), g.random(n), .3, .25, seg=2 if l == 0 else 1)
    for k in range(niv(l, 13, 11, 7, 0)):
        c = np.array([-112 + k * 18.5, (1 if k % 2 else -1) * 13, 84])
        for j in range(niv(l, 26, 12, 4)): t = j / 26; a = j * 2.4; r = 4.4 * (1 - t) ** .7 * niv(l, 1, .9, .6); V_, F = ico(1 if l == 0 and j % 1 == 0 else 0); o = m.ajoute(V_ * niv(l, 1.35, 1.9, 3.4) + c + [np.cos(a) * r, np.sin(a) * r, -t * 16], F, V_[:, :2] * .4 + .5, 'zone_2', ao=.75 + .25 * (j % 3) / 2, fl=.2); vers(o, 'uni')
    m.ucx.append(np.array([(x, y, z) for x in (-122, 122) for y in (-10, 10) for z in (0, 165)], float))
def champ(id, nom, var, n, R, h, t0, nb, taille, rayon, sp, L, w, lf, nl=5, **k):
    @K__(id, nom, var, P2)
    def _(m, l, g):
        for i, P, d, ph in tetes(l, g, m, n, R, h, .2, .10, .3, .12, 0): epi(m, g, l, P, ph, t0, nb, taille, rayon, sp, **k); feuilles_tige(m, g, l, P, nl, L, w, lf, .05, t0, .6, .8, ph)
champ('colza', 'Colza', V(('jaune', 'En fleurs', ['#9ccb62', '#ffe21a']),), 15, 24, 105, .62, 52, 4.4, 4.6, 'petale_coeur', 17, 8, 'lance', creux=.2, penche=1.2); champ('coton', 'Coton', V(('blanc', 'Mûr', ['#9dbb62', '#ffffff']),), 5, 22, 82, .30, 11, 9, 9, 'petale_ondule', 17, 17, 'vigne', 9, creux=1.4); champ('lin', 'Lin', V(('bleu', 'En fleurs', ['#a2c97a', '#8fb2ff']),), 34, 22, 62, .66, 10, 4.6, 5, 'petale_rond', 6, 1.6, 'lance', 7, creux=.2, penche=1.1); champ('sarrasin', 'Sarrasin', V(('blanc', 'En fleurs', ['#93c25e', '#fff2f4']),), 15, 24, 66, .68, 30, 2.4, 2.4, 'petale_rond', 11, 11, 'coeur', 6)
@K__('the', 'Rang de théiers', V(('vert', 'Vert tendre', '#a6db58')), {'zone_1': F_('feuilles_laurier')}, vent=.25)
def _(m, l, g): n = niv(l, 1000, 450, 160, 45); P, N = surface('boite', (200, 95, 78), n, g); y = P[:, 1] / 47.5; P[:, 2] *= 1 - .22 * y ** 2; tapis(m, g, l, P - N * 5, N, 26 * niv(l, 1, 1.4, 2.2, 3.6) * g.uniform(.85, 1.15, n), 3 if l > 1 else g.integers(0, 4, n), rel=.25, ao=np.clip(.5 + P[:, 2] / 130, .5, 1)); b = np.array([190, 84, 62.]); c = np.array([(x, y, w) for w in (0, 1) for x, y in ((-.5, -.5), (.5, -.5), (.5, .5), (-.5, .5))]) * b; F = np.array([(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)]); m.ajoute(c[F].reshape(-1, 3), np.arange(20).reshape(-1, 4), np.tile([(.6, .1), (.9, .1), (.9, .4), (.6, .4)], (5, 1)), 'zone_1', ao=.32); boite_ucx(m, c)

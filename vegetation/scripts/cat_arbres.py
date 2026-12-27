"""Arbres, conifères, palmiers, fruitiers."""
from petites import *; from arbres import Arbre; from coniferes import *
_t = {}
def garde(k, f):
    if k not in _t: _t.clear(); _t[k] = f()
    return _t[k]
ETE, PRI, AUT = '#b4d94f', '#d6ec6a', '#e8a23c'
def V(*l): return [(i, n, list(c) if isinstance(c, (list, tuple)) else [c]) for i, n, c in l]
SAIS = lambda e=ETE, p=PRI, a=AUT, r='#c4733a': V(('ete', 'Été', e), ('printemps', 'Printemps', p), ('automne', 'Automne', a), ('fin_automne', 'Fin d’automne', r))


def fruits(m, A, l, n, r, forme='rond', g=None, zone='zone_2', pend=0.):
    """fruits accrochés sous le feuillage extérieur"""
    if l > 2: return
    g = np.random.default_rng(6); I = g.choice(len(A.cp), int(n * niv(l, 1, .6, .35)), replace=False); f = niv(l, 1, 1.2, 1.6)
    petit = r < 3.5
    for i in I:
        if petit and l == 2 and i % 3: continue
        p = A.milieu[i] + unit(A.milieu[i] - A.centre[i]) * A.carte * .22 - [0, 0, r * 1.5 + pend]; t = np.linspace(-pi / 2, pi / 2, niv(l, 4 if petit else 6, 3 if petit else 4, 3)); h = {'rond': 1., 'poire': 1.25, 'ovale': 1.35, 'plat': .85}[forme]; q = np.c_[np.cos(t) * r * f + .001, np.sin(t) * r * f * h]
        if forme == 'poire': q[:, 0] *= 1 - .38 * np.clip(np.sin(t), 0, 1)
        m.tour(q, niv(l, 5 if petit else 8, 4 if petit else 6, 3 if petit else 4), zone, p, None, 'cyl', tuile=99, fl=A.fl[A.ip[i]], ph=A.ph[A.ip[i]], ao=np.linspace(.62, 1, len(t))); vers(m.parts[-1], 'uni')


def arbre(id, nom, var, feuille, ecorce, h, rt, rx, ages='jag', lieu='arbres', nue=False, neige=False, fleurs=None, fruit=None, noms=None, tr=.38, dit='', **k):
    """j jeune, a adulte, g grand : trois charpentes différentes de la même espèce"""
    mats = {'zone_1': F_('feuilles_' + feuille, trans=tr), 'ecorce': O_(ecorce)}
    if fleurs: mats['zone_2'] = F_('feuilles_' + fleurs, trans=.5)
    if fruit: mats['zone_2'] = O_('petales', rug=.4, spec=.45, nor=False)
    for s, (suf, titre, eh, er, ex, en, ec) in {'j': ('_jeune', 'jeune', .52, .42, .50, .5, .82), 'a': ('', '', 1, 1, 1, 1, 1), 'g': ('_grand', 'grand', 1.38, 1.65, 1.42, 1.55, 1.22)}.items():
        if s not in ages: continue
        P = dict(k); nc = P.pop('ncartes', 2100); ca = P.pop('carte', 78); nb = P.pop('nb', 10); cle = id + suf
        def f(l, g, P=P, cle=cle, a=(eh, er, ex, en, ec), nb=nb, s=s, nc=nc, ca=ca):
            A = garde(cle, lambda: Arbre(graine(cle) % 9973, h=h * a[0], rt=rt * a[1], rx=rx * a[2], carte=ca * a[4], ncartes=int(nc * a[3]), nb=max(4, nb + {'j': -3, 'a': 0, 'g': 3}[s]), **P)); m = A.mailler(l)
            if fruit: fruits(m, A, l, **fruit); m.fini()
            m.ucx.append(('tronc', A.rt * 1.15, A.h * max(A.z0, .2) * 1.2)); return m
        modele(cle, f'{nom} {dit or titre}'.strip(), lieu, var, mats, nom)(f)
    if nue:
        for suf, titre, c in ((('_hiver', 'en hiver', False),) + ((('_neige', 'sous la neige', True),) if neige else ())):
            def f(l, g, c=c):
                P = {q: v for q, v in k.items() if q != 'ncartes'}; A = garde(id + 'n', lambda: Arbre(graine(id) % 9973, h=h, rt=rt, rx=rx, nue=True, brindilles=True, na=1500, **{**P, 'nb': k.get('nb', 10)})); m = A.mailler(l)
                if c:
                    for i, q in enumerate([q for q in m.parts if q[5] == 'ecorce']): m.coque(q, 'zone_3', .12 if i else .45, .25, 1.6 if i else 3, 40)
                    m.fini()
                m.ucx.append(('tronc', A.rt * 1.15, A.h * max(A.z0, .2) * 1.2)); return m
            modele(id + suf, f'{nom} {titre}', lieu, V(('naturel', 'Naturel', ['#ffffff'] * 3)), {'ecorce': O_(ecorce), 'zone_3': K_('neige')}, nom)(f)


arbre('chene', 'Chêne', SAIS(), 'chene', 'ecorce_chene', 900, 22, 330, nue=True, neige=True)
arbre('hetre', 'Hêtre', SAIS('#a8d255', '#cdeb72', '#e08a34', '#b55f2e'), 'hetre', 'ecorce_hetre', 1050, 21, 300, z0=.32, forme='haut', nb=11, bosse=.02, nue=True)
arbre('bouleau', 'Bouleau', SAIS('#bfe05a', '#dcf07c', '#f7cf3a', '#dba236'), 'bouleau', 'ecorce_bouleau', 950, 11, 210, z0=.30, forme='haut', nb=9, rp=.46, desc=.35, pied=.3, bosse=.01, tuile=52, nue=True, neige=True)
arbre('erable', 'Érable', V(('ete', 'Été', '#a9d650'), ('rouge', 'Automne rouge', '#e8492c'), ('orange', 'Automne orange', '#f58f2a'), ('or', 'Automne doré', '#f6c93c')), 'erable', 'ecorce_chene', 880, 19, 310, nb=11, carte=84, nue=True)
arbre('erable_japon', 'Érable du Japon', V(('rouge', 'Rouge', '#e23b32'), ('vert', 'Vert tendre', '#c3e25c'), ('orange', 'Orange', '#f7853a'), ('pourpre', 'Pourpre', '#9c2f48')), 'erable_japon', 'ecorce_hetre', 430, 10, 250, z0=.20, forme='parasol', nb=9, rp=.36, carte=58, ncartes=1700, courbe=.12, D=17, tuile=45, nue=True)
arbre('tilleul', 'Tilleul', SAIS('#b2dc58', '#d8f07a', '#f3cc48', '#c99a3a'), 'tilleul', 'ecorce_chene', 980, 20, 290, forme='haut', nb=11, nue=True)
arbre('platane', 'Platane', SAIS('#a6cf58', '#cfe676', '#dfa546', '#b0713a'), 'platane', 'ecorce_platane', 1150, 26, 380, z0=.34, nb=12, carte=92, bosse=.03, nue=True)
arbre('frene', 'Frêne', SAIS('#a3cd58', '#cbe676', '#f0d04a', '#c79d3c'), 'frene', 'ecorce_hetre', 1080, 18, 290, z0=.34, nb=10, carte=90)
arbre('robinier', 'Robinier', V(('ete', 'Été', '#b6da66'), ('dore', 'Doré', '#ecdc50')), 'acacia', 'ecorce_olivier', 880, 17, 270, nb=9, rp=.38, carte=84, ncartes=1800)
arbre('ginkgo', 'Ginkgo', V(('or', 'Automne doré', '#ffd93b'), ('vert', 'Été', '#b0d95c')), 'ginkgo', 'ecorce_chene', 900, 17, 230, forme='haut', nb=10, rp=.45, nue=True)
arbre('peuplier', 'Peuplier', SAIS('#a9d356', '#cfe872', '#f5cb3e', '#cc983a'), 'peuplier', 'ecorce_chene', 1350, 18, 150, z0=.12, forme='colonne', nb=12, rp=.72, nue=True)
arbre('tremble', 'Tremble', SAIS('#bfe06a', '#daf088', '#ffd23c', '#e89a34'), 'peuplier', 'ecorce_bouleau', 1050, 12, 190, z0=.38, forme='haut', nb=9, rp=.48, pied=.2, bosse=.01)
arbre('saule', 'Saule pleureur', V(('ete', 'Été', '#b9db62'), ('printemps', 'Printemps', '#dcee7a'), ('automne', 'Automne', '#e9cb4e')), 'saule', 'ecorce_chene', 820, 24, 360, forme='parasol', z0=.30, nb=10, rp=.40, rideau=5, ncartes=760, carte=88)
arbre('eucalyptus', 'Eucalyptus', V(('bleu', 'Bleu gris', '#a9cfae'), ('vert', 'Vert', '#a6cc6a')), 'eucalyptus', 'ecorce_eucalyptus', 1250, 18, 300, z0=.42, nb=8, rp=.40, desc=.6, bosse=.02, tuile=80)
arbre('chataignier', 'Châtaignier', SAIS('#a5cf52', '#cde872', '#e6b444', '#b97c38'), 'chataignier', 'ecorce_chene', 900, 26, 360, nb=11, carte=88)
arbre('chene_rouge', 'Chêne rouge', V(('rouge', 'Automne rouge', '#d8402c'), ('ete', 'Été', '#9cca50'), ('brun', 'Brun', '#a75a34')), 'chene_rouge', 'ecorce_hetre', 1080, 21, 340, z0=.32, nb=11, carte=86)
arbre('sorbier', 'Sorbier', V(('rouge', 'Baies rouges', ['#a8d05a', '#f0432a']), ('automne', 'Automne', ['#ef7e34', '#e8301c']), ('orange', 'Baies orange', ['#b0d560', '#ff9226'])), 'sorbier', 'ecorce_cerisier', 620, 10, 210, ages='ja', nb=8, carte=66, tuile=45, fruit=dict(n=420, r=3.4, forme='rond'))
arbre('cerisier', 'Cerisier en fleurs', V(('rose', 'Rose', ['#c9e070', '#ffcfe0']), ('blanc', 'Blanc', ['#c9e070', '#fff6f6']), ('rose_vif', 'Rose vif', ['#c9e070', '#ff9fc4'])), 'cerisier', 'ecorce_cerisier', 620, 15, 330, z0=.24, forme='large', nb=11, part_fleurs=.92, carte=74, tuile=60, gonfle=.8, fleurs='fl_cerisier')
arbre('cerisier_pleureur', 'Cerisier pleureur', V(('rose', 'Rose', ['#c9e070', '#ffc3d8']), ('blanc', 'Blanc', ['#c9e070', '#fff4f6'])), 'cerisier', 'ecorce_cerisier', 560, 16, 300, ages='a', z0=.34, forme='parasol', nb=9, rp=.38, part_fleurs=.94, carte=66, ncartes=720, rideau=4, tuile=60, fleurs='fl_cerisier')
arbre('magnolia', 'Magnolia', V(('rose', 'Rose', ['#a6cc58', '#ffc0dc']), ('blanc', 'Blanc', ['#a6cc58', '#fffaf0']), ('pourpre', 'Pourpre', ['#a6cc58', '#d86aa8'])), 'magnolia', 'ecorce_hetre', 560, 13, 260, ages='ja', z0=.20, nb=9, part_fleurs=.72, carte=70, ncartes=1300, dens=.35, tuile=50, fleurs='fl_magnolia')
arbre('jacaranda', 'Jacaranda', V(('violet', 'Violet', ['#aed36a', '#a98bff']), ('bleu', 'Bleu', ['#aed36a', '#7fa0ff'])), 'jacaranda', 'ecorce_chene', 820, 18, 360, ages='ag', z0=.28, forme='large', nb=11, part_fleurs=.86, fleurs='fl_glycine')
arbre('mimosa', 'Mimosa', V(('jaune', 'Jaune', ['#a9c98a', '#ffd92e']),), 'mimosa', 'ecorce_hetre', 520, 10, 230, ages='ja', z0=.18, nb=9, part_fleurs=.72, carte=64, fleurs='fl_mimosa', tuile=50)
arbre('acacia_parasol', 'Acacia parasol', V(('vert', 'Vert', '#a7c65a'), ('sec', 'Saison sèche', '#cfc468')), 'acacia', 'ecorce_olivier', 720, 18, 460, ages='ag', z0=.58, forme='parasol', nb=13, rp=.24, carte=72, courbe=.10)
arbre('glycine_arbre', 'Glycine en arbre', V(('violet', 'Violette', ['#c0df70', '#b79cff']), ('blanc', 'Blanche', ['#c0df70', '#fbf7ff']), ('rose', 'Rose', ['#c0df70', '#ffb8dc'])), 'glycine', 'ecorce_olivier', 520, 20, 400, ages='a', z0=.44, forme='parasol', nb=11, rp=.28, carte=74, ncartes=900, part_fleurs=.80, rideau=3, courbe=.14, bosse=.10, fleurs='fl_glycine')
arbre('arbre_enchante', 'Arbre enchanté', V(('turquoise', 'Turquoise', ['#5ff0d0', '#c8fff4']), ('violet', 'Violet', ['#b06cff', '#ffc4ff']), ('blanc', 'Blanc argent', ['#eef6ff', '#cfe4ff'])), 'cerisier', 'ecorce_olivier', 980, 40, 460, ages='a', z0=.26, forme='large', nb=13, ncartes=2800, part_fleurs=.35, carte=88, courbe=.12, pied=1.3, bosse=.12, fleurs='fl_cerisier')
# fruitiers
FR = dict(z0=.26, forme='boule', nb=8, carte=56, ncartes=1500, D=17, tuile=48, ages='a', lieu='fruitiers')
arbre('pommier', 'Pommier', V(('rouge', 'Pommes rouges', ['#a7d156', '#e2342a']), ('vert', 'Pommes vertes', ['#a7d156', '#b6dc4a']), ('or', 'Pommes dorées', ['#b4d65c', '#f6c944'])), 'cerisier', 'ecorce_hetre', 430, 12, 210, fruit=dict(n=90, r=4.4, forme='plat'), **FR)
arbre('pommier_fleurs', 'Pommier en fleurs', V(('blanc', 'Blanc rosé', ['#c9e878', '#fff0f4']), ('rose', 'Rose', ['#c9e878', '#ffc4d8'])), 'cerisier', 'ecorce_hetre', 430, 12, 210, part_fleurs=.75, fleurs='fl_pommier', **FR)
arbre('poirier', 'Poirier', V(('jaune', 'Poires jaunes', ['#a2cc56', '#e9d14e']), ('vert', 'Poires vertes', ['#a2cc56', '#b5cf55'])), 'hetre', 'ecorce_chene', 520, 12, 170, fruit=dict(n=80, r=3.9, forme='poire'), **{**FR, 'forme': 'haut'})
arbre('oranger', 'Oranger', V(('orange', 'Oranges', ['#7dbb48', '#ff8f1f']), ('sanguine', 'Oranges sanguines', ['#7dbb48', '#e5532a'])), 'laurier', 'ecorce_hetre', 360, 10, 170, fruit=dict(n=110, r=4.4), **FR)
arbre('citronnier', 'Citronnier', V(('jaune', 'Citrons', ['#8cc64c', '#ffe23a']), ('vert', 'Citrons verts', ['#8cc64c', '#8ccb3a'])), 'laurier', 'ecorce_hetre', 320, 9, 150, fruit=dict(n=95, r=3.3, forme='ovale'), **FR)
arbre('cerisier_fruits', 'Cerisier à cerises', V(('rouge', 'Cerises rouges', ['#9ccd52', '#d3152c']), ('noire', 'Cerises noires', ['#9ccd52', '#6e1230'])), 'cerisier', 'ecorce_cerisier', 460, 12, 200, fruit=dict(n=380, r=2.1, pend=4), **FR)
arbre('pecher', 'Pêcher', V(('peche', 'Pêches', ['#a5d05a', '#ff9e6a']), ('nectarine', 'Nectarines', ['#a5d05a', '#e2503a'])), 'saule', 'ecorce_cerisier', 380, 10, 180, fruit=dict(n=95, r=4.), **FR)
arbre('prunier', 'Prunier', V(('violette', 'Prunes violettes', ['#a2cc58', '#6a4aa0']), ('mirabelle', 'Mirabelles', ['#a9d25c', '#f8c63a'])), 'hetre', 'ecorce_cerisier', 400, 10, 180, fruit=dict(n=200, r=2.8, forme='ovale'), **FR)
arbre('figuier', 'Figuier', V(('violette', 'Figues violettes', ['#93c252', '#5d3a6e']), ('verte', 'Figues vertes', ['#93c252', '#a5c24e'])), 'figuier', 'ecorce_hetre', 380, 13, 220, fruit=dict(n=90, r=3.2, forme='poire'), **{**FR, 'carte': 66, 'ncartes': 1100})
arbre('grenadier', 'Grenadier', V(('rouge', 'Grenades', ['#a3cd58', '#d23a34']),), 'olivier', 'ecorce_olivier', 330, 8, 150, fruit=dict(n=60, r=4.8), **FR)
arbre('olivier', 'Olivier', V(('argent', 'Vert argenté', ['#b3c795', '#59663a']), ('noir', 'Olives noires', ['#a3bd84', '#2f2838'])), 'olivier', 'ecorce_olivier', 430, 24, 230, fruit=dict(n=320, r=1.4, forme='ovale'), **{**FR, 'ages': 'ag', 'bosse': .16, 'pied': 1.2, 'courbe': .12, 'ncartes': 1900, 'z0': .30})
arbre('avocatier', 'Avocatier', V(('vert', 'Avocats', ['#86bf4c', '#57783a']),), 'magnolia', 'ecorce_hetre', 560, 13, 230, fruit=dict(n=80, r=4.6, forme='poire'), **{**FR, 'carte': 66})


def conif(id, nom, var, feuille, ecorce, ages='jag', neige=False, tr=.2, lieu='coniferes', **k):
    for s, (suf, titre, e, ec) in {'j': ('_jeune', 'jeune', .38, .62), 'a': ('', '', 1, 1), 'g': ('_grand', 'grand', 1.5, 1.28)}.items():
        if s not in ages: continue
        def P(e=e, ec=ec): q = dict(k); return {**q, 'h': q['h'] * e, 'rt': q['rt'] * e, 'rx': q['rx'] * (e ** .85), 'carte': q.get('carte', 95) * ec, 'pas': q.get('pas', 42) * ec}
        def f(l, g, P=P, cle=id + suf, blanc=False):
            A = garde(cle, lambda: Conifere(graine(cle) % 9973, **P())); m = A.mailler(l)
            if blanc:
                c = m.parts[-1]; g2 = np.random.default_rng(3); n = 6 if l == 0 else 4; nb = len(c[0]) // n; I = np.nonzero(g2.random(nb) < .72)[0]; j = (I[:, None] * n + np.arange(n)).ravel(); Q, N, U, C = (c[q][j].copy() for q in range(4)); Q = Q + [0, 0, 3.5] + unit(np.c_[Q[:, :2], Q[:, 2] * 0]) * 2; seg = n // 2 - 1; q = (np.arange(len(I))[:, None] * n + np.arange(seg) * 2).ravel(); m.ajoute(Q, np.c_[q, q + 1, q + 3, q + 2], U, 'zone_2', unit(N + Z3 * .8)); m.parts[-1][3][:] = C; m.parts[-1][3][:, 0] = np.clip(C[:, 0] * .35 + .68, 0, 1); m.fini()
            m.ucx.append(('tronc', A.rt * 1.15, A.h * .3)); return m
        modele(id + suf, f'{nom} {titre}'.strip(), lieu, var, {'zone_1': F_('feuilles_' + feuille, trans=tr), 'ecorce': O_(ecorce)}, nom)(f)
        if neige and s != 'j': modele(id + suf + '_neige', f'{nom} {titre} enneigé'.replace('  ', ' '), lieu, [(a, b, [c[0], '#f2f8ff']) for a, b, c in var[:2]], {'zone_1': F_('feuilles_' + feuille, trans=tr), 'zone_2': F_('feuilles_sapin_neige', trans=.2), 'ecorce': O_(ecorce)}, nom)(lambda l, g, f=f: f(l, g, blanc=True))


conif('sapin', 'Sapin', V(('vert', 'Vert', '#96cf90'), ('bleu', 'Bleu', '#9ccfd0'), ('sombre', 'Vert sombre', '#6fa878')), 'sapin', 'ecorce_sapin', neige=True, h=1200, rt=20, rx=260)
conif('epicea', 'Épicéa', V(('vert', 'Vert', '#86bd78'), ('bleu', 'Bleu argenté', '#b4d8dc')), 'sapin', 'ecorce_sapin', neige=True, h=1500, rt=20, rx=230, chute=-.42, releve=.30, profil=.8, pas=36, z0=.05)
conif('pin_sylvestre', 'Pin sylvestre', V(('vert', 'Vert', '#a3cb78'), ('bleu', 'Bleuté', '#a2cbb0')), 'pin', 'ecorce_pin', h=1300, rt=21, rx=260, z0=.52, pas=62, nv=5, chute=.12, releve=.5, profil=.45, pointe=.5, carte=105, courbe=.03, irr=.22, dens=.85)
conif('pin_maritime', 'Pin parasol', V(('vert', 'Vert', '#9ccb68'),), 'pin', 'ecorce_pin', ages='ag', h=1000, rt=24, rx=430, z0=.74, pas=46, nv=9, chute=.30, releve=.22, profil=.55, pointe=1., carte=110, courbe=.04, irr=.18)
conif('cedre', 'Cèdre', V(('vert', 'Vert', '#93bf80'), ('bleu', 'Bleu de l’Atlas', '#a5cdd0')), 'cedre', 'ecorce_sapin', h=1250, rt=30, rx=430, z0=.14, pas=70, nv=6, chute=.05, releve=.06, profil=.7, pointe=.4, carte=100, irr=.25, etage=40)
conif('cypres', 'Cyprès de Provence', V(('vert', 'Vert sombre', '#7fb066'), ('clair', 'Vert clair', '#a9cf70')), 'cypres', 'ecorce_sequoia', h=1000, rt=14, rx=62, z0=.05, pas=30, nv=7, chute=.9, releve=1.3, profil=.35, carte=74, bas=.7, irr=.06)
conif('meleze', 'Mélèze', V(('ete', 'Été', '#b5dc72'), ('automne', 'Automne doré', '#f7c23e')), 'cedre', 'ecorce_sapin', h=1300, rt=18, rx=220, chute=-.20, releve=.25, pas=52, nv=5, dens=.9, carte=80, irr=.2)
conif('sequoia', 'Séquoia géant', V(('vert', 'Vert', '#8dbd72'),), 'cypres', 'ecorce_sequoia', ages='ag', h=2600, rt=95, rx=420, z0=.36, pas=85, nv=7, chute=-.25, releve=.4, profil=.5, carte=170, pied=1.1, tuile=150, irr=.25)
conif('if', 'If', V(('vert', 'Vert sombre', '#6da25a'),), 'sapin', 'ecorce_sequoia', ages='ja', h=520, rt=22, rx=230, z0=.06, pas=30, nv=8, chute=.25, releve=.35, profil=.5, pointe=.4, carte=78)
conif('genevrier', 'Genévrier', V(('bleu', 'Bleuté', '#9cc8b4'), ('vert', 'Vert', '#93c270')), 'cedre', 'ecorce_sequoia', ages='ja', h=300, rt=7, rx=75, z0=.04, pas=20, nv=7, chute=.8, releve=.9, profil=.45, carte=46, tuile=40)


PA = {'zone_1': F_('feuilles_palme', trans=.3), 'zone_3': F_('feuilles_palme', trans=.2), 'zone_2': O_('petales', rug=.6, nor=False), 'ecorce': O_('ecorce_palmier')}
def palmier(id, nom, var, lieu='tropical', **k):
    @modele(id, nom, lieu, var, PA, 'Palmier')
    def f(l, g): A = Palmier(graine(id) % 9973, **k); m = A.mailler(l); m.ucx.append(('tronc', k['rt'] * 1.1, k['h'] * .7)); return m
PV = V(('vert', 'Vert', ['#a5d458', '#7c5a3a', '#c9a565']), ('soleil', 'Plein soleil', ['#cfdf5e', '#8fae3e', '#d8b56e']))
palmier('cocotier', 'Cocotier', PV, h=850, rt=14, nf=24, L=300, noix=9, courbe=.24)
palmier('cocotier_penche', 'Cocotier penché', PV, h=760, rt=14, nf=22, L=290, noix=7, courbe=.52)
palmier('palmier_dattier', 'Palmier dattier', V(('vert', 'Vert', ['#93bd6c', '#b8752c', '#bf9d62']),), h=950, rt=24, nf=44, L=310, larg=.42, courbe=.03, tombe=1.0, seches=12, renfle=.15, noix=16)
palmier('palmier_royal', 'Palmier royal', PV, h=1300, rt=19, nf=22, L=320, courbe=.02, renfle=.5, seches=2)
palmier('palmier_eventail', 'Palmier éventail', PV, h=620, rt=16, nf=30, L=170, larg=1., courbe=.05, eventail=True, seches=9, tombe=.7)
palmier('palmier_nain', 'Palmier nain', PV, h=70, rt=10, nf=26, L=130, larg=1., courbe=.05, seches=4, eventail=True)

import sys, time, numpy as np
from arbres import Arbre; from coniferes import *; import rendu
t = time.time(); L = [(Arbre(4), 'chene', 'ecorce_chene', '#b4d94f', '#ffffff'), (Conifere(3), 'sapin', 'ecorce_sapin', '#6fae72', '#fff'), (Arbre(8, h=620, rt=15, z0=.24, rx=330, forme='large', nb=11, part_fleurs=.86, carte=74), 'cerisier', 'ecorce_cerisier', '#b9d65c', '#ffc4d6')]
rendu.scene((1500, 700), 24); X = []; x = 0
for A, f, e, c1, c2 in L:
    m = A.mailler(0); m.mat = {'ecorce': {'tex': e, 'genre': 'opaque'}, 'zone_1': {'tex': 'feuilles_' + f if f != 'cerisier' else 'feuilles_chene', 'genre': 'feuille'}, 'zone_2': {'tex': 'feuilles_fl_cerisier', 'genre': 'feuille'}}; print(f, len(m.T), {z: int((m.M == z).sum()) for z in set(m.M)}); o = rendu.objet(m, [c1, c2, '#ffffff'], f); o.location.x = x; X.append(m.P + [x, 0, 0]); x += 730
rendu.cadrer(np.concatenate(X), 0, 8); import bpy; bpy.context.scene.render.film_transparent = False; rendu.rendre('/tmp/t1.png'); print(round(time.time() - t, 1))

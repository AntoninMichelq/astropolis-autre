import sys, time, numpy as np
from arbres import Arbre; import rendu
t = time.time(); A = Arbre(4); print('charpente', round(time.time() - t, 1), len(A.P))
rendu.scene((1500, 620), 24); X = []; x = 0
for l in range(4):
    m = A.mailler(l); m.mat = {'ecorce': {'tex': 'ecorce_chene', 'genre': 'opaque'}, 'zone_1': {'tex': 'feuilles_chene', 'genre': 'feuille'}}; print(l, len(m.T), {z: int((m.M == z).sum()) for z in set(m.M)}, m.P.min(0).round(), m.P.max(0).round()); o = rendu.objet(m, ['#86b83f', '#ffffff', '#ffffff'], f'l{l}'); o.location.x = x; X.append(m.P + [x, 0, 0]); x += 760
rendu.cadrer(np.concatenate(X), 0, 8); rendu.rendre('/tmp/t1.png'); print(round(time.time() - t, 1))

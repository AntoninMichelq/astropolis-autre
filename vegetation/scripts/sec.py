"""LOTS=.. python sec.py [motif] : essai sans rendu"""
import os, sys, re, importlib, warnings, traceback, numpy as np, petites
warnings.filterwarnings('ignore')
for f in os.environ['LOTS'].split(','): importlib.import_module(f)
def f(i):
    d = petites.MODELES[i]
    try:
        L = [d['f'](l, np.random.default_rng(petites.graine(i))) for l in range(4)]; T = [len(m.T) for m in L]; mi = set(L[0].M) - set(d['mats']); nan = any(not np.isfinite(m.P).all() or not np.isfinite(m.N).all() for m in L)
        return f"{i} {T} {[int(x) for x in L[0].P.max(0) - L[0].P.min(0)]} {len(L[0].ucx)} {'<<<<' if T[0] > 26000 or T[2] > 2500 or T[3] > 900 or mi or nan else ''}"
    except Exception: return 'ERREUR ' + i + ' ' + traceback.format_exc()[-300:].replace('\n', ' | ')
if __name__ == '__main__':
    from concurrent.futures import ProcessPoolExecutor
    I = [i for i in petites.MODELES if re.search(sys.argv[1] if len(sys.argv) > 1 else '.', i)]
    with ProcessPoolExecutor(3) as e:
        for r in e.map(f, I): print(r, flush=True)

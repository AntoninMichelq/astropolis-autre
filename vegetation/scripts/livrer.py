"""python livrer.py essai|complet : copie dans /mnt/project-files/vegetation/ (catalogue.json en dernier) et compare les tailles"""
import json, os, shutil, sys, glob
from concurrent.futures import ThreadPoolExecutor
O, L, D = '/home/user/w/out', '/home/user/w/liv', '/mnt/project-files/vegetation/'
FAM = dict(arbres='Arbres', coniferes='Conifères', tropical='Palmiers et bambous', fruitiers='Arbres fruitiers', buissons='Buissons et haies', fleurs='Fleurs', herbes='Herbes et fougères', champignons='Champignons', bois_mort='Souches et bois mort', rochers='Rochers et mousse', eau="Plantes d'eau", lianes='Lierres et lianes', cultures='Cultures')
essai = sys.argv[1] == 'essai'; ID = ['chene', 'sapin', 'rosier', 'marguerite', 'amanite', 'rocher_moussu', 'nenuphar']
import importlib, petites
for f in 'lot1,cat_arbres,cat_fleurs,cat_sol,cat_verts'.split(','): importlib.import_module(f)
from functools import lru_cache; from PIL import Image; import numpy as np
@lru_cache(None)
def vert(n): return float(np.asarray(Image.open(f'../tex/T_{n}_O.png'))[..., 1].mean()) / 255
M = [json.load(open(f"{O}/info/{d['id']}.json")) for k, d in petites.MODELES.items() if (not essai or k in ID)]
for m in M:
    for x in m['matieres'].values():
        n = x['couleur'].split('T_vegetation_')[1].rsplit('_', 1)[0]
        if x['mere'] == 'M_Astro_Vegetal': x['rugosite'] = round(min(1, max(0, x['rugosite'] + .5 - vert(n))), 2)  # l'import ajoute le vert de l'ORM, moins 0,5
        if x['mere'] == 'M_Astro_Vegetal' and 'orm' not in x: x['orm'] = x['couleur'].rsplit('_', 1)[0] + '_O.jpg'
M.sort(key=lambda m: list(FAM).index(m['lieux'][0])); T = sorted({x[k] for m in M for x in m['matieres'].values() for k in ('couleur', 'normale', 'orm') if k in x})
C = {'version': 2, 'genre': 'vegetation', 'unite': 'cm', 'lieux': FAM, 'textures': T, 'modeles': M}
if essai: C['essai'] = True
if sys.argv[1] == 'controle': json.dump(C, open('/tmp/controle/catalogue.json', 'w')); print(len(M)); sys.exit()
F = [(f'{L}/{t}', D + t) for t in T] + [(f'{O}/{m[k]}', D + m[k]) for m in M for k in ('fbx', 'glb')] + [(f"{O}/{v['vignette']}", D + v['vignette']) for m in M for v in m['variantes']]
for f in glob.glob('*.py') + ['../liv/matiere_vegetal.py']: F.append((f, D + 'scripts/' + os.path.basename(f)))
[os.makedirs(os.path.dirname(b), exist_ok=True) for _, b in F]
def cp(x):
    a, b = x
    if os.path.exists(b) and abs(os.path.getsize(b) - os.path.getsize(a)) in (0, 5768) and not b.endswith(('.py', '.webp')) and '--tout' not in sys.argv: return 0
    shutil.copyfile(a, b); return os.path.getsize(a)
with ThreadPoolExecutor(8) as e: n = sum(e.map(cp, F))
s = lambda k: sum(os.path.getsize(a) for a, b in F if k in b) / 1e6
print(len(M), 'modèles', sum(len(m['variantes']) for m in M), 'coloris ; Mo :', {k: round(s(k), 1) for k in ('/fbx/', '/glb/', '/vignettes/', '/textures/')}, 'copié', n // 10 ** 6)
nom = 'catalogue_essai.json' if essai else 'catalogue.json'; json.dump(C, open('/tmp/' + nom, 'w'), ensure_ascii=False, indent=1); shutil.copyfile('/tmp/' + nom, D + nom)

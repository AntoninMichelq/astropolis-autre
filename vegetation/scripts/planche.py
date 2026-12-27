"""python planche.py sortie.png id... : rend des modèles côte à côte (variante 0) pour contrôle"""
import sys, time, importlib, os, numpy as np, petites
for f in os.environ.get('LOTS', 'lot1').split(','): importlib.import_module(f)
import rendu
from PIL import Image
L = sys.argv[2:] or list(petites.MODELES); lod = int(os.environ.get('LOD', 0)); R = int(os.environ.get('R', 480)); T = []
for i in L:
    d = petites.MODELES[i]; t = time.time(); m = d['f'](lod, np.random.default_rng(petites.graine(i))); m.mat = d['mats']; tm = time.time() - t; rendu.scene((R, R), 20, transparent=False); w = rendu.bpy.context.scene.world.node_tree; v = (d['variantes'][int(os.environ.get('V', 0)) % len(d['variantes'])][2] + ['#ffffff'] * 3)[:3]; rendu.objet(m, v, 'o')
    g = rendu.bpy.data.meshes.new('sol'); s = 12 * np.abs(m.P).max(); g.from_pydata([(-s, -s, -.1), (s, -s, -.1), (s, s, -.1), (-s, s, -.1)], [], [(0, 1, 2, 3)]); go = rendu.bpy.data.objects.new('sol', g); rendu.bpy.context.scene.collection.objects.link(go); mt = rendu.bpy.data.materials.new('sol'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.36, .40, .36, 1); g.materials.append(mt)
    zs = m.P[:, 2].min() if m.P[:, 2].max() < 30 and m.P[:, 2].min() < -30 else 0; go.location.z = zs - (3 if zs else 0)
    rendu.cadrer(m.P if zs else m.P[m.P[:, 2] > -3], el=float(os.environ.get('EL', 16))); f = f'/tmp/pl_{os.getpid()}.png'; rendu.rendre(f); T.append(Image.open(f).convert('RGB')); print(i, len(m.T), 'tri', [int(x) for x in m.P.max(0) - m.P.min(0)], round(tm, 2), round(time.time() - t, 1), flush=True)
c = min(len(T), int(os.environ.get('COL', 4))); im = Image.new('RGB', (c * R, -(-len(T) // c) * R))
for i, t in enumerate(T): im.paste(t, (i % c * R, i // c * R))
im.save(sys.argv[1])

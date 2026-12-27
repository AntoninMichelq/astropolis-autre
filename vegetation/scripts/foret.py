"""foret.py sortie largeur hauteur echantillons : scène de contrôle avec le premier lot"""
import sys, time, numpy as np, petites, lot1, rendu, bpy
import cat_arbres
from mathutils import Matrix, Vector
from petites import *
W, H, S = map(int, sys.argv[2:5]); t = time.time(); s = rendu.scene((W, H), S, transparent=False, soleil=5.6, ciel=2.6, az=(-.55, -.75, .80), angle=.03, couleur=(1, .86, .62)); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 64
g = np.random.default_rng(12); base = {}
def modele_(i, lod=0, v=0, gr=None):
    k = (i, lod, v)
    if k not in base: d = MODELES[i]; m = d['f'](lod, np.random.default_rng(graine(i))); m.mat = d['mats']; o = rendu.objet(m, (d['variantes'][v][2] + ['#ffffff'] * 3)[:3], f'{i}_{lod}_{v}', varie=.06 if d['vent'] else 0); s.collection.objects.unlink(o); base[k] = o.data
    return base[k]
X = lambda y: 60 * np.sin(y / 420.) + 25 * np.sin(y / 170.)   # sentier
haut = lambda x, y: 26 * np.sin(x / 330. + 1) * np.cos(y / 410.) + 9 * np.sin(x / 90. + y / 130.) + np.clip((np.abs(x - X(y)) - 90) / 240, 0, 1.6) * 42
def pose(i, x, y, e=1., lod=0, v=0, rz=None, dz=0, inc=.0): o = bpy.data.objects.new(i, modele_(i, lod, v)); o.location = (x, y, haut(x, y) + dz); o.rotation_euler = (g.normal(0, inc), g.normal(0, inc), g.uniform(0, 6.3) if rz is None else rz); o.scale = (e,) * 3; s.collection.objects.link(o)
# sol
n = 220; gx, gy = np.meshgrid(np.linspace(-1700, 1700, n), np.linspace(-500, 3600, n)); m = Plante(1); P = np.c_[gx.ravel(), gy.ravel(), haut(gx, gy).ravel()]; i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); m.ajoute(P, np.c_[k, k + 1, k + n + 1, k + n], P[:, :2] / 130, 'terre'); a = m.parts[-1]; Q = [q.copy() for q in a[:5]]
al = np.clip((np.abs(P[:, 0] - X(P[:, 1])) - 34 + 26 * bruit3(P / 40, 4, 1, 3)) / 34, 0, 1); m.ajoute(P + [0, 0, 1.2], Q[4], P[:, :2] / 60, 'mousse', Q[1], al=al); m.mat = {'terre': O_('terre', rug=.95), 'mousse': K_('mousse')}; m.fini(); o = rendu.objet(m, ['#ffffff'] * 3, 'sol'); mt = [q for q in o.data.materials if 'mousse' in q.name][0]
for q in mt.node_tree.nodes:
    if q.type == 'MIX' and not q.inputs[7].is_linked and not q.inputs[7].default_value[2] < 1: q.inputs[7].default_value = rendu.lin('#98bd48'); break
arb = []
def libre(x, y, d): return all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in arb)
for (i, x, y, e, v) in (('chene', -430, 520, 1.05, 0), ('cerisier', 430, 760, 1.15, 0), ('sapin', -420, 1150, .9, 0), ('sapin', 900, 900, 1.1, 0), ('chene', 330, 1700, 1.1, 1)): pose(i, x, y, e, 0, v); arb.append((x, y))
for _ in range(200):
    y = g.uniform(300, 3500); x = g.uniform(-1500, 1500)
    if abs(x - X(y)) < 330 or not libre(x, y, 250): continue
    i = g.choice(['chene', 'sapin', 'chene', 'cerisier'], p=[.42, .38, .12, .08]); pose(i, x, y, g.uniform(.75, 1.25), 0 if y < 1100 else 1, int(g.integers(0, 2)) if i == 'chene' else 0, inc=.02); arb.append((x, y))
for _ in range(9): y = g.uniform(40, 1500); x = X(y) + g.choice([-1, 1]) * g.uniform(75, 330); pose('rocher_moussu', x, y, g.uniform(.4, .95), 1 if y > 500 else 0, 0)
for _ in range(5200):
    y = -140 + 1900 * g.random() ** 1.5; x = X(y) + g.choice([-1, 1]) * (38 + 520 * g.random() ** 1.3)
    q = g.random(); i = 'herbe_haute' if q < .72 else 'fougere_aigle' if q < .86 else 'marguerite' if q < .985 else 'amanite'
    if i == 'fougere_aigle' and abs(x - X(y)) < 75: continue
    if i == 'marguerite' and np.sin(x / 70) + np.sin(y / 95 + 1) < .3: continue
    pose(i, x, y, g.uniform(.6, 1.15) * (1.25 if i == 'amanite' else 1), 0 if y < 500 else 1 if y < 1000 else 2, int(g.integers(0, 2)) if i == 'herbe_haute' else 0, inc=.06)
for x, y, e in ((46, -92, 1.5), (-58, -60, 1.1), (62, 40, 1.3)): pose('amanite', X(y) + x, y, e)
pose('rocher_moussu', X(20) - 120, 30, .75, 0, 0, 2.0)
w = s.world.node_tree; w.nodes['Background'].inputs[0].default_value = (.60, .80, 1, 1)
ca = bpy.data.cameras.new('c'); ca.lens = 27; ca.clip_end = 1e6; ca.clip_start = 2; oc = bpy.data.objects.new('c', ca); y0 = -330; oc.location = (X(y0) + 8, y0, haut(X(y0), y0) + 78); v = Vector((X(900) * .4 - oc.location.x, 900 - y0, 215 - oc.location.z)); oc.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(oc); s.camera = oc; ca.dof.use_dof = True; ca.dof.focus_distance = 620; ca.dof.aperture_fstop = 5.6
v = s.view_layers[0]; v.use_pass_mist = True; s.world.mist_settings.start = 500; s.world.mist_settings.depth = 4200; s.world.mist_settings.falloff = 'LINEAR'
print('scene', round(time.time() - t), len(s.collection.objects), flush=True); s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; s.render.film_transparent = True; s.render.filepath = '/tmp/foret.exr'; bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio; from scipy import ndimage as nd; from PIL import Image
i = oiio.ImageInput.open('/tmp/foret.exr'); nm = i.spec().channelnames; A = i.read_image('float'); i.close(); c = lambda e: A[..., [j for j, q in enumerate(nm) if q.endswith(e)][0]]
rgb = np.stack([c('Combined.' + q) for q in 'RGB'], -1); al = np.clip(c('Combined.A'), 0, 1)[..., None]; mi = np.clip(c('Mist.Z') if any('Mist.Z' in q for q in nm) else c('Mist.V'), 0, 1)[..., None]
h = np.linspace(0, 1, H)[:, None, None]; ciel = np.array([.52, .74, 1.]) * (1 - h) + np.array([1., .93, .78]) * h; img_ = rgb + (1 - al) * ciel; br = np.array([.78, .95, 1.0]) * (1 - .4 * h) + np.array([1., .95, .8]) * .4 * h; m_ = .50 * (1 - np.exp(-np.maximum(mi - .04, 0) * 1.5)); img_ = img_ * (1 - m_ * al) + br * m_ * al
gl = np.clip(img_ - .85, 0, 2); q = max(1, W // 480); gl = np.stack([nd.zoom(nd.gaussian_filter(gl[::4, ::4, k], 9 * W / 1920), 4, order=1)[:H, :W] for k in range(3)], -1); img_ = img_ + .55 * gl; img_ = np.where(img_ > .8, .8 + .2 * (1 - np.exp(-(img_ - .8) / .2)), img_); srgb = np.where(img_ < .0031, img_ * 12.92, 1.055 * np.clip(img_, 1e-6, None) ** (1 / 2.4) - .055); L = srgb.mean(-1, keepdims=True); srgb = np.clip(L + (srgb - L) * 1.12, 0, 1); Image.fromarray((srgb * 255).astype('u1')).save(sys.argv[1]); print('fin', round(time.time() - t))

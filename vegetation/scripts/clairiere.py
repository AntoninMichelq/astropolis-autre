"""clairiere.py sortie largeur hauteur echantillons : clairière au bord d'un étang, avec une centaine d'espèces"""
import sys, time, numpy as np, petites, lot1, rendu, bpy
import cat_arbres, cat_fleurs, cat_sol, cat_verts
from mathutils import Matrix, Vector
from petites import *
W, H, S = map(int, sys.argv[2:5]); t = time.time(); s = rendu.scene((W, H), S, transparent=False, soleil=5.6, ciel=2.3, az=(-.75, -.62, .82), angle=.03, couleur=(1, .86, .62)); s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 64
g = np.random.default_rng(12); base = {}
def modele_(i, lod=0, v=0, gr=None):
    k = (i, lod, v)
    if k not in base: d = MODELES[i]; m = d['f'](lod, np.random.default_rng(graine(i))); m.mat = d['mats']; o = rendu.objet(m, (d['variantes'][v][2] + ['#ffffff'] * 3)[:3], f'{i}_{lod}_{v}', varie=.06 if d['vent'] else 0); s.collection.objects.unlink(o); base[k] = o.data
    return base[k]
# étang en x > 0 près de la caméra, sentier à gauche, clairière au centre, forêt en couronne
EC, ER = np.array([330., 420.]), np.array([430., 300.])
rive = lambda x, y: np.sqrt(((x - EC[0]) / ER[0]) ** 2 + ((y - EC[1]) / ER[1]) ** 2) * (1 + .10 * np.sin(np.arctan2(y - EC[1], x - EC[0]) * 3 + 1) + .05 * np.sin(np.arctan2(y - EC[1], x - EC[0]) * 7))
X = lambda y: -190 + 70 * np.sin(y / 330.) + 22 * np.sin(y / 150.) - 60 * np.clip((y - 300) / 900, 0, 1)
def haut(x, y):
    r = rive(x, y); h = 22 * np.sin(x / 330. + 1) * np.cos(y / 410.) + 8 * np.sin(x / 90. + y / 130.) + 30 + np.clip((np.hypot(x - 60, (y - 700) * .8) - 900) / 900, 0, 2) * 90; return h * np.clip((r - .9) / .5, 0, 1) + np.where(r < 1.05, -40 * np.clip((1.05 - r) / .4, 0, 1), 0)
def pose(i, x, y, e=1., lod=0, v=0, rz=None, dz=0, inc=.0, z=None): o = bpy.data.objects.new(i, modele_(i, lod, v)); o.location = (x, y, haut(x, y) + dz if z is None else z); o.rotation_euler = (g.normal(0, inc), g.normal(0, inc), g.uniform(0, 6.3) if rz is None else rz); o.scale = (e,) * 3; s.collection.objects.link(o)
n = 260; gx, gy = np.meshgrid(np.linspace(-2600, 2600, n), np.linspace(-500, 4300, n)); m = Plante(1); P = np.c_[gx.ravel(), gy.ravel(), haut(gx, gy).ravel()]; i, j = np.meshgrid(np.arange(n - 1), np.arange(n - 1), indexing='ij'); k = (i * n + j).ravel(); m.ajoute(P, np.c_[k, k + 1, k + n + 1, k + n], P[:, :2] / 130, 'terre'); a = m.parts[-1]; Q = [q.copy() for q in a[:5]]
al = np.clip((np.abs(P[:, 0] - X(P[:, 1])) - 30 + 26 * bruit3(P / 40, 4, 1, 3)) / 34, 0, 1) * np.clip((rive(P[:, 0], P[:, 1]) - 1.02) / .1, 0, 1); m.ajoute(P + [0, 0, 1.2], Q[4], P[:, :2] / 60, 'mousse', Q[1], al=al); m.mat = {'terre': O_('terre', rug=.95), 'mousse': K_('mousse')}; m.fini(); o = rendu.objet(m, ['#ffffff'] * 3, 'sol'); mt = [q for q in o.data.materials if 'mousse' in q.name][0]
for q in mt.node_tree.nodes:
    if q.type == 'MIX' and not q.inputs[7].is_linked and not q.inputs[7].default_value[2] < 1: q.inputs[7].default_value = rendu.lin('#8fb54a'); break
# eau : miroir teinté avec de petites rides
me = bpy.data.meshes.new('eau'); me.from_pydata([(-400, -300, -6), (1100, -300, -6), (1100, 1100, -6), (-400, 1100, -6)], [], [(0, 1, 2, 3)]); o = bpy.data.objects.new('eau', me); s.collection.objects.link(o); q = bpy.data.materials.new('eau'); q.use_nodes = True; b = q.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.03, .13, .13, 1); b.inputs['Roughness'].default_value = .04; b.inputs['Specular IOR Level'].default_value = .9; no = q.node_tree.nodes.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .035; bu = q.node_tree.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .10; tc = q.node_tree.nodes.new('ShaderNodeTexCoord'); q.node_tree.links.new(tc.outputs['Object'], no.inputs['Vector']); q.node_tree.links.new(no.outputs[0], bu.inputs['Height']); q.node_tree.links.new(bu.outputs[0], b.inputs['Normal']); me.materials.append(q)
arb = []
def libre(x, y, d): return all((x - a) ** 2 + (y - b) ** 2 > d * d for a, b in arb)
def var(i, n=2): return int(g.integers(0, min(n, len(MODELES[i]['variantes']))))
VED = [('chene', -760, 760, 1.05, 0), ('erable', 120, 1650, 1.05, 1), ('cerisier', -330, 1330, 1.05, 0), ('saule', 900, 1080, 1.0, 0), ('bouleau', -520, 1500, 1.0, 0), ('bouleau', -610, 1620, .9, 0), ('sapin', 560, 1900, 1.1, 0), ('erable_japon', 420, 1130, .95, 0), ('ginkgo', -980, 1500, 1.0, 0), ('hetre', 1350, 1500, 1.1, 0), ('epicea', -120, 2250, 1.1, 0), ('magnolia', -900, 330, .8, 0)]
for i, x, y, e, v in VED: pose(i, x, y, e, 0 if y < 1200 else 1, v); arb.append((x, y))
ESP = ['chene', 'hetre', 'tilleul', 'chataignier', 'frene', 'sapin', 'sapin_grand', 'epicea', 'epicea_grand', 'pin_sylvestre', 'cedre', 'meleze', 'bouleau', 'tremble', 'erable', 'platane', 'sorbier', 'peuplier']
for _ in range(900):
    y = g.uniform(500, 4100); x = g.uniform(-2400, 2400)
    if np.hypot(x - 40, (y - 700) * .85) < 1050 or not libre(x, y, 330) or len(arb) > 120: continue
    i = str(g.choice(ESP)); pose(i, x, y, g.uniform(.85, 1.2), 1 if y < 2600 else 2, 0 if i != 'erable' else var(i, 4), inc=.02); arb.append((x, y))
def semer(L, n, y0, y1, lar, bord=48, p=1.5, e=(.7, 1.15), cond=None):
    k = 0
    while k < n:
        y = y0 + (y1 - y0) * g.random() ** p; x = g.uniform(-1, 1) * lar * (.55 + .45 * (y - y0) / (y1 - y0)) - 20
        if abs(x - X(y)) < bord or rive(x, y) < 1.12 or not libre(x, y, 45) or (cond and not cond(x, y)): k += .02; continue
        i = str(g.choice(L)); d = y + 330; pres = y < 260 and x > -70 and x < 640
        if pres and i in ('lupin', 'digitale', 'cosmos', 'fougere_male', 'hosta', 'zinnia', 'fougere_aigle', 'coquelicot') or pres and g.random() < .12: k += 1; continue
        pose(i, x, y, g.uniform(*e) * (.55 if pres else 1), 0 if d < 650 else 1 if d < 1300 else 2, var(i, 3), inc=.05); k += 1
tache = lambda a, b, s_=.5: (lambda x, y: np.sin(x / 83 + a) + np.sin(y / 105 + b) > s_)
semer(['herbe_haute', 'herbe_haute', 'herbe_moyenne', 'herbe_moyenne', 'fetuque'], 5200, -170, 2000, 1050)
for L, a, n in ((['marguerite', 'coquelicot'], 0, 170), (['bleuet', 'lupin', 'jacinthe_bois'], 1.6, 130), (['cosmos', 'digitale', 'zinnia'], 3.1, 130), (['bouton_or', 'jonquille', 'tulipe'], 4.6, 120), (['fougere_aigle', 'fougere_male', 'hosta'], 2.4, 260)):
    L = [q for q in L if q in MODELES]; L and semer(L, n, -150, 1500, 850, 60, 1.25, (.75, 1.15), tache(a, a * 1.7))
semer([q for q in ('hortensia', 'azalee', 'rosier', 'buisson_rond', 'lilas', 'forsythia', 'fusain', 'genet', 'noisetier', 'buisson_sauvage', 'framboisier', 'houx') if q in MODELES], 34, 420, 2000, 1250, 130, 1., (.8, 1.1), lambda x, y: libre(x, y, 170) and not (arb.append((x, y)) if g.random() < 0 else 0))
semer(['rocher_moussu', 'rocher_petit', 'rocher_plat', 'rochers_groupe', 'souche_1', 'souche_4', 'champignon_geant'][:6], 16, 60, 1500, 900, 85, 1., (.5, 1.0))
semer(['cepe', 'amanite', 'girolle', 'bolet_satan'], 34, -160, 500, 420, 34, 1.4, (1.1, 1.7))
semer(['marguerite', 'myosotis', 'pensee', 'bouton_or', 'primevere', 'camomille'], 90, -170, 200, 620, 44, 1., (.7, 1.1), lambda x, y: x > -60 and np.sin(x / 45) + np.sin(y / 60 + 2) > .1)
# premier plan et bord de l'eau
pose('tronc_couche_1', -60, 40, .6, 0, 0, .3, 9); pose('rocher_moussu', -330, 90, .72, 0, 0, 2.); pose('amanite', X(-90) + 52, -92, 1.7, 0); pose('cepe', X(-60) - 50, -70, 1.5); pose('mycene_lumineuse', X(-20) + 58, -10, 1.6)
for k in range(64):
    a = k * 2.39996; r = g.uniform(1.0, 1.16); q = EC + ER * r * [np.cos(a), np.sin(a)]; f = rive(*q); q = EC + (q - EC) * r / f
    if q[1] < 330 and k % 5: continue
    i = str(g.choice(['massettes', 'roseaux', 'iris_eau', 'joncs', 'rocher_riviere', 'galets', 'rocher_petit', 'papyrus', 'fougere_aigle'], p=[.17, .12, .2, .15, .08, .1, .1, .05, .03])); pose(i, *q, g.uniform(.5, .95) * (.55 if i == 'rocher_riviere' else 1), 0 if q[1] < 500 else 1, 0)
for i, x, y, e in (('nenuphar', 150, 330, 1.2), ('nenuphar', 330, 270, 1.1), ('nenuphar_feuilles', 420, 420, 1.0), ('lotus', 560, 360, 1.), ('nenuphar', 250, 520, 1.1), ('nenuphar_feuilles', 80, 480, .8), ('lentilles_eau', 480, 230, 1.2), ('jacinthe_eau', 640, 520, 1.), ('nenuphar', 480, 600, 1.)): pose(i, x, y, e, 0, var(i, 2), z=-5.4)
w = s.world.node_tree; w.nodes['Background'].inputs[0].default_value = (.60, .80, 1, 1)
ca = bpy.data.cameras.new('c'); ca.lens = 24; ca.clip_end = 1e6; ca.clip_start = 2; oc = bpy.data.objects.new('c', ca); y0 = -400; oc.location = (-70, y0, haut(-70., y0) + 150); v = Vector((150 - oc.location.x, 900 - y0, 130 - oc.location.z)); oc.rotation_euler = v.to_track_quat('-Z', 'Y').to_euler(); s.collection.objects.link(oc); s.camera = oc; ca.dof.use_dof = True; ca.dof.focus_distance = 700; ca.dof.aperture_fstop = 5.6
v = s.view_layers[0]; v.use_pass_mist = True; s.world.mist_settings.start = 900; s.world.mist_settings.depth = 4200; s.world.mist_settings.falloff = 'LINEAR'
print('scene', round(time.time() - t), len(s.collection.objects), flush=True); s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; s.render.film_transparent = True; s.render.filepath = '/tmp/clairiere.exr'; bpy.ops.render.render(write_still=True)
import OpenImageIO as oiio; from scipy import ndimage as nd; from PIL import Image
i = oiio.ImageInput.open('/tmp/clairiere.exr'); nm = i.spec().channelnames; A = i.read_image('float'); i.close(); c = lambda e: A[..., [j for j, q in enumerate(nm) if q.endswith(e)][0]]
rgb = np.stack([c('Combined.' + q) for q in 'RGB'], -1); al = np.clip(c('Combined.A'), 0, 1)[..., None]; mi = np.clip(c('Mist.Z') if any('Mist.Z' in q for q in nm) else c('Mist.V'), 0, 1)[..., None]
h = np.linspace(0, 1, H)[:, None, None]; ciel = np.array([.52, .74, 1.]) * (1 - h) + np.array([1., .93, .78]) * h; img_ = rgb + (1 - al) * ciel; br = np.array([.78, .95, 1.0]) * (1 - .4 * h) + np.array([1., .95, .8]) * .4 * h; m_ = .42 * (1 - np.exp(-np.maximum(mi - .04, 0) * 1.5)); img_ = img_ * (1 - m_ * al) + br * m_ * al
gl = np.clip(img_ - .85, 0, 2); q = max(1, W // 480); gl = np.stack([nd.zoom(nd.gaussian_filter(gl[::4, ::4, k], 9 * W / 1920), 4, order=1)[:H, :W] for k in range(3)], -1); img_ = img_ + .55 * gl; img_ = np.where(img_ > .8, .8 + .2 * (1 - np.exp(-(img_ - .8) / .2)), img_); srgb = np.where(img_ < .0031, img_ * 12.92, 1.055 * np.clip(img_, 1e-6, None) ** (1 / 2.4) - .055); L = srgb.mean(-1, keepdims=True); srgb = np.clip(L + (srgb - L) * 1.12, 0, 1); Image.fromarray((srgb * 255).astype('u1')).save(sys.argv[1]); print('fin', round(time.time() - t))

"""Planches de rameaux : modélise de petits rameaux 3D avec les feuilles de feuilles.py et les rend à plat.
python atlas.py <nom...> -> tex/T_feuilles_<nom>_C.png (2 x 2 cases : trois rameaux et une touffe), _N, _O"""
import sys, os, numpy as np, bpy
from math import pi
from PIL import Image
import feuilles
from bruit import baver, img
A = {}; C = 1024


class Rameau:
    def __init__(s, graine): s.L = []; s.g = np.random.default_rng(graine)
    def feuille(s, sp, p, d, l, w=1., creux_=.25, vrille=None, teinte=None, haut=(0, 0, 1), pli=.35):
        """p base, d direction, l longueur, w largeur/longueur du sprite, creux_ = courbure vers le bas"""
        g = s.g; s.L.append((sp, np.array(p, float), np.array(d, float), l, w, creux_, g.uniform(-.5, .5) if vrille is None else vrille, g.uniform(.82, 1.0) if teinte is None else teinte, np.array(haut, float), pli))
    def tige(s, P, e0, e1, teinte=.62): s.L.append(('TIGE', np.array(P, float), e0, e1, teinte))


def courbe(p, a, l, n=8, plie=.3, z=0.): 
    """ligne qui part de p à l'angle a et tourne de plie ; renvoie points et angles"""
    t = np.linspace(0, 1, n); A_ = a + plie * t; d = np.c_[np.sin(A_), np.cos(A_), np.full(n, 0.)] * l / (n - 1); P = np.array([*p, z]) + np.r_[[[0, 0, 0]], np.cumsum(d[1:], 0)]; return P, A_


def rameau(s, sp, x0=0., n=5, lf=.26, w=1., br=5, ec=50, long_=.80, lbr=.42, creux_=.25, desc=0., pend=0.):
    """rameau à feuilles alternes : tige principale, branches latérales, feuilles étagées en hauteur"""
    g = s.g; P, A_ = courbe((x0, -.48), g.uniform(-.12, .12), long_, 14, g.uniform(-.3, .3)); s.tige(P, .008, .003); B = [(P, A_, n + 2, lf)]
    for i in range(br):
        t = .12 + .72 * i / max(br - 1, 1); k = int(t * 13); q, b = courbe(P[k][:2], A_[k] + (1 if i % 2 else -1) * np.radians(ec) * g.uniform(.75, 1.15), lbr * (1 - .5 * t) * g.uniform(.85, 1.1), 8, g.uniform(-.4, .1) * (1 if i % 2 else -1), z=.01 * i); s.tige(q, .005, .002); B.append((q, b, max(2, int(n * (1 - .35 * t))), lf * .95))
    for q, b, m, l in B:
        for j in range(m + 1):
            t = (j + .6) / (m + .6) if j < m else 1.; k = t * (len(q) - 1); i0 = min(int(k), len(q) - 2); p = q[i0] + (q[i0 + 1] - q[i0]) * (k - i0); a = b[i0] + (0 if j == m else (1 if j % 2 else -1) * np.radians(ec + 5) * g.uniform(.7, 1.2)); L = l * g.uniform(.8, 1.08) * (1 - .22 * t)
            s.feuille(sp, p + [0, 0, .015 + .05 * g.random()], (np.sin(a), np.cos(a), g.uniform(-.05, .35)), L, w, creux_ * g.uniform(.5, 1.5))


def touffe(s, sp, n=110, lf=.26, w=1., r=.40, creux_=.3):
    """masse dense vue de dessus : les feuilles rayonnent, celles du bord vers l'extérieur"""
    g = s.g
    for i in range(n):
        q = (i + .5) / n; u = r * (1 - q) ** .55; a = i * 2.39996 + g.uniform(-.3, .3); p = np.array([u * np.sin(a), u * np.cos(a), .32 * np.sqrt(max(0, 1 - (u / r) ** 2)) * q ** .3 + g.uniform(0, .03)]); b = a + g.uniform(-.8, .8); s.feuille(sp, p - np.array([np.sin(b), np.cos(b), 0]) * lf * .35, (np.sin(b), np.cos(b), g.uniform(.0, .5)), lf * g.uniform(.8, 1.1), w, creux_, teinte=.72 + .28 * q * g.uniform(.85, 1))


def quatre(a, b, c, d): return [a, b, c, d]
def feuillu(nom, sp, n=5, lf=.26, w=1., br=5, ec=50, nt=110, **k):
    def f():
        R = []
        for i, (dx, kb, kl) in enumerate(((0, br, 1.), (.0, br + 1, .92), (0, max(br - 2, 2), 1.12))): s = Rameau(hash_(nom) + i); rameau(s, sp, dx, n if i < 2 else max(n - 1, 2), lf * kl * 1.2, w, kb + 2, ec, **k); R.append(s)
        s = Rameau(hash_(nom) + 9); touffe(s, sp, nt, lf * 1.1, w); return R + [s]
    A[nom] = f
def hash_(s): import zlib; return zlib.crc32(s.encode()) % 10 ** 6


def aiguilles(s, P, A_, n, l, ec=60, w=.10, dehors=1., plat=True, sp='aiguille', t0=0.):
    """aiguilles le long d'un rameau : à plat des deux côtés (sapin) ou tout autour (pin, cèdre)"""
    g = s.g
    for j in range(n):
        t = t0 + (1 - t0) * (j + .5) / n; k = t * (len(P) - 1); i0 = min(int(k), len(P) - 2); p = P[i0] + (P[i0 + 1] - P[i0]) * (k - i0); m = (1 if j % 2 else -1); e = np.radians(ec) * (1 - .45 * t ** 3) * g.uniform(.8, 1.15) * m
        if plat: a = A_[i0] + e; d = (np.sin(a), np.cos(a), g.uniform(.05, .35))
        else: v = g.uniform(-1, 1); a = A_[i0] + abs(e) * v * 1.5; d = (np.sin(a), np.cos(a), g.uniform(.0, 1) * (1 - abs(v)))
        s.feuille(sp, p, d, l * g.uniform(.82, 1.1) * (1 - .35 * t ** 4), w * g.uniform(.85, 1.15), .08, 0, g.uniform(.78, 1.), pli=.1)


def conifere(nom, l=.075, na=70, br=9, plat=True, ec=58, w=.55, ebr=52, lbr=.44, sp='aiguille', gros=.014):
    def f():
        R = []
        for i, (b, lo, k) in enumerate(((br, .92, 1.), (br - 2, .90, 1.05), (max(br // 2, 3), .72, 1.1))):
            s = Rameau(hash_(nom) + i); g = s.g; P, a = courbe((0, -.48), 0, lo, 16, g.uniform(-.15, .15)); s.tige(P, gros, .004, .5)
            for j in range(b * 2):
                t = .04 + .84 * (j // 2 + .5 * (j % 2)) / b; m = 1 if j % 2 else -1; i0 = int(t * 15); L = lbr * k * (1 - .80 * t) * g.uniform(.88, 1.08) + .06; q, c = courbe(P[i0][:2], a[i0] + m * np.radians(ebr) * g.uniform(.9, 1.1), L, 10, -m * g.uniform(.1, .5), z=.01); s.tige(q, .005, .002, .55); aiguilles(s, q, c, int(na * L / lbr) + 8, l * k, ec, w, plat=plat, sp=sp)
                if L > .3:
                    for h in (.35, .6): q2, c2 = courbe(q[int(h * 9)][:2], c[int(h * 9)] - m * .75, L * .42, 7, m * .3, z=.02); s.tige(q2, .004, .002, .55); aiguilles(s, q2, c2, int(na * .45), l * k * .9, ec, w, plat=plat, sp=sp)
            aiguilles(s, P, a, int(na * 1.6), l * k, ec, w, plat=plat, sp=sp, t0=.05); R.append(s)
        s = Rameau(hash_(nom) + 9); g = s.g
        for i in range(34):
            q = (i + .5) / 34; u = .30 * (1 - q) ** .6; b = i * 2.39996; p = (u * np.sin(b), u * np.cos(b)); P, a = courbe(p, b + g.uniform(-.5, .5), .17, 6, g.uniform(-.4, .4), z=.22 * q); s.tige(P, .005, .002, .5); aiguilles(s, P, a, int(na * .7), l * 1.05, ec, w, plat=plat, sp=sp)
        return R + [s]
    A[nom] = f


def geometrie(s):
    """feuilles et tiges -> sommets, faces, uv, teinte, sprite"""
    V, Fa, U, T, M = [], [], [], [], []; n = 0; nx, ny = 5, 8
    for q in s.L:
        if q[0] == 'TIGE':
            _, P, e0, e1, te = q; t = np.linspace(0, 1, len(P)); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; c = np.cross(d, (0, 0, 1)); e = (e0 + (e1 - e0) * t)[:, None]; v = np.stack([P - c * e, P + [0, 0, 1] * e, P + c * e], 1).reshape(-1, 3); a = np.arange(len(P) - 1)[:, None] * 3 + np.arange(2); a = a.ravel(); f = np.c_[a, a + 1, a + 4, a + 3]; V.append(v); Fa.append(f + n); U.append(np.zeros((len(v), 2))); T.append(np.full(len(v), te)); M += [0] * len(f); n += len(v); continue
        sp, p, d, l, w, cr, vr, te, up, pli = q; ny_, nx_ = (4, 3) if sp == 'aiguille' else (ny, nx); d = d / np.linalg.norm(d); c = np.cross(d, up); c /= np.linalg.norm(c); h = np.cross(c, d); c, h = c * np.cos(vr) + h * np.sin(vr), h * np.cos(vr) - c * np.sin(vr)
        t, x = np.meshgrid(np.linspace(0, 1, ny_), np.linspace(-.5, .5, nx_), indexing='ij'); t, x = t.ravel(), x.ravel(); z = -cr * l * t ** 2 * .5 + np.abs(x) * pli * l * w; v = p + d * (t * l)[:, None] + c * (x * l * w)[:, None] + h * z[:, None]
        a = (np.arange(ny_ - 1)[:, None] * nx_ + np.arange(nx_ - 1)).ravel(); f = np.c_[a, a + 1, a + nx_ + 1, a + nx_]; V.append(v); Fa.append(f + n); U.append(np.c_[x + .5, t]); T.append(np.full(len(v), te)); M += [sp] * len(f); n += len(v)
    return np.concatenate(V), np.concatenate(Fa), np.concatenate(U), np.concatenate(T), M


def rendre(s, chemin, ao=.13, res=C, marge=.01, ech=10):
    V, Fa, U, T, M = geometrie(s); k = np.abs(V[:, :2]).max(); V = V * ((.5 - marge) / k if k > .5 - marge else 1)
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('r'); me.from_pydata(V.tolist(), [], Fa.tolist()); noms = sorted(set(map(str, M)))
    uv = me.uv_layers.new(); uv.data.foreach_set('uv', U[Fa.ravel()].astype('f4').ravel()); k = me.color_attributes.new('T', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', np.c_[T, T, T, T * 0 + 1].astype('f4').ravel())
    for nm in noms:
        m = bpy.data.materials.new(nm); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N_ = t.nodes.new; L_ = t.links.new; at = N_('ShaderNodeVertexColor'); at.layer_name = 'T'; oc = N_('ShaderNodeAmbientOcclusion'); oc.inputs['Distance'].default_value = ao; oc.samples = 4; mr = N_('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .52; L_(oc.outputs['AO'], mr.inputs[0]); mu = N_('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; mu2 = N_('ShaderNodeMix'); mu2.data_type = 'RGBA'; mu2.blend_type = 'MULTIPLY'; mu2.inputs[0].default_value = 1
        L_(at.outputs[0], mu.inputs[6]); L_(mu.outputs[2], mu2.inputs[6]); L_(mr.outputs[0], mu2.inputs[7]); di = N_('ShaderNodeBsdfDiffuse'); L_(mu2.outputs[2], di.inputs[0]); o = N_('ShaderNodeOutputMaterial')
        if nm != '0':
            c, h = feuilles.sprite(nm); n = c.shape[0]; im = bpy.data.images.new(nm, n, n, alpha=True, float_buffer=False); lin = c.copy(); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'; im.pixels.foreach_set(lin[::-1].astype('f4').ravel()); ti = N_('ShaderNodeTexImage'); ti.image = im; ti.extension = 'CLIP'; L_(ti.outputs[0], mu.inputs[7])
            ih = bpy.data.images.new(nm + 'h', n, n, float_buffer=True); ih.colorspace_settings.name = 'Non-Color'; hh = np.dstack([h, h, h, h * 0 + 1]); ih.pixels.foreach_set(hh[::-1].astype('f4').ravel()); th = N_('ShaderNodeTexImage'); th.image = ih; bu = N_('ShaderNodeBump'); bu.inputs['Distance'].default_value = .012; bu.inputs['Strength'].default_value = .7; L_(th.outputs[0], bu.inputs['Height']); L_(bu.outputs[0], di.inputs['Normal'])
            tr = N_('ShaderNodeBsdfTransparent'); mx = N_('ShaderNodeMixShader'); L_(ti.outputs[1], mx.inputs[0]); L_(tr.outputs[0], mx.inputs[1]); L_(di.outputs[0], mx.inputs[2]); L_(mx.outputs[0], o.inputs[0])
        else: mu.inputs[7].default_value = (1, .95, .78, 1); L_(di.outputs[0], o.inputs[0])
        me.materials.append(m)
    me.polygons.foreach_set('material_index', [noms.index(str(x)) for x in M]); me.polygons.foreach_set('use_smooth', [True] * len(M)); sc.collection.objects.link(bpy.data.objects.new('r', me))
    ca = bpy.data.cameras.new('c'); ca.type = 'ORTHO'; ca.ortho_scale = 1; oc = bpy.data.objects.new('c', ca); oc.location = (0, 0, 5); sc.collection.objects.link(oc); sc.camera = oc
    sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.samples = ech; cy.use_adaptive_sampling = False; cy.use_denoising = False; cy.max_bounces = 0; cy.transparent_max_bounces = 40; sc.render.resolution_x = sc.render.resolution_y = res; sc.render.film_transparent = True; v = sc.view_layers[0]; v.use_pass_normal = v.use_pass_diffuse_color = True
    sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ.get('FILS', 4)); sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '32'; sc.render.filepath = chemin; bpy.ops.render.render(write_still=True)
    import OpenImageIO as oiio
    i = oiio.ImageInput.open(chemin); n = i.spec().channelnames; X = i.read_image('float'); i.close(); os.remove(chemin); g = lambda x: X[..., [j for j, c in enumerate(n) if c.endswith(x)][0]]
    a = np.clip(g('Combined.A'), 0, 1); z = np.maximum(a, 1e-4)[..., None]; return np.clip(np.stack([g('DiffCol.' + c) for c in 'RGB'], -1) / z, 0, 1), np.stack([g('Normal.' + c) for c in 'XYZ'], -1) / z, a


def faire(nom, res=C):
    R = A[nom](); f = f'/tmp/at_{os.getpid()}.exr'; o = np.zeros((res * 2, res * 2, 4), 'f4'); no = np.zeros((res * 2, res * 2, 3), 'f4')
    for i, s in enumerate(R):
        c, n, a = rendre(s, f, res=res, ech=5 if i == 3 else 10); a = np.clip((a - .04) / .92, 0, 1); y, x = divmod(i, 2); sl = (slice(y * res, y * res + res), slice(x * res, x * res + res)); o[sl] = np.dstack([baver(c, a), a]); n = baver(n, a); l = np.linalg.norm(n, axis=-1, keepdims=True); no[sl] = n / np.maximum(l, 1e-3)
    q = np.percentile(o[..., :3][o[..., 3] > .5].max(-1), 80 if nom.startswith('fl_') else 97); o[..., :3] = np.clip(o[..., :3] / q, 0, 1)  # la partie la plus claire vaut 1 : la teinte du coloris donne la couleur au soleil
    img(o).save(f'../tex/T_feuilles_{nom}_C.png'); img(no * .5 + .5).save(f'../tex/T_feuilles_{nom}_N.png'); print(nom, sum(len(s.L) for s in R), flush=True)


feuillu('chene', 'chene', 4, .25, br=5); feuillu('hetre', 'hetre', 5, .22, br=6); feuillu('bouleau', 'bouleau', 5, .17, br=7, lbr=.44, nt=200); feuillu('erable', 'erable', 3, .29, br=4, ec=58, nt=80); feuillu('erable_japon', 'erable_japon', 4, .25, br=5, ec=55); feuillu('tilleul', 'tilleul', 4, .24, br=5)
feuillu('platane', 'platane', 3, .30, br=4, nt=80); feuillu('cerisier', 'cerisier', 5, .23, br=5); feuillu('frene', 'frene', 2, .42, .9, br=4, nt=60); feuillu('acacia', 'acacia', 3, .38, .8, br=4, nt=70); feuillu('ginkgo', 'ginkgo', 6, .19, br=6, nt=170); feuillu('olivier', 'olivier', 8, .19, br=7, ec=42, nt=220)
feuillu('buis', 'buis', 8, .105, br=9, ec=52, nt=420, lbr=.40); feuillu('laurier', 'laurier', 6, .27, br=4, ec=45); feuillu('magnolia', 'magnolia', 4, .30, br=4, nt=80); feuillu('peuplier', 'peuplier', 5, .20, br=6, nt=150)
feuillu('saule', 'saule', 9, .22, br=6, ec=34, nt=170, lbr=.40); feuillu('eucalyptus', 'eucalyptus', 7, .27, br=5, ec=38, nt=150); feuillu('bambou', 'bambou', 6, .30, br=6, ec=40, nt=130); feuillu('houx', 'houx', 6, .16, br=6, nt=220); feuillu('chataignier', 'chataignier', 4, .33, br=4, nt=80); feuillu('chene_rouge', 'chene_rouge', 4, .27, br=4, nt=80); feuillu('sorbier', 'sorbier', 3, .36, 1., br=4, nt=70)
feuillu('jacaranda', 'jacaranda', 2, .46, .9, br=4, nt=50); feuillu('mimosa', 'mimosa', 3, .36, .7, br=5, nt=80); feuillu('glycine', 'glycine', 2, .44, .9, br=4, nt=55); feuillu('lierre', 'lierre', 6, .20, br=5, ec=60, nt=170); feuillu('vigne', 'vigne', 3, .30, br=4, ec=62, nt=80); feuillu('figuier', 'figuier', 3, .36, br=3, ec=58, nt=60)
conifere('sapin', .070, 74, 10); conifere('pin', .20, 60, 5, False, 48, .17, 46, .40); conifere('cedre', .085, 90, 8, False, 70, .40, 58, .42); conifere('cypres', .055, 60, 10, False, 24, .85, 34, .40, sp='ecaille')


def corolle(s, sp, p, d, r, np_, w, ouv=.45, creux_=.2, te=1., n2=0):
    """fleur : pétales en couronne autour de l'axe d ; ouv = ouverture (0 plate, 1 fermée)"""
    g = s.g; d = np.array(d, float); d /= np.linalg.norm(d); a = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (0, 1, 0)); a /= np.linalg.norm(a); b = np.cross(d, a); f0 = g.uniform(0, 6)
    for k in range(np_ + n2): 
        f = f0 + (k % np_ + (.5 if k >= np_ else 0)) * 2 * pi / np_; u = a * np.cos(f) + b * np.sin(f); q = r * (1 if k < np_ else .72); s.feuille(sp, np.array(p) + d * (.02 * r + (.08 * r if k >= np_ else 0)), u + d * (ouv + (.35 if k >= np_ else 0)), q, w, creux_, g.uniform(-.1, .1), te * g.uniform(.9, 1), haut=d, pli=.2)
    for k in range(5): f = g.uniform(0, 6); u = a * np.cos(f) + b * np.sin(f); s.tige(np.array(p) + np.array([[0, 0, 0]]) + d * np.linspace(0, .35 * r, 3)[:, None] + u * np.linspace(0, .18 * r, 3)[:, None], .010 * r / .1, .012 * r / .1, .95)


def fleuri(nom, sp, r=.085, np_=5, w=.95, nb=26, n2=0, ouv=.4, nt=95, mode='bouquet'):
    def f():
        R = []
        for i in range(3):
            s = Rameau(hash_(nom) + i); g = s.g; P, a = courbe((0, -.48), 0, .84, 14, g.uniform(-.35, .35)); s.tige(P, .010, .004, .45)
            for j in range(nb - 4 * i):
                t = .10 + .9 * j / (nb - 4 * i); k = min(int(t * 13), 13); e = g.uniform(-1, 1) * .30 * (1.1 - .6 * t); p = P[k] + [e, g.uniform(-.05, .05) + abs(e) * .35, .05 + .10 * g.random()]; s.tige(np.linspace(P[k], p, 4), .004, .003, .5); corolle(s, sp, p, (e * 2.2, g.uniform(-.4, .5), 1), r * g.uniform(.85, 1.12), np_, w, ouv * g.uniform(.6, 1.5), n2=n2)
            R.append(s)
        s = Rameau(hash_(nom) + 9); g = s.g
        for j in range(nt): q = (j + .5) / nt; u = .41 * (1 - q) ** .55; a = j * 2.39996; h = np.sqrt(max(0, 1 - (u / .43) ** 2)); corolle(s, sp, (u * np.sin(a), u * np.cos(a), .25 * h), (u / .43 * np.sin(a) + g.uniform(-.3, .3), u / .43 * np.cos(a) + g.uniform(-.3, .3), h + .3), r * g.uniform(.9, 1.15), np_, w, ouv, te=.7 + .3 * q, n2=n2)
        return R + [s]
    A[nom] = f


def grappe(nom, sp='petale_rond', r=.042, n=150, forme=lambda t: .17 * np.sin(pi * np.clip(t * .9 + .1, 0, 1)) ** .7, np_=4, w=1., ouv=.35):
    """inflorescences en grappe : lilas, glycine, marronnier, buddleia"""
    def f():
        R = []
        for i, (dx, k) in enumerate((((0,), 1.5), ((-.22, .22), 1.15), ((0,), 1.1), ((-.27, 0, .27), 1.))):
            s = Rameau(hash_(nom) + i); g = s.g
            for x in dx:
                P, a = courbe((x * .4, -.48), x * .5, .92, 14, g.uniform(-.15, .15)); s.tige(P, .009, .003, .5)
                for j in range(int(n * (.75 if len(dx) > 1 else 1))): t = g.random() ** .85; v = P[0] + (P[-1] - P[0]) * 0; q = P[min(int((.14 + .86 * t) * 13), 13)]; f_ = g.uniform(-1.35, 1.35); e = forme(t) * k; p = q + [np.sin(f_) * e, g.uniform(-.03, .03), np.cos(f_) * e * .8]; corolle(s, sp, p, (np.sin(f_), .25, np.cos(f_) + .2), r * g.uniform(.85, 1.15), np_, w, ouv, te=.75 + .25 * np.cos(f_))
            R.append(s)
        return R
    A[nom] = f


def palmes():
    R = []
    for i in range(4):
        s = Rameau(500 + i); g = s.g
        if i != 2:
            P, a = courbe((0, -.49), 0, .95, 20, .04); s.tige(P, .012, .003, .72); n = 46 if i != 3 else 34
            for j in range(n * 2):
                t = .06 + .93 * (j // 2 + .5 * (j % 2)) / n; m = 1 if j % 2 else -1; k = min(int(t * 19), 18); p = P[k] + (P[k + 1] - P[k]) * (t * 19 - k); e = np.radians(68 - 42 * t) * g.uniform(.93, 1.07) * m; l = .47 * np.sin(pi * min(t * .80 + .17, 1)) ** .75 + .03
                if i == 3 and g.random() < .25: continue
                s.feuille('bambou', p + [0, 0, .004 * (j % 3)], (np.sin(e), np.cos(e), .10), l * (g.uniform(.5, 1) if i == 3 else 1), .42 * (.5 / max(l, .2)) ** .5 * (.6 if i == 3 else .8), .12, g.uniform(-.35, .35), g.uniform(.80, 1), pli=.5)
        else:
            s.tige(np.array([[0, -.49, 0], [0, -.10, 0]]), .013, .010, .7)
            for j in range(34): e = np.radians(-128 + 256 * j / 33); s.feuille('bambou', (0, -.06, .003 * (j % 2)), (np.sin(e), np.cos(e), .04), .53 * (1 - .16 * abs(e) / 2.2), .60, .10, 0, .80 + .2 * (j % 2), pli=.6)
        R.append(s)
    return R
A['palme'] = palmes


fleuri('fl_cerisier', 'petale_coeur', .080, 5, .95, 30, 3); fleuri('fl_pommier', 'petale_rond', .085, 5, .95, 20); fleuri('fl_magnolia', 'petale_ondule', .20, 6, .75, 7, 3, 1.1, 24); fleuri('fl_hibiscus', 'petale_ondule', .17, 5, 1., 8, 0, .5, 30); fleuri('fl_pompon', 'petale_rond', .055, 5, .9, 60, 4, .7, 200)
grappe('fl_lilas'); grappe('fl_glycine', 'petale_ondule', .06, 95, lambda t: .13 * (1.05 - t) ** .6, 3, 1.); grappe('fl_mimosa', 'petale_rond', .026, 230, lambda t: .20 * np.sin(pi * np.clip(t * .8 + .2, 0, 1)), 5, .9, .9)

if __name__ == '__main__':
    import subprocess
    L = [a for a in sys.argv[1:] if a in A] or list(A); part = os.environ.get('PART')
    if part: i, n = map(int, part.split('/')); [faire(a) for a in L[i::n]]
    else: [p.wait() for p in [subprocess.Popen([sys.executable, 'atlas.py', *L], env={**os.environ, 'PART': f'{i}/4', 'FILS': '1'}) for i in range(4)]]

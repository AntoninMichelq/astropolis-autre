"""Exports : FBX à niveaux de détail, GLB texturé, vignettes. python sortiev.py part total [motif]   (LOTS=lot1,... SORTIE=dossier)"""
import sys, os, json, struct, time, re, traceback, importlib, numpy as np, bpy
from PIL import Image
import rendu, petites
from petites import graine
O = os.environ.get('SORTIE', '/home/user/w/out'); BL = np.ones(3)
def zones(m): return sorted(set(m.M))
def masquee(t): return t.startswith('feuilles_') or t in ('plantes', 'petales', 'mousse', 'neige')
def tex(n): return n if n.startswith('T_') else 'T_vegetation_' + n


def poser_normales(me, m):
    """Blender perd la normale d'un sommet dont les faces s'annulent exactement : on le décale de quelques dixièmes de millimètre"""
    g = np.random.default_rng(1)
    for _ in range(8):
        me.normals_split_custom_set_from_vertices(m.N.tolist()); a = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', a); b = np.unique(m.T.ravel()[np.linalg.norm(a.reshape(-1, 3), axis=1) < .5])
        if not len(b): return
        for v in b: me.vertices[v].co = m.P[v] + g.normal(0, .04, 3)
        me.update()


def fbx(ms, d, chemin):
    """groupe LodGroup : SM_x_LOD0 à LOD3, collisions UCX_SM_x_00"""
    import addon_utils
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.scale_length = .01; addon_utils.enable('io_scene_fbx'); nom = 'SM_' + d['id']; gr = bpy.data.objects.new(nom, None); gr['fbx_type'] = 'LodGroup'; s.collection.objects.link(gr); zs = zones(ms[0]); mats = {z: bpy.data.materials.new(z) for z in zs}; c0 = d['variantes'][0][2]
    for z, a in mats.items(): a.use_nodes = True; b = a.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = rendu.lin(c0[int(z[-1]) - 1]) if z.startswith('zone_') and len(c0) >= int(z[-1]) else (1, 1, 1, 1); b.inputs['Roughness'].default_value = d['mats'][z].get('rug', .7)
    for l, m in enumerate(ms):
        me = bpy.data.meshes.new(f'{nom}_LOD{l}'); me.from_pydata(m.P.tolist(), [], m.T.tolist()); [me.materials.append(mats[z]) for z in zs]; me.polygons.foreach_set('material_index', np.searchsorted(zs, m.M)); me.polygons.foreach_set('use_smooth', np.ones(len(m.T), bool)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', m.UV[m.T.ravel()].astype('f4').ravel()); k = me.color_attributes.new('Vent', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', m.C.astype('f4').ravel()); poser_normales(me, m); o = bpy.data.objects.new(f'{nom}_LOD{l}', me); s.collection.objects.link(o); o.parent = gr
    import bmesh
    for i, u in enumerate(ms[0].ucx):
        if isinstance(u, tuple): _, r, h = u; e = ms[0].P[np.unique(ms[0].T[ms[0].M == 'ecorce'])]; q = []; t = np.arange(8) * np.pi / 4; b0 = e[(e[:, 2] < r * 2.5)].mean(0); b1 = b0 if not ((e[:, 2] > h * .4) & (np.hypot(e[:, 0], e[:, 1]) < r * 3)).any() else e[(e[:, 2] > h * .4) & (e[:, 2] < h) & (np.hypot(e[:, 0], e[:, 1]) < r * 3)].mean(0); q = np.r_[np.c_[b0[0] + r * np.cos(t), b0[1] + r * np.sin(t), t * 0], np.c_[b1[0] + r * .8 * np.cos(t), b1[1] + r * .8 * np.sin(t), t * 0 + h]]
        else: q = u
        bm = bmesh.new(); [bm.verts.new(p) for p in q]; bmesh.ops.convex_hull(bm, input=bm.verts); [bm.verts.remove(v) for v in list(bm.verts) if not v.link_faces]; me = bpy.data.meshes.new('u'); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new(f'UCX_{nom}_{i:02d}', me); s.collection.objects.link(o)
    for o in s.objects: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=chemin, object_types={'MESH', 'EMPTY'}, use_selection=True, global_scale=1, apply_unit_scale=True, apply_scale_options='FBX_SCALE_NONE', axis_forward='-Z', axis_up='Y', mesh_smooth_type='FACE', bake_anim=False, colors_type='LINEAR', add_leaf_bones=False)


def webp(n, t, q=70):
    """texture réduite pour le web, en cache"""
    f = f'/home/user/w/tex/web/{n}_{t}.webp'
    if not os.path.exists(f):
        os.makedirs(os.path.dirname(f), exist_ok=True); i = Image.open(f'{rendu.TEX}T_{n}.png').resize((t, t), Image.LANCZOS)
        if i.mode == 'RGBA': a = np.asarray(i).copy(); al = a[..., 3] / 255.; a[..., 3] = np.clip((al - .5) * 1.35 + .56, 0, 1) * 255; i = Image.fromarray(a)  # garde la surface des feuilles une fois réduites
        i.save(f + f'.{os.getpid()}', 'WEBP', quality=q, method=6); os.replace(f + f'.{os.getpid()}', f)
    return open(f, 'rb').read()


def glb(m, d, chemin):
    J = {'asset': {'version': '2.0', 'generator': 'Astropolis'}, 'extensionsUsed': ['KHR_mesh_quantization', 'EXT_texture_webp'], 'extensionsRequired': ['KHR_mesh_quantization', 'EXT_texture_webp'], 'scene': 0, 'scenes': [{'nodes': [0]}], 'samplers': [{'magFilter': 9729, 'minFilter': 9987, 'wrapS': 10497, 'wrapT': 10497}], 'images': [], 'textures': [], 'materials': [], 'meshes': [{'name': d['id'], 'primitives': []}], 'accessors': [], 'bufferViews': [], 'buffers': []}; buf = bytearray(); ti = {}
    def vue(b, cible=None, pas=None):
        buf.extend(b'\0' * (-len(buf) % 4)); J['bufferViews'].append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(b), **({'target': cible} if cible else {}), **({'byteStride': pas} if pas else {})}); buf.extend(b); return len(J['bufferViews']) - 1
    def acc(a, typ, comp, cible, **k): J['accessors'].append({'bufferView': vue(a.tobytes(), cible, a.shape[1] * a.itemsize if a.ndim > 1 else None), 'componentType': comp, 'count': len(a), 'type': typ, **k}); return len(J['accessors']) - 1
    def texture(n, t):
        if n not in ti: J['images'].append({'bufferView': vue(webp(n, t)), 'mimeType': 'image/webp', 'name': n}); J['textures'].append({'sampler': 0, 'extensions': {'EXT_texture_webp': {'source': len(J['images']) - 1}}}); ti[n] = len(J['textures']) - 1
        return ti[n]
    P = m.P[:, [0, 2, 1]] * [1, 1, -1] * .01; lo, hi = P.min(0), P.max(0); e = float((hi - lo).max()) / 65535; c = lo; q = np.clip(np.round((P - c) / e), 0, 65535).astype('<u2'); N = np.clip(np.round(m.N[:, [0, 2, 1]] * [1, 1, -1] * 127), -127, 127).astype('i1'); UV = np.c_[m.UV[:, 0], 1 - m.UV[:, 1]].astype('<f4'); J['nodes'] = [{'name': d['id'], 'children': [1]}, {'mesh': 0, 'translation': [float(x) for x in c], 'scale': [e] * 3, 'name': 'corps'}]; c0 = d['variantes'][0][2]
    for z in zones(m):
        i = d['mats'][z]; col = rendu.lin(c0[int(z[-1]) - 1]) if z.startswith('zone_') and len(c0) >= int(z[-1]) else [1, 1, 1, 1]; g = i['genre']; t = i['tex']; big = t.startswith('feuilles_') or t in ('plantes', 'petales'); mt = {'name': z, 'pbrMetallicRoughness': {'baseColorFactor': [round(float(x), 5) for x in col], 'metallicFactor': 0, 'roughnessFactor': i.get('rug', .7), 'baseColorTexture': {'index': texture(t + '_C', 512 if big or g == 'opaque' and t in ('roche',) else 256)}}, 'extras': {'contour': False}}
        if g != 'opaque': mt.update(alphaMode='MASK', alphaCutoff=.4, doubleSided=True)
        elif t.startswith(('ecorce', 'roche', 'bois', 'galet')): mt['normalTexture'] = {'index': texture(t + '_N', 256), 'scale': 1}
        if i.get('lueur'): mt['emissiveFactor'] = [round(min(1, float(x) * i['lueur']), 4) for x in col[:3]]; mt['emissiveTexture'] = mt['pbrMetallicRoughness']['baseColorTexture']
        J['materials'].append(mt); T = m.T[m.M == z]; u, inv = np.unique(T, return_inverse=True); ix = inv.reshape(-1).astype('<u2' if len(u) < 65535 else '<u4'); o = np.c_[m.C[u, 0], m.C[u, 0], m.C[u, 0], m.C[u, 3]]; Q = np.c_[q[u], np.zeros(len(u), '<u2')].astype('<u2'); n4 = np.c_[N[u], np.zeros(len(u), 'i1')].astype('i1')
        J['bufferViews']; pa = {'POSITION': acc(Q, 'VEC3', 5123, 34962, min=q[u].min(0).tolist(), max=q[u].max(0).tolist()), 'NORMAL': acc(n4, 'VEC3', 5120, 34962, normalized=True), 'TEXCOORD_0': acc(UV[u], 'VEC2', 5126, 34962), 'COLOR_0': acc(np.round(o * 255).astype('u1'), 'VEC4', 5121, 34962, normalized=True)}; J['meshes'][0]['primitives'].append({'attributes': pa, 'indices': acc(ix, 'SCALAR', 5123 if ix.dtype.itemsize == 2 else 5125, 34963), 'material': len(J['materials']) - 1})
    buf.extend(b'\0' * (-len(buf) % 4)); J['buffers'] = [{'byteLength': len(buf)}]; j = json.dumps(J, ensure_ascii=False).encode(); j += b' ' * (-len(j) % 4); open(chemin, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(j) + len(buf)) + struct.pack('<I4s', len(j), b'JSON') + j + struct.pack('<I4s', len(buf), b'BIN\0') + buf)


def depart(V, mats):
    """coloris à rendre : celui d'où les autres se déduisent sans trop éclaircir un canal (jamais un vert tiré d'un rouge)"""
    L = [np.array([rendu.lin(c)[:3] for z, c in zip(('zone_1', 'zone_2', 'zone_3'), (v[2] + ['#ffffff'] * 3)[:3]) if mats.get(z, {}).get('genre') in ('feuille', 'coque')] or [[1, 1, 1]]) + .02 for v in V]; r = [max((b / a).max() for b in L) for a in L]; k = int(np.argmin(r)); return (0, r[0]) if r[0] < 5 else (k, r[0])


def vignettes(m, d, dossier, R=640, ech=14):
    """un seul rendu ; les autres coloris sont recalculés à partir de la part de chaque zone dans chaque pixel"""
    V = d['variantes']; k0, _r = depart(V, d['mats']); c0 = (V[k0][2] + ['#ffffff'] * 3)[:3]; ech = 8 if len(m.T) > 4000 and any(i['genre'] == 'feuille' for i in d['mats'].values()) else ech; s = rendu.scene((R, R), ech, fils=int(os.environ.get('FILS', 4)), ciel=1.9, soleil=4.9); s.world.node_tree.nodes['Background'].inputs[0].default_value = (.80, .88, 1, 1); m.mat = d['mats']; o = rendu.objet(m, c0, 'o'); vl = s.view_layers[0]; zs = zones(m)
    for z, a in zip(zs, o.data.materials):
        k = z if z.startswith('zone_') else 'fixe'; t = a.node_tree; b = t.nodes['Principled BSDF']; x = t.nodes.new('ShaderNodeOutputAOV'); x.aov_name = k; t.links.new(b.inputs['Base Color'].links[0].from_socket, x.inputs[0])
        if k not in [q.name for q in vl.aovs]: q = vl.aovs.add(); q.name = k; q.type = 'COLOR'
    rendu.cadrer(m.P, el=20 if d['pose'] != 'eau' else 34); f = f'/tmp/vg_{os.getpid()}.exr'; s.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth = '32'; s.render.filepath = f; bpy.ops.render.render(write_still=True)
    import OpenImageIO as oiio
    i = oiio.ImageInput.open(f); nm = i.spec().channelnames; A = i.read_image('float'); i.close(); os.remove(f); g = lambda k: np.stack([A[..., [j for j, q in enumerate(nm) if q.endswith(k + '.' + c)][0]] for c in 'RGB'], -1); rgb, al = g('Combined'), np.clip(A[..., [j for j, q in enumerate(nm) if q.endswith('Combined.A')][0]], 0, 1); part = {k: np.maximum(g(k), 0) for k in [q.name for q in vl.aovs]}; tot = sum(part.values())
    for v in V:
        c = (v[2] + ['#ffffff'] * 3)[:3]; new = sum(p * (np.array(rendu.lin(c[int(k[-1]) - 1])[:3]) / np.array(rendu.lin(c0[int(k[-1]) - 1])[:3]) if k != 'fixe' else BL) for k, p in part.items()); r = np.where(tot > 1e-4, new / np.maximum(tot, 1e-4), 1); im = rgb * r; im = np.where(im > .75, .75 + .25 * (1 - np.exp(-(im - .75) / .25)), im); a = al.reshape(R // 2, 2, R // 2, 2).mean((1, 3)); im = im.reshape(R // 2, 2, R // 2, 2, 3).mean((1, 3)) / np.maximum(a, 1e-3)[..., None]; im = np.clip(im, 0, 1); im = np.where(im < .0031, im * 12.92, 1.055 * np.maximum(im, 1e-6) ** (1 / 2.4) - .055); Image.fromarray((np.dstack([im, a]) * 255 + .5).astype('u1'), 'RGBA').save(f"{dossier}/{d['id']}_{v[0]}.webp", quality=90, method=5)


ECRAN = [1., .35, .15, .05]
def fiche(d, ms, lg):
    m = ms[0]; b = m.P.max(0) - m.P.min(0); zs = zones(m); fe = {}
    for z in zs:
        i = d['mats'][z]; t = i['tex']; g = i['genre']; q = {'couleur': f'textures/{tex(t)}_C.' + ('png' if g != 'opaque' or masquee(t) else 'jpg'), 'normale': f'textures/{tex(t)}_N.jpg'}
        if os.path.exists(f'{rendu.TEX}T_{t}_O.png'): q['orm'] = f'textures/{tex(t)}_O.jpg'
        fe[z] = {**q, 'rugosite': i.get('rug', .7), 'masque': g != 'opaque', 'alpha_sommets': g == 'coque', 'deux_faces': g != 'opaque', 'translucide': i.get('trans', .38) if g == 'feuille' else 0, 'mere': 'M_Astro_Vegetal' + {'feuille': '_Feuille', 'coque': '_Coque'}.get(g, ''), 'vent': bool(d['vent']) and g != 'coque', **({'lueur': i['lueur']} if i.get('lueur') else {})}
    return {'id': d['id'], 'nom': d['nom'], 'famille': d['famille'], 'lieux': d['lieux'], 'type': 'vegetation', 'style': 'naturel', 'pose': d['pose'], 'vent': d['vent'], 'vent_cm': round(float(np.clip(b.max() * .02 * d['vent'], .4, 30)), 1) if d['vent'] else 0, 'dimensions': [round(float(x), 1) for x in b], 'triangles': len(m.T), 'fbx': f"fbx/SM_{d['id']}.fbx", 'glb': f"glb/{d['id']}.glb", 'lods': [{'triangles': len(x.T), 'ecran': e} for x, e in zip(ms, ECRAN)], 'collisions': len(m.ucx), 'matieres': fe, 'variantes': [{'id': v[0], 'nom': v[1], 'couleurs': (v[2] + ['#ffffff'] * 3)[:3], 'vignette': f"vignettes/{d['id']}_{v[0]}.webp"} for v in d['variantes']]}


def faire(cle, d):
    t = time.time(); ms = []
    for l in range(4):
        m = d['f'](l, np.random.default_rng(graine(cle))); m.mat = d['mats']
        if ms and len(m.T) > .92 * len(ms[-1].T): m = ms[-1]
        ms.append(m)
    assert all(np.isfinite(m.P).all() and np.isfinite(m.UV).all() for m in ms); z0 = set(ms[0].M); assert all(set(m.M) <= z0 for m in ms), [set(m.M) for m in ms]
    while len(ms) > 1 and ms[-1] is ms[-2]: ms.pop()
    lg = next((i for i, m in enumerate(ms) if len(m.T) <= d.get('max_web', 9500)), len(ms) - 1); fbx(ms, d, f"{O}/fbx/SM_{d['id']}.fbx"); glb(ms[lg], d, f"{O}/glb/{d['id']}.glb")
    if not os.environ.get('SANS_IMAGE'): vignettes(ms[0], d, f'{O}/vignettes')
    json.dump(fiche(d, ms, lg), open(f"{O}/info/{d['id']}.json", 'w'), ensure_ascii=False); print('OK', cle, [len(m.T) for m in ms], 'web', lg, round(time.time() - t, 1), 's', flush=True)


if __name__ == '__main__':
    for f in os.environ.get('LOTS', 'lot1').split(','): importlib.import_module(f)
    [os.makedirs(f'{O}/{k}', exist_ok=True) for k in ('fbx', 'glb', 'vignettes', 'info')]; i, n = int(sys.argv[1]), int(sys.argv[2]); mo = sys.argv[3] if len(sys.argv) > 3 else '.'
    for c, d in [q for q in petites.MODELES.items() if re.search(mo, q[0])][i::n]:
        if os.environ.get('VIGNETTES'):
            if depart(d['variantes'], d['mats'])[0]: m = d['f'](0, np.random.default_rng(graine(c))); m.mat = d['mats']; vignettes(m, d, f'{O}/vignettes'); print('VIG', c, flush=True)
            continue
        if os.path.exists(f"{O}/info/{d['id']}.json"): continue
        try: faire(c, d)
        except Exception: print('ERREUR', c, traceback.format_exc()[-900:], flush=True)

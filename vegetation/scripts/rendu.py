"""Images : vignettes, contrôles et scènes, avec Cycles."""
import bpy, numpy as np, os
from math import radians, pi, sin, cos
from mathutils import Vector
TEX = '/home/user/w/tex/'
def lin(h): c = np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255; return [*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), 1]


def image(nom, coul=True):
    k = nom + ('' if coul else '#'); i = bpy.data.images.get(k)
    if not i: i = bpy.data.images.load(f'{TEX}T_{nom}.png'); i.name = k; i.alpha_mode = 'CHANNEL_PACKED'; i.colorspace_settings.name = 'sRGB' if coul else 'Non-Color'
    return i


def matiere(nom, d, coul='#ffffff', varie=.0):
    """d : {'tex', 'genre': feuille | opaque | coque, 'rug', 'trans'}"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; b = t.nodes['Principled BSDF']; o = t.nodes['Material Output']; f = d['genre']
    def mul(a, c):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1
        for s, k in ((a, 6), (c, 7)):
            if isinstance(s, (list, tuple)): x.inputs[k].default_value = s
            else: L(s, x.inputs[k])
        return x.outputs[2]
    ti = N('ShaderNodeTexImage'); ti.image = image(d['tex'] + '_C'); c = mul(ti.outputs[0], lin(coul)); vc = N('ShaderNodeVertexColor'); vc.layer_name = 'C'; se = N('ShaderNodeSeparateColor'); L(vc.outputs[0], se.inputs[0]); cb = N('ShaderNodeCombineColor'); [L(se.outputs[0], cb.inputs[i]) for i in range(3)]; c = mul(c, cb.outputs[0])
    if varie:
        oi = N('ShaderNodeObjectInfo'); hs = N('ShaderNodeHueSaturation'); mr = N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .5 - varie * .28; mr.inputs['To Max'].default_value = .5 + varie * .28; L(oi.outputs['Random'], mr.inputs[0]); L(mr.outputs[0], hs.inputs['Hue']); mr2 = N('ShaderNodeMapRange'); mr2.inputs['To Min'].default_value = 1 - varie * 1.5; mr2.inputs['To Max'].default_value = 1 + varie; L(oi.outputs['Random'], mr2.inputs[0]); L(mr2.outputs[0], hs.inputs['Value']); L(c, hs.inputs['Color']); c = hs.outputs[0]
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = d.get('rug', .7); b.inputs['Specular IOR Level'].default_value = d.get('spec', .3)
    if d.get('nor', True) and os.path.exists(f"{TEX}T_{d['tex']}_N.png"): tn = N('ShaderNodeTexImage'); tn.image = image(d['tex'] + '_N', False); nm = N('ShaderNodeNormalMap'); nm.inputs[0].default_value = d.get('nforce', 1. if f != 'feuille' else .45); L(tn.outputs[0], nm.inputs[1]); L(nm.outputs[0], b.inputs['Normal'])
    if d.get('lueur'): L(c, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = d['lueur']
    s = b.outputs[0]
    if f == 'feuille':
        tr = N('ShaderNodeBsdfTranslucent'); hs = N('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = 1.15; hs.inputs['Value'].default_value = 1.25; L(c, hs.inputs['Color']); L(hs.outputs[0], tr.inputs[0]); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = d.get('trans', .38); L(s, x.inputs[1]); L(tr.outputs[0], x.inputs[2]); s = x.outputs[0]
    if f in ('feuille', 'coque'):
        a = ti.outputs[1]
        if f == 'coque': y = N('ShaderNodeMath'); y.operation = 'MULTIPLY'; L(a, y.inputs[0]); L(vc.outputs[1], y.inputs[1]); a = y.outputs[0]
        g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = d.get('seuil', .4); L(a, g.inputs[0]); tp = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); L(g.outputs[0], x.inputs[0]); L(tp.outputs[0], x.inputs[1]); L(s, x.inputs[2]); s = x.outputs[0]
    L(s, o.inputs[0]); return m


def objet(m, coul, nom='o', varie=0., mats=None):
    """Plante terminée -> objet Blender. coul = couleurs des zones 1 à 3"""
    me = bpy.data.meshes.new(nom); me.from_pydata(m.P.tolist(), [], m.T.tolist()); zs = sorted(set(m.M)); 
    for z in zs: me.materials.append(mats[z] if mats else matiere(f'{nom}_{z}', m.mat[z], coul[int(z[-1]) - 1] if z.startswith('zone_') else '#ffffff', varie))
    me.polygons.foreach_set('material_index', np.searchsorted(zs, m.M)); me.polygons.foreach_set('use_smooth', np.ones(len(m.T), bool)); uv = me.uv_layers.new(name='UVMap'); uv.data.foreach_set('uv', m.UV[m.T.ravel()].astype('f4').ravel()); k = me.color_attributes.new('C', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', m.C.astype('f4').ravel()); me.normals_split_custom_set_from_vertices(m.N.tolist()); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o


def scene(res=(640, 640), ech=32, transparent=True, soleil=4.6, ciel=1.15, az=(.75, -.85, 1.25), angle=.02, couleur=(1, .95, .86), fils=4):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.unit_settings.scale_length = .01; s.render.engine = 'CYCLES'; c = s.cycles; c.device = 'CPU'; c.samples = ech; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 1; c.transmission_bounces = 2; c.transparent_max_bounces = 24; s.render.resolution_x, s.render.resolution_y = res; s.render.film_transparent = transparent; s.view_settings.view_transform = 'Standard'; s.render.threads_mode = 'FIXED'; s.render.threads = fils
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62, .78, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = ciel
    l = bpy.data.lights.new('s', 'SUN'); l.energy = soleil; l.angle = angle; l.color = couleur; ol = bpy.data.objects.new('s', l); ol.rotation_euler = Vector(az).to_track_quat('Z', 'Y').to_euler(); s.collection.objects.link(ol); return s


def cadrer(P, az=-32, el=14, foc=85, marge=.94):
    s = bpy.context.scene; az, el = radians(az), radians(el); v = np.array([sin(az) * cos(el), -cos(az) * cos(el), sin(el)]); ca = bpy.data.cameras.new('c'); ca.lens = foc; ca.clip_start = 1; ca.clip_end = 1e6; oc = bpy.data.objects.new('c', ca); s.collection.objects.link(oc); s.camera = oc; q = Vector(v).to_track_quat('Z', 'Y'); M = np.array(q.to_matrix()); E = P @ M; r = s.render.resolution_y / s.render.resolution_x; f = 36 / foc / 2 * marge * np.array([1, r]) / max(1, r); c = (E.min(0) + E.max(0)) / 2
    for _ in range(12): dist = max((np.abs(E[:, i] - c[i]) / f[i] + E[:, 2] - c[2]).max() for i in (0, 1)); p = (E[:, :2] - c[:2]) / (dist - (E[:, 2] - c[2]))[:, None]; c[:2] += (p.min(0) + p.max(0)) / 2 * dist * .9
    oc.location = M @ (c + [0, 0, dist]); oc.rotation_euler = q.to_euler(); return oc


def rendre(chemin, fmt='PNG'):
    s = bpy.context.scene; s.render.image_settings.file_format = fmt; s.render.image_settings.color_mode = 'RGBA' if s.render.film_transparent else 'RGB'; s.render.filepath = chemin; bpy.ops.render.render(write_still=True)

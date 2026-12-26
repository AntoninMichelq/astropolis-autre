#!/usr/bin/env python3
"""Fabrique les livres dans Blender (module bpy 4.2) : FBX pour Unreal, GLB pour le web.
Usage : python exporter.py <rendu de pages.mjs> <livres (dossier du projet)> [identifiants…]

Par livre : SM_livre_<id>.fbx (fermé, avec collision), SK_livre_<id>.fbx (squelette),
A_livre_<id>_<clip>.fbx (une animation par fichier) et livre_<id>.glb (tout en un, en mètres).
"""
import json
import os
import sys
from pathlib import Path

import bpy  # avant addon_utils, qu'il rend disponible
import addon_utils
import numpy as np
from mathutils import Matrix, Vector

sys.path.insert(0, str(Path(__file__).parent))
from geometrie import Livre  # noqa: E402

IPS = 30
MATIERES = ["couverture", "garde", "tranche", "page_gauche", "page_droite", "feuille_recto", "feuille_verso", "signet"]
OPTIONS = dict(use_selection=True, global_scale=1, apply_unit_scale=True, apply_scale_options="FBX_SCALE_NONE", axis_forward="-Z", axis_up="Y",
               mesh_smooth_type="FACE", colors_type="NONE", add_leaf_bones=False, primary_bone_axis="Y", secondary_bone_axis="X", use_armature_deform_only=False)


def lineaire(hexa):
    c = np.array([int(hexa[i:i + 2], 16) for i in (1, 3, 5)]) / 255
    return [*np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4), 1]


def vider(metres):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.scale_length = 1 if metres else .01
    s.render.fps = IPS
    addon_utils.enable("io_scene_fbx")


def matiere(nom, images, couleur):
    m = bpy.data.materials.new(nom)
    m.use_nodes = True
    m.use_backface_culling = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = .62 if nom == "couverture" else .9
    b.inputs["Base Color"].default_value = couleur
    if nom in images:
        t = m.node_tree.nodes.new("ShaderNodeTexImage")
        t.image = bpy.data.images.load(str(images[nom]), check_existing=True)
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
    return m


def objet(nom, livre, images, fiche, k):
    d = livre.maillage()
    me = bpy.data.meshes.new(nom)
    me.from_pydata((np.array(d.pts) * k).tolist(), [], d.faces)
    noms = [m for m in MATIERES if m in d.mat]
    for n in noms:
        me.materials.append(matiere(n, images, lineaire(fiche.get("signet", "#ffffff") if n == "signet" else fiche.get("papier", "#f7f0df"))))
    me.polygons.foreach_set("material_index", [noms.index(m) for m in d.mat])
    me.polygons.foreach_set("use_smooth", [True] * len(d.faces))
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", np.array(d.uv)[[v for f in d.faces for v in f]].reshape(-1))
    o = bpy.data.objects.new(nom, me)
    bpy.context.scene.collection.objects.link(o)
    return o, d


def matrice(x, z, angle, k):
    """Os dirigé selon `angle` dans le plan XZ : son axe Y est cette direction."""
    y = Vector((np.cos(angle), 0, np.sin(angle)))
    zz = Vector((-np.sin(angle), 0, np.cos(angle)))
    r = Matrix((y.cross(zz), y, zz)).transposed().to_4x4()
    r.translation = (x * k, 0, z * k)
    return r


def squelette(livre, k):
    ar = bpy.data.armatures.new("Armature")
    oa = bpy.data.objects.new("Armature", ar)
    bpy.context.scene.collection.objects.link(oa)
    bpy.context.view_layer.objects.active = oa
    bpy.ops.object.mode_set(mode="EDIT")
    repos = livre.pose(0, .5)
    for nom, parent in livre.parents().items():
        b = ar.edit_bones.new(nom)
        b.head, b.tail = (0, 0, 0), (0, k, 0)
        b.matrix = matrice(*repos[nom], k)
        b.length = k * 1.5
        b.parent = ar.edit_bones[parent] if parent else None
    bpy.ops.object.mode_set(mode="OBJECT")
    for pb in oa.pose.bones:
        pb.rotation_mode = "QUATERNION"
    return oa


def animer(oa, livre, nom, duree, pose, k):
    """Écrit une action : une clé par os et par image."""
    n = round(duree * IPS)
    parents = livre.parents()
    ordre = list(parents)
    repos = {b.name: b.matrix_local.copy() for b in oa.data.bones}
    local = {b: (repos[parents[b]].inverted() @ repos[b] if parents[b] else repos[b]).inverted() for b in ordre}
    cles = {b: np.zeros((n + 1, 7)) for b in ordre}
    for i in range(n + 1):
        p = livre.pose(**pose(i / n))
        monde = {b: matrice(*p[b], k) for b in ordre}
        for b in ordre:
            q = parents[b]
            m = local[b] @ (monde[q].inverted() @ monde[b] if q else monde[b])
            loc, rot, _ = m.decompose()
            rot = np.array(rot)
            if i and rot @ cles[b][i - 1, 3:] < 0:
                rot = -rot
            cles[b][i] = [*loc, *rot]
    a = bpy.data.actions.new(nom)
    a.use_fake_user = True
    for b in ordre:
        for champ, debut, taille in (("location", 0, 3), ("rotation_quaternion", 3, 4)):
            for c in range(taille):
                f = a.fcurves.new(f'pose.bones["{b}"].{champ}', index=c, action_group=b)
                f.keyframe_points.add(n + 1)
                f.keyframe_points.foreach_set("co", np.c_[np.arange(n + 1), cles[b][:, debut + c]].reshape(-1))
                f.keyframe_points.foreach_set("interpolation", [1] * (n + 1))  # linéaire
                f.update()
    return a, n


def choisir(*objets):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objets:
        o.select_set(True)


def fabriquer(ident, fiche, rendu, sortie):
    livre = Livre(**fiche)
    images = {n: (rendu / ident / f).resolve() for n, f in (("couverture", "couverture.jpg"), ("garde", "garde.jpg"), ("tranche", "tranche.png"))}
    nom = f"livre_{ident}"
    for d in ("fbx", "glb"):
        (sortie / d).mkdir(parents=True, exist_ok=True)

    # maillage statique, livre fermé, une boîte de collision
    vider(False)
    o, d = objet(f"SM_{nom}", livre, images, fiche, 1)
    P = np.array(d.pts)
    corps = P[[i for f, m in zip(d.faces, d.mat) if m != "signet" for i in f]]
    bas, haut = corps.min(0), corps.max(0)
    coins = [(x, y, z) for x in (bas[0], haut[0]) for y in (bas[1], haut[1]) for z in (bas[2], haut[2])]
    me = bpy.data.meshes.new("collision")
    me.from_pydata([list(map(float, c)) for c in coins], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    u = bpy.data.objects.new(f"UCX_SM_{nom}_00", me)
    bpy.context.scene.collection.objects.link(u)
    choisir(o, u)
    bpy.ops.export_scene.fbx(filepath=str(sortie / f"fbx/SM_{nom}.fbx"), object_types={"MESH"}, bake_anim=False, path_mode="COPY", embed_textures=True, **OPTIONS)

    clips = []
    for metres in (False, True):
        k = .01 if metres else 1
        vider(metres)
        o, d = objet(f"SK_{nom}", livre, images, fiche, k)
        oa = squelette(livre, k)
        groupes = {b: o.vertex_groups.new(name=b) for b in livre.parents()}
        for i, w in enumerate(d.poids):
            for b, v in w.items():
                groupes[b].add([i], v, "REPLACE")
        o.parent = oa
        o.modifiers.new("Armature", "ARMATURE").object = oa
        if not metres:
            choisir(o, oa)
            bpy.ops.export_scene.fbx(filepath=str(sortie / f"fbx/SK_{nom}.fbx"), object_types={"MESH", "ARMATURE"}, bake_anim=False, path_mode="COPY", embed_textures=True, **OPTIONS)
        oa.animation_data_create()
        actions = [(c, *animer(oa, livre, c, duree, pose, k)) for c, duree, pose in livre.animations()]
        s = bpy.context.scene
        if metres:
            for c, action, _ in actions:  # une piste NLA par clip, pour que l'export GLB les prenne tous
                piste = oa.animation_data.nla_tracks.new()
                piste.name = c
                piste.strips.new(c, 0, action)
            choisir(o, oa)
            bpy.ops.export_scene.gltf(filepath=str(sortie / f"glb/{nom}.glb"), export_format="GLB", use_selection=True, export_animations=True, export_animation_mode="ACTIONS",
                                      export_force_sampling=True, export_optimize_animation_size=True, export_image_format="AUTO", export_yup=True, export_skins=True, export_def_bones=False)
            continue
        choisir(oa)
        for c, action, n in actions:
            oa.animation_data.action = action
            s.frame_start, s.frame_end = 0, n
            bpy.ops.export_scene.fbx(filepath=str(sortie / f"fbx/A_{nom}_{c}.fbx"), object_types={"ARMATURE"}, bake_anim=True, bake_anim_use_all_bones=True, bake_anim_use_nla_strips=False,
                                     bake_anim_use_all_actions=False, bake_anim_force_startend_keying=True, bake_anim_step=1, bake_anim_simplify_factor=0, **OPTIONS)
            clips.append({"nom": c, "fbx": f"fbx/A_{nom}_{c}.fbx", "duree": n / IPS, "images": n + 1, "boucle": c.startswith("Lecture")})
    triangles = sum(len(f) - 2 for f in d.faces)
    dims = [round(float(v), 1) for v in haut - bas]
    return {"dimensions": dims, "triangles": triangles, "clips": clips, "jaquette_cm": round(livre.jaquette, 2)}


if __name__ == "__main__":
    rendu, sortie = Path(sys.argv[1]), Path(sys.argv[2])
    formats = json.loads((Path(__file__).parent / "formats.json").read_text())
    textes = {l["id"]: l for l in json.loads((rendu / "livres.json").read_text())}
    (rendu / "info").mkdir(exist_ok=True)
    for i in sys.argv[3:] or formats:
        info = fabriquer(i, {**formats[i], "papier": textes[i]["papier"]}, rendu, sortie)
        (rendu / "info" / f"{i}.json").write_text(json.dumps(info))
        print("fait :", i, info["triangles"], "triangles", flush=True)
    os._exit(0)  # bpy plante parfois en se fermant, une fois tout écrit

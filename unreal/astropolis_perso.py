"""Astropolis - préparation d'un personnage anime pour Unreal Engine 5.

Installation : Edit > Preferences > Add-ons > flèche en haut à droite >
Install from Disk, puis choisir ce fichier.
Le panneau est dans la vue 3D : touche N, onglet « Astropolis ».
"""

bl_info = {
    "name": "Astropolis - Perso pour UE5",
    "author": "Astropolis",
    "version": (1, 1, 0),
    "blender": (4, 2, 0),
    "location": "Vue 3D > N > Astropolis",
    "description": "Scène en cm, squelette UE5, Shape Keys, normales du visage, contrôles et export FBX",
    "category": "Rigging",
}

import os

import addon_utils
import bmesh
import bpy
import numpy as np
from bpy.props import (
    BoolProperty, EnumProperty, FloatProperty, IntProperty, PointerProperty, StringProperty,
)
from bpy_extras.io_utils import ExportHelper
from mathutils import Matrix, Vector

UNITE_CM = 0.01
HAUTEUR_REF = 170.0

CLES_BASE = [
    "Blink_L", "Blink_R", "A", "I", "U", "E", "O",
    "Smile_L", "Smile_R", "Frown_L", "Frown_R",
    "BrowUp_L", "BrowUp_R", "BrowDown_L", "BrowDown_R",
]

CLES_ARKIT = [
    "eyeBlinkLeft", "eyeLookDownLeft", "eyeLookInLeft", "eyeLookOutLeft", "eyeLookUpLeft",
    "eyeSquintLeft", "eyeWideLeft", "eyeBlinkRight", "eyeLookDownRight", "eyeLookInRight",
    "eyeLookOutRight", "eyeLookUpRight", "eyeSquintRight", "eyeWideRight", "jawForward",
    "jawLeft", "jawRight", "jawOpen", "mouthClose", "mouthFunnel", "mouthPucker", "mouthLeft",
    "mouthRight", "mouthSmileLeft", "mouthSmileRight", "mouthFrownLeft", "mouthFrownRight",
    "mouthDimpleLeft", "mouthDimpleRight", "mouthStretchLeft", "mouthStretchRight",
    "mouthRollLower", "mouthRollUpper", "mouthShrugLower", "mouthShrugUpper", "mouthPressLeft",
    "mouthPressRight", "mouthLowerDownLeft", "mouthLowerDownRight", "mouthUpperUpLeft",
    "mouthUpperUpRight", "browDownLeft", "browDownRight", "browInnerUp", "browOuterUpLeft",
    "browOuterUpRight", "cheekPuff", "cheekSquintLeft", "cheekSquintRight", "noseSneerLeft",
    "noseSneerRight", "tongueOut",
]

# Réglages de modificateurs exprimés en longueur, à convertir avec la géométrie.
LONGUEURS_MODIFICATEURS = {
    "SOLIDIFY": ("thickness",),
    "BEVEL": ("width",),
    "DISPLACE": ("strength",),
    "WELD": ("merge_threshold",),
    "MIRROR": ("merge_threshold",),
    "SHRINKWRAP": ("offset",),
}


# --------------------------------------------------------------------------- outils

def mode_objet():
    if bpy.context.mode != "OBJECT":
        bpy.ops.object.mode_set(mode="OBJECT")


def activer(context, objet):
    mode_objet()
    for o in context.view_layer.objects:
        o.select_set(False)
    objet.hide_set(False)
    objet.select_set(True)
    context.view_layer.objects.active = objet


def maillages_du_rig(scene, rig):
    """Maillages déformés par ce rig ou simplement parentés à lui."""
    trouves = []
    for o in scene.objects:
        if o.type != "MESH":
            continue
        lie = any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers)
        if lie or o.parent == rig:
            trouves.append(o)
    return trouves


def coordonnees_monde(objet):
    me = objet.data
    co = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", co)
    m = np.array(objet.matrix_world)
    return co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]


# Coque de contour pour l'aperçu dans Blender : dans Unreal, le contour se fait en matériau.
NOM_CONTOUR = "Contour"


def est_contour(modificateur):
    return modificateur.name.startswith(NOM_CONTOUR)


def autres_modificateurs(objet):
    return [m for m in objet.modifiers
            if m.type != "ARMATURE" and not est_contour(m) and (m.show_render or m.show_viewport)]


def a_des_shape_keys(objet):
    cles = objet.data.shape_keys
    return bool(cles and len(cles.key_blocks) > 1)


# --------------------------------------------------------------------------- 1. scène

def redimensionner(objets, f):
    """Multiplie la géométrie par f sans toucher à l'échelle des objets.

    Renvoie la liste de ce qui n'a pas pu être converti.
    """
    echelle = Matrix.Scale(f, 4)
    ignores = []
    faits = set()
    for o in objets:
        o.location *= f
        o.delta_location *= f
        inverse = o.matrix_parent_inverse.copy()
        inverse.translation *= f
        o.matrix_parent_inverse = inverse
        if o.type == "EMPTY":
            o.empty_display_size *= f
        for m in getattr(o, "modifiers", ()):
            for attribut in LONGUEURS_MODIFICATEURS.get(m.type, ()):
                setattr(m, attribut, getattr(m, attribut) * f)
        if o.type == "ARMATURE":
            for pb in o.pose.bones:
                pb.location *= f
        if o.animation_data and o.animation_data.action:
            ignores.append(f"animation de {o.name}")

        data = o.data
        if data is None or data.as_pointer() in faits or o.type in {"LIGHT", "CAMERA"}:
            continue
        faits.add(data.as_pointer())
        if data.library:
            ignores.append(f"{o.name} (lié à un autre fichier)")
        elif o.type == "MESH":
            data.transform(echelle, shape_keys=True)
            data.update()
        elif o.type == "ARMATURE":
            data.transform(echelle)
        elif o.type in {"CURVE", "SURFACE"}:
            data.transform(echelle, shape_keys=True)
            data.bevel_depth *= f
            data.extrude *= f
        else:
            ignores.append(f"{o.name} ({o.type})")
    return ignores


class ASTRO_OT_scene(bpy.types.Operator):
    bl_idname = "astro.scene"
    bl_label = "Passer la scène en cm"
    bl_description = ("Unités en centimètres (1 unité = 1 cm, comme Unreal). "
                      "Les objets déjà présents sont convertis et gardent leur taille réelle")
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        mode_objet()
        unites = context.scene.unit_settings
        ancienne = unites.scale_length if unites.system != "NONE" else 1.0
        f = ancienne / UNITE_CM
        ignores = []
        if abs(f - 1.0) > 1e-4:
            ignores = redimensionner(list(context.scene.objects), f)
        unites.system = "METRIC"
        unites.scale_length = UNITE_CM
        unites.length_unit = "CENTIMETERS"
        for ecran in bpy.data.screens:
            for zone in ecran.areas:
                if zone.type == "VIEW_3D":
                    zone.spaces.active.clip_start = 1.0
                    zone.spaces.active.clip_end = 10000.0
        if ignores:
            self.report({"WARNING"}, "Non converti : " + ", ".join(ignores))
        else:
            self.report({"INFO"}, "Scène en centimètres")
        return {"FINISHED"}


class ASTRO_OT_agrandir(bpy.types.Operator):
    bl_idname = "astro.agrandir"
    bl_label = "Agrandir tout ×100"
    bl_description = "À utiliser si le personnage mesure 1,7 cm au lieu de 170 cm"
    bl_options = {"REGISTER", "UNDO"}

    def invoke(self, context, event):
        return context.window_manager.invoke_confirm(self, event)

    def execute(self, context):
        mode_objet()
        ignores = redimensionner(list(context.scene.objects), 100.0)
        if ignores:
            self.report({"WARNING"}, "Non converti : " + ", ".join(ignores))
        return {"FINISHED"}


# --------------------------------------------------------------------------- 2. squelette

def definition_squelette(torsion, ik):
    """Liste (nom, parent, tête, queue, déforme) en cm pour un perso de 170 cm.

    Perso face à -Y, donc son côté gauche est du côté +X.
    """
    os_ = []

    def ajoute(nom, parent, tete, queue, deforme=True):
        os_.append((nom, parent, Vector(tete), Vector(queue), deforme))

    ajoute("root", None, (0, 0, 0), (0, 10, 0), False)
    colonne = [
        ("pelvis", (0, 0.5, 94)), ("spine_01", (0, 0, 98)), ("spine_02", (0, -0.3, 103.5)),
        ("spine_03", (0, -0.2, 110)), ("spine_04", (0, 0.4, 117)), ("spine_05", (0, 1.4, 125)),
        ("neck_01", (0, 2.2, 138)), ("neck_02", (0, 1.6, 142)), ("head", (0, 1, 146)),
    ]
    fins = [p for _, p in colonne[1:]] + [(0, 1, HAUTEUR_REF)]
    parent = "root"
    for (nom, tete), queue in zip(colonne, fins):
        ajoute(nom, parent, tete, queue)
        parent = nom

    for cote, s in (("_l", 1), ("_r", -1)):
        def p(x, y, z):
            return Vector((x * s, y, z))

        epaule, coude, poignet = p(14, 1.5, 134), p(31.5, 2.5, 116.5), p(47.5, 0.5, 100.5)
        d = (poignet - coude).normalized()
        d.y = 0
        d.normalize()
        ajoute("clavicle" + cote, "spine_05", p(2, 0.5, 134.5), epaule)
        ajoute("upperarm" + cote, "clavicle" + cote, epaule, coude)
        ajoute("lowerarm" + cote, "upperarm" + cote, coude, poignet)
        ajoute("hand" + cote, "lowerarm" + cote, poignet, poignet + d * 7)

        # La main est à plat dans la pose en A : l'index est devant (-Y).
        avant = Vector((0, -1, 0))
        for doigt, ecart, longueur in (("index", 2.4, 1.0), ("middle", 0.8, 1.1),
                                       ("ring", -0.8, 1.0), ("pinky", -2.3, 0.8)):
            base = poignet + d * 2 + avant * ecart * 0.6
            a = poignet + d * 8 + avant * ecart
            b, c, e = (a + d * longueur * k for k in (3.6, 6.0, 8.0))
            ajoute(f"{doigt}_metacarpal{cote}", "hand" + cote, base, a)
            ajoute(f"{doigt}_01{cote}", f"{doigt}_metacarpal{cote}", a, b)
            ajoute(f"{doigt}_02{cote}", f"{doigt}_01{cote}", b, c)
            ajoute(f"{doigt}_03{cote}", f"{doigt}_02{cote}", c, e)
        dp = (d + avant * 0.9 + Vector((0, 0, -0.25))).normalized()
        t0 = poignet + d * 1.5 + avant * 1.8
        parent = "hand" + cote
        for i, (k1, k2) in enumerate(((0, 3.8), (3.8, 6.6), (6.6, 8.8)), 1):
            ajoute(f"thumb_0{i}{cote}", parent, t0 + dp * k1, t0 + dp * k2)
            parent = f"thumb_0{i}{cote}"

        hanche, genou, cheville = p(8.5, 0.3, 91), p(9, -1, 50), p(9.2, 2.5, 8.5)
        ajoute("thigh" + cote, "pelvis", hanche, genou)
        ajoute("calf" + cote, "thigh" + cote, genou, cheville)
        ajoute("foot" + cote, "calf" + cote, cheville, p(9.6, -9.5, 2))
        ajoute("ball" + cote, "foot" + cote, p(9.6, -9.5, 2), p(9.6, -16, 2))

        if torsion:
            for membre, a, b, parts in (
                ("upperarm", epaule, coude, (0.0, 0.5)), ("lowerarm", coude, poignet, (0.67, 0.33)),
                ("thigh", hanche, genou, (0.0, 0.5)), ("calf", genou, cheville, (0.67, 0.33)),
            ):
                for i, t in enumerate(parts, 1):
                    ajoute(f"{membre}_twist_0{i}{cote}", membre + cote,
                           a.lerp(b, t), a.lerp(b, t + 0.3))

    if ik:
        position = {nom: tete for nom, _, tete, _, _ in os_}
        haut = Vector((0, 0, 8))

        def ajoute_ik(nom, parent, tete):
            ajoute(nom, parent, tete, tete + haut, False)

        ajoute_ik("ik_foot_root", "root", Vector((0, 0, 0)))
        ajoute_ik("ik_foot_l", "ik_foot_root", position["foot_l"])
        ajoute_ik("ik_foot_r", "ik_foot_root", position["foot_r"])
        ajoute_ik("ik_hand_root", "root", Vector((0, 0, 0)))
        ajoute_ik("ik_hand_gun", "ik_hand_root", position["hand_r"])
        ajoute_ik("ik_hand_l", "ik_hand_gun", position["hand_l"])
        ajoute_ik("ik_hand_r", "ik_hand_gun", position["hand_r"])
    return os_


class ASTRO_OT_squelette(bpy.types.Operator):
    bl_idname = "astro.squelette"
    bl_label = "Créer le squelette UE5"
    bl_description = "Squelette avec les noms et la hiérarchie du mannequin UE5, en pose A"
    bl_options = {"REGISTER", "UNDO"}

    def execute(self, context):
        p = context.scene.astro
        if abs(context.scene.unit_settings.scale_length - UNITE_CM) > 1e-6:
            self.report({"ERROR"}, "Commence par « Passer la scène en cm »")
            return {"CANCELLED"}
        mode_objet()
        f = p.hauteur / HAUTEUR_REF
        data = bpy.data.armatures.new(f"RIG_{p.nom}")
        rig = bpy.data.objects.new(f"RIG_{p.nom}", data)
        context.scene.collection.objects.link(rig)
        rig.show_in_front = True
        activer(context, rig)
        bpy.ops.object.mode_set(mode="EDIT")
        for nom, parent, tete, queue, deforme in definition_squelette(p.torsion, p.ik):
            eb = data.edit_bones.new(nom)
            eb.head, eb.tail = tete * f, queue * f
            eb.use_deform = deforme
            if parent:
                eb.parent = data.edit_bones[parent]
                # Soudés : déplacer une articulation entraîne les deux os.
                eb.use_connect = (eb.parent.tail - eb.head).length < 1e-4 and deforme
            if nom != "root":
                axe = Vector((0, -1, 0))
                if abs((eb.tail - eb.head).normalized().dot(axe)) > 0.9:
                    axe = Vector((0, 0, 1))
                eb.align_roll(axe)
        data.use_mirror_x = True
        bpy.ops.object.mode_set(mode="OBJECT")
        p.rig = rig
        self.report({"INFO"}, f"{len(data.bones)} os. Passe en mode Edit pour les caler sur ton perso")
        return {"FINISHED"}


class ASTRO_OT_recaler_ik(bpy.types.Operator):
    bl_idname = "astro.recaler"
    bl_label = "Symétriser et recaler"
    bl_description = "Recopie les os gauches (_l) à droite, puis replace les os IK sur les mains et les pieds"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.scene.astro.rig is not None

    def execute(self, context):
        rig = context.scene.astro.rig
        activer(context, rig)
        bpy.ops.object.mode_set(mode="EDIT")
        ebs = rig.data.edit_bones
        for eb in ebs:
            choisi = eb.name.endswith("_l") and not eb.name.startswith("ik_")
            eb.select = eb.select_head = eb.select_tail = choisi
        bpy.ops.armature.symmetrize(direction="POSITIVE_X")
        for nom, cible in (("ik_foot_l", "foot_l"), ("ik_foot_r", "foot_r"),
                           ("ik_hand_gun", "hand_r"), ("ik_hand_l", "hand_l"),
                           ("ik_hand_r", "hand_r")):
            if nom in ebs and cible in ebs:
                ebs[nom].use_connect = False
                longueur = ebs[nom].tail - ebs[nom].head
                ebs[nom].head = ebs[cible].head
                ebs[nom].tail = ebs[cible].head + longueur
        bpy.ops.object.mode_set(mode="OBJECT")
        return {"FINISHED"}


class ASTRO_OT_chaine(bpy.types.Operator):
    bl_idname = "astro.chaine"
    bl_label = "Ajouter une chaîne d'os"
    bl_description = "Mèche, ruban ou pan de jupe : part du curseur 3D et descend"
    bl_options = {"REGISTER", "UNDO"}

    nom: StringProperty(name="Nom", default="cheveux_a",
                        description="Termine par _l ou _r pour pouvoir symétriser")
    parent: StringProperty(name="Os parent", default="head")
    nombre: IntProperty(name="Nombre d'os", default=4, min=1, max=20)
    longueur: FloatProperty(name="Longueur totale (cm)", default=30.0, min=1.0)

    @classmethod
    def poll(cls, context):
        return context.scene.astro.rig is not None

    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

    def draw(self, context):
        rig = context.scene.astro.rig
        self.layout.prop(self, "nom")
        self.layout.prop_search(self, "parent", rig.data, "bones")
        self.layout.prop(self, "nombre")
        self.layout.prop(self, "longueur")

    def execute(self, context):
        rig = context.scene.astro.rig
        if self.parent not in rig.data.bones:
            self.report({"ERROR"}, f"L'os parent « {self.parent} » n'existe pas")
            return {"CANCELLED"}
        base, cote = self.nom, ""
        if base[-2:] in {"_l", "_r"}:
            base, cote = base[:-2], base[-2:]
        noms = [f"{base}_{i:02d}{cote}" for i in range(1, self.nombre + 1)]
        pris = [n for n in noms if n in rig.data.bones]
        if pris:
            self.report({"ERROR"}, f"Le nom « {pris[0]} » est déjà utilisé")
            return {"CANCELLED"}
        depart = rig.matrix_world.inverted() @ context.scene.cursor.location
        activer(context, rig)
        bpy.ops.object.mode_set(mode="EDIT")
        pas = Vector((0, 0, -self.longueur / self.nombre))
        precedent = rig.data.edit_bones[self.parent]
        for i, nom in enumerate(noms):
            eb = rig.data.edit_bones.new(nom)
            eb.head, eb.tail = depart + pas * i, depart + pas * (i + 1)
            eb.parent = precedent
            eb.use_connect = i > 0
            eb.align_roll(Vector((0, -1, 0)))
            precedent = eb
        bpy.ops.object.mode_set(mode="OBJECT")
        return {"FINISHED"}


# --------------------------------------------------------------------------- 3. visage

class ASTRO_OT_shape_keys(bpy.types.Operator):
    bl_idname = "astro.shape_keys"
    bl_label = "Créer les Shape Keys"
    bl_description = "Ajoute à l'objet actif les clés vides qui manquent, prêtes à sculpter"
    bl_options = {"REGISTER", "UNDO"}

    liste: EnumProperty(name="Liste", items=[
        ("BASE", "Base (15)", "Clignements, voyelles, sourires, sourcils"),
        ("ARKIT", "ARKit (52)", "Pour la capture faciale"),
    ])

    @classmethod
    def poll(cls, context):
        return context.object is not None and context.object.type == "MESH"

    def execute(self, context):
        mode_objet()
        o = context.object
        if not o.data.shape_keys:
            o.shape_key_add(name="Basis", from_mix=False)
        existantes = o.data.shape_keys.key_blocks
        ajoutees = 0
        for nom in (CLES_BASE if self.liste == "BASE" else CLES_ARKIT):
            if nom not in existantes:
                o.shape_key_add(name=nom, from_mix=False)
                ajoutees += 1
        self.report({"INFO"}, f"{ajoutees} clé(s) ajoutée(s) à {o.name}")
        return {"FINISHED"}


class ASTRO_OT_normales(bpy.types.Operator):
    bl_idname = "astro.normales"
    bl_label = "Lisser les normales du visage"
    bl_description = ("Remplace les normales du groupe de sommets par celles d'un ovale lisse. "
                      "Écrit dans le maillage, donc compatible avec les Shape Keys")
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        return context.object is not None and context.object.type == "MESH"

    def execute(self, context):
        p = context.scene.astro
        o = context.object
        mode_objet()
        me = o.data
        groupe = o.vertex_groups.get(p.groupe_visage)
        if groupe is None:
            self.report({"ERROR"}, f"Crée d'abord le groupe de sommets « {p.groupe_visage} » sur {o.name}")
            return {"CANCELLED"}
        poids = np.zeros(len(me.vertices), dtype=np.float32)
        for v in me.vertices:
            for g in v.groups:
                if g.group == groupe.index:
                    poids[v.index] = g.weight
        dedans = poids > 0.0
        if dedans.sum() < 4:
            self.report({"ERROR"}, f"Le groupe « {p.groupe_visage} » est vide")
            return {"CANCELLED"}

        co = np.empty(len(me.vertices) * 3, dtype=np.float32)
        me.vertices.foreach_get("co", co)
        co = co.reshape(-1, 3)
        bas, haut = co[dedans].min(axis=0), co[dedans].max(axis=0)
        # Ovale centré à l'arrière du visage (+Y), pour que la face avant soit bombée vers -Y.
        centre = (bas + haut) / 2
        centre[1] = haut[1]
        rayons = np.maximum(np.array([(haut[0] - bas[0]) / 2, haut[1] - bas[1],
                                      (haut[2] - bas[2]) / 2]) * 1.15, 1e-4)
        cible = (co - centre) / rayons ** 2
        cible /= np.maximum(np.linalg.norm(cible, axis=1, keepdims=True), 1e-9)

        # On repart des normales d'origine : relancer l'outil ne cumule pas l'effet.
        if me.has_custom_normals:
            retirer_normales(context, o)
        boucles = np.empty(len(me.loops) * 3, dtype=np.float32)
        me.corner_normals.foreach_get("vector", boucles)
        boucles = boucles.reshape(-1, 3)
        sommets = np.empty(len(me.loops), dtype=np.int32)
        me.loops.foreach_get("vertex_index", sommets)
        w = (poids * p.force_normales)[sommets][:, None]
        n = boucles * (1 - w) + cible[sommets] * w
        n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
        me.normals_split_custom_set(n.tolist())
        me.update()
        self.report({"INFO"}, f"Normales lissées sur {int(dedans.sum())} sommets")
        return {"FINISHED"}


def retirer_normales(context, objet):
    with context.temp_override(object=objet, active_object=objet, mesh=objet.data):
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
    objet.data.update()


class ASTRO_OT_normales_retirer(bpy.types.Operator):
    bl_idname = "astro.normales_retirer"
    bl_label = "Annuler le lissage"
    bl_description = "Revient aux normales d'origine sur l'objet actif"
    bl_options = {"REGISTER", "UNDO"}

    @classmethod
    def poll(cls, context):
        o = context.object
        return o is not None and o.type == "MESH" and o.data.has_custom_normals

    def execute(self, context):
        mode_objet()
        retirer_normales(context, context.object)
        return {"FINISHED"}


# --------------------------------------------------------------------------- 4. contrôles

def elements_a_revoir(objet, rig, sorte):
    """Indices des sommets, arêtes ou faces concernés par un contrôle."""
    me = objet.data
    if sorte == "SANS_POIDS":
        deformants = {b.name for b in rig.data.bones if b.use_deform}
        indices = {g.index for g in objet.vertex_groups if g.name in deformants}
        return [v.index for v in me.vertices
                if not any(g.group in indices and g.weight > 0 for g in v.groups)]
    if sorte == "NGONES":
        return [f.index for f in me.polygons if f.loop_total > 4]
    if sorte == "ARETES":
        bm = bmesh.new()
        bm.from_mesh(me)
        trouvees = [e.index for e in bm.edges if len(e.link_faces) > 2 or not e.link_faces]
        bm.free()
        return trouvees
    raise ValueError(sorte)


def controler(scene):
    """Renvoie une liste (niveau, texte, objet, sorte). Niveaux : ERREUR, AVIS, OK."""
    res = []

    def note(niveau, texte, objet="", sorte=""):
        res.append((niveau, texte, objet, sorte))

    rig = scene.astro.rig
    if abs(scene.unit_settings.scale_length - UNITE_CM) > 1e-6:
        note("ERREUR", "La scène n'est pas en cm (étape 1)")
    if rig is None or rig.name not in scene.objects:
        note("ERREUR", "Aucun squelette choisi (étape 2)")
        return res

    racines = [b for b in rig.data.bones if b.parent is None]
    if len(racines) != 1:
        note("ERREUR", f"{len(racines)} os sans parent, il en faut un seul : "
             + ", ".join(b.name for b in racines[:4]))
    elif (rig.matrix_world @ racines[0].head_local).length > 0.1:
        note("ERREUR", f"L'os « {racines[0].name} » n'est pas à l'origine (0, 0, 0)")

    maillages = maillages_du_rig(scene, rig)
    if not maillages:
        note("ERREUR", "Aucun maillage relié au squelette (Ctrl+P > With Automatic Weights)")

    for o in [rig] + maillages:
        if any(abs(s - 1) > 1e-4 for s in o.matrix_world.to_scale()):
            note("ERREUR", f"{o.name} : échelle non appliquée (Ctrl+A > Rotation & Scale)")
        elif o.matrix_world.to_quaternion().angle > 1e-3:
            note("ERREUR", f"{o.name} : rotation non appliquée (Ctrl+A > Rotation & Scale)")

    pleins = [o for o in maillages if len(o.data.vertices)]
    if pleins:
        points = np.concatenate([coordonnees_monde(o) for o in pleins])
        bas, haut = points[:, 2].min(), points[:, 2].max()
        taille = haut - bas
        if taille < 10:
            note("ERREUR", f"Le perso mesure {taille:.1f} cm : utilise « Agrandir tout ×100 »")
        elif not 80 <= taille <= 260:
            note("AVIS", f"Hauteur inhabituelle : {taille:.0f} cm")
        else:
            note("OK", f"Hauteur : {taille:.0f} cm (cheveux et chaussures compris)")
        if abs(bas) > 1:
            note("AVIS", f"Le point le plus bas est à Z = {bas:.1f} cm au lieu de 0")

    for o in maillages:
        me = o.data
        if not any(m.type == "ARMATURE" and m.object == rig for m in o.modifiers):
            note("ERREUR", f"{o.name} : parenté au squelette mais sans modificateur Armature")
        else:
            n = len(elements_a_revoir(o, rig, "SANS_POIDS"))
            if n:
                note("ERREUR", f"{o.name} : {n} sommet(s) sans poids", o.name, "SANS_POIDS")
        if not me.uv_layers:
            note("ERREUR", f"{o.name} : pas d'UV")
        if not me.materials or None in list(me.materials):
            note("AVIS", f"{o.name} : emplacement de matériau vide")
        n = len(elements_a_revoir(o, rig, "NGONES"))
        if n:
            note("AVIS", f"{o.name} : {n} face(s) à plus de 4 côtés", o.name, "NGONES")
        tris = sum(1 for f in me.polygons if f.loop_total == 3)
        if tris:
            note("OK", f"{o.name} : {tris} triangle(s) sur {len(me.polygons)} faces")
        n = len(elements_a_revoir(o, rig, "ARETES"))
        if n:
            note("AVIS", f"{o.name} : {n} arête(s) isolée(s) ou partagée(s) par plus de 2 faces",
                 o.name, "ARETES")
        if a_des_shape_keys(o):
            perdus = autres_modificateurs(o)
            if perdus:
                note("AVIS", f"{o.name} a des Shape Keys : ces modificateurs ne seront pas exportés : "
                     + ", ".join(m.name for m in perdus))
            blocs = me.shape_keys.key_blocks
            base = np.empty(len(me.vertices) * 3, dtype=np.float32)
            blocs[0].points.foreach_get("co", base)
            vides = []
            autre = np.empty_like(base)
            for k in blocs[1:]:
                k.points.foreach_get("co", autre)
                if np.abs(autre - base).max() < 1e-5:
                    vides.append(k.name)
            if vides:
                note("AVIS", f"{o.name} : {len(vides)} Shape Key(s) pas encore sculptée(s) : "
                     + ", ".join(vides[:4]) + ("…" if len(vides) > 4 else ""))
    if not any(r[0] == "ERREUR" for r in res):
        note("OK", "Aucune erreur : prêt à exporter")
    return res


class ASTRO_PG_resultat(bpy.types.PropertyGroup):
    niveau: StringProperty()
    texte: StringProperty()
    objet: StringProperty()
    sorte: StringProperty()


def memoriser(scene, resultats):
    liste = scene.astro.resultats
    liste.clear()
    for niveau, texte, objet, sorte in resultats:
        r = liste.add()
        r.niveau, r.texte, r.objet, r.sorte = niveau, texte, objet, sorte


class ASTRO_OT_controler(bpy.types.Operator):
    bl_idname = "astro.controler"
    bl_label = "Contrôler le personnage"
    bl_description = "Cherche ce qui poserait problème à l'import dans Unreal"

    def execute(self, context):
        mode_objet()
        resultats = controler(context.scene)
        memoriser(context.scene, resultats)
        n = sum(1 for r in resultats if r[0] == "ERREUR")
        self.report({"WARNING"} if n else {"INFO"}, f"{n} erreur(s) à corriger")
        return {"FINISHED"}


class ASTRO_OT_montrer(bpy.types.Operator):
    bl_idname = "astro.montrer"
    bl_label = "Montrer"
    bl_description = "Sélectionne les éléments concernés en mode Edit"
    bl_options = {"REGISTER", "UNDO"}

    objet: StringProperty()
    sorte: StringProperty()

    def execute(self, context):
        o = context.scene.objects.get(self.objet)
        rig = context.scene.astro.rig
        if o is None or rig is None:
            self.report({"ERROR"}, "Relance le contrôle, la scène a changé")
            return {"CANCELLED"}
        activer(context, o)
        indices = elements_a_revoir(o, rig, self.sorte)
        mode = {"SANS_POIDS": "VERT", "ARETES": "EDGE", "NGONES": "FACE"}[self.sorte]
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.mesh.select_mode(type=mode)
        bpy.ops.mesh.reveal(select=False)
        bpy.ops.mesh.select_all(action="DESELECT")
        bm = bmesh.from_edit_mesh(o.data)
        suite = {"VERT": bm.verts, "EDGE": bm.edges, "FACE": bm.faces}[mode]
        suite.ensure_lookup_table()
        for i in indices:
            suite[i].select_set(True)
        bmesh.update_edit_mesh(o.data)
        return {"FINISHED"}


# --------------------------------------------------------------------------- 5. export

class ASTRO_OT_export(bpy.types.Operator, ExportHelper):
    bl_idname = "astro.export"
    bl_label = "Exporter le FBX"
    bl_description = "Contrôle puis exporte le squelette et ses maillages pour Unreal"

    filename_ext = ".fbx"
    filter_glob: StringProperty(default="*.fbx", options={"HIDDEN"})
    forcer: BoolProperty(name="Exporter malgré les erreurs", default=False)

    @classmethod
    def poll(cls, context):
        return context.scene.astro.rig is not None

    def invoke(self, context, event):
        dossier = os.path.dirname(bpy.data.filepath) if bpy.data.filepath else os.path.expanduser("~")
        self.filepath = os.path.join(dossier, f"SK_{context.scene.astro.nom}.fbx")
        context.window_manager.fileselect_add(self)
        return {"RUNNING_MODAL"}

    def execute(self, context):
        mode_objet()
        scene = context.scene
        resultats = controler(scene)
        memoriser(scene, resultats)
        erreurs = [r for r in resultats if r[0] == "ERREUR"]
        if erreurs and not self.forcer:
            self.report({"ERROR"}, f"Export annulé, {len(erreurs)} erreur(s). Première : {erreurs[0][1]}")
            return {"CANCELLED"}

        addon_utils.enable("io_scene_fbx")
        rig = scene.astro.rig
        objets = [rig] + maillages_du_rig(scene, rig)
        selection = [o for o in context.view_layer.objects if o.select_get()]
        actif = context.view_layer.objects.active
        caches = [(o, o.hide_get(), o.hide_viewport, o.hide_select) for o in objets]
        coupes = []
        nom_rig = rig.name
        homonyme = bpy.data.objects.get("Armature")
        if homonyme == rig:
            homonyme = None
        try:
            for o in selection:
                o.select_set(False)
            for o in objets:
                o.hide_viewport = False
                o.hide_select = False
                o.hide_set(False)
                o.select_set(True)
            context.view_layer.objects.active = rig
            # Avec des Shape Keys, évaluer un modificateur les ferait disparaître du FBX.
            for o in objets[1:]:
                a_couper = [m for m in o.modifiers if est_contour(m)]
                if a_des_shape_keys(o):
                    a_couper += autres_modificateurs(o)
                for m in a_couper:
                    coupes.append((m, m.show_render, m.show_viewport))
                    m.show_render = m.show_viewport = False
            # Unreal n'ignore l'objet squelette de Blender que s'il s'appelle « Armature » ;
            # sous un autre nom, il l'ajoute comme os racine en trop.
            if homonyme:
                homonyme.name = "Armature__astro_tmp"
            rig.name = "Armature"
            bpy.ops.export_scene.fbx(
                filepath=self.filepath,
                use_selection=True,
                object_types={"ARMATURE", "MESH"},
                global_scale=1.0,
                apply_unit_scale=True,
                apply_scale_options="FBX_SCALE_NONE",
                axis_forward="-Z",
                axis_up="Y",
                use_mesh_modifiers=True,
                mesh_smooth_type="FACE",
                use_triangles=False,
                add_leaf_bones=False,
                use_armature_deform_only=False,
                bake_anim=False,
            )
        finally:
            rig.name = nom_rig
            if homonyme:
                homonyme.name = "Armature"
            for m, rendu, vue in coupes:
                m.show_render, m.show_viewport = rendu, vue
            for o, cache, vue, sel in caches:
                o.select_set(False)
                o.hide_set(cache)
                o.hide_viewport = vue
                o.hide_select = sel
            for o in selection:
                o.select_set(True)
            context.view_layer.objects.active = actif
        self.report({"INFO"}, f"Exporté : {self.filepath}")
        return {"FINISHED"}


# --------------------------------------------------------------------------- interface

class ASTRO_PG_reglages(bpy.types.PropertyGroup):
    nom: StringProperty(name="Nom", default="MonPerso", description="Sans espace ni accent")
    hauteur: FloatProperty(name="Hauteur (cm)", default=165.0, min=50.0, max=300.0)
    torsion: BoolProperty(name="Os de torsion", default=False,
                          description="Ajoute les os twist du mannequin (bras et jambes)")
    ik: BoolProperty(name="Os IK", default=True,
                     description="Ajoute ik_foot_* et ik_hand_*, comme le mannequin")
    rig: PointerProperty(name="Squelette", type=bpy.types.Object,
                         poll=lambda self, o: o.type == "ARMATURE")
    groupe_visage: StringProperty(name="Groupe", default="Visage",
                                  description="Groupe de sommets peint sur le visage, sans les oreilles")
    force_normales: FloatProperty(name="Force", default=1.0, min=0.0, max=1.0, subtype="FACTOR")
    resultats: bpy.props.CollectionProperty(type=ASTRO_PG_resultat)


class ASTRO_PT_panneau(bpy.types.Panel):
    bl_label = "Perso pour UE5"
    bl_idname = "ASTRO_PT_panneau"
    bl_space_type = "VIEW_3D"
    bl_region_type = "UI"
    bl_category = "Astropolis"

    def draw(self, context):
        p = context.scene.astro
        o = context.object

        b = self.layout.box()
        b.label(text="1. Scène")
        b.prop(p, "nom")
        b.operator("astro.scene")
        b.operator("astro.agrandir")

        b = self.layout.box()
        b.label(text="2. Squelette")
        b.prop(p, "hauteur")
        ligne = b.row()
        ligne.prop(p, "ik")
        ligne.prop(p, "torsion")
        b.operator("astro.squelette")
        b.prop(p, "rig")
        b.operator("astro.recaler")
        b.operator("astro.chaine")

        b = self.layout.box()
        b.label(text="3. Visage : " + (o.name if o and o.type == "MESH" else "choisis un maillage"))
        ligne = b.row(align=True)
        ligne.operator("astro.shape_keys", text="Clés de base").liste = "BASE"
        ligne.operator("astro.shape_keys", text="Clés ARKit").liste = "ARKIT"
        if o and o.type == "MESH":
            b.prop_search(p, "groupe_visage", o, "vertex_groups")
        b.prop(p, "force_normales")
        b.operator("astro.normales")
        b.operator("astro.normales_retirer")

        b = self.layout.box()
        b.label(text="4. Contrôle et export")
        b.operator("astro.controler")
        icones = {"ERREUR": "CANCEL", "AVIS": "ERROR", "OK": "CHECKMARK"}
        for r in p.resultats:
            ligne = b.row()
            ligne.label(text=r.texte, icon=icones[r.niveau])
            if r.sorte:
                op = ligne.operator("astro.montrer", text="", icon="RESTRICT_SELECT_OFF")
                op.objet, op.sorte = r.objet, r.sorte
        b.operator("astro.export")


CLASSES = (
    ASTRO_PG_resultat, ASTRO_PG_reglages,
    ASTRO_OT_scene, ASTRO_OT_agrandir, ASTRO_OT_squelette, ASTRO_OT_recaler_ik, ASTRO_OT_chaine,
    ASTRO_OT_shape_keys, ASTRO_OT_normales, ASTRO_OT_normales_retirer,
    ASTRO_OT_controler, ASTRO_OT_montrer, ASTRO_OT_export,
    ASTRO_PT_panneau,
)


def register():
    for c in CLASSES:
        bpy.utils.register_class(c)
    bpy.types.Scene.astro = PointerProperty(type=ASTRO_PG_reglages)


def unregister():
    del bpy.types.Scene.astro
    for c in reversed(CLASSES):
        bpy.utils.unregister_class(c)


if __name__ == "__main__":
    register()

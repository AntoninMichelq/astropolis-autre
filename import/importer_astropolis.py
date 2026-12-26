# -*- coding: utf-8 -*-
"""Astropolis : importe les habits, les meubles, les objets d'extérieur, les portes, les livres et les persos dans Unreal Engine 5.9, puis contrôle chaque asset.

Dans Unreal, barre de commande en bas (mode « Cmd ») :
    py "C:/chemin/unreal/importer_astropolis.py" essai "C:/chemin/des/fbx"

Commandes :
    essai      44 assets pris dans chaque sorte, posés en ligne dans le niveau ouvert. À lancer en premier.
    stable     tout ce qui est terminé, à la suite : habits, persos, meubles, exterieur, portes, livres, coloris

Ou une sorte à la fois, dans cet ordre :
    habits     les deux corps et tous les habits
    meubles    tous les meubles et appareils
    exterieur  tous les objets de rue
    portes     les portes et leurs animations
    livres     les livres, leurs animations et leurs pages
    interieurs les pièces meublées, une par niveau (importe aussi les meubles qui leur manquent)
    persos     les deux persos complets, avec leurs textures
    coloris    les matières de tous les autres coloris
    verifier   recontrôle ce qui est déjà importé, sans rien importer

Options après le dossier des FBX :
    lod        crée trois niveaux de détail sur les habits et les persos (plus long)
    refaire    réimporte aussi ce qui existe déjà
    ancien     utilise l'ancien importeur FBX au lieu d'Interchange, si l'essai montre des erreurs

Un asset déjà importé est sauté : on peut arrêter et relancer. Si son FBX a changé depuis, il est réimporté.
Le bilan est écrit dans Saved/Astropolis/bilan_<commande>.json et résumé dans le journal (Output Log).
"""
import hashlib
import json
import os
import sys

import unreal

RACINE = "/Game/Astropolis"
MATIERES = RACINE + "/Matieres"
ICI = os.path.dirname(os.path.abspath(__file__))
STABLE = ("habits", "persos", "meubles", "exterieur", "portes", "livres", "coloris")
COMMANDES = ("essai", "stable", "habits", "meubles", "exterieur", "portes", "livres", "interieurs", "persos", "coloris", "verifier")
TRACE = "AstropolisFbx"  # empreinte du FBX, gardée sur l'asset pour voir s'il a changé
CVAR = "Interchange.FeatureFlags.Import.FBX"
ECART = 0.5  # cm, écart accepté sur les tailles et les positions
LAMPES = 12  # lumières au plus par pièce ; les petites sont déjà rendues par les matières lumineuses
PAQUET = 40  # nombre d'imports entre deux nettoyages de la mémoire

lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
absents = set()  # réglages que cette version d'Unreal ne connaît pas


def regler(objet, valeur, *noms):
    """Pose un réglage sous le premier nom que cette version d'Unreal connaît."""
    for nom in noms:
        try:
            objet.set_editor_property(nom, valeur)
            return True
        except Exception:
            continue
    absents.add(type(objet).__name__ + "." + noms[0])
    return False


# ---------------------------------------------------------------- matières

def matiere_mere(nom):
    """Couleur x ombrage des sommets, avec rugosité, métal, lumière et opacité réglables. Une variante a une texture."""
    transparente = nom == "M_Astro_Verre"
    chemin = MATIERES + "/" + nom
    if lib.does_asset_exist(chemin):
        return lib.load_asset(chemin)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nom, MATIERES, unreal.Material, unreal.MaterialFactoryNew())
    regler(m, True, "two_sided")
    if transparente:
        regler(m, unreal.BlendMode.BLEND_TRANSLUCENT, "blend_mode")
        regler(m, unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING, "translucency_lighting_mode")

    def noeud(classe, x, y, **reglages):
        n = mel.create_material_expression(m, classe, x, y)
        for k, v in reglages.items():
            regler(n, v, k)
        return n

    def scalaire(nom_, valeur, y):
        return noeud(unreal.MaterialExpressionScalarParameter, -700, y, parameter_name=nom_, default_value=valeur)

    couleur = noeud(unreal.MaterialExpressionVectorParameter, -700, -300, parameter_name="Couleur",
                    default_value=unreal.LinearColor(0.5, 0.5, 0.5, 1))
    sommets = noeud(unreal.MaterialExpressionVertexColor, -700, -80)
    ombre = noeud(unreal.MaterialExpressionLinearInterpolate, -450, -80, const_b=1.0)
    ok = []
    if nom in ("M_Astro_Texture", "M_Astro_Page"):  # « Page » : image que le jeu change pendant la lecture
        texture = noeud(unreal.MaterialExpressionTextureSampleParameter2D, -700, -560, parameter_name=nom[8:])
        teinte = noeud(unreal.MaterialExpressionMultiply, -450, -400)
        ok += [mel.connect_material_expressions(texture, "RGB", teinte, "A"),
               mel.connect_material_expressions(couleur, "", teinte, "B")]
        couleur = teinte
    produit = noeud(unreal.MaterialExpressionMultiply, -220, -200)
    lueur = noeud(unreal.MaterialExpressionMultiply, -220, 260)
    P = unreal.MaterialProperty
    ok += [
        mel.connect_material_expressions(scalaire("OmbreMin", 0.45, 60), "", ombre, "A"),
        mel.connect_material_expressions(sommets, "R", ombre, "Alpha"),
        mel.connect_material_expressions(couleur, "", produit, "A"),
        mel.connect_material_expressions(ombre, "", produit, "B"),
        mel.connect_material_property(produit, "", P.MP_BASE_COLOR),
        mel.connect_material_property(scalaire("Rugosite", 0.8, 140), "", P.MP_ROUGHNESS),
        mel.connect_material_property(scalaire("Metal", 0.0, 200), "", P.MP_METALLIC),
        mel.connect_material_expressions(couleur, "", lueur, "A"),
        mel.connect_material_expressions(scalaire("Lumiere", 0.0, 300), "", lueur, "B"),
        mel.connect_material_property(lueur, "", P.MP_EMISSIVE_COLOR),
    ]
    if transparente:
        ok.append(mel.connect_material_property(scalaire("Opacite", 0.3, 380), "", P.MP_OPACITY))
    if not all(ok):
        unreal.log_error("Astropolis : %s, %d liaison(s) refusée(s) dans la matière" % (nom, ok.count(False)))
    U = unreal.MaterialUsage
    pose = getattr(mel, "set_base_material_usage", None) or mel.set_material_usage
    for u in ("MATUSAGE_SKELETAL_MESH", "MATUSAGE_MORPH_TARGETS", "MATUSAGE_INSTANCED_STATIC_MESHES"):
        if hasattr(U, u):
            pose(m, getattr(U, u))
    mel.recompile_material(m)
    lib.save_loaded_asset(m)
    return m


_meres, _instances, _fichiers = {}, {}, {}


def importer_texture(nom, dossier):
    if not lib.does_asset_exist(dossier + "/" + nom):
        if nom not in _fichiers:
            raise RuntimeError("texture %s.png introuvable" % nom)
        t = unreal.AssetImportTask()
        for champ, v in (("filename", _fichiers[nom]), ("destination_path", dossier), ("automated", True), ("save", True)):
            regler(t, v, champ)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    return lib.load_asset(dossier + "/" + nom)


def instance(cle, donnees):
    """Une matière par couleur et par aspect, partagée entre tous les assets."""
    if cle in _instances:
        return _instances[cle]
    v = donnees["matieres"][cle]
    chemin = MATIERES + "/Couleurs/" + cle
    if lib.does_asset_exist(chemin):
        mi = lib.load_asset(chemin)
    else:
        mere = "M_Astro_Page" if v.get("page") else "M_Astro_Texture" if v.get("texture") else "M_Astro_Verre" if v["opacite"] < 1 else "M_Astro"
        if mere not in _meres:
            _meres[mere] = matiere_mere(mere)
        mi = unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            cle, MATIERES + "/Couleurs", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, _meres[mere])
        mel.set_material_instance_vector_parameter_value(mi, "Couleur", unreal.LinearColor(*v["couleur"], 1.0))
        for nom, champ in (("Rugosite", "rugosite"), ("Metal", "metal"), ("Lumiere", "lumiere"), ("OmbreMin", "ombre_min")):
            mel.set_material_instance_scalar_parameter_value(mi, nom, v[champ])
        if v["opacite"] < 1:
            mel.set_material_instance_scalar_parameter_value(mi, "Opacite", v["opacite"])
        if v.get("texture"):
            mel.set_material_instance_texture_parameter_value(mi, mere[8:], importer_texture(v["texture"], v["dossier"]))
        mel.update_material_instance(mi)
        lib.save_loaded_asset(mi)
    _instances[cle] = mi
    return mi


def habiller(mesh, fiche, donnees):
    """Pose les matières du premier coloris. Les emplacements sont retrouvés par leur nom, jamais par leur numéro."""
    champ = "static_materials" if isinstance(mesh, unreal.StaticMesh) else "materials"
    liste, inconnus = mesh.get_editor_property(champ), []
    neuve = []
    for s in liste:
        nom = nom_emplacement(s)
        if nom in fiche["matieres"]:
            s.set_editor_property("material_interface", instance(fiche["matieres"][nom], donnees))
        else:
            inconnus.append(nom)
        neuve.append(s)
    mesh.set_editor_property(champ, neuve)
    return inconnus


def nom_emplacement(s):
    nom = str(s.get_editor_property("imported_material_slot_name"))
    return nom if nom not in ("", "None") else str(s.get_editor_property("material_slot_name"))


# ---------------------------------------------------------------- import

def options_interchange(anime, squelette, animation):
    p = unreal.InterchangeGenericAssetsPipeline()
    regler(p, True, "use_source_name_for_asset")
    c = p.get_editor_property("common_meshes_properties")
    regler(c, unreal.InterchangeVertexColorImportOption.IVCIO_REPLACE, "vertex_color_import_option")
    regler(c, False, "recompute_normals")
    regler(c, True, "import_sockets")
    regler(c, True, "bake_meshes")
    s = p.get_editor_property("common_skeletal_meshes_and_animations_properties")
    if squelette:
        regler(s, squelette, "skeleton")
    m = p.get_editor_property("mesh_pipeline")
    regler(m, True, "import_morph_targets")
    regler(m, True, "merge_morph_targets_with_same_name")
    regler(m, False, "update_skeleton_reference_pose")
    regler(m, False, "create_physics_asset")
    regler(m, False, "build_nanite")
    regler(m, False, "generate_lightmap_u_vs")
    regler(m, True, "collision", "import_collision")
    regler(m, True, "import_collision_according_to_mesh_name")
    regler(m, True, "one_convex_hull_per_ucx")
    a = p.get_editor_property("animation_pipeline")
    regler(a, animation, "import_animations")
    if animation:
        regler(s, True, "import_only_animations")
        regler(a, unreal.InterchangeAnimationRange.ANIMATED, "animation_range")
    mat = p.get_editor_property("material_pipeline")
    regler(mat, False, "import_materials")
    regler(mat.get_editor_property("texture_pipeline"), False, "import_textures")
    pile = unreal.InterchangePipelineStackOverride()
    pile.add_pipeline(p)
    return pile, p  # p doit rester en vie jusqu'à la fin de l'import


def options_anciennes(anime, squelette, animation):
    o = unreal.FbxImportUI()
    regler(o, False, "automated_import_should_detect_type")
    regler(o, unreal.FBXImportType.FBXIT_SKELETAL_MESH if anime else unreal.FBXImportType.FBXIT_STATIC_MESH, "mesh_type_to_import")
    regler(o, anime, "import_as_skeletal")
    regler(o, not animation, "import_mesh")
    regler(o, animation, "import_animations")
    regler(o, False, "create_physics_asset")
    regler(o, False, "import_materials")
    regler(o, False, "import_textures")
    if squelette:
        regler(o, squelette, "skeleton")
    if animation:
        regler(o, unreal.FBXImportType.FBXIT_ANIMATION, "mesh_type_to_import")
        regler(o.get_editor_property("anim_sequence_import_data"), unreal.FBXAnimationLengthImportType.FBXALIT_ANIMATED_KEY, "animation_length")
        return o, o
    d = o.get_editor_property("skeletal_mesh_import_data" if anime else "static_mesh_import_data")
    regler(d, unreal.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS, "normal_import_method")
    regler(d, unreal.VertexColorImportOption.REPLACE, "vertex_color_import_option")
    if anime:
        regler(d, True, "import_morph_targets")
        regler(d, False, "update_skeleton_reference_pose")
    else:
        regler(d, True, "one_convex_hull_per_ucx")
        regler(d, False, "auto_generate_collision")
        regler(d, False, "generate_lightmap_u_vs")
        regler(d, False, "combine_meshes")
        regler(d, False, "build_nanite")
    return o, o


def importer(fiche, chemin_fbx, squelette, ancien, refaire):
    animation = "duree" in fiche
    options, garde = (options_anciennes if ancien else options_interchange)(animation or bool(fiche.get("os")), squelette, animation)
    t = unreal.AssetImportTask()
    regler(t, chemin_fbx, "filename")
    regler(t, fiche["dossier"], "destination_path")
    regler(t, True, "automated")
    regler(t, refaire, "replace_existing")
    regler(t, False, "save")
    regler(t, False, "async_")
    regler(t, options, "options")
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
    del garde
    mesh = charger(fiche)
    if mesh is None:  # importé sous un autre nom : on le renomme s'il n'y a pas de doute
        type_ = unreal.AnimSequence if animation else unreal.SkeletalMesh if fiche.get("os") else unreal.StaticMesh
        venus = [o for o in (lib.load_asset(str(c)) for c in t.get_editor_property("imported_object_paths")) if isinstance(o, type_)]
        if len(venus) == 1 and lib.rename_loaded_asset(venus[0], fiche["dossier"] + "/" + fiche["nom"]):
            mesh = charger(fiche)
    return mesh


def charger(fiche):
    chemin = fiche["dossier"] + "/" + fiche["nom"]
    return lib.load_asset(chemin) if lib.does_asset_exist(chemin) else None


# ---------------------------------------------------------------- contrôle

def loin(v, attendu, ecart=ECART):
    return max(abs(v.x - attendu[0]), abs(v.y - attendu[1]), abs(v.z - attendu[2])) > ecart


def prises(mesh, fiche):
    """Points d'accroche des meubles. Ceux que l'import aurait oubliés sont créés."""
    crees = 0
    for nom, pos in fiche.get("prises", {}).items():
        if mesh.find_socket(nom) is None:
            s = unreal.new_object(unreal.StaticMeshSocket, mesh)
            s.set_editor_property("socket_name", nom)
            s.set_editor_property("relative_location", unreal.Vector(*pos))
            mesh.add_socket(s)
            crees += 1
    return crees


def bonne_taille(b, fiche):
    """Unreal agrandit les limites d'un maillage à squelette (x2 en largeur, vers le haut en hauteur) : les deux sont acceptées."""
    c, h = fiche["centre"], fiche["demi_taille"]
    cas = [(c, h)]
    if fiche.get("os"):
        cas.append(((c[0], c[1], c[2] + 0.45 * h[2]), (2 * h[0], 2 * h[1], 1.55 * h[2])))
    return any(not loin(b.origin, x) and not loin(b.box_extent, y) for x, y in cas)


def controler_animation(anim, fiche, donnees):
    if not isinstance(anim, unreal.AnimSequence):
        return ["mauvais type : " + type(anim).__name__]
    e, modele = [], charger(donnees["assets"][fiche["squelette_de"]])
    if abs(anim.get_play_length() - fiche["duree"]) > 0.02:
        e.append("durée %.3f s au lieu de %.3f" % (anim.get_play_length(), fiche["duree"]))
    if modele and anim.get_editor_property("skeleton") != modele.get_editor_property("skeleton"):
        e.append("squelette différent de celui du modèle")
    return e


def controler(mesh, fiche, donnees):
    """Compare l'asset d'Unreal à ce que contient le FBX. Renvoie la liste des écarts."""
    if mesh is None:
        return ["asset absent"]
    if "duree" in fiche:
        return controler_animation(mesh, fiche, donnees)
    e, anime = [], bool(fiche.get("os"))
    if anime != isinstance(mesh, unreal.SkeletalMesh):
        return ["mauvais type : " + type(mesh).__name__]
    b = mesh.get_imported_bounds() if anime else mesh.get_bounds()
    if not bonne_taille(b, fiche):
        e.append("taille ou position : centre %s, demi-taille %s, attendu %s et %s"
                 % (b.origin.to_tuple(), b.box_extent.to_tuple(), fiche["centre"], fiche["demi_taille"]))
    slots = [nom_emplacement(s) for s in mesh.get_editor_property("materials" if anime else "static_materials")]
    manque = [m for m in fiche["emplacements"] if m not in slots]
    if manque:
        e.append("emplacements de matière absents : %s, trouvés : %s" % (manque, slots))
    if anime:
        cles = {str(n) for n in mesh.get_all_morph_target_names()}
        manque = sorted(set(fiche.get("cles", [])) - cles)
        if manque:
            e.append("morph targets absents : %s" % manque)
        sq = unreal.SkeletonModifier() if hasattr(unreal, "SkeletonModifier") else None
        if sq is None:
            absents.add("SkeletonModifier (os non contrôlés)")
        elif sq.set_skeletal_mesh(mesh):
            noms = {str(n) for n in sq.get_all_bone_names()}
            os_ = donnees["squelettes"][fiche["os"]] if isinstance(fiche["os"], str) else fiche["os"]
            attendus = set(os_)
            if noms != attendus:
                e.append("os en trop %s, os absents %s" % (sorted(noms - attendus)[:5], sorted(attendus - noms)[:5]))
            for n in noms & attendus:
                if loin(sq.get_bone_transform(n, True).translation, os_[n]):
                    e.append("os mal placé : " + n)
        if fiche.get("squelette_de"):
            corps = charger(donnees["assets"][fiche["squelette_de"]])
            if corps and mesh.get_editor_property("skeleton") != corps.get_editor_property("skeleton"):
                e.append("squelette différent de celui du corps")
    else:
        sous = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        n = sous.get_convex_collision_count(mesh) + sous.get_simple_collision_count(mesh)
        if n < fiche["collisions"]:
            e.append("collisions : %d au lieu de %d" % (n, fiche["collisions"]))
        if not fiche.get("sans_couleurs") and not sous.has_vertex_colors(mesh):
            e.append("couleurs de sommets absentes")
        for nom, pos in fiche.get("prises", {}).items():
            s = mesh.find_socket(nom)
            if s is None:
                e.append("point d'accroche absent : " + nom)
            elif loin(s.get_editor_property("relative_location"), pos):
                e.append("point d'accroche mal placé : " + nom)
    return e


# ---------------------------------------------------------------- déroulement

def trouver_fichiers(dossier):
    """Les FBX et les textures sont retrouvés par leur nom, quel que soit le rangement."""
    out = {}
    for d, sous, fichiers in os.walk(dossier):
        sous[:] = [x for x in sous if not (x[:1] == "v" and x[1:].isdigit())]  # anciennes versions des persos
        for f in fichiers:
            if f.lower().endswith((".fbx", ".png")):
                out.setdefault(f[:-4], os.path.join(d, f).replace("\\", "/"))
    return out


def corriger_hauts(fbx, bilan):
    """Corrige sur place les hauts que le pantalon traverse sous une veste. Sans effet sur un fichier déjà corrigé."""
    dossier = os.path.join(ICI, "correctif")
    if not os.path.exists(os.path.join(dossier, "hauts_correctif.bin")):
        bilan["hauts_non_corriges"] = "dossier correctif/ absent"
        return
    if dossier not in sys.path:
        sys.path.insert(0, dossier)
    from corriger_hauts import corriger_dossier
    bilan["hauts_corriges"], bilan["hauts_non_corriges"] = 0, []
    for d in sorted({os.path.dirname(c) for n, c in fbx.items() if n.startswith(("SK_Femme_haut_", "SK_Homme_haut_"))}):
        r = corriger_dossier(d, os.path.join(dossier, "hauts_correctif.bin"), lambda message: None)
        bilan["hauts_corriges"] += len(r[0])
        bilan["hauts_non_corriges"] += r[3]
    unreal.log("Astropolis : %d hauts corrigés dans le dossier des FBX" % bilan["hauts_corriges"])


# ---------------------------------------------------------------- pièces meublées

def pieces(donnees, bilan, fournir):
    """Un niveau par pièce, un acteur par meuble. Un niveau qui existe déjà n'est jamais refait."""
    niveaux = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        unreal.log_error("Astropolis : le niveau ouvert n'est pas enregistré. L'enregistrer, puis relancer.")
        return
    bilan["niveaux"], bilan["niveaux_deja_la"] = 0, 0
    with unreal.ScopedSlowTask(len(donnees["pieces"]), "Astropolis : pièces") as barre:
        barre.make_dialog(True)
        for cle, piece in donnees["pieces"].items():
            if barre.should_cancel():
                bilan["arrete_a"] = cle
                break
            barre.enter_progress_frame(1, piece["nom"])
            chemin = RACINE + "/Interieurs/L_" + cle
            if lib.does_asset_exist(chemin):
                bilan["niveaux_deja_la"] += 1
                continue
            try:
                manque = [n for n in sorted({piece["coque"]} | {o["asset"] for o in piece["objets"]}) if not fournir(n)]
                if manque:
                    bilan["defauts"]["L_" + cle] = ["assets absents : %s" % manque]
                    continue
                if not niveaux.new_level(chemin):
                    bilan["defauts"]["L_" + cle] = ["niveau refusé"]
                    continue
                poses = monter(piece, donnees)
                if poses != 1 + len(piece["objets"]):
                    bilan["defauts"]["L_" + cle] = ["%d acteurs posés au lieu de %d" % (poses, 1 + len(piece["objets"]))]
                niveaux.save_current_level()
                bilan["niveaux"] += 1
            except Exception as err:
                bilan["defauts"]["L_" + cle] = ["erreur : %s" % err]
            unreal.SystemLibrary.collect_garbage()


def monter(piece, donnees):
    acteurs, n = unreal.get_editor_subsystem(unreal.EditorActorSubsystem), 0
    for o in [{"asset": piece["coque"], "p": [0, 0, 0], "yaw": 0}] + piece["objets"]:
        fiche = donnees["assets"][o["asset"]]
        a = acteurs.spawn_actor_from_object(charger(fiche), unreal.Vector(*o["p"]), unreal.Rotator(roll=0, pitch=0, yaw=o["yaw"]))
        if a is None:
            continue
        n += 1
        a.set_actor_label(fiche.get("titre") or piece["nom"])
        a.set_folder_path("Meubles" if o["asset"] != piece["coque"] else "Coque")
        coloris = fiche.get("coloris", {}).get(o.get("coloris"))
        if coloris:
            composant = a.get_component_by_class(unreal.MeshComponent)
            for emplacement, cle in coloris["matieres"].items():
                composant.set_material_by_name(emplacement, instance(cle, donnees))
    for i, l in enumerate(piece["lumieres"][:LAMPES]):
        a = acteurs.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*l["p"]))
        a.set_folder_path("Lumieres")
        c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_intensity_units(unreal.LightUnits.LUMENS)
        c.set_intensity(l["lumens"])
        c.set_light_color(unreal.LinearColor(*l["couleur"], 1.0), True)
        c.set_attenuation_radius(600.0)
        c.set_cast_shadows(i < 4)
    return n


def choisir(commande, donnees):
    A = donnees["assets"]
    if commande == "essai":
        return [A[n] for n in donnees["essai"]]
    if commande == "verifier":
        return [a for a in A.values() if lib.does_asset_exist(a["dossier"] + "/" + a["nom"])]
    # les corps d'abord, les animations à la fin : elles ont besoin des squelettes
    return sorted((a for a in A.values() if a["genre"] == commande), key=lambda a: (not a.get("corps"), "duree" in a))


def exposer(faits):
    """Pose les assets de l'essai en ligne dans le niveau ouvert."""
    acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    x = 0.0
    for fiche in faits:
        if "duree" in fiche:
            continue
        demi = max(fiche["demi_taille"][0], 30)
        x += demi
        a = acteurs.spawn_actor_from_object(charger(fiche), unreal.Vector(x, 0, 0))
        if a:
            a.set_folder_path("Astropolis_essai")
        x += demi + 40


def lancer(commande, dossier, reglages):
    with open(os.path.join(ICI, "donnees_unreal.json"), encoding="utf-8") as f:
        donnees = json.load(f)
    bilan = {"commande": commande, "unreal": unreal.SystemLibrary.get_engine_version(), "importes": 0, "deja_la": 0,
             "sans_defaut": 0, "prises_creees": 0, "fbx_introuvables": [], "defauts": {}}
    ancien, refaire, lod = ("ancien" in reglages), ("refaire" in reglages), ("lod" in reglages)
    if commande == "coloris":
        cles = sorted(donnees["matieres"])
        with unreal.ScopedSlowTask(len(cles), "Astropolis : coloris") as barre:
            barre.make_dialog(True)
            for c in cles:
                if barre.should_cancel():
                    break
                barre.enter_progress_frame(1, c)
                instance(c, donnees)
        bilan["matieres"] = len(_instances)
        return finir(bilan)

    liste = choisir(commande, donnees)
    fbx = trouver_fichiers(dossier) if commande != "verifier" else {}
    _fichiers.update(fbx)
    if commande != "verifier" and not fbx:
        unreal.log_error("Astropolis : aucun FBX dans « %s »" % dossier)
        return None
    if commande in ("essai", "habits"):
        corriger_hauts(fbx, bilan)
    sl = unreal.SystemLibrary
    avant = sl.get_console_variable_bool_value(CVAR)
    sl.execute_console_command(None, "%s %d" % (CVAR, 0 if ancien else 1))
    faits = []
    try:
        with unreal.ScopedSlowTask(len(liste), "Astropolis : " + commande) as barre:
            barre.make_dialog(True)
            for i, fiche in enumerate(liste):
                if barre.should_cancel():
                    bilan["arrete_a"] = fiche["nom"]
                    break
                barre.enter_progress_frame(1, fiche["nom"])
                try:
                    defauts = traiter(fiche, fbx, commande, donnees, bilan, ancien, refaire, lod)
                except Exception as err:
                    defauts = ["erreur : %s" % err]
                if defauts:
                    bilan["defauts"][fiche["nom"]] = defauts
                else:
                    bilan["sans_defaut"] += 1
                if charger(fiche):
                    faits.append(fiche)
                if i % PAQUET == PAQUET - 1:
                    sl.collect_garbage()
        if commande == "interieurs" and "arrete_a" not in bilan:
            def fournir(nom):
                fiche = donnees["assets"][nom]
                if charger(fiche) is None:
                    defauts = traiter(fiche, fbx, commande, donnees, bilan, ancien, False, lod)
                    if defauts:
                        bilan["defauts"][nom] = defauts
                return charger(fiche) is not None
            pieces(donnees, bilan, fournir)
    finally:
        sl.execute_console_command(None, "%s %d" % (CVAR, 1 if avant else 0))
    if commande == "essai":
        exposer(faits)
    return finir(bilan)


def empreinte(chemin):
    h = hashlib.md5()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def traiter(fiche, fbx, commande, donnees, bilan, ancien, refaire, lod):
    mesh = charger(fiche)
    trace = empreinte(fbx[fiche["nom"]]) if fiche["nom"] in fbx else ""
    if mesh and trace and not refaire and lib.get_metadata_tag(mesh, TRACE) != trace:
        refaire = True
        bilan["fbx_changes"] = bilan.get("fbx_changes", 0) + 1
    if commande != "verifier" and (mesh is None or refaire):
        if fiche["nom"] not in fbx:
            bilan["fbx_introuvables"].append(fiche["nom"])
            return ["FBX introuvable"]
        squelette = None
        if fiche.get("squelette_de"):
            corps = charger(donnees["assets"][fiche["squelette_de"]])
            if corps is None:
                return ["%s à importer d'abord" % fiche["squelette_de"]]
            squelette = corps.get_editor_property("skeleton")
        mesh = importer(fiche, fbx[fiche["nom"]], squelette, ancien, refaire)
        if mesh is None:
            return ["import refusé, voir le journal"]
        bilan["importes"] += 1
        inconnus = [] if "duree" in fiche else habiller(mesh, fiche, donnees)
        for t in fiche.get("pages", []):
            importer_texture(t, fiche["dossier"] + "/Textures")
        if isinstance(mesh, unreal.StaticMesh):
            bilan["prises_creees"] += prises(mesh, fiche)
        elif lod and fiche["genre"] in ("habits", "persos"):
            unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).regenerate_lod(mesh, 3)
        lib.set_metadata_tag(mesh, TRACE, trace)
        if not isinstance(mesh, unreal.StaticMesh):  # un premier import crée ou complète aussi le squelette
            lib.save_loaded_asset(mesh.get_editor_property("skeleton"))
        lib.save_loaded_asset(mesh)
        return controler(mesh, fiche, donnees) + (["matière inconnue : %s" % inconnus] if inconnus else [])
    if commande != "verifier":
        bilan["deja_la"] += 1
    return controler(mesh, fiche, donnees)


def finir(bilan):
    bilan["reglages_absents"] = sorted(absents)
    dossier = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Astropolis")
    os.makedirs(dossier, exist_ok=True)
    chemin = os.path.join(dossier, "bilan_%s.json" % bilan["commande"])
    with open(chemin, "w", encoding="utf-8") as f:
        json.dump(bilan, f, ensure_ascii=False, indent=1)
    dire = unreal.log_warning if bilan["defauts"] or absents or bilan.get("hauts_non_corriges") else unreal.log
    dire("Astropolis, %s : %d importés, %d déjà là, %d sans défaut, %d avec défaut. Bilan : %s" % (
        bilan["commande"], bilan["importes"], bilan["deja_la"], bilan["sans_defaut"], len(bilan["defauts"]), chemin))
    for nom, d in list(bilan["defauts"].items())[:20]:
        unreal.log_warning("  %s : %s" % (nom, " ; ".join(d)))
    return bilan


def principal(arguments):
    if not arguments or arguments[0] not in COMMANDES:
        unreal.log_error("Astropolis : commande attendue, une parmi " + ", ".join(COMMANDES))
        return None
    commande = arguments[0]
    if commande == "stable":
        bilans = {}
        for c in STABLE:
            bilans[c] = principal([c] + arguments[1:])
            if bilans[c] is None or "arrete_a" in bilans[c]:
                break
        return bilans
    dossier = arguments[1] if len(arguments) > 1 else os.path.dirname(ICI)
    return lancer(commande, dossier, arguments[2:])


if __name__ == "__main__":
    principal(sys.argv[1:])

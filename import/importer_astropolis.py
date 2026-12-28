# -*- coding: utf-8 -*-
"""Astropolis : importe les habits, les meubles, les objets d'extérieur, les portes, les livres, les produits, les aliments, les animaux, la végétation et les persos dans Unreal Engine 5.9, puis contrôle chaque asset.

Dans Unreal, barre de commande en bas (mode « Cmd ») :
    py "C:/chemin/unreal/importer_astropolis.py" essai "C:/chemin/des/fbx"

Commandes :
    essai      57 assets pris dans chaque sorte, posés en ligne dans le niveau ouvert. À lancer en premier.
    stable     tout, à la suite, des habits aux pièces meublées. Enregistrer d'abord le niveau ouvert.

Ou une sorte à la fois, dans cet ordre :
    habits     les deux corps et tous les habits
    meubles    tous les meubles et appareils
    exterieur  tous les objets de rue
    portes     les portes et leurs animations
    livres     les livres, leurs animations et leurs pages
    produits   les articles des magasins, avec toutes leurs étiquettes
    aliments   la nourriture et les boissons
    animaux    les animaux, leurs robes et leurs animations
    vegetation arbres, buissons, fleurs, champignons et rochers
    interieurs les pièces meublées, une par niveau (importe aussi les meubles qui leur manquent)
    persos     les deux persos complets, avec leurs textures
    coloris    les matières de tous les autres coloris des assets déjà importés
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
STABLE = ("habits", "persos", "meubles", "exterieur", "portes", "livres", "produits", "aliments", "animaux", "vegetation", "interieurs", "coloris")
COMMANDES = ("essai", "stable", "habits", "meubles", "exterieur", "portes", "livres", "produits", "aliments", "animaux", "vegetation", "interieurs", "persos", "coloris", "verifier")
TRACE = "AstropolisFbx"  # empreinte du FBX, gardée sur l'asset pour voir s'il a changé
CVAR = "Interchange.FeatureFlags.Import.FBX"
ECART = 0.5  # cm, écart accepté sur les tailles et les positions
VERSION_PIECES = 1  # à augmenter quand la façon de monter une pièce change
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

def matiere_mere(nom, orm=None):
    """Couleur x ombrage des sommets, avec rugosité, métal, lumière et opacité réglables. Une variante a une texture.

    M_Astro_Produit : texture x ombrage des sommets, relief et ORM (occlusion, rugosité, métal). « orm » est une première texture ORM,
    car Unreal refuse une matière dont la texture de départ n'a pas le bon type.
    """
    transparente = nom.startswith("M_Astro_Verre")
    chemin = MATIERES + "/" + nom
    if lib.does_asset_exist(chemin):
        return lib.load_asset(chemin)
    m = unreal.AssetToolsHelpers.get_asset_tools().create_asset(nom, MATIERES, unreal.Material, unreal.MaterialFactoryNew())
    regler(m, True, "two_sided")
    if nom.startswith("M_Astro_Vegetal"):
        return finir_mere(m, nom, brancher_vegetal(m, nom, orm))
    if nom in ("M_Astro_Produit", "M_Astro_Interieur"):
        return finir_mere(m, nom, (brancher_produit if nom == "M_Astro_Produit" else brancher_interieur)(m, orm))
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
        opacite = scalaire("Opacite", 0.3, 380)
        if nom == "M_Astro_Verre_Reflet":  # boissons et bocaux : les bords, vus de biais, sont plus opaques et plus brillants
            bord = noeud(unreal.MaterialExpressionLinearInterpolate, -220, 420)
            ok += [mel.connect_material_expressions(opacite, "", bord, "A"),
                   mel.connect_material_expressions(scalaire("OpaciteBord", 0.75, 460), "", bord, "B"),
                   mel.connect_material_expressions(noeud(unreal.MaterialExpressionFresnel, -700, 540, exponent=4.0, base_reflect_fraction=0.02), "", bord, "Alpha")]
            opacite = bord
        ok.append(mel.connect_material_property(opacite, "", P.MP_OPACITY))
    return finir_mere(m, nom, ok)


def parametre_texture(m, nom, y, sorte, depart=None):
    n = mel.create_material_expression(m, unreal.MaterialExpressionTextureSampleParameter2D, -700, y)
    regler(n, nom, "parameter_name")
    if depart:
        regler(n, depart, "texture")
    regler(n, sorte, "sampler_type")
    return n


def brancher_interieur(m, orm):
    """Couleur x gain x texture neutre x ombrage des sommets ; rugosité décalée par le vert de l'ORM."""
    T, P, ok = unreal.MaterialSamplerType, unreal.MaterialProperty, []

    def scalaire(nom, valeur, y):
        n = mel.create_material_expression(m, unreal.MaterialExpressionScalarParameter, -700, y)
        regler(n, nom, "parameter_name")
        regler(n, valeur, "default_value")
        return n

    def calcul(classe, a, sortie_a, b, sortie_b, x, y):
        n = mel.create_material_expression(m, classe, x, y)
        ok.append(mel.connect_material_expressions(a, sortie_a, n, "A"))
        ok.append(mel.connect_material_expressions(b, sortie_b, n, "B"))
        return n

    fois, plus = unreal.MaterialExpressionMultiply, unreal.MaterialExpressionAdd
    couleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, -600)
    regler(couleur, "Couleur", "parameter_name")
    regler(couleur, unreal.LinearColor(1, 1, 1, 1), "default_value")
    ombre = mel.create_material_expression(m, unreal.MaterialExpressionLinearInterpolate, -450, -150)
    regler(ombre, 1.0, "const_b")
    sommets = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -700, -100)
    ok += [mel.connect_material_expressions(scalaire("OmbreMin", 0.45, 60), "", ombre, "A"),
           mel.connect_material_expressions(sommets, "R", ombre, "Alpha")]
    image = parametre_texture(m, "Texture", -350, T.SAMPLERTYPE_COLOR)
    canaux = parametre_texture(m, "Orm", 250, T.SAMPLERTYPE_MASKS, orm)
    relief = parametre_texture(m, "Normale", 500, T.SAMPLERTYPE_NORMAL, lib.load_asset("/Engine/EngineMaterials/DefaultNormal"))
    base = calcul(fois, calcul(fois, couleur, "", image, "RGB", -450, -500), "", scalaire("Gain", 2.0, 0), "", -300, -500)
    base = calcul(fois, base, "", ombre, "", -150, -400)
    # le décalage est rangé dans le paramètre : Rugosite = rugosité voulue - 0,5
    brillance = calcul(plus, scalaire("Rugosite", 0.0, 150), "", canaux, "G", -300, 200)
    lueur = calcul(fois, base, "", scalaire("Lumiere", 0.0, 400), "", 0, 350)
    return ok + [mel.connect_material_property(base, "", P.MP_BASE_COLOR),
                 mel.connect_material_property(brillance, "", P.MP_ROUGHNESS),
                 mel.connect_material_property(scalaire("Metal", 0.0, 330), "", P.MP_METALLIC),
                 mel.connect_material_property(lueur, "", P.MP_EMISSIVE_COLOR),
                 mel.connect_material_property(relief, "RGB", P.MP_NORMAL)]


def brancher_produit(m, orm):
    T, P = unreal.MaterialSamplerType, unreal.MaterialProperty
    couleur = mel.create_material_expression(m, unreal.MaterialExpressionVectorParameter, -700, -600)
    regler(couleur, "Couleur", "parameter_name")
    regler(couleur, unreal.LinearColor(1, 1, 1, 1), "default_value")
    teinte = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -350, -450)
    ombre = mel.create_material_expression(m, unreal.MaterialExpressionMultiply, -150, -450)
    sommets = mel.create_material_expression(m, unreal.MaterialExpressionVertexColor, -350, -250)  # blanc si le maillage n'en a pas
    canaux = parametre_texture(m, "Orm", 0, T.SAMPLERTYPE_MASKS, orm)
    relief = parametre_texture(m, "Normale", 300, T.SAMPLERTYPE_NORMAL, lib.load_asset("/Engine/EngineMaterials/DefaultNormal"))
    return [
        mel.connect_material_expressions(parametre_texture(m, "Texture", -300, T.SAMPLERTYPE_COLOR), "RGB", teinte, "A"),
        mel.connect_material_expressions(couleur, "", teinte, "B"),
        mel.connect_material_expressions(teinte, "", ombre, "A"),
        mel.connect_material_expressions(sommets, "", ombre, "B"),
        mel.connect_material_property(ombre, "", P.MP_BASE_COLOR),
        mel.connect_material_property(canaux, "R", P.MP_AMBIENT_OCCLUSION),
        mel.connect_material_property(canaux, "G", P.MP_ROUGHNESS),
        mel.connect_material_property(canaux, "B", P.MP_METALLIC),
        mel.connect_material_property(relief, "RGB", P.MP_NORMAL),
    ]


def brancher_vegetal(m, nom, orm):
    """Écorces, feuillages et mousses, avec le vent.

    M_Astro_Vegetal : opaque, avec ORM. M_Astro_Vegetal_Feuille : masquée, lumière à travers la feuille.
    M_Astro_Vegetal_Coque : mousse et neige, l'alpha des sommets adoucit le bord.
    Couleurs de sommets : R ombrage, G décalage du vent, B souplesse (0 au pied, 1 au bout), A bord des mousses.
    """
    T, P, ok = unreal.MaterialSamplerType, unreal.MaterialProperty, []
    feuille, masquee = nom.endswith("_Feuille"), nom != "M_Astro_Vegetal"
    if masquee:
        regler(m, unreal.BlendMode.BLEND_MASKED, "blend_mode")
        regler(m, 0.4, "opacity_mask_clip_value")
    if feuille:
        regler(m, unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, "shading_model")
    regler(m, masquee, "two_sided")

    def noeud(classe, x, y, **reglages):
        n = mel.create_material_expression(m, getattr(unreal, "MaterialExpression" + classe), x, y)
        for k, v in reglages.items():
            regler(n, v, k)
        return n

    def scalaire(nom_, valeur, y):
        return noeud("ScalarParameter", -1300, y, parameter_name=nom_, default_value=valeur)

    def relier(a, sortie, b, entree):
        ok.append(mel.connect_material_expressions(a, sortie, b, entree))

    def calcul(classe, a, sortie_a, b, sortie_b, x, y):
        """b : un nœud, ou un nombre pour une constante"""
        n = noeud(classe, x, y)
        relier(a, sortie_a, n, "A")
        if isinstance(b, (int, float)):
            regler(n, float(b), "const_b")
        else:
            relier(b, sortie_b, n, "B")
        return n

    def sortie(n, s, propriete):
        ok.append(mel.connect_material_property(n, s, propriete))

    couleur = noeud("VectorParameter", -1300, -800, parameter_name="Couleur", default_value=unreal.LinearColor(1, 1, 1, 1))
    image = parametre_texture(m, "Texture", -550, T.SAMPLERTYPE_COLOR)
    relief = parametre_texture(m, "Normale", 500, T.SAMPLERTYPE_NORMAL, lib.load_asset("/Engine/EngineMaterials/DefaultNormal"))
    sommets = noeud("VertexColor", -1300, -250)

    # couleur : texture x coloris x ombrage x petit écart d'une instance à l'autre
    ombre = noeud("LinearInterpolate", -900, -300, const_b=1.0)
    relier(scalaire("OmbreMin", 0.25, -120), "", ombre, "A")
    relier(sommets, "R", ombre, "Alpha")
    hasard = calcul("Subtract", noeud("PerInstanceRandom", -1300, -1000), "", 0.5, "", -1100, -1000)
    ecart = calcul("Add", calcul("Multiply", hasard, "", scalaire("Variation", 0.25, -900), "", -950, -1000), "", 1.0, "", -800, -1000)
    base = calcul("Multiply", image, "RGB", couleur, "", -600, -600)
    base = calcul("Multiply", base, "", ombre, "", -450, -500)
    base = calcul("Multiply", base, "", ecart, "", -300, -500)
    sortie(base, "", P.MP_BASE_COLOR)
    sortie(relief, "RGB", P.MP_NORMAL)
    sortie(calcul("Multiply", base, "", scalaire("Lumiere", 0.0, 60), "", -150, 60), "", P.MP_EMISSIVE_COLOR)
    if masquee:
        sortie(scalaire("Rugosite", 0.7, 140), "", P.MP_ROUGHNESS)
        sortie(sommets, "R", P.MP_AMBIENT_OCCLUSION)
        sortie(calcul("Multiply", image, "A", sommets, "A", -600, 250), "", P.MP_OPACITY_MASK)
    else:
        canaux = parametre_texture(m, "Orm", 250, T.SAMPLERTYPE_MASKS, orm)
        # comme M_Astro_Interieur : Rugosite = rugosité voulue - 0,5
        sortie(calcul("Add", canaux, "G", scalaire("Rugosite", 0.0, 140), "", -300, 200), "", P.MP_ROUGHNESS)
        sortie(calcul("Multiply", canaux, "R", sommets, "R", -300, 330), "", P.MP_AMBIENT_OCCLUSION)
    if feuille:
        sortie(calcul("Multiply", base, "", scalaire("Translucide", 0.4, 220), "", -150, 200), "", P.MP_SUBSURFACE_COLOR)

    # vent : une houle lente qui traverse la forêt et un frisson rapide, tous deux nuls au pied de la plante
    lieu = noeud("WorldPosition", -1300, 800)
    if hasattr(unreal, "WorldPositionIncludedOffsets"):
        regler(lieu, unreal.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS, "world_position_shader_offset")
    onde = calcul("DotProduct", lieu, "", noeud("Constant3Vector", -1300, 900, constant=unreal.LinearColor(0.0025, 0.0016, 0, 0)), "", -1100, 800)
    temps = calcul("Multiply", noeud("Time", -1300, 1000), "", scalaire("VentVitesse", 1.0, 1080), "", -1100, 1000)
    phase = calcul("Add", onde, "", calcul("Multiply", sommets, "G", 6.283, "", -1100, 1150), "", -950, 900)

    def vague(vitesse, frequence, direction, y):
        t = calcul("Multiply", temps, "", vitesse, "", -900, y)
        s = noeud("Sine", -600, y, period=6.283185)
        relier(calcul("Add", t, "", calcul("Multiply", phase, "", frequence, "", -900, y + 90), "", -750, y), "", s, "")
        return calcul("Multiply", noeud("Constant3Vector", -600, y + 90, constant=unreal.LinearColor(*direction, 0)), "", s, "", -450, y)

    houle = calcul("Add", vague(1.3, 1.0, (1.0, 0.55, -0.12), 850), "", vague(4.3, 3.0, (0.12, -0.18, 0.2), 1100), "", -300, 950)
    force = calcul("Multiply", sommets, "B", scalaire("Vent", 0.0, 1250), "", -450, 1300)
    sortie(calcul("Multiply", houle, "", force, "", -150, 1000), "", P.MP_WORLD_POSITION_OFFSET)
    return ok


def finir_mere(m, nom, ok):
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


_meres, _instances, _fichiers, _textures = {}, {}, {}, {}


def importer_texture(nom, dossier, sorte=None):
    """« sorte » : orm ou normale, des données et non des couleurs. Une image qui a changé est réimporté."""
    chemin = dossier + "/" + nom
    if chemin in _textures:
        return _textures[chemin]
    trace = empreinte(_fichiers[nom]) if nom in _fichiers else ""
    existe = lib.does_asset_exist(chemin)
    if not existe or trace and lib.get_metadata_tag(lib.load_asset(chemin), TRACE) != trace:
        if nom not in _fichiers:
            raise RuntimeError("texture %s introuvable" % nom)
        t = unreal.AssetImportTask()
        for champ, v in (("filename", _fichiers[nom]), ("destination_path", dossier), ("automated", True),
                         ("replace_existing", existe), ("save", False)):
            regler(t, v, champ)
        unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([t])
        image = lib.load_asset(chemin)
        if image is None:
            raise RuntimeError("texture %s refusée" % nom)
        if sorte:
            C = unreal.TextureCompressionSettings
            regler(image, C.TC_NORMALMAP if sorte == "normale" else C.TC_MASKS, "compression_settings")
            regler(image, False, "srgb")
            regler(image, sorte == "normale", "flip_green_channel")  # nos reliefs ont le vert vers le haut, Unreal vers le bas
        lib.set_metadata_tag(image, TRACE, trace)
        lib.save_loaded_asset(image)
    _textures[chemin] = lib.load_asset(chemin)
    return _textures[chemin]


def instance(cle, donnees):
    """Une matière par couleur et par aspect, partagée entre tous les assets."""
    if cle in _instances:
        return _instances[cle]
    v = donnees["matieres"][cle]
    images = {champ: importer_texture(v[champ], v["dossier"], None if champ == "texture" else champ)
              for champ in ("texture", "orm", "normale") if v.get(champ)}
    chemin = MATIERES + "/Couleurs/" + cle
    mi = lib.load_asset(chemin) if lib.does_asset_exist(chemin) else None
    trace = hashlib.md5(json.dumps(v, sort_keys=True).encode()).hexdigest()
    ancienne = lib.get_metadata_tag(mi, TRACE) if mi else ""
    # une couleur dont la fiche a changé est remise à jour ; sans empreinte (premières versions du script), seuls les intérieurs ont changé
    if mi is None or (ancienne != trace if ancienne else cle.startswith("MI_interieur_")):
        mere = v["mere"] if v.get("mere") else "M_Astro_Produit" if v.get("orm") else "M_Astro_Page" if v.get("page") else "M_Astro_Texture" if v.get("texture") else "M_Astro_Verre" if v["opacite"] < 1 else "M_Astro"
        if mere not in _meres:
            _meres[mere] = matiere_mere(mere, images.get("orm"))
        mi = mi or unreal.AssetToolsHelpers.get_asset_tools().create_asset(
            cle, MATIERES + "/Couleurs", unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
        mel.set_material_instance_parent(mi, _meres[mere])
        mel.set_material_instance_vector_parameter_value(mi, "Couleur", unreal.LinearColor(*v["couleur"], 1.0))
        for nom, champ in () if mere == "M_Astro_Produit" else (
                ("Rugosite", "rugosite"), ("Metal", "metal"), ("Lumiere", "lumiere"), ("OmbreMin", "ombre_min"), ("Gain", "gain")):
            if champ in v:
                mel.set_material_instance_scalar_parameter_value(mi, nom, v[champ])
        for nom, valeur in v.get("reglages", {}).items():
            mel.set_material_instance_scalar_parameter_value(mi, nom, valeur)
        if v["opacite"] < 1:
            mel.set_material_instance_scalar_parameter_value(mi, "Opacite", v["opacite"])
        for champ, image in images.items():
            nom = "Page" if v.get("page") else champ.capitalize()
            mel.set_material_instance_texture_parameter_value(mi, nom, image)
        mel.update_material_instance(mi)
        lib.set_metadata_tag(mi, TRACE, trace)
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
    regler(c, True, "import_lods")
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
        regler(d, True, "import_mesh_lods")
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
                e.append("squelette différent de celui de " + fiche["squelette_de"])
    else:
        sous = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
        n = sous.get_convex_collision_count(mesh) + sous.get_simple_collision_count(mesh)
        niveaux = sous.get_lod_count(mesh)
        if niveaux < len(fiche.get("tailles_lod", [])):
            e.append("niveaux de détail : %d au lieu de %d" % (niveaux, len(fiche["tailles_lod"])))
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
            if f.lower().endswith((".fbx", ".png", ".jpg")):
                out.setdefault(os.path.splitext(f)[0], os.path.join(d, f).replace("\\", "/"))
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
    """Un niveau par pièce, un acteur par meuble.

    Un niveau dont le plan a changé est refait, sauf s'il a été modifié à la main : il est alors laissé et signalé.
    """
    carnet = os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_saved_dir()), "Astropolis", "niveaux.json")
    contenu = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_content_dir())
    connus = {}
    if os.path.exists(carnet):
        with open(carnet, encoding="utf-8") as f:
            connus = json.load(f)
    bilan["niveaux_refaits"], bilan["niveaux_modifies_a_la_main"] = 0, []
    niveaux = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    bilan["niveaux"], bilan["niveaux_deja_la"] = 0, 0
    with unreal.ScopedSlowTask(len(donnees["pieces"]), "Astropolis : pièces") as barre:
        barre.make_dialog(True)
        for cle, piece in donnees["pieces"].items():
            if barre.should_cancel():
                bilan["arrete_a"] = cle
                break
            barre.enter_progress_frame(1, piece["nom"])
            chemin = RACINE + "/Interieurs/L_" + cle
            fichier = os.path.join(contenu, "Astropolis", "Interieurs", "L_%s.umap" % cle)
            plan = hashlib.md5(json.dumps([piece, VERSION_PIECES], sort_keys=True).encode()).hexdigest()
            existe, note = lib.does_asset_exist(chemin), connus.get(cle, {})
            if existe and note.get("plan") == plan:
                bilan["niveaux_deja_la"] += 1
                continue
            if existe and (not os.path.exists(fichier) or note.get("umap") != empreinte(fichier)):
                bilan["niveaux_modifies_a_la_main"].append("L_" + cle)
                continue
            try:
                manque = [n for n in sorted({piece["coque"]} | {o["asset"] for o in piece["objets"] + piece["rangees"]}) if not fournir(n)]
                if manque:
                    bilan["defauts"]["L_" + cle] = ["assets absents : %s" % manque]
                    continue
                if not (niveaux.load_level(chemin) if existe else niveaux.new_level(chemin)):
                    bilan["defauts"]["L_" + cle] = ["niveau refusé"]
                    continue
                if existe:
                    vider()
                    bilan["niveaux_refaits"] += 1
                poses = monter(piece, donnees)
                rangs = ranger(piece, donnees)
                attendus = sum(len(r["poses"]) for r in piece["rangees"])
                bilan["instances"] = bilan.get("instances", 0) + rangs
                if rangs != attendus:
                    bilan["defauts"]["L_" + cle] = ["%d livres ou articles posés au lieu de %d" % (rangs, attendus)]
                if poses != 1 + len(piece["objets"]):
                    bilan["defauts"]["L_" + cle] = ["%d acteurs posés au lieu de %d" % (poses, 1 + len(piece["objets"]))]
                niveaux.save_current_level()
                if os.path.exists(fichier) and "L_" + cle not in bilan["defauts"]:
                    connus[cle] = {"plan": plan, "umap": empreinte(fichier)}
                    os.makedirs(os.path.dirname(carnet), exist_ok=True)
                    with open(carnet, "w", encoding="utf-8") as f:
                        json.dump(connus, f)
                bilan["niveaux"] += 1
            except Exception as err:
                bilan["defauts"]["L_" + cle] = ["erreur : %s" % err]
            unreal.SystemLibrary.collect_garbage()


def vider():
    """Retire du niveau ouvert ce que le script y avait posé."""
    acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    for a in acteurs.get_all_level_actors():
        if str(a.get_folder_path()) in ("Meubles", "Coque", "Lumieres", "Rayons", "Ciel"):
            acteurs.destroy_actor(a)


def eclairer_dehors(nuit):
    """Ciel et soleil derrière les fenêtres, ou lueur de lune."""
    acteurs = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
    soleil = acteurs.spawn_actor_from_class(unreal.DirectionalLight, unreal.Vector(0, 0, 1000), unreal.Rotator(roll=0, pitch=-35, yaw=-65))
    c = soleil.get_component_by_class(unreal.DirectionalLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_intensity(0.1 if nuit else 6.0)
    c.set_light_color(unreal.LinearColor(0.55, 0.7, 1, 1) if nuit else unreal.LinearColor(1, 0.95, 0.86, 1), True)
    c.set_atmosphere_sun_light(True)
    ciel = acteurs.spawn_actor_from_class(unreal.SkyLight, unreal.Vector(0, 0, 1000))
    c = ciel.get_component_by_class(unreal.SkyLightComponent)
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_real_time_capture(True)
    for a in (soleil, ciel, acteurs.spawn_actor_from_class(unreal.SkyAtmosphere, unreal.Vector(0, 0, 0))):
        a.set_folder_path("Ciel")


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
    for i, l in enumerate(piece["lumieres"]):
        a = acteurs.spawn_actor_from_class(unreal.PointLight, unreal.Vector(*l["p"]))
        a.set_folder_path("Lumieres")
        c = a.get_component_by_class(unreal.PointLightComponent)
        c.set_mobility(unreal.ComponentMobility.MOVABLE)
        c.set_intensity_units(unreal.LightUnits.LUMENS)
        c.set_intensity(l["lumens"])
        c.set_light_color(unreal.LinearColor(*l["couleur"], 1.0), True)
        c.set_attenuation_radius(l["rayon"])
        c.set_cast_shadows(i < 6)  # les plus fortes seulement
    eclairer_dehors(piece["ambiance"] == "nuit")
    return n


def ranger(piece, donnees):
    """Livres et articles en rayon : un composant d'instances par modèle et par étiquette, au lieu de milliers d'acteurs."""
    if not piece["rangees"]:
        return 0
    acteur = unreal.get_editor_subsystem(unreal.EditorActorSubsystem).spawn_actor_from_class(unreal.StaticMeshActor, unreal.Vector(0, 0, 0))
    acteur.set_actor_label("Articles en rayon")
    acteur.set_folder_path("Rayons")
    objets, F, n = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem), unreal.SubobjectDataBlueprintFunctionLibrary, 0
    parent = objets.k2_gather_subobject_data_for_instance(acteur)[0]
    for r in piece["rangees"]:
        fiche = donnees["assets"][r["asset"]]
        reglages = unreal.AddNewSubobjectParams()
        regler(reglages, parent, "parent_handle")
        regler(reglages, unreal.HierarchicalInstancedStaticMeshComponent, "new_class")
        nouveau, refus = objets.add_new_subobject(reglages)
        c = F.get_associated_object(objets.k2_find_subobject_data_from_handle(nouveau))
        if c is None:
            raise RuntimeError("composant d'instances refusé : %s" % refus)
        c.set_mobility(unreal.ComponentMobility.STATIC)
        c.set_static_mesh(charger(fiche))
        for emplacement, cle in fiche.get("coloris", {}).get(r["coloris"], {"matieres": {}})["matieres"].items():
            c.set_material_by_name(emplacement, instance(cle, donnees))
        c.add_instances([unreal.Transform(unreal.Vector(x, y, z), unreal.Rotator(roll=0, pitch=pitch, yaw=yaw)) for x, y, z, yaw, pitch in r["poses"]],
                        False, True)
        n += c.get_instance_count()
    return n


def choisir(commande, donnees):
    A = donnees["assets"]
    if commande == "essai":
        return [A[n] for n in donnees["essai"]]
    if commande == "verifier":
        return [a for a in A.values() if lib.does_asset_exist(a["dossier"] + "/" + a["nom"])]
    # les corps et les modèles qui créent un squelette d'abord, les animations à la fin : elles ont besoin des squelettes
    return sorted((a for a in A.values() if a["genre"] == commande), key=lambda a: (not a.get("corps"), "duree" in a, "squelette_de" in a))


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
        _fichiers.update(trouver_fichiers(dossier))
        cles = sorted({c for a in choisir("verifier", donnees) for v in [a, *a.get("coloris", {}).values()] for c in v.get("matieres", {}).values()})
        with unreal.ScopedSlowTask(len(cles), "Astropolis : coloris") as barre:
            barre.make_dialog(True)
            for c in cles:
                if barre.should_cancel():
                    break
                barre.enter_progress_frame(1, c)
                try:
                    instance(c, donnees)
                except Exception as err:
                    bilan["defauts"][c] = ["erreur : %s" % err]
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


def alleger(mesh, fiche):
    """Niveaux de détail des petits objets posés en grand nombre."""
    if fiche["triangles"] < 500:
        return
    o = unreal.StaticMeshReductionOptions()
    regler(o, False, "auto_compute_lod_screen_size")
    niveaux = []
    for part, ecran in ((1.0, 1.0), (0.4, 0.15), (0.12, 0.05), (0.04, 0.02))[:fiche["lods"]]:
        r = unreal.StaticMeshReductionSettings()
        regler(r, part, "percent_triangles")
        regler(r, ecran, "screen_size")
        niveaux.append(r)
    regler(o, niveaux, "reduction_settings")
    if unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lods(mesh, o) < fiche["lods"]:
        unreal.log_warning("Astropolis : niveaux de détail refusés pour " + fiche["nom"])


def empreinte(*chemins):
    h = hashlib.md5()
    for chemin in chemins:
        with open(chemin, "rb") as f:
            for bloc in iter(lambda: f.read(1 << 20), b""):
                h.update(bloc)
    return h.hexdigest()


def traiter(fiche, fbx, commande, donnees, bilan, ancien, refaire, lod):
    mesh = charger(fiche)
    trace = empreinte(*(fbx[n] for n in [fiche["nom"], *fiche.get("fbx_lods", [])] if n in fbx)) if fiche["nom"] in fbx else ""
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
        niveaux = []
        for i, n in enumerate(fiche.get("fbx_lods", []), 1):  # niveaux de détail faits à la main, en fichiers séparés
            if n not in fbx:
                niveaux.append("niveau de détail introuvable : " + n)
            elif unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).import_lod(mesh, i, fbx[n]) != i:
                niveaux.append("niveau de détail refusé : " + n)
        inconnus = [] if "duree" in fiche else habiller(mesh, fiche, donnees)
        for v in fiche.get("coloris", {}).values() if fiche["genre"] in ("produits", "aliments", "animaux", "vegetation") else ():
            for c in v["matieres"].values():
                instance(c, donnees)
        for t in fiche.get("pages", []):
            importer_texture(t, fiche["dossier"] + "/Textures")
        if isinstance(mesh, unreal.StaticMesh):
            bilan["prises_creees"] += prises(mesh, fiche)
        if fiche.get("tailles_lod"):  # niveaux de détail contenus dans le FBX
            unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem).set_lod_screen_sizes(mesh, fiche["tailles_lod"])
        if isinstance(mesh, unreal.StaticMesh) and fiche.get("lods"):
            alleger(mesh, fiche)
        elif lod and fiche["genre"] in ("habits", "persos"):
            unreal.get_editor_subsystem(unreal.SkeletalMeshEditorSubsystem).regenerate_lod(mesh, 3)
        lib.set_metadata_tag(mesh, TRACE, trace)
        if not isinstance(mesh, unreal.StaticMesh):  # un premier import crée ou complète aussi le squelette
            lib.save_loaded_asset(mesh.get_editor_property("skeleton"))
        lib.save_loaded_asset(mesh)
        return controler(mesh, fiche, donnees) + niveaux + (["matière inconnue : %s" % inconnus] if inconnus else [])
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
    if bilan.get("niveaux_modifies_a_la_main"):
        unreal.log_warning("Astropolis : niveaux déjà là et laissés tels quels (les supprimer pour avoir la nouvelle version) : " +
                           ", ".join(bilan["niveaux_modifies_a_la_main"]))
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
    if commande in ("stable", "interieurs") and unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages():
        # les pièces ouvrent de nouveaux niveaux : ne rien perdre de celui qui est ouvert
        unreal.log_error("Astropolis : le niveau ouvert n'est pas enregistré. L'enregistrer, puis relancer.")
        return None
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

"""Matières de la végétation pour Unreal : à ranger dans importer_astropolis.py, à côté de brancher_produit.

Trois matières mères, un seul branchement :
  M_Astro_Vegetal          opaque (écorces, roches, tiges, fruits, champignons) ; ORM obligatoire quand la texture en a un
  M_Astro_Vegetal_Feuille  masquée, « Two Sided Foliage », lumière à travers la feuille
  M_Astro_Vegetal_Coque    masquée, mousse et neige : l'alpha des sommets adoucit le bord

Couleurs de sommets : R ombrage, G décalage du vent, B souplesse (0 au pied, 1 au bout), A bord des mousses.
Paramètres : Texture, Normale, Orm, Couleur, Rugosite, Lumiere, OmbreMin, Translucide, Variation (écart de teinte entre
instances), Vent (déplacement en cm, champ « vent_cm » de la fiche), VentVitesse.
"""
import unreal

VEGETAL = ("M_Astro_Vegetal", "M_Astro_Vegetal_Feuille", "M_Astro_Vegetal_Coque")


def brancher_vegetal(m, nom, orm):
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

#!/usr/bin/env python3
"""Reconstruit donnees/catalogue.json et images/ à partir du dossier du projet.

Usage : python3 outils/construire.py [racine du projet]   (défaut : /mnt/project-files)
Les modèles 3D sont traités à part par outils/modeles.mjs.
Les fichiers pour Unreal vont dans ../astropolis-unreal, copie de travail de la branche « unreal ».
Les fiches modifiées dans le site ne sont jamais touchées : elles vivent dans la base
et se posent par-dessus ce catalogue, reliées par l'identifiant.
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

RACINE = Path(sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files")
SITE = Path(__file__).resolve().parent.parent
IMAGES = SITE / "images"
UNREAL = SITE.parent / "astropolis-unreal"  # copie de travail de la branche « unreal », hors du site
EXPORTS = {".fbx", ".png", ".jpg", ".py"}  # ce qui sert dans Unreal, copié tel quel ; les .blend sont trop gros pour GitHub
CASE, COLONNES, LIGNES = 160, 12, 40  # au-delà de 40 lignes, une planche pèse trop en mémoire sur téléphone
OBJETS = ("meubles", "exterieur", "portes", "produits", "vegetation", "animaux", "aliments")  # dossiers au même format de catalogue
REALISTES = {"produit", "aliment", "animal", "vegetation"}  # modèles à textures ; seules les zones de « zones » prennent une teinte
ONGLETS = {"poissonnerie": "boucherie", "chaussures": "mode", "vetements": "mode", "bijouterie": "mode", "opticien": "mode"}  # magasins réunis sur la page produits/
LOTS = {"produit", "aliment", "animal", "vegetation", "batiment"}  # types rangés sur la branche unreal comme dans le dossier du projet
PAR_PAQUET, PAR_PAQUET_OBJETS, PAR_PAQUET_LOURDS = 6, 24, {"produit": 8, "aliment": 12, "animal": 2, "vegetation": 12}  # mêmes valeurs que dans outils/modeles.mjs


class Planches:
    """Range les vignettes dans des planches de taille limitée. Un groupe reste toujours entier dans la même planche."""

    def __init__(self):
        self.feuilles = {}

    def ranger(self, nom, vignettes):
        n = 1
        while len(self.feuilles.get(f"{nom}_{n}", [])) + len(vignettes) > COLONNES * LIGNES:
            n += 1
        feuille = self.feuilles.setdefault(f"{nom}_{n}", [])
        feuille.extend(vignettes)
        return f"{nom}_{n}", len(feuille) - len(vignettes)

    def dessiner(self):
        with ThreadPoolExecutor(4) as pool:
            return dict(pool.map(planche, self.feuilles.items()))


def planche(feuille):
    nom, vignettes = feuille
    lignes = -(-len(vignettes) // COLONNES)
    out = Image.new("RGBA", (COLONNES * CASE, lignes * CASE))
    for i, chemin in enumerate(vignettes):
        img = Image.open(RACINE / chemin).convert("RGBA").resize((CASE, CASE), Image.LANCZOS)
        out.paste(img, (i % COLONNES * CASE, i // COLONNES * CASE))
    out.save(IMAGES / f"planche_{nom}.webp", quality=80, method=4)
    return nom, lignes


def habits(planches):
    source = json.loads((RACINE / "habits/catalogue.json").read_text())
    refaits = RACINE / "habits/scripts/refaits.json"  # FBX publiés à passer au correctif avant l'import
    a_corriger = set(json.loads(refaits.read_text())["fbx_a_corriger_avec_le_correctif"]) if refaits.exists() else set()
    assets, rang = [], {}
    for m in source["modeles"]:
        cat = m["emplacement"]
        rang[cat] = rang.get(cat, -1) + 1
        vues = [m["variantes"][0]["vignette"]]
        if "homme" in m["corps"] and m["vignette"].get("homme"):
            vues.append(m["vignette"]["homme"])
        une, case_une = planches.ranger(f"une_{cat}", [f"habits/{v}" for v in vues])
        feuille, debut = planches.ranger(cat, [f"habits/{v['vignette']}" for v in m["variantes"]])
        cache = list(m["cache"])
        if m["id"] == "bas_jupe_longue" and "corps_cuisses" not in cache:
            cache.append("corps_cuisses")  # la hanche traversait la jupe
        a = {
            "id": m["id"], "nom": m["nom"], "cat": cat, "planche": cat, "famille": m.get("famille") or "",
            "sous": m["sous_emplacement"] or "", "style": m["style"], "corps": m["corps"], "cache": cache,
            "triangles": max(m["triangles"].values()), "paquet": f"{cat}_{rang[cat] // PAR_PAQUET + 1:03d}",
            "une": [une, case_une, len(vues)], "feuille": feuille,
            "fichiers": [f"habits/{f}" for s in m["corps"] for f in (m["fbx"][s], m["glb"][s])],
            "variantes": [{"id": v["id"][len(m["id"]) + 1:], "nom": v["nom"], "couleurs": v["couleurs"], "case": debut + i}
                          for i, v in enumerate(m["variantes"])],
        }
        if m.get("marque"):
            a["marque"] = m["marque"]
        if m.get("logo_visible"):
            a["logo"] = True
        if any(f in a_corriger for f in m["fbx"].values()):
            a["correctif"] = True
        for champ, cle in (("couvre", "couvre_chaussures"), ("epais", "epais"), ("capuche", "capuche"),
                           ("manches", "manches"), ("tailleLarge", "taille_large"), ("cachePar", "cache_par")):
            if m.get(cle):
                a[champ] = m[cle]
        assets.append(a)
    corps = [{
        "id": f"corps_{s}", "nom": f"Corps {s}", "cat": "personnage", "corps": [s], "modele": f"corps_{s}",
        "fichiers": [f"habits/{c['fbx']}", f"habits/{c['glb']}"],
        "note": "Corps à habiller, sans visage, découpé en parties à cacher sous les habits.",
    } for s, c in source["corps"].items()]
    return assets, corps


def textures(m, v):
    """Images propres à une version, par matière, sous leur nom dans le paquet 3D (voir outils/modeles.mjs). Aucune : celles du modèle."""
    images = v.get("textures_web") or ({m["matiere_variante"]: v["texture"]} if v.get("texture") else {})
    return {matiere: f"{m['id']}/{Path(f).stem}" for matiere, f in images.items()}


def textures_unreal(m):
    """Textures à poser dans Unreal sur un modèle et toutes ses versions, sans les copies allégées pour le site."""
    blocs = [*m["matieres"].values(), *(b for v in m["variantes"] for b in v.get("matieres", {}).values())]
    images = [b.get(c) for b in blocs for c in ("couleur", "normale", "orm")] + [v.get("texture_pleine") for v in m["variantes"]]
    return [f for f in dict.fromkeys(images) if f]


def objets(planches):
    """Meubles, bâtiments et objets d'extérieur : catalogue.json de chaque dossier d'OBJETS. Pas de corps, une vignette par coloris, un ou plusieurs lieux."""
    out, rang = [], {}
    for dossier, m in [(d, m) for d in OBJETS if (RACINE / d / "catalogue.json").exists()
                       for m in json.loads((RACINE / d / "catalogue.json").read_text())["modeles"]]:
        cat = m["type"]
        rang[cat] = rang.get(cat, -1) + 1
        vignettes = [f"{dossier}/{v['vignette']}" for v in m["variantes"]]
        une, case_une = planches.ranger(f"une_{cat}", vignettes[:1])
        feuille, debut = planches.ranger(cat, vignettes)
        out.append({
            "id": m["id"], "nom": m["nom"], "cat": cat, "famille": m.get("famille") or "", "lieux": [m["magasin"]] if cat == "produit" else m["lieux"],
            "style": m.get("style") or "", "pose": m.get("pose") or "sol", "dimensions": m["dimensions"], "triangles": m["triangles"],
            "paquet": f"{cat}_{rang[cat] // PAR_PAQUET_LOURDS.get(cat, PAR_PAQUET_OBJETS) + 1:03d}", "une": [une, case_une, 1], "feuille": feuille,
            "fichiers": [f"{dossier}/{f}" for f in dict.fromkeys((m["fbx"], m.get("fbx_anime"), *m.get("fbx_lods", []), *(x["fbx"] for x in m.get("animations", [])), m["glb"],
                                                           *(textures_unreal(m) if cat in LOTS else ()))) if f],
            "variantes": [{"id": v["id"], "nom": v["nom"], "couleurs": v["couleurs"], "case": debut + i,
                           **({"textures": images} if (images := textures(m, v)) else {})}
                          for i, v in enumerate(m["variantes"])],
        })
        if cat in REALISTES:
            out[-1]["reel"] = True
            zones = [i for i in range(3) if f"zone_{i + 1}" in m.get("matieres", {})]
            if zones:
                out[-1]["zones"] = zones
        if cat == "animal":
            out[-1]["animations"] = [x["nom"] for x in m["animations"]]
        if cat == "produit":
            out[-1]["liens"] = [["Voir le magasin et prendre les articles", f"https://antoninmichelq.github.io/astropolis-autre/produits/#{ONGLETS.get(m['magasin'], m['magasin'])}"]]
        for champ, cle in (("marque", "marque"), ("logo", "logo_visible"), ("prix", "prix"), ("contenance", "contenance")):
            if m.get(cle):
                out[-1][champ] = m[cle]
        if m.get("mobiles"):
            out[-1]["mobiles"] = [{k: v for k, v in p.items() if k not in ("cles_ouvrir", "cles_fermer", "courbe")} for p in m["mobiles"]]
        if cat == "porte":
            out[-1]["liens"] = [["Essayer la porte et son interface", f"https://antoninmichelq.github.io/astropolis-autre/portes/#{m['id'].removeprefix('porte_')}"]]
    return out


def livres():
    """Livres animés de livres/catalogue.json : une image, un lien vers la page de lecture et un autre vers les animations et textures."""
    chemin, out = RACINE / "livres/catalogue.json", []
    for m in json.loads(chemin.read_text())["livres"] if chemin.exists() else []:
        cle = m["id"].removeprefix("livre_")
        out.append({
            "id": m["id"], "nom": m["nom"], "cat": "objet", "famille": "Livre", "tags": ["livre", m["genre"].lower()],
            "dimensions": m["dimensions"], "triangles": m["triangles"],
            "note": f"{m['auteur']}. {m['resume']}", "image": image(f"livres/{m['vignette']}", m["id"], 512),
            "fichiers": [f"livres/{m[k]}" for k in ("fbx", "fbx_anime", "glb")],
            "liens": [["Ouvrir et lire le livre", f"https://antoninmichelq.github.io/astropolis-autre/livres/#{cle}"],
                      ["Animations", "https://github.com/AntoninMichelq/astropolis-autre/tree/unreal/livres/fbx"],
                      ["Textures", f"https://github.com/AntoninMichelq/astropolis-autre/tree/unreal/livres/textures/{cle}"]],
        })
    return out


def interieurs():
    """Lieux de interieurs/catalogue.json déjà visitables : l'image et le lien de la page interieurs/. Leurs meubles n'ont pas encore de fiche."""
    chemin, out = RACINE / "interieurs/catalogue.json", []
    for m in json.loads(chemin.read_text())["modeles"] if chemin.exists() else []:
        cle = m["id"].removeprefix("interieur_")
        vue = SITE / f"interieurs/images/{cle}.webp"
        if m["type"] != "batiment" or not vue.exists():
            continue
        out.append({
            "id": m["id"], "nom": m["nom"], "cat": "batiment", "famille": m["genre"], "lieux": m["lieux"], "style": m.get("style") or "",
            "dimensions": m["dimensions"], "tags": ["intérieur"], "image": f"interieurs/images/{cle}.webp",
            "fichiers": [f"interieurs/{m['fbx']}", f"interieurs/{m['plan']}"],
            "liens": [["Entrer dans ce lieu", f"https://antoninmichelq.github.io/astropolis-autre/interieurs/#{cle}"],
                      ["Meubles et coques", "https://github.com/AntoninMichelq/astropolis-autre/tree/unreal/interieurs/fbx"],
                      ["Textures", "https://github.com/AntoninMichelq/astropolis-autre/tree/unreal/interieurs/textures"]],
        })
    return out


def lire_marques(chemin):
    brut = json.loads(chemin.read_text())
    return brut if isinstance(brut, list) else brut["marques"]


def marques():
    """Marques fictives des marques.json de chaque dossier : la liste pour les fiches, et un asset par marque avec ses logos."""
    liste, assets = [], []
    sources = [(d, m) for d in ("habits", *OBJETS) if (RACINE / d / "marques.json").exists()
               for m in lire_marques(RACINE / d / "marques.json")]
    for dossier, m in sources:
        if any(m["id"] == x["id"] for x in liste):
            continue  # marque partagée entre deux dossiers
        if not m.get("logo_png"):  # marque sans logo séparé : seulement dans la liste des fiches
            liste.append({"id": m["id"], "nom": m["nom"], "phrase": m.get("phrase") or m["univers"], "pour": dossier})
            continue
        logo = Image.open(RACINE / dossier / m["logo_png"]).convert("RGBA")
        logo.thumbnail((256, 256), Image.LANCZOS)
        fond = Image.new("RGB", (320, 320), "white")
        fond.paste(logo, ((320 - logo.width) // 2, (320 - logo.height) // 2), logo)
        fond.save(IMAGES / f"marque_{m['id']}.webp", quality=88, method=4)
        image = f"images/marque_{m['id']}.webp"
        liste.append({"id": m["id"], "nom": m["nom"], "phrase": m["phrase"], "logo": image, "pour": dossier})
        assets.append({
            "id": f"marque_{m['id']}", "nom": m["nom"], "cat": "marque", "image": image, "note": f"{m['univers']}. {m['phrase']}",
            "fichiers": [f"{dossier}/{f}" for f in dict.fromkeys(m.get(k) for k in ("logo_png", "logo_png_clair", "logo", "logo_clair", "nom_svg")) if f],
        })
    return liste, assets


def image(chemin, nom, largeur, cadre=None):
    """Copie allégée d'une image ; cadre = (gauche, haut, droite, bas) en parts de l'image."""
    img = Image.open(RACINE / chemin)
    img = img.convert("RGBA" if "A" in img.getbands() or "transparency" in img.info else "RGB")
    if cadre:
        w, h = img.size
        img = img.crop((int(cadre[0] * w), int(cadre[1] * h), int(cadre[2] * w), int(cadre[3] * h)))
    img.thumbnail((largeur, largeur), Image.LANCZOS)
    img.save(IMAGES / f"{nom}.webp", quality=84, method=4)
    return f"images/{nom}.webp"


def autres():
    """Tout ce qui n'est pas un habit : la liste est dans outils/autres.json."""
    out = []
    for a in json.loads((SITE / "outils/autres.json").read_text()):
        manquants = [f for f in a["fichiers"] if not (RACINE / f).exists()]
        if manquants:
            print("absent, ignoré :", a["id"], manquants)
            continue
        a = dict(a)
        source = a.pop("source", None)
        if source:
            a["image"] = image(source, a["id"], 1400, a.pop("cadre", None))
        out.append(a)
    textures = RACINE / "blender/persos/textures"
    for f in sorted(textures.glob("T_*.png")):
        brut = f.stem[2:]
        sexe = [s for s in ("homme", "femme") if brut.lower().endswith(s)]
        out.append({
            "id": f"texture_{brut.lower()}", "nom": brut.replace("_", " "), "cat": "texture", "corps": sexe,
            "image": image(f.relative_to(RACINE), f"texture_{brut.lower()}", 640),
            "fichiers": [str(f.relative_to(RACINE))],
        })
    return out


def dossier_unreal(asset, nom):
    """Rangement sur la branche unreal : habits/<catégorie>/<corps>/, meubles/<lieu>/, batiments/<lieu>/, exterieur/<famille>/, corps/, personnages/, textures/, marques/, outils/."""
    if asset.get("planche"):
        return f"habits/{asset['planche']}/{'femme' if '_Femme_' in nom else 'homme'}"
    if asset["cat"] == "porte":
        return "portes/fbx"
    if asset.get("lieux"):
        racine = asset["cat"] if asset["cat"] == "exterieur" else f"{asset['cat']}s"
        return f"{racine}/{asset['lieux'][0]}"
    if asset.get("famille") == "Livre":
        return "livres/fbx"
    if asset.get("modele"):
        return "corps"
    return {"personnage": "personnages", "texture": "textures", "marque": "marques"}.get(asset["cat"], "outils")


def exporter(asset):
    """Copie les fichiers utiles dans Unreal et renvoie leurs chemins et tailles."""
    out = []
    for f in asset["fichiers"]:
        source = RACINE / f
        if source.suffix not in EXPORTS:
            continue
        chemin = f if asset["cat"] in LOTS else f"{dossier_unreal(asset, source.name)}/{source.name}"
        cible = UNREAL / chemin
        taille = source.stat().st_size
        if not cible.exists() or cible.stat().st_size != taille or cible.stat().st_mtime < source.stat().st_mtime:
            cible.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, cible)
            if cible.stat().st_size != taille:
                raise SystemExit(f"Copie tronquée : {f}")
        out.append([chemin, taille])
    return out


def main():
    IMAGES.mkdir(exist_ok=True)
    UNREAL.mkdir(exist_ok=True)
    planches = Planches()
    assets, corps = habits(planches)
    meubles = objets(planches)
    lignes = planches.dessiner()
    liste_marques, logos = marques()
    tenues = json.loads((SITE / "outils/tenues.json").read_text())
    connus = {a["id"]: {v["id"] for v in a["variantes"]} for a in assets}
    for t in tenues:
        for piece, coloris in t["pieces"]:
            if coloris not in connus.get(piece, ()):
                raise SystemExit(f"Tenue {t['id']} : {piece} / {coloris} n'existe pas")
    tout = assets + meubles + interieurs() + livres() + corps + logos + autres()
    for a in tout:
        exports = exporter(a)
        if exports:
            a["unreal"] = exports
    ids = [a["id"] for a in tout]
    assert len(ids) == len(set(ids)), "identifiants en double"
    with open(SITE / "donnees/catalogue.json", "w") as f:
        f.write('{"planches":' + json.dumps(lignes) + ',\n"marques":' + json.dumps(liste_marques, ensure_ascii=False) + ',\n"tenues":[\n')
        f.write(",\n".join(json.dumps(t, ensure_ascii=False, separators=(",", ":")) for t in tenues) + '],\n"assets":[\n')
        f.write(",\n".join(json.dumps(a, ensure_ascii=False, separators=(",", ":")) for a in tout) + "]}\n")
    print(len(tout), "assets, dont", len(assets), "habits,", len(meubles), "objets (meubles, extérieur, portes, produits), et", sum(len(a["variantes"]) for a in assets + meubles), "coloris")


main()

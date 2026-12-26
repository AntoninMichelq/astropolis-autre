#!/usr/bin/env python3
"""Reconstruit donnees/catalogue.json et images/ à partir du dossier du projet.

Usage : python3 outils/construire.py [racine du projet]   (défaut : /mnt/project-files)
Les modèles 3D sont traités à part par outils/modeles.mjs.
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
UNREAL = SITE / "unreal"
EXPORTS = {".fbx", ".png", ".py"}  # ce qui sert dans Unreal, copié tel quel ; les .blend sont trop gros pour GitHub
CASE, COLONNES = 160, 12


def planche(cat, vignettes):
    """Assemble les vignettes d'une catégorie en une seule image."""
    lignes = -(-len(vignettes) // COLONNES)
    out = Image.new("RGBA", (COLONNES * CASE, lignes * CASE))
    for i, chemin in enumerate(vignettes):
        img = Image.open(RACINE / "habits" / chemin).convert("RGBA").resize((CASE, CASE), Image.LANCZOS)
        out.paste(img, (i % COLONNES * CASE, i // COLONNES * CASE))
    out.save(IMAGES / f"planche_{cat}.webp", quality=82, method=4)
    return cat, lignes


def habits():
    source = json.loads((RACINE / "habits/catalogue.json").read_text())
    planches, assets = {}, []
    for m in source["modeles"]:
        cases = planches.setdefault(m["emplacement"], [])
        variantes = []
        for v in m["variantes"]:
            variantes.append({"id": v["id"][len(m["id"]) + 1:], "nom": v["nom"], "couleurs": v["couleurs"], "case": len(cases)})
            cases.append(v["vignette"])
        case_homme = None
        if "homme" in m["corps"] and m["vignette"].get("homme"):
            case_homme = len(cases)
            cases.append(m["vignette"]["homme"])
        cache = list(m["cache"])
        if m["id"] == "bas_jupe_longue" and "corps_cuisses" not in cache:
            cache.append("corps_cuisses")  # la hanche traversait la jupe
        assets.append({
            "id": m["id"], "nom": m["nom"], "cat": m["emplacement"], "planche": m["emplacement"],
            "sous": m["sous_emplacement"] or "", "style": m["style"], "corps": m["corps"], "cache": cache,
            "couvre": bool(m["couvre_chaussures"]), "epais": bool(m.get("epais")),
            "capuche": bool(m.get("capuche")), "manches": bool(m.get("manches")), "tailleLarge": bool(m.get("taille_large")),
            "cachePar": m.get("cache_par") or [], "triangles": m["triangles"],
            "fichiers": [f"habits/{f}" for s in m["corps"] for f in (m["fbx"][s], m["glb"][s])],
            "caseHomme": case_homme, "variantes": variantes,
        })
    with ThreadPoolExecutor(4) as pool:
        lignes = dict(pool.map(lambda kv: planche(*kv), planches.items()))
    corps = [{
        "id": f"corps_{s}", "nom": f"Corps {s}", "cat": "personnage", "corps": [s], "modele": f"corps_{s}",
        "fichiers": [f"habits/{c['fbx']}", f"habits/{c['glb']}"],
        "note": "Corps à habiller, sans visage, découpé en parties à cacher sous les habits.",
    } for s, c in source["corps"].items()]
    return assets, corps, lignes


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


def exporter(asset):
    """Copie les fichiers utiles dans Unreal et renvoie leurs noms et tailles."""
    out = []
    for f in asset["fichiers"]:
        source = RACINE / f
        if source.suffix not in EXPORTS:
            continue
        cible = UNREAL / source.name
        taille = source.stat().st_size
        if not cible.exists() or cible.stat().st_size != taille or cible.stat().st_mtime < source.stat().st_mtime:
            shutil.copyfile(source, cible)
            if cible.stat().st_size != taille:
                raise SystemExit(f"Copie tronquée : {f}")
        out.append([source.name, taille])
    return out


def main():
    IMAGES.mkdir(exist_ok=True)
    UNREAL.mkdir(exist_ok=True)
    assets, corps, lignes = habits()
    tenues = json.loads((SITE / "outils/tenues.json").read_text())
    connus = {a["id"]: {v["id"] for v in a["variantes"]} for a in assets}
    for t in tenues:
        for piece, coloris in t["pieces"]:
            if coloris not in connus.get(piece, ()):
                raise SystemExit(f"Tenue {t['id']} : {piece} / {coloris} n'existe pas")
    tout = assets + corps + autres()
    for a in tout:
        exports = exporter(a)
        if exports:
            a["unreal"] = exports
    ids = [a["id"] for a in tout]
    assert len(ids) == len(set(ids)), "identifiants en double"
    with open(SITE / "donnees/catalogue.json", "w") as f:
        f.write('{"planches":' + json.dumps(lignes) + ',\n"tenues":[\n')
        f.write(",\n".join(json.dumps(t, ensure_ascii=False, separators=(",", ":")) for t in tenues) + '],\n"assets":[\n')
        f.write(",\n".join(json.dumps(a, ensure_ascii=False, separators=(",", ":")) for a in tout) + "]}\n")
    print(len(tout), "assets, dont", len(assets), "habits et", sum(len(a["variantes"]) for a in assets), "coloris")


main()

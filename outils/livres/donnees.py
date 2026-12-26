#!/usr/bin/env python3
"""Écrit livres/catalogue.json et livres/contenu/<id>.json (projet, pour Unreal) et livres/donnees.json (site).
Usage : python donnees.py <rendu> <livres (dossier du projet)> <livres (site)>"""
import html
import json
import re
import sys
from pathlib import Path

RENDU, PROJET, SITE = map(Path, sys.argv[1:4])
TOUTES = ["couverture", "garde", "tranche", "signet"]


def texte(h):
    """Texte simple d'une page, un paragraphe par ligne."""
    h = re.sub(r"<svg.*?</svg>", "", h, flags=re.S)
    h = re.sub(r"</td><td>", " : ", h)
    h = re.sub(r"<li>", "• ", re.sub(r"<br>|</(p|h1|h2|li|tr|small)>", "\n", h))
    return "\n".join(l.strip() for l in html.unescape(re.sub(r"<[^>]+>", "", h)).split("\n") if l.strip(" :\u00a0"))


livres = json.loads((RENDU / "livres.json").read_text())
(PROJET / "contenu").mkdir(parents=True, exist_ok=True)
fiches, site = [], []
for l in livres:
    i, f = l["id"], l["format"]
    info = json.loads((RENDU / "info" / f"{i}.json").read_text())
    t = lambda n: f"textures/{i}/T_livre_{i}_{n}.png"
    pages = [{"numero": n + 1, "texture": t(f"p{n + 1:02d}"), "texte": texte(p), "illustration": not p} for n, p in enumerate(l["pages"])]
    commun = {"titre": l["titre"], "auteur": l["auteur"], "genre": l["genre"], "resume": l["resume"]}
    (PROJET / "contenu" / f"{i}.json").write_text(json.dumps({"id": f"livre_{i}", **commun, "chapitres": l["chapitres"], "pages": pages}, ensure_ascii=False, indent=1))
    fiches.append({
        "id": f"livre_{i}", "nom": l["titre"], "type": "livre", **commun, "reliure": f["reliure"], "page_cm": [f["largeur"], f["hauteur"]],
        "dimensions": info["dimensions"], "triangles": info["triangles"], "pose": "table",
        "fbx": f"fbx/SM_livre_{i}.fbx", "fbx_anime": f"fbx/SK_livre_{i}.fbx", "glb": f"glb/livre_{i}.glb", "vignette": f"vignettes/livre_{i}.webp",
        "animations": info["clips"],
        "matieres": {**{m: t(m) for m in ("couverture", "garde", "tranche")}, "page_gauche": t("garde_page"), "page_droite": t("p01"), "feuille_recto": t("p01"), "feuille_verso": t("p02"),
                     **({"signet": f["signet"]} if f.get("signet") else {})},
        "contenu": f"contenu/{i}.json", "textures_pages": [p["texture"] for p in pages],
        "ecrans": [[p, p + 1 if p < 12 else 0] for p in range(0, 13, 2)],
    })
    site.append({k: l[k] for k in ("id", "titre", "court", "auteur", "genre", "resume", "papier", "accent", "fond", "pages", "chapitres")} | {"format": f, "dimensions": info["dimensions"]})
(PROJET / "catalogue.json").write_text(json.dumps({
    "version": 1, "unite": "cm", "images_par_seconde": 30,
    "note": "Animations par paires : mélanger _Debut et _Fin selon l'avancement (numéro d'écran / 6). Écrans : [page de gauche, page de droite], 0 = garde.",
    "livres": fiches}, ensure_ascii=False, indent=1))
(SITE / "donnees.json").write_text(json.dumps(site, ensure_ascii=False, separators=(",", ":")))
print(len(fiches), "livres,", sum(len(p["texte"]) for l in livres for p in [{"texte": texte("".join(l["pages"]))}]), "caractères de texte")

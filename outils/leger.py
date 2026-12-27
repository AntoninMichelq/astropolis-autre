#!/usr/bin/env python3
"""Prépare la version claude.ai du site, limitée à 256 Mio et 512 fichiers.

Usage : python3 outils/leger.py ../astropolis-leger   (après construire.py et modeles.mjs --leger)
Les planches de vignettes sont plus compressées. Les types de SANS_3D n'ont pas la place d'avoir leurs modèles :
la fiche montre la vignette du coloris et un lien vers la 3D du site public.
"""
import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from PIL import Image

SITE = Path(__file__).resolve().parent.parent
PUBLIC = "https://antoninmichelq.github.io/astropolis-autre/"
SANS_3D = {"vegetation", "aliment", "animal"}  # même liste que dans outils/modeles.mjs
LISIBLES = ("planche_tenues_", "planche_tetes")  # planches de dessins, à garder nettes


def alleger(source, cible):
    if cible.exists() and cible.stat().st_mtime >= source.stat().st_mtime:
        return
    if source.name.startswith("planche_") and not source.name.startswith(LISIBLES):
        Image.open(source).save(cible, quality=55, alpha_quality=70, method=4)
    else:
        shutil.copyfile(source, cible)


def main():
    sortie = Path(sys.argv[1]).resolve()
    (sortie / "donnees").mkdir(parents=True, exist_ok=True)
    (sortie / "images").mkdir(exist_ok=True)
    catalogue = json.loads((SITE / "donnees/catalogue.json").read_text())
    for a in catalogue["assets"]:
        if a["cat"] in SANS_3D and a.pop("paquet", None):
            for champ in ("zones", "animations"):
                a.pop(champ, None)
            a["liens"] = [["Voir en 3D", f"{PUBLIC}#a-{a['id'].replace('_', '-')}"], *a.get("liens", [])]
    (sortie / "donnees/catalogue.json").write_text(json.dumps(catalogue, ensure_ascii=False, separators=(",", ":")))
    images = sorted((SITE / "images").iterdir())
    with ThreadPoolExecutor(4) as pool:
        list(pool.map(lambda f: alleger(f, sortie / "images" / f.name), images))
    for f in set((sortie / "images").iterdir()) - {sortie / "images" / f.name for f in images}:
        f.unlink()
    fichiers = [f for f in sortie.rglob("*") if f.is_file()]
    print(len(fichiers), "fichiers,", round(sum(f.stat().st_size for f in fichiers) / 2**20, 1), "Mio")


main()

#!/usr/bin/env python3
"""Range les images de pages.mjs : PNG en puissances de deux pour Unreal, WebP pour le site.
Usage : python preparer_textures.py <rendu> <livres (dossier du projet)> <livres (site)>"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from PIL import Image, ImageDraw

RENDU, PROJET, SITE = map(Path, sys.argv[1:4])
FORMATS = json.loads((Path(__file__).parent / "formats.json").read_text())


def tranche(couleur):
    """Bord des pages : fines lignes parallèles, à répéter dans le sens de la longueur."""
    base = tuple(int(couleur[i:i + 2], 16) for i in (1, 3, 5))
    img = Image.new("RGB", (64, 256), base)
    d = ImageDraw.Draw(img)
    for y in range(256):
        k = (.80, .97, 1, .92, 1, .87)[(y * 7 // 3) % 6]
        d.line([(0, y), (64, y)], fill=tuple(int(c * k) for c in base))
    return img


def livre(i):
    png, web = PROJET / "textures" / i, SITE / "pages" / i
    png.mkdir(parents=True, exist_ok=True)
    web.mkdir(parents=True, exist_ok=True)
    paysage = FORMATS[i]["largeur"] > FORMATS[i]["hauteur"]
    images = {f"p{n:02d}": Image.open(RENDU / i / f"p{n:02d}.png").convert("RGB") for n in range(1, 13)}
    for nom, img in images.items():
        taille = (2048, 1024) if paysage else (1024, 2048)
        img.resize(taille, Image.LANCZOS).save(png / f"T_livre_{i}_{nom}.png")
        k = 1000 / min(img.size)
        img.resize((round(img.width * k), round(img.height * k)), Image.LANCZOS).save(web / f"{nom}.webp", quality=84, method=4)
    j = Image.open(RENDU / i / "jaquette.png").convert("RGB")
    j.resize((2048, 2048), Image.LANCZOS).save(png / f"T_livre_{i}_couverture.png")
    j.resize((560, round(560 * j.height / j.width)), Image.LANCZOS).save(web / "vignette.webp", quality=84, method=4)
    j.resize((2048, 1024), Image.LANCZOS).save(RENDU / i / "couverture.jpg", quality=86)
    g = Image.open(RENDU / i / "garde.png").convert("RGB").resize((512, 512), Image.LANCZOS)
    g.save(png / f"T_livre_{i}_garde.png")
    g.save(RENDU / i / "garde.jpg", quality=88)
    # garde aux dimensions d'une page, pour le premier et le dernier écran ; motif de 6 cm comme dans geometrie.py
    f = FORMATS[i]
    grande = Image.new("RGB", (round(f["largeur"] * 60), round(f["hauteur"] * 60)))
    motif = g.resize((360, 360), Image.LANCZOS)
    for x in range(0, grande.width, 360):
        for y in range(0, grande.height, 360):
            grande.paste(motif, (x, y))
    grande.resize((2048, 1024) if paysage else (1024, 2048), Image.LANCZOS).save(png / f"T_livre_{i}_garde_page.png")
    grande.save(web / "garde.webp", quality=80, method=4)
    t = tranche(FORMATS[i]["tranche"])
    t.save(png / f"T_livre_{i}_tranche.png")
    t.save(RENDU / i / "tranche.png")


if __name__ == "__main__":
    with ProcessPoolExecutor(4) as pool:
        list(pool.map(livre, FORMATS))

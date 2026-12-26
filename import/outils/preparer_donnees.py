"""Écrit donnees_unreal.json, lu par importer_astropolis.py.

Usage : python3 preparer_donnees.py <dossier des audits> <dossier du projet>
Les audits (audit_habits.json, audit_meubles.json, audit_persos.json) viennent de audit.py, qui lit chaque FBX.
"""
import json
import math
import sys
from pathlib import Path

AUDITS, PROJET, ICI = Path(sys.argv[1]), Path(sys.argv[2]), Path(__file__).resolve().parent.parent
R = "/Game/Astropolis"
habits = json.loads((PROJET / "habits/catalogue.json").read_text())
meubles = json.loads((PROJET / "meubles/catalogue.json").read_text())
lire = lambda n: json.loads((AUDITS / f"audit_{n}.json").read_text())
MAT, ASSETS, SQUELETTES = {}, {}, {}


def lineaire(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


def hexa(lin):
    return "".join("%02x" % max(0, min(255, round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))) for x in lin)


def matiere(couleur, rugosite, metal, lumiere, opacite, ombre, texture=None):
    """Nom de la matière partagée ; elle est décrite une seule fois dans MAT."""
    cle = f"MI_{hexa(couleur)}_r{round(rugosite * 100):02d}_m{round(metal * 100):02d}"
    if lumiere:
        cle += f"_l{round(lumiere * 10):02d}"
    if opacite < 1:
        cle += f"_o{round(opacite * 100):02d}"
    if ombre:
        cle += "_t"  # tissu : l'ombrage du fichier est brut, il faut l'éclaircir
    if texture:
        cle = "MI_" + texture[2:]
    MAT[cle] = {"couleur": [round(x, 4) for x in couleur], "rugosite": round(rugosite, 2), "metal": metal,
                "lumiere": lumiere, "opacite": opacite, "ombre_min": ombre}
    if texture:
        MAT[cle]["texture"] = texture
    return cle


def du_fbx(p, ombre):
    couleur, lumiere, opacite, metal, brillance = p
    return couleur, 1 - math.sqrt(brillance) / 10, metal, lumiere, opacite, ombre


def ue(p):  # Blender (droitier, avant vers -Y) vers Unreal (gaucher)
    return [round(p[0], 3), round(-p[1], 3), round(p[2], 3)]


def produit(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]


def positions(os_):
    """Position de chaque os dans le repère du maillage, en suivant la chaîne des parents."""
    M = {}

    def monde(n):
        if n not in M:
            parent, (tx, ty, tz, rx, ry, rz) = os_[n][0], os_[n][1]
            a, b, c = (math.radians(v) for v in (rx, ry, rz))
            X = [[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]
            Y = [[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]
            Z = [[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]
            L, t = produit(Z, produit(Y, X)), (tx, ty, tz)
            if parent in os_:
                P, p = monde(parent)
                t = [p[i] + sum(P[i][k] * t[k] for k in range(3)) for i in range(3)]
                L = produit(P, L)
            M[n] = (L, t)
        return M[n]

    return {n: ue(monde(n)[1]) for n in os_}


def base(nom, genre, dossier, a, ombre):
    corps = [m for m in a["mail"] if not m["nom"].startswith("UCX_")]
    bas = [min(m["min"][i] for m in corps) for i in range(3)]
    haut = [max(m["max"][i] for m in corps) for i in range(3)]
    emplacements = sorted({x for m in corps for x in m["mats_utilises"]})
    fiche = {"nom": nom, "genre": genre, "dossier": f"{R}/{dossier}", "centre": ue([(x + y) / 2 for x, y in zip(bas, haut)]),
             "demi_taille": [round((y - x) / 2, 3) for x, y in zip(bas, haut)], "triangles": sum(m["tri"] for m in corps),
             "emplacements": emplacements, "matieres": {e: matiere(*du_fbx(a["matieres"][e], ombre)) for e in emplacements}}
    cles = sorted({c[0] for m in corps for c in m.get("cles", [])})
    if cles:
        fiche["cles"] = cles
    ASSETS[nom] = fiche
    return fiche


def coloris(fiche, variantes, rugosite, ombre, doublure):
    out = {}
    for v in variantes:
        L = {f"zone_{i + 1}": matiere(lineaire(c), rugosite, 0, 0, 1, ombre) for i, c in enumerate(v["couleurs"])
             if f"zone_{i + 1}" in fiche["matieres"]}
        if doublure and "doublure" in fiche["matieres"]:
            c = [round(int(v["couleurs"][0][i:i + 2], 16) * .62) for i in (1, 3, 5)]
            L["doublure"] = matiere(lineaire("#%02x%02x%02x" % tuple(c)), rugosite, 0, 0, 1, ombre)
        out[v["id"].rsplit("_", 1)[-1] if doublure else v["id"]] = {"nom": v["nom"], "matieres": L}
    fiche["coloris"] = out


A = lire("habits")
for T in ("Femme", "Homme"):
    nom = f"SK_{T}_Corps"
    f = base(nom, "habits", "Corps", A[nom + ".fbx"], .45)
    SQUELETTES[nom] = positions(A[nom + ".fbx"]["os"])
    f.update(corps=True, os=nom)
for m in habits["modeles"]:
    for s in m["corps"]:
        T = s.capitalize()
        nom = Path(m["fbx"][s]).stem
        f = base(nom, "habits", f"Habits/{m['emplacement'].capitalize()}/{T}", A[nom + ".fbx"], .45)
        f.update(id=m["id"], titre=m["nom"], os=f"SK_{T}_Corps", squelette_de=f"SK_{T}_Corps", marque=m["marque"])
        for c in ("cache", "cache_par", "sous_emplacement", "capuche", "taille_large", "manches", "epais", "couvre_chaussures"):
            if m.get(c):
                f[c] = m[c]
        if m["id"] == "bas_jupe_longue":  # même correction que sur le site : la hanche traversait la jupe
            f["cache"] = sorted({*f.get("cache", []), "corps_cuisses"})
        coloris(f, m["variantes"], .85, .45, True)
A = lire("meubles")
echange = lambda v, k=1: [round(v[0] * k, 3), round(v[2] * k, 3), round(v[1] * k, 3)]  # catalogue (Y en haut) vers Unreal
for m in meubles["modeles"]:
    for champ in ("fbx", "fbx_anime"):
        if not m.get(champ):
            continue
        nom = Path(m[champ]).stem
        f = base(nom, "meubles", "Meubles/" + m["lieux"][0].capitalize(), A[nom + ".fbx"], 0)
        f.update(id=m["id"], titre=m["nom"], marque=m.get("marque"))
        coloris(f, m["variantes"], .6, 0, False)
        if champ == "fbx":
            f["collisions"] = sum(x["nom"].startswith("UCX_") for x in A[nom + ".fbx"]["mail"])
            f["prises"] = {p["nom"]: echange(p["position"], 100) for p in m.get("points", [])}
        else:
            f["os"] = positions(A[nom + ".fbx"]["os"])
            # miroir entre les deux repères : une rotation garde son angle si l'axe est échangé puis retourné
            f["mobiles"] = [{"os": q["nom"], "type": q["type"], "libre": q["libre"],
                             "axe": echange(q["axe"], -1 if q["type"] == "rotation" else 1),
                             "min": q["min"] * (1 if q["type"] == "rotation" else 100),
                             "max": q["max"] * (1 if q["type"] == "rotation" else 100)} for q in m["mobiles"]]
A = lire("persos")
for T in ("Femme", "Homme"):
    nom = f"SK_{T}_Sport"
    f = base(nom, "persos", "Personnages", A[nom + ".fbx"], 0)
    f.update(os=positions(A[nom + ".fbx"]["os"]), squelette_de=f"SK_{T}_Corps")
    for e in f["matieres"]:
        t = "T_Cheveux" if e == "M_Cheveux_Femme" else "T" + e[1:]
        if (PROJET / f"blender/persos/textures/{t}.png").exists():
            f["matieres"][e] = matiere([1, 1, 1], .8, 0, 0, 1, 0, t)

essai = ["SK_Femme_Corps", "SK_Homme_Corps", "SK_Femme_Sport", "SK_Homme_Sport"]
for e in ("haut", "veste", "bas", "chaussures", "accessoire", "tete"):  # par emplacement, les modèles qui ont le plus de clés
    for T in ("Femme", "Homme"):
        L = [f for f in ASSETS.values() if f["genre"] == "habits" and f["dossier"].endswith(f"/{e.capitalize()}/{T}")]
        essai.append(max(L, key=lambda f: (len(f.get("cles", [])), len(f["emplacements"]), f["nom"]))["nom"])
M = [f for f in ASSETS.values() if f["genre"] == "meubles"]
for f in (max((x for x in M if x.get("mobiles")), key=lambda x: len(x["os"])),
          next(x for x in M if x.get("mobiles") and any(q["type"] == "translation" for q in x["mobiles"])),
          max((x for x in M if "prises" in x), key=lambda x: len(x["prises"])), max((x for x in M if "prises" in x), key=lambda x: x["collisions"]),
          next(x for x in M if "prises" in x and "verre" in x["emplacements"]), next(x for x in M if "prises" in x and "lumiere" in x["emplacements"]),
          max(M, key=lambda x: x["triangles"])):
    for n in (f["nom"], f["nom"].replace("SK_", "SM_", 1)):
        if n not in essai:
            essai.append(n)
(ICI / "donnees_unreal.json").write_text(json.dumps(
    {"version": 1, "essai": essai, "regles_cles": habits["regles_cles"], "regle_cache_par": habits["regle_cache_par"],
     "matieres": MAT, "squelettes": SQUELETTES, "assets": ASSETS}, ensure_ascii=False, separators=(",", ":")))
print(len(ASSETS), "assets,", len(MAT), "matières,", len({m for f in ASSETS.values() for m in f["matieres"].values()}), "pour les coloris de départ, essai :", len(essai))
print(essai)

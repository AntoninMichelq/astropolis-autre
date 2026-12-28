"""Écrit donnees_unreal.json, lu par importer_astropolis.py.

Usage : python3 preparer_donnees.py <dossier des audits> <dossier du projet>
Les audits (audit_habits.json, audit_meubles.json, audit_exterieur.json, audit_portes.json, audit_interieurs.json, audit_livres.json, audit_produits.json, audit_aliments.json, audit_animaux.json, audit_vegetation.json, audit_persos.json) viennent de audit.py, qui lit chaque FBX.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

AUDITS, PROJET, ICI = Path(sys.argv[1]), Path(sys.argv[2]), Path(__file__).resolve().parent.parent
R = "/Game/Astropolis"
habits = json.loads((PROJET / "habits/catalogue.json").read_text())
lire = lambda n: json.loads((AUDITS / f"audit_{n}.json").read_text())
MAT, ASSETS, SQUELETTES = {}, {}, {}


def lineaire(h):
    v = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]


def hexa(lin):
    return "".join("%02x" % max(0, min(255, round(255 * (12.92 * x if x <= .0031308 else 1.055 * x ** (1 / 2.4) - .055)))) for x in lin)


def matiere(couleur, rugosite, metal, lumiere, opacite, ombre, texture=None, dossier=None, page=False):
    """Nom de la matière partagée ; elle est décrite une seule fois dans MAT."""
    cle = f"MI_{hexa(couleur)}_r{round(rugosite * 100):02d}_m{round(metal * 100):02d}"
    if lumiere:
        cle += f"_l{round(lumiere * 10):02d}"
    if opacite < 1:
        cle += f"_o{round(opacite * 100):02d}"
    if ombre:
        cle += "_t"  # tissu : l'ombrage du fichier est brut, il faut l'éclaircir
    if texture:
        cle = "MI_" + texture[2:] + ("_page" if page else "")
    MAT[cle] = {"couleur": [round(x, 4) for x in couleur], "rugosite": round(rugosite, 2), "metal": metal,
                "lumiere": lumiere, "opacite": opacite, "ombre_min": ombre}
    if texture:
        MAT[cle].update(texture=texture, dossier=f"{R}/{dossier}/Textures")
        if page:
            MAT[cle]["page"] = True
    return cle


def matiere_produit(images, dossier, genre):
    """Matière à textures : couleur, ORM et, s'il y en a un, relief."""
    noms = {k: Path(v).stem for k, v in images.items() if k in ("couleur", "orm", "normale") and v}
    for n in noms.values():
        if not any((PROJET / genre / "textures" / (n + x)).exists() for x in (".png", ".jpg")):
            sys.exit(f"texture absente : {n}")
    cle = "MI_" + noms["couleur"][2:]
    fiche = {"couleur": [1, 1, 1], "rugosite": .8, "metal": 0, "lumiere": 0, "opacite": 1, "ombre_min": 0,
             "texture": noms["couleur"], "dossier": f"{R}/{dossier}/Textures", "orm": noms["orm"]}
    if "normale" in noms:
        fiche["normale"] = noms["normale"]
    if MAT.setdefault(cle, fiche) != fiche:
        sys.exit(f"{noms['couleur']} : même texture avec deux reliefs, deux ORM ou deux dossiers différents")
    return cle


def matiere_lot(d, dossier, genre):
    """Un emplacement de produit ou d'aliment : des textures, ou une matière translucide sans texture."""
    if "orm" in d:
        return matiere_produit(d, dossier, genre)
    if d.get("couleur", "").startswith("textures/"):  # texture seule : poils, yeux
        t, rugosite = Path(d["couleur"]).stem, d.get("rugosite", .8)
        if not any((PROJET / genre / "textures" / (t + x)).exists() for x in (".png", ".jpg")):
            sys.exit(f"texture absente : {t}")
        cle = f"MI_{t[2:]}_r{round(rugosite * 100):02d}"
        MAT[cle] = {"couleur": [1, 1, 1], "rugosite": rugosite, "metal": 0, "lumiere": 0, "opacite": 1, "ombre_min": 0,
                    "texture": t, "dossier": f"{R}/{dossier}/Textures"}
        return cle
    cle = matiere(lineaire(d.get("teinte") or d["couleur"]), d["rugosite"], 0, 0, d["opacite"], 0)
    if d["opacite"] < 1:
        MAT[cle + "_reflet"] = {**MAT[cle], "mere": "M_Astro_Verre_Reflet"}
        cle += "_reflet"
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
    emplacements = sorted({x for m in corps for x in m["mats_utilises"]})
    if len(corps) > 1 and any(m["nom"].endswith("_LOD0") for m in corps):  # Unreal mesure le premier niveau
        corps = [m for m in corps if m["nom"].endswith("_LOD0")]
    bas = [min(m["min"][i] for m in corps) for i in range(3)]
    haut = [max(m["max"][i] for m in corps) for i in range(3)]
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
echange = lambda v, k=1: [round(v[0] * k, 3), round(v[2] * k, 3), round(v[1] * k, 3)]  # catalogue (Y en haut) vers Unreal
OBJETS = [(g, m) for g in ("meubles", "exterieur", "portes")
          for m in json.loads((PROJET / g / "catalogue.json").read_text())["modeles"]]
A = {**lire("meubles"), **lire("exterieur"), **lire("portes")}
for genre, m in OBJETS:
    for champ in ("fbx", "fbx_anime"):
        if not m.get(champ):
            continue
        nom = Path(m[champ]).stem
        f = base(nom, genre, f"{genre.capitalize()}/{m['lieux'][0].capitalize()}", A[nom + ".fbx"], 0)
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
            for n in m.get("animations", []):
                a = Path(n["fbx"]).stem
                ASSETS[a] = {"nom": a, "genre": genre, "dossier": f["dossier"], "duree": n["duree"], "boucle": n.get("boucle", False), "squelette_de": nom}
for genre in ("produits", "aliments"):
    A = lire(genre)
    for m in json.loads((PROJET / genre / "catalogue.json").read_text())["modeles"]:
        nom, dossier = Path(m["fbx"]).stem, f"{genre.capitalize()}/{m['lieux'][0].capitalize()}"
        a = A[nom + ".fbx"]
        f = base(nom, genre, dossier, a, 0)
        f.update(id=m["id"], titre=m["nom"], marque=m.get("marque"), sans_couleurs=not a["mail"][0]["Colors"], prix=m.get("prix"),
                 lods=m.get("lods") or (4 if f["triangles"] > 20000 else 3),
                 collisions=sum(x["nom"].startswith("UCX_") for x in a["mail"]),
                 prises={p["nom"]: echange(p["position"], 100) for p in m.get("points", [])}, coloris={})
        for e, d in m["matieres"].items():
            if e not in f["matieres"]:
                sys.exit(f"{nom} : emplacement {e} absent du FBX")
            f["matieres"][e] = matiere_lot(d, dossier, genre)
        for v in m["variantes"]:
            if "texture_pleine" in v:  # produits : seule l'étiquette change
                e = m["matiere_variante"]
                images = {e: {**m["matieres"][e], "couleur": v["texture_pleine"]}}
            else:
                images = v["matieres"]
            f["coloris"][v["id"]] = {"nom": v["nom"], "prix": v.get("prix"), "matieres": {e: matiere_lot(d, dossier, genre) for e, d in images.items()}}
A, VEGETATION = lire("vegetation"), PROJET / "vegetation"


def matiere_vegetale(d, couleur, vent):
    T = {k: Path(d[k]).stem for k in ("couleur", "normale", "orm") if d.get(k)}
    for n in T.values():
        if not any((VEGETATION / "textures" / (n + x)).exists() for x in (".png", ".jpg")):
            sys.exit(f"texture absente : {n}")
    opaque = d["mere"] == "M_Astro_Vegetal"
    if opaque and "orm" not in T:
        sys.exit(f"{T['couleur']} : matière opaque sans ORM")
    vent, lueur, passe, r = vent if d.get("vent") else 0, d.get("lueur") or 0, d.get("translucide") or 0, d["rugosite"]
    vent, lueur, passe, r = round(vent, 1), round(lueur, 1), round(passe, 2), round(r, 2)  # arrondis pour partager les matières
    cle = f"MI_{T['couleur'][2:]}_{couleur[1:].lower()}_r{round(r * 100):02d}_v{round(vent * 10)}_t{round(passe * 100)}" + (f"_l{round(lueur * 10)}" if lueur else "")
    cle += {"M_Astro_Vegetal": "", "M_Astro_Vegetal_Feuille": "_f", "M_Astro_Vegetal_Coque": "_c"}[d["mere"]]
    fiche = {"mere": d["mere"], "couleur": [round(x, 4) for x in lineaire(couleur)], "rugosite": round(r - .5 if opaque else r, 3), "lumiere": lueur,
             "opacite": 1, "ombre_min": .25, "texture": T["couleur"], "dossier": f"{R}/Vegetation/Textures",
             "reglages": {"Vent": vent, **({"Translucide": passe} if d["mere"].endswith("_Feuille") else {})}}
    fiche.update({k: T[k] for k in ("normale", "orm") if k in T and (k != "orm" or opaque)})  # les matières masquées ne lisent pas l'ORM
    if MAT.setdefault(cle, fiche) != fiche:
        sys.exit(f"{cle} : deux réglages différents sous le même nom : {fiche} {MAT[cle]}")
    return cle


chemin = VEGETATION / "catalogue.json"
for m in json.loads((chemin if chemin.exists() else VEGETATION / "catalogue_essai.json").read_text())["modeles"]:
    nom = Path(m["fbx"]).stem
    a = A[nom + ".fbx"]
    f = base(nom, "vegetation", "Vegetation/" + m["lieux"][0].capitalize(), a, 0)
    if set(f["emplacements"]) != set(m["matieres"]):
        sys.exit(f"{nom} : emplacements {f['emplacements']} et matières {sorted(m['matieres'])} différents")
    teinte = lambda e, v: v["couleurs"][int(e[-1]) - 1] if e.startswith("zone_") else "#ffffff"
    f.update(id=m["id"], titre=m["nom"], tailles_lod=[x["ecran"] for x in m["lods"]], prises={}, collisions=sum(x["nom"].startswith("UCX_") for x in a["mail"]),
             coloris={v["id"]: {"nom": v["nom"], "matieres": {e: matiere_vegetale(d, teinte(e, v), m["vent_cm"]) for e, d in m["matieres"].items()}} for v in m["variantes"]})
    f["matieres"] = dict(f["coloris"][m["variantes"][0]["id"]]["matieres"])
    if sum(x["nom"][-5:-1] == "_LOD" for x in a["mail"]) != len(f["tailles_lod"]):
        sys.exit(f"{nom} : niveaux de détail différents du catalogue")
A = lire("animaux")
for m in json.loads((PROJET / "animaux/catalogue.json").read_text())["modeles"]:
    nom, dossier = Path(m["fbx_anime"]).stem, "Animaux/" + m["id"].removeprefix("animal_").capitalize()
    f = base(nom, "animaux", dossier, A[nom + ".fbx"], 0)
    lot = lambda d: {e: matiere_lot(x, dossier, "animaux") for e, x in d.items() if e in f["emplacements"]}
    f["matieres"].update(lot(m["matieres"]))
    f.update(id=m["id"], titre=m["nom"], os=positions(A[nom + ".fbx"]["os"]), fbx_lods=[Path(x).stem for x in m.get("fbx_lods", [])],
             coloris={v["id"]: {"nom": v["nom"], "matieres": lot(v["matieres"])} for v in m["variantes"]})
    if m["squelette_de"] != nom:
        f["squelette_de"] = m["squelette_de"]
        if set(A[nom + ".fbx"]["os"]) != set(A[m["squelette_de"] + ".fbx"]["os"]):
            sys.exit(f"{nom} : os différents de {m['squelette_de']}")
    for n in m["animations"]:
        a = Path(n["fbx"]).stem
        ASSETS[a] = {"nom": a, "genre": "animaux", "dossier": f"{R}/{dossier}", "duree": n["duree"], "boucle": n["boucle"],
                     "squelette_de": nom, "vitesse_cm_s": n.get("vitesse_cm_s", 0)}
A = lire("persos")
for T in ("Femme", "Homme"):
    nom = f"SK_{T}_Sport"
    f = base(nom, "persos", "Personnages", A[nom + ".fbx"], 0)
    f.update(os=positions(A[nom + ".fbx"]["os"]), squelette_de=f"SK_{T}_Corps")
    for e in f["matieres"]:
        t = "T_Cheveux" if e == "M_Cheveux_Femme" else "T" + e[1:]
        if (PROJET / f"blender/persos/textures/{t}.png").exists():
            f["matieres"][e] = matiere([1, 1, 1], .8, 0, 0, 1, 0, t, "Personnages")
A = lire("livres")
for m in json.loads((PROJET / "livres/catalogue.json").read_text())["livres"]:
    sk, dossier = Path(m["fbx_anime"]).stem, "Livres/" + m["id"].removeprefix("livre_").capitalize()
    for nom in (Path(m["fbx"]).stem, sk):
        a = A[nom + ".fbx"]
        f = base(nom, "livres", dossier, a, 0)
        f.update(id=m["id"], titre=m["nom"], sans_couleurs=True)
        for e, t in m["matieres"].items():
            if e in f["matieres"] and not t.startswith("#"):  # le signet a une couleur, pas une texture
                f["matieres"][e] = matiere([1, 1, 1], .8, 0, 0, 1, 0, Path(t).stem, dossier, e.startswith(("page_", "feuille_")))
        if nom == sk:
            f.update(os=positions(a["os"]), ecrans=m["ecrans"], pages=sorted({Path(t).stem for t in [*m["textures_pages"], *m["matieres"].values()] if t[0] != "#"}))
        else:
            f["collisions"] = sum(x["nom"].startswith("UCX_") for x in a["mail"])
    for n in m["animations"]:
        nom = Path(n["fbx"]).stem
        ASSETS[nom] = {"nom": nom, "genre": "livres", "dossier": f"{R}/{dossier}", "duree": n["duree"], "boucle": n["boucle"], "squelette_de": sk}
A = lire("interieurs")
interieurs = json.loads((PROJET / "interieurs/catalogue.json").read_text())


def matiere_interieur(nom):
    """Matière partagée par tout le lot : couleur x gain x texture neutre, ou couleur seule."""
    m = interieurs["matieres"][nom]
    T = {k: Path(v).stem for k, v in m["textures"].items()}
    for n in T.values():
        if not any((PROJET / "interieurs/textures" / (n + x)).exists() for x in (".png", ".jpg")):
            sys.exit(f"texture absente : {n}")
    c = lineaire(m["couleur"])
    fiche = {"couleur": c, "rugosite": m["rugosite"], "metal": m["metal"], "lumiere": m["lumiere"], "opacite": m["opacite"], "ombre_min": .45}
    if T:
        fiche.update(texture=T["couleur"], dossier=f"{R}/Interieurs/Textures")
    if "orm" in T:  # l'ombrage normal des sommets donne 0,9 : le gain le compense
        fiche.update(mere="M_Astro_Interieur", orm=T["orm"], normale=T["normale"], gain=round(m["gain"] / .9, 4), rugosite=round(m["rugosite"] - .5, 3))
    else:
        fiche["couleur"] = [min(1, x / .9) for x in c]
    fiche["couleur"] = [round(x, 4) for x in fiche["couleur"]]
    MAT["MI_" + nom] = fiche
    return "MI_" + nom


for m in interieurs["modeles"]:
    nom = Path(m["fbx"]).stem
    a = A[nom + ".fbx"]
    sorte = {"batiment": "Coques", "livre": "Livres"}.get(m["type"], "Meubles")
    f = base(nom, "interieurs", "Interieurs/" + sorte, a, 0)
    f.update(id=m["id"], titre=m["nom"], coloris={v["id"]: {"nom": v["nom"], "matieres": {}} for v in m["variantes"]},
             matieres={e: matiere_interieur(e) for e in f["emplacements"]}, collisions=sum(x["nom"].startswith("UCX_") for x in a["mail"]),
             prises={n[0][7:]: ue(n[2]) for n in a["nuls"] if n[0].startswith("SOCKET_")})
    if m.get("auteur"):
        f["auteur"] = m["auteur"]


def eclairage(p):
    """Regroupe les surfaces lumineuses proches et de même couleur : toute la lumière est gardée, avec peu de lampes.

    60 lumens par m² : échelle habituelle d'Unreal (soleil à quelques lux), celle des matières lumineuses du lot.
    """
    L = [q for q in p["lumieres"] if q["surface"] > 0]
    if not L:
        return []
    P = np.array([[q["x"], q["y"], q["z"]] for q in L], float)
    C = np.array([lineaire(q["couleur"]) for q in L])
    F = np.array([q["surface"] for q in L], float)
    limite = int(min(48, max(12, p["dimensions"][0] * p["dimensions"][1] / 60000)))
    groupes, X, W = [[i] for i in range(len(L))], np.hstack([P, C * 300]), F.copy()
    while len(groupes) > limite:  # méthode de Ward, une différence de couleur compte comme une distance
        D = ((X[:, None] - X[None]) ** 2).sum(2) * (W[:, None] * W[None] / (W[:, None] + W[None]))
        np.fill_diagonal(D, np.inf)
        a, b = sorted(divmod(int(D.argmin()), len(W)))
        X[a] = (X[a] * W[a] + X[b] * W[b]) / (W[a] + W[b])
        W[a] += W[b]
        groupes[a] += groupes.pop(b)
        X, W = np.delete(X, b, 0), np.delete(W, b)
    out = []
    for g, x, w in sorted(zip(groupes, X, W), key=lambda t: -t[2]):
        i = min(g, key=lambda k: ((P[k] - x[:3]) ** 2).sum())  # sur une vraie source, jamais au milieu d'un meuble
        v = np.array(L[i]["vers"], float)
        n = np.linalg.norm(v)
        q = P[i] + (v / n * 15 if n > .05 else [0, 0, -25])  # devant la surface, sinon la lampe s'ombrage elle-même
        etendue = float(np.sqrt((((P[g] - x[:3]) ** 2).sum(1) * F[g]).sum() / w))
        out.append({"p": ue(q), "couleur": [round(float(c), 4) for c in np.clip(x[3:] / 300, 0, 1)], "lumens": round(float(w) * 60, 2),
                    "rayon": round(min(1500, 500 + 2 * etendue))})
    return out


PIECES, sans_porte, sans_article = {}, set(), {}
for chemin in sorted((PROJET / "interieurs/plans").glob("*.json")):
    p = json.loads(chemin.read_text())
    objets = [{"asset": "SM_" + o["m"], "coloris": o["c"], "p": ue(o["p"]), "yaw": round(-o["r"], 3) + 0.} for o in p["meubles"]]
    for o in p["ouvertures"]:
        if o.get("porte"):
            nom = next((n for n in ("SK_" + o["porte"], "SM_" + o["porte"]) if n in ASSETS), None)
            if nom:
                objets.append({"asset": nom, "coloris": o["coloris"], "p": ue([o["x"], o["y"], o["z"]]), "yaw": round(-o["rz"], 3) + 0.})
            else:
                sans_porte.add(o["porte"])
    # pose : x, y, z, lacet, tangage ; un livre penché de ry autour de Y a un tangage de -ry dans Unreal
    pose = lambda x, y, z, rz, ry=0: [round(v, 2) + 0. for v in (x, -y, z, -rz, -ry)]
    rangees = [{"asset": "SM_" + k, "coloris": None, "poses": [pose(*b) for b in v]} for k, v in (p.get("livres") or {}).items()]
    lots = {}
    for q in p.get("articles") or []:
        lots.setdefault(("SM_" + q["id"], q["c"]), []).append(pose(q["x"], q["y"], q["z"], q["rz"], q.get("ry") or 0))
    for (nom, c), poses in lots.items():
        if nom in ASSETS and c in ASSETS[nom]["coloris"]:
            rangees.append({"asset": nom, "coloris": c, "poses": poses})
        else:
            sans_article[f"{nom} {c}"] = len(poses)
    for o in [{"asset": p["coque"], "coloris": None}, *objets, *rangees]:
        if o["asset"] not in ASSETS or (o["coloris"] and o["coloris"] not in ASSETS[o["asset"]]["coloris"]):
            sys.exit(f"{p['id']} : {o['asset']} ou son coloris {o['coloris']} est inconnu")
    PIECES[p["id"]] = {"nom": p["nom"], "coque": p["coque"], "ambiance": "jour" if p.get("ambiance", "jour") == "jour" else "nuit",
                       "objets": objets, "rangees": rangees, "lumieres": eclairage(p)}
print({k: (len(v["objets"]), sum(len(r["poses"]) for r in v["rangees"])) for k, v in PIECES.items()}, "portes absentes :", sorted(sans_porte), "articles absents :", sans_article)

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
          max(M, key=lambda x: x["triangles"]),
          max((f for f in ASSETS.values() if f["genre"] == "exterieur" and f.get("mobiles")), key=lambda x: len(x["os"])),
          ASSETS["SM_exterieur_banc_vague"], ASSETS["SM_exterieur_entree_metro"]):
    for n in (f["nom"], f["nom"].replace("SK_", "SM_", 1)):
        if n in ASSETS and n not in essai:
            essai.append(n)
essai += [n for n, f in ASSETS.items() if f["dossier"].endswith("/Dernier_metro") or "porte_bibliotheque" in n]
essai += ["SM_produit_canette_soda", "SM_produit_bouteille_the", "SM_produit_sachet_chips", "SM_aliment_ramen_shoyu", "SM_aliment_pomme",
          "SK_animal_renard", "A_animal_renard_Marche", "SK_animal_pigeon", "SM_vegetation_chene", "SM_vegetation_rocher_moussu", "SM_vegetation_amanite",
          "SM_lieu_laveuse_pro_1", "SM_interieur_livre_015"]
if set(essai) - set(ASSETS):
    sys.exit(f"essai : assets inconnus {set(essai) - set(ASSETS)}")
(ICI / "donnees_unreal.json").write_text(json.dumps(
    {"version": 1, "essai": essai, "regles_cles": habits["regles_cles"], "regle_cache_par": habits["regle_cache_par"],
     "matieres": MAT, "squelettes": SQUELETTES, "pieces": PIECES, "assets": ASSETS}, ensure_ascii=False, separators=(",", ":")))
print(len(ASSETS), "assets,", len(MAT), "matières,", len({m for f in ASSETS.values() for m in f.get("matieres", {}).values()}), "pour les coloris de départ, essai :", len(essai))
print(essai)

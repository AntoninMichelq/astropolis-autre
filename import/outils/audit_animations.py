"""Lit les FBX d'animation bruts et les compare au squelette du modèle.

Usage : python3 -I audit_animations.py <dossier des fbx> <catalogue.json des livres ou des portes> <fichier audit_*.json à écrire>
"""
import json
import os
import sys
from multiprocessing import Pool

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from audit import ch, lis, lit, nom

SECONDE = 46186158000
CIBLES = {b"Lcl Translation": 0, b"Lcl Rotation": 1, b"Lcl Scaling": 2}


def lire(f):
    r, os_ = lis(f), lit(f)["os"]
    O = {o.props[0]: o for o in ch(r, b"Objects")[0].elems}
    noeuds, courbes = {}, []
    for c in ch(r, b"Connections")[0].elems:
        t, a, b = c.props[:3]
        if t == b"OP" and a in O and b in O:
            if O[a].id == b"AnimationCurveNode" and O[b].id == b"Model":
                noeuds[a] = (nom(O[b].props[1]), CIBLES.get(c.props[3]))
            elif O[a].id == b"AnimationCurve":
                courbes.append((a, b, "XYZ".index(c.props[3].decode()[-1])))
    P, debut, fin, pas = [], [], [], set()
    vus, ech = set(), 0.0
    boucle = 0.0
    for a, b, _ in courbes:
        if b not in noeuds:
            continue
        os_nom, quoi = noeuds[b]
        T = np.asarray(ch(O[a], b"KeyTime")[0].props[0]) / SECONDE
        V = np.asarray(ch(O[a], b"KeyValueFloat")[0].props[0])
        if not np.isfinite(V).all():
            P.append("NaN " + os_nom)
        debut.append(T[0]); fin.append(T[-1])
        if len(T) > 1:
            pas.add(round(float(np.diff(T).min()), 4))
        vus.add(os_nom)
        if quoi == 2:
            ech = max(ech, float(abs(V - 1).max()))
        elif quoi == 0:
            boucle = max(boucle, float(abs(V[-1] - V[0])))
        else:
            boucle = max(boucle, float(abs((V[-1] - V[0] + 180) % 360 - 180)))
            if len(V) > 1 and abs(np.diff(V)).max() > 180:
                P.append("saut de rotation " + os_nom)
    return {"P": sorted(set(P)), "prises": sum(o.id == b"AnimationStack" for o in O.values()), "debut": max(debut), "duree": max(fin),
            "fin_min": min(fin), "pas": sorted(pas), "os": {k: v[0] for k, v in os_.items()}, "sans_cle": sorted(set(os_) - vus),
            "echelle": ech, "boucle": boucle}


if __name__ == "__main__":
    dossier, catalogue, sortie = sys.argv[1:4]
    taches, squelettes = [], {}
    c = json.load(open(catalogue))
    for m in c.get("livres") or c["modeles"]:
        sk = {k: v[0] for k, v in lit(os.path.join(dossier, os.path.basename(m["fbx_anime"])))["os"].items()}
        taches += [(a, os.path.basename(a["fbx"]), sk) for a in m["animations"]]
    with Pool(4) as p:
        R = p.map(lire, [os.path.join(dossier, t[1]) for t in taches], 4)
    for (a, f, sk), r in zip(taches, R):
        if r["os"] != sk:
            r["P"].append("squelette différent")
        if r["prises"] != 1 or r["debut"] > 1e-4 or abs(r["duree"] - a["duree"]) > .002 or abs(r["fin_min"] - a["duree"]) > .002:
            r["P"].append("durée %s, attendu %s" % (r["duree"], a["duree"]))
        if a.get("boucle") and r["boucle"] > .05:
            r["P"].append("boucle ouverte %s" % r["boucle"])
        if r["echelle"] > .001:
            r["P"].append("échelle des os %s" % r["echelle"])
    json.dump({f: r for (_, f, _), r in zip(taches, R)}, open(sortie, "w"))
    print(len(R), "animations, avec alerte", sum(bool(r["P"]) for r in R))
    for (_, f, _), r in list(zip(taches, R)):
        if r["P"]:
            print(f, r["P"][:4])

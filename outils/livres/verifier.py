#!/usr/bin/env python3
"""Relit les fichiers exportés et les compare à la forme calculée.
Usage : python verifier.py <livres (dossier du projet)> [identifiants…]

Contrôles : un seul os racine « root », os et matières attendus, échelle 1, une prise par fichier, 30 images par seconde,
position de chaque os à 1/100 cm, poids, UV, durées, mélange Debut/Fin, aucune page qui traverse une pile."""
import json
import struct
import sys
from pathlib import Path

import bpy
import addon_utils
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from geometrie import DEBUT, FIN, UNI, Livre  # noqa: E402

FORMATS = json.loads((Path(__file__).parent / "formats.json").read_text())
defauts = []


def dire(cond, texte):
    if not cond:
        defauts.append(texte)


def importer(chemin):
    bpy.ops.import_scene.fbx(filepath=str(chemin), automatic_bone_orientation=False, ignore_leaf_bones=False)


def polyligne(p, nom):
    return np.array([p[f"{nom}_{i}"][:2] for i in range(1, 9)] + [p[f"_{nom}_bout"][:2]])


def traverse(livre):
    """Plus grande profondeur d'une feuille dans une pile, sur toutes les poses utiles."""
    pire = 0
    for part in np.linspace(DEBUT, FIN, 7):
        for t in np.linspace(0, 1, 25):
            p = livre.pose(1, part, t, max(0, t * 1.12 - .12))
            piles = [polyligne(p, "droite"), polyligne(p, "gauche")[::-1]]
            for nom in ("feuille_bas", "feuille_haut"):
                f = polyligne(p, nom)
                for pile in piles:
                    x = f[1:, 0]
                    dans = (x > pile[0, 0]) & (x < pile[-1, 0])
                    if dans.any():
                        pire = max(pire, float((np.interp(x[dans], pile[:, 0], pile[:, 1]) - f[1:, 1][dans]).max()))
    return pire


def melange(livre):
    """Écart entre le mélange Debut/Fin fait par le moteur et la pose exacte, au milieu du livre."""
    pire = 0
    for t in np.linspace(0, 1, 9):
        a, b, m = (livre.pose(1, s, t, t) for s in (DEBUT, FIN, (DEBUT + FIN) / 2))
        for nom in ("droite", "gauche", "feuille_bas"):
            x, z = ((a[f"{nom}_1"][i] + b[f"{nom}_1"][i]) / 2 for i in (0, 1))
            for i in range(1, 9):
                angle = (a[f"{nom}_{i}"][2] + b[f"{nom}_{i}"][2]) / 2
                d = livre.joints[i] - livre.joints[i - 1]
                x, z = x + d * np.cos(angle), z + d * np.sin(angle)
            pire = max(pire, float(np.hypot(x - m[f"_{nom}_bout"][0], z - m[f"_{nom}_bout"][1])))
    return pire


def controler(ident, dossier):
    livre, nom = Livre(**FORMATS[ident]), f"livre_{ident}"
    os_attendus, matieres = set(livre.parents()), set(livre.maillage().mat)
    ecart = 0
    # squelette et maillage
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    importer(dossier / f"fbx/SK_{nom}.fbx")
    arm = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    mail = [o for o in bpy.data.objects if o.type == "MESH"]
    dire(len(arm) == 1 and arm[0].name == "Armature", f"{ident} : armature {[o.name for o in arm]}")
    dire(len(mail) == 1, f"{ident} : {len(mail)} maillages")
    o, oa = mail[0], arm[0]
    dire({b.name for b in oa.data.bones} == os_attendus, f"{ident} : os différents")
    dire([b.name for b in oa.data.bones if not b.parent] == ["root"], f"{ident} : racines")
    dire({m.name.split('.')[0] for m in o.data.materials} == matieres, f"{ident} : matières {[m.name for m in o.data.materials]}")
    dire({p.material_index for p in o.data.polygons} == set(range(len(matieres))), f"{ident} : matière sans face")
    dire(all(abs(sum(g.weight for g in v.groups) - 1) < 1e-3 and len(v.groups) <= 8 for v in o.data.vertices), f"{ident} : poids")
    uv = {}
    for p in o.data.polygons:
        n = o.data.materials[p.material_index].name
        for b in p.loop_indices:
            uv.setdefault(n, []).append((*o.data.uv_layers[0].data[b].uv, *o.data.vertices[o.data.loops[b].vertex_index].co))
    for n, L in uv.items():
        L = np.array(L)
        if n.startswith(("page_", "feuille_")):
            dire(np.allclose([L[:, :2].min(0), L[:, :2].max(0)], [[0, 0], [1, 1]], atol=1e-4), f"{ident} : UV de {n}")
            sens = np.corrcoef(L[:, 0], L[:, 2])[0, 1]
            dire(sens > .9 if n in ("page_droite", "feuille_recto") else sens < -.9, f"{ident} : {n} en miroir")
    # sens des faces, livre fermé : une face à l'envers serait invisible en jeu
    attendu = {"page_droite": (2, 1), "page_gauche": (2, -1), "feuille_recto": (2, 1), "feuille_verso": (2, -1)}
    m = livre.maillage()
    P, mat = np.array(m.pts), np.array(m.mat)
    coins = P[np.array(m.faces)]
    N = np.cross(coins[:, 2] - coins[:, 0], coins[:, 3] - coins[:, 1])
    C = coins.mean(1) - [livre.plat / 2, 0, livre.dos / 2]
    for n, (axe, signe) in attendu.items():
        dire((N[mat == n][:, axe] * signe > 0).all(), f"{ident} : {n} à l'envers")
    lateral = np.abs(N[:, 1]) > .9 * np.linalg.norm(N, axis=1)
    dire((np.sign(N[lateral, 1]) == np.sign(C[lateral, 1])).all(), f"{ident} : chants à l'envers {set(mat[lateral][np.sign(N[lateral, 1]) != np.sign(C[lateral, 1])])}")
    plats = (np.abs(N[:, 2]) > .9 * np.linalg.norm(N, axis=1)) & ~lateral
    dehors = np.array([m.uv[f[0]] != UNI for f in m.faces])  # le dedans des plats est d'une seule couleur
    for n, s in (("couverture", 1), ("garde", -1)):
        q = plats & (mat == n) & dehors
        dire((np.sign(N[q, 2]) == s * np.sign(C[q, 2])).all(), f"{ident} : {n} à l'envers")
    q = (np.abs(N[:, 0]) > .9 * np.linalg.norm(N, axis=1)) & (mat != "garde") & dehors
    dire((np.sign(N[q, 0]) == np.sign(C[q, 0])).all(), f"{ident} : dos ou gouttière à l'envers {set(mat[q][np.sign(N[q, 0]) != np.sign(C[q, 0])])}")
    taille = np.ptp(np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices]), axis=0)
    # animations
    for clip, duree, pose in livre.animations():
        avant = set(bpy.data.objects)
        actions = set(bpy.data.actions)
        importer(dossier / f"fbx/A_{nom}_{clip}.fbx")
        nouv = [x for x in bpy.data.objects if x not in avant]
        prises = [a for a in bpy.data.actions if a not in actions]
        a = [x for x in nouv if x.type == "ARMATURE"][0]
        dire(len(prises) == 1, f"{ident} {clip} : {len(prises)} prises")
        dire({b.name for b in a.data.bones} == os_attendus, f"{ident} {clip} : os différents")
        n = round(duree * 30)
        d, f = prises[0].frame_range
        dire(round(f - d) == n, f"{ident} {clip} : {f - d} images au lieu de {n}")
        for i in sorted({0, n // 5, n // 2, n * 4 // 5, n}):
            bpy.context.scene.frame_set(int(d) + i)
            p = livre.pose(**pose(i / n))
            for b in a.pose.bones:
                h = a.matrix_world @ b.head
                k = 100 if bpy.context.scene.unit_settings.scale_length == 1 else 1
                e = np.hypot(h.x * k - p[b.name][0], h.z * k - p[b.name][1])
                ecart = max(ecart, float(e))
                dire(max(abs(s - 1) for s in b.scale) < 1e-3, f"{ident} {clip} : échelle de {b.name}")
        for x in nouv:
            bpy.data.objects.remove(x)
    dire(ecart < .01, f"{ident} : os décalés de {ecart:.3f} cm")
    # collision du maillage fixe
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("io_scene_fbx")
    importer(dossier / f"fbx/SM_{nom}.fbx")
    noms = sorted(x.name for x in bpy.data.objects)
    dire(noms == [f"SM_{nom}", f"UCX_SM_{nom}_00"], f"{ident} : objets du SM {noms}")
    # GLB
    g = (dossier / f"glb/{nom}.glb").read_bytes()
    j = json.loads(g[20:20 + struct.unpack("<I", g[12:16])[0]])
    dire({a["name"] for a in j["animations"]} == {c for c, *_ in livre.animations()}, f"{ident} : animations du GLB {[a['name'] for a in j['animations']]}")
    fond, mel = traverse(livre), melange(livre)
    dire(fond < .03, f"{ident} : une page traverse une pile de {fond:.3f} cm")
    dire(mel < .6, f"{ident} : mélange à {mel:.2f} cm de la pose exacte")
    print(f"{ident:16} écart des os {ecart:.4f} cm, traversée {fond:.3f} cm, mélange {mel:.2f} cm, taille {np.round(taille * 100, 1)}")


if __name__ == "__main__":
    for i in sys.argv[2:] or FORMATS:
        controler(i, Path(sys.argv[1]))
    print(f"{len(defauts)} défaut(s)", *sorted(set(defauts)), sep="\n")
    sys.exit(bool(defauts))

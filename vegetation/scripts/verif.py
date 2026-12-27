"""python verif.py : compare chaque FBX relu (audit.py), chaque GLB et chaque vignette avec le catalogue"""
import json, os, re, struct, sys
D = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/vegetation/'; C = json.load(open(D + 'catalogue.json')); A = {}
for f in sys.argv[2:]: A.update(json.load(open(f)))
E = []; ids = [m['id'] for m in C['modeles']]; assert len(ids) == len(set(ids))
for m in C['modeles']:
    a = A.get(os.path.basename(m['fbx']))
    if not a: E.append(m['id'] + ' : pas relu'); continue
    L = [x for x in a['mail'] if '_LOD' in x['nom']]; U = [x for x in a['mail'] if x['nom'].startswith('UCX_')]
    if len(L) != len(m['lods']): E.append(f"{m['id']} : {len(L)} LOD au lieu de {len(m['lods'])}")
    if len(U) != m['collisions']: E.append(f"{m['id']} : {len(U)} collisions au lieu de {m['collisions']}")
    for x, l in zip(sorted(L, key=lambda x: x['nom']), m['lods']):
        if x['mats'] != sorted(m['matieres']): E.append(f"{x['nom']} : emplacements {x['mats']} / {sorted(m['matieres'])}")
        if abs(x['tri'] - l['triangles']) > 2: E.append(f"{x['nom']} : {x['tri']} triangles / {l['triangles']}")
        if x['degen'] or x['ngones'] or x['Normals'] != 1 or x['UV'] != 1 or x['Colors'] != 1: E.append(x['nom'] + ' : maillage')
    d = [b - c for b, c in zip(L[0]['max'], L[0]['min'])]
    if max(abs(p - q) for p, q in zip(d, m['dimensions'])) > .5: E.append(f"{m['id']} : taille {d} / {m['dimensions']}")
    for z, x in m['matieres'].items():
        if not x['masque'] and 'orm' not in x: E.append(f"{m['id']} {z} : pas d'ORM")
        for k in ('couleur', 'normale', 'orm'):
            if k in x and not os.path.exists(D + x[k]): E.append(x[k] + ' manque')
    g = open(D + m['glb'], 'rb').read(); n = struct.unpack('<I', g[12:16])[0]; j = json.loads(g[20:20 + n])
    if struct.unpack('<I', g[8:12])[0] != len(g) and struct.unpack('<I', g[8:12])[0] > len(g): E.append(m['glb'] + ' tronqué')
    if {x['name'] for x in j['materials']} - set(m['matieres']): E.append(m['glb'] + ' : matières')
    for v in m['variantes']:
        if not os.path.exists(D + v['vignette']) or os.path.getsize(D + v['vignette']) < 1500: E.append(v['vignette'] + ' manque')
print(len(ids), 'modèles,', len(E), 'erreurs'); print('\n'.join(E[:40]))

# Animaux d'Astropolis

26 espèces, 80 robes, 88 animations en boucle. Tout est original, fabriqué par les scripts du dossier `scripts/`.

| Dossier | Contenu |
|---|---|
| `fbx/SK_animal_<nom>.fbx` | l'animal, en centimètres, posé au sol, tourné vers -Y |
| `fbx/lods/` | deux niveaux allégés (`_LOD1`, `_LOD2`), mêmes matières, même squelette |
| `fbx/A_animal_<nom>_<animation>.fbx` | une animation par fichier, 30 images par seconde |
| `textures/` | `T_animal_<nom>_<robe>` couleur, `_N` relief (DirectX), `_ORM` occlusion, rugosité, métal, `_oeil_` yeux, `_plumes_` plumes, nageoires ou ailes |
| `textures_web/` | robes allégées pour le site |
| `glb/`, `vignettes/` | modèles et images du site |
| `catalogue.json` | la fiche de chaque animal : tailles, matières, robes, animations, vitesses |

## Dans Unreal

La commande `animaux` de `importer_astropolis.py` importe tout.

- **Squelettes.** Les quadrupèdes ont tous les 38 mêmes os, avec les noms du mannequin d'Unreal pour les pattes (`thigh_l`, `calf_l`, `upperarm_l`…). Les six oiseaux partagent un second squelette. Grenouille, carpe et papillon ont chacun le leur. Chaque animal a des proportions différentes : ses animations sont faites pour lui.
- **Pose de départ.** Oiseaux ailes ouvertes, grenouille pattes arrière écartées. C'est voulu : l'animation `Repos` replie les ailes et assoit la grenouille.
- **Vitesse.** Les animations restent sur place. `vitesse_cm_s` dans le catalogue donne la vitesse de déplacement qui évite aux pattes de glisser.
- **Matières.** `Corps`, `Poils` (mèches opaques, à deux faces), `Yeux`, et selon l'espèce `Plumes`, `Nageoires` ou `Ailes` (à deux faces). Aucune transparence.
- **Changer de robe** : remplacer les textures de couleur, le relief reste le même.

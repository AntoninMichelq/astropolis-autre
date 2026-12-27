# Végétation d'Astropolis

376 modèles et 899 versions de couleur : arbres, conifères, palmiers et bambous, fruitiers, buissons et haies, fleurs, herbes et fougères, champignons, bois mort, rochers, plantes d'eau, lianes, cultures.

- `fbx/` : un fichier par modèle, en centimètres, quatre niveaux de détail, collisions simples pour les troncs, haies et rochers.
- `textures/` : partagées entre tous les modèles. `_C` couleur, `_N` relief, `_O` occlusion, rugosité et métal.
- `glb/` et `vignettes/` : pour le site.
- `catalogue.json` : la fiche de chaque modèle (tailles, matières, couleurs, force du vent).
- `scripts/` : tout ce qui a servi à fabriquer le lot.

## Dans Unreal

Le script `importer_astropolis.py` importe tout avec la commande `vegetation` : il crée les matières avec le vent, la lumière à travers les feuilles et une petite différence de teinte d'un arbre à l'autre.

Pour planter une forêt : mode Foliage, puis glisser les modèles dans la palette. Pour garder de bonnes performances :

- régler « Cull Distance » : environ 5 000 à 8 000 cm pour l'herbe et les fleurs, 15 000 pour les buissons, aucune pour les arbres ;
- régler « World Position Offset Disable Distance » : environ 6 000 cm, le vent ne se voit plus au-delà ;
- couper les ombres de l'herbe et des petites fleurs.

Le vent se règle dans la matière : `Vent` (force en cm) et `VentVitesse`.

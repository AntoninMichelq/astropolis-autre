# Fichiers pour Unreal Engine 5.9

- `corps/` : les deux corps à habiller, à importer en premier (Skeletal Mesh). Ils créent le squelette.
- `habits/<catégorie>/<femme ou homme>/` : un FBX par habit. À importer avec le squelette du corps correspondant et « Import Morph Targets » activé.
- `personnages/`, `textures/`, `outils/` : personnages complets, textures d'origine et add-on Blender.

Les coloris (couleurs des matériaux zone_1, zone_2, zone_3) et les règles d'assemblage sont dans la branche `main` : `donnees/catalogue.json` et `js/fiches.js`.
Ces fichiers ont été vérifiés dans Blender, pas encore dans Unreal.

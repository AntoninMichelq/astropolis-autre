# Fichiers pour Unreal Engine 5.9

**Pour tout importer, suivre [import/LISEZMOI.md](import/LISEZMOI.md)** : un script règle l'import, pose les couleurs et contrôle chaque asset. Commencer par son essai.

- `import/` : le script d'import, ses données et son mode d'emploi.
- `corps/` : les deux corps à habiller. Ils créent les squelettes.
- `habits/<catégorie>/<femme ou homme>/` : un FBX par habit.
- `habits/correctif/` : à passer sur les hauts avant l'import, sinon le bas peut les traverser sous une veste. Le script d'import le fait tout seul. Pour le faire à la main, depuis ce dossier, avec Python 3.7 ou plus : `python habits/correctif/corriger_hauts.py .` (680 hauts corrigés attendus).
- `meubles/<lieu>/` : `SM_` pour le meuble fixe, `SK_` pour la version avec des parties mobiles.
- `exterieur/<famille>/` : mobilier urbain, signalisation, éclairage, voirie, etc., rangés comme les meubles.
- `portes/` : 56 portes d'immeubles animées, avec leur mode d'emploi [portes/LISEZMOI.md](portes/LISEZMOI.md).
- `interieurs/` : laverie, bibliothèque et épicerie : coques, meubles, livres et plans, avec leur mode d'emploi [interieurs/LISEZMOI.md](interieurs/LISEZMOI.md). Le script d'import monte les pièces.
- `produits/` : articles des magasins, un FBX par modèle et une étiquette par version.
- `aliments/` : 397 aliments. `animaux/` : 26 espèces animées, versions allégées dans `animaux/fbx/lods/`. `vegetation/` : 376 plantes, arbres, champignons et rochers.
- Ces cinq dossiers ont tous un dossier `fbx/`, un dossier `textures/` et un `catalogue.json` qui relie les deux.
- `livres/` : 12 livres animés, avec leur mode d'emploi [livres/LISEZMOI.md](livres/LISEZMOI.md).
- `marques/` : logos des marques fictives.
- `personnages/`, `textures/`, `outils/` : personnages complets, textures d'origine et add-on Blender.

Les règles d'assemblage des habits sont aussi dans la branche `main` : `donnees/catalogue.json` et `js/fiches.js`.
Ces fichiers ont été vérifiés dans Blender et le script sur une imitation d'Unreal, pas encore dans Unreal.

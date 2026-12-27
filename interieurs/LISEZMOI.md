# Intérieurs détaillés pour Unreal 5.9

Lu et remonté dans Blender à partir des FBX. Jamais essayé dans Unreal.

- `catalogue.json` : `modeles` (coques de type `batiment`, meubles `lieu_…`, livres `interieur_livre_…`) et `matieres`, une seule liste partagée par tout le lot.
- `matieres` d'un modèle : liste des noms d'emplacements. Chaque nom est une clé de `matieres` à la racine.
- Une matière : `couleur` (hex sRGB) x `gain` x texture `couleur` ; `rugosite` + (vert de `orm` - 0,5) ; `metal` et `opacite` en nombres ; `lumiere` = force d'émission ; `normale` au format OpenGL. Sans texture `couleur`, ne pas appliquer `gain`.
- Le `gain` vaut 2 parce que les textures sont neutres, avec une moyenne linéaire de 0,5 : une même texture sert à toutes les couleurs.
- Couleur de sommet, rouge : 0,82 = teinte normale ; plus ou moins selon les lames et les dalles. Même formule que les autres lots, OmbreMin 0,45, résultat à diviser par 0,9.
- `plans/<lieu>.json` : `coque`, `meubles` (m, c, p en cm, r en degrés), `lumieres`, `ouvertures` (porte à poser), `livres` ({modèle : [[x, y, z, rz, ry], …]}) et `articles` ({id, c = variante, x, y, z, rz}). Repère de l'atelier : Unreal = (x, -y, z), lacet = -r. Pour `ry` (livre penché), roulis ou tangage à vérifier à l'essai.
- La bibliothèque a 6 470 livres pour 128 modèles : poser chaque modèle en instances (HISM), pas en acteurs. Pour prendre un livre, retirer l'instance et créer un acteur.
- `tablettes` : surfaces de rangement de chaque rayon, en cm, dans le repère du meuble.
- L'épicerie a 4 459 `articles` (modèles et étiquettes de `/mnt/project-files/produits/`) : même méthode, en instances.
- Un meuble a 1 à 21 emplacements de matière (le comptoir de caisse en a le plus). C'est plus que la règle des 3 ou 4 : les matières sont partagées par tout le lot, et la qualité passe avant.

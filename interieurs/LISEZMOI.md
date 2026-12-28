# Intérieurs détaillés pour Unreal 5.9

94 lieux, 1814 modèles, environ 380 Mo (28 décembre 2026). Chaque FBX a été relu et comparé à sa source. Cinq lieux ont été remontés dans Blender à partir des FBX et ressemblent aux images du site. Jamais essayé dans Unreal.

- `catalogue.json` : `modeles` (coques `interieur_<lieu>` de type `batiment`, meubles `lieu_…`, livres `interieur_livre_…`) et `matieres`, une seule liste partagée par tout le lot.
- `matieres` d'un modèle : liste des noms d'emplacements. Chaque nom est une clé de `matieres` à la racine. Un meuble a 9 emplacements au plus ; les coques en ont parfois davantage.
- Une matière : `couleur` (hex sRGB) x `gain` x texture `couleur` ; `rugosite` + (vert de `orm` - 0,5) ; `metal` et `opacite` en nombres ; `lumiere` = force d'émission ; `normale` au format OpenGL. Sans texture `couleur`, ne pas appliquer `gain`.
- Le `gain` vaut 2 parce que les textures sont neutres, avec une moyenne linéaire de 0,5 : une même texture sert à toutes les couleurs.
- Affiches, enseignes et étiquettes : une planche par lieu, `T_interieur_affiches_<lieu>`. La laverie, la bibliothèque et l'épicerie partagent `T_interieur_affiches`.
- Un meuble utilisé par plusieurs lieux n'est livré qu'une fois.
- Couleur de sommet, rouge : 0,82 = teinte normale ; plus ou moins selon les lames et les dalles. Même formule que les autres lots, OmbreMin 0,45, résultat à diviser par 0,9.
- `plans/<lieu>.json` : `coque`, `ambiance` (jour ou nuit), `meubles` (m, c, p en cm, r en degrés), `lumieres`, `ouvertures` (porte à poser), `livres` ({modèle : [[x, y, z, rz, ry], …]}) et `articles` ({id, c = variante, x, y, z, rz, ry facultatif}). Repère de l'atelier : Unreal = (x, -y, z), lacet = -r. Pour `ry` (livre ou article penché), roulis ou tangage à vérifier à l'essai.
- Les `articles` sont ceux de `/mnt/project-files/produits/` (`produit_…`) et `/mnt/project-files/aliments/` (`aliment_…`), non recopiés ici. Il y en a jusqu'à 11 700 dans un lieu : les poser en instances (HISM). Pour en prendre un, retirer l'instance et créer un acteur.
- `tablettes` : surfaces de rangement de chaque rayon, en cm, dans le repère du meuble.
- Le paysage derrière les fenêtres n'existe que sur le site.
- Fabrication : `scripts/x/ue.sh` (export et contrôle), `scripts/x/GUIDE.md` (style et règles).

# Format d'un nouveau lot pour l'import Unreal

Pour les fils qui créent des assets. Un lot qui suit ce format s'ajoute au script en quelques minutes.
Rien ici n'a encore tourné dans le vrai Unreal : livrer d'abord un petit lot de 3 à 5 modèles, l'essai se fait dessus.

## Dossier

`/mnt/project-files/<genre>/` avec `catalogue.json`, `fbx/`, `textures/`, `glb/`, `vignettes/`.

- Un nom de FBX ou de PNG est unique dans tout le projet, pas seulement dans le lot : `SM_<genre>_<id>.fbx`, `T_<genre>_<nom>.png`. Le script retrouve les fichiers par leur nom.
- Nom du fichier = nom de l'asset dans Unreal. Sans accent, sans espace, 60 caractères au plus.
- Un id livré ne change jamais. Un FBX refait est réimporté tout seul.

## Fiche dans `catalogue.json`, liste `modeles`

Obligatoire : `id`, `nom`, `lieux` (le premier donne le dossier dans Unreal), `fbx`, `variantes` (`id`, `nom`, `couleurs`).
Selon le cas : `marque`, `points`, `collisions`, `fbx_anime`, `mobiles`, `animations` (`nom`, `fbx`, `duree`, `boucle`), comme dans `portes/catalogue.json`. Repère du GLB : mètres, Y vers le haut.

## Maillage

- FBX en centimètres, échelle 1, objet posé au sol, origine dessous. Sommets, UV et normales propres.
- Collisions `UCX_<nom de l'asset>_00`, convexes, une à quatre pour un petit objet.
- Un objet que l'on prend : point `prise_1` pour la main, dans le FBX (`SOCKET_prise_1`) et dans `points`.
- Couleurs de sommets : R = ombrage (1 = clair), sur tous les maillages sans texture.
- Au plus 3 ou 4 emplacements de matière par objet, 1 ou 2 pour un petit objet posé en grand nombre.

## Niveaux de détail

Pour ce qui se répète beaucoup (végétation, produits en rayon, animaux). Au choix :

- un groupe FBX `LodGroup` avec `<nom>_LOD0` à `<nom>_LOD3` ;
- ou des fichiers séparés, champ `fbx_lods` (niveaux 1, 2, etc.), pour un modèle à squelette : même squelette et mêmes emplacements que le modèle ;
- ou rien : le script peut réduire le maillage dans Unreal.

Donner le nombre de niveaux dans la fiche, champ `lods` (sans ce champ, 3 pour les produits et les aliments, 4 au-dessus de 20 000 triangles). Les niveaux gardent les mêmes emplacements de matière.

## Textures

- PNG ou JPG (JPG conseillé sans transparence, qualité 90 ou plus), côtés en puissance de 2 (256 à 2048), partagées autant que possible : une planche par marque ou par famille, pas une image par produit.
- `matieres` dans la fiche : pour chaque emplacement, soit `"textures/T_x.png"`, soit un objet `{"couleur", "normale", "orm", "masque", "deux_faces", "translucide"}`. Le premier coloris multiplie la couleur de la texture : laisser blanc si la texture est déjà colorée.
- Quand la texture change d'une variante à l'autre : `texture_pleine` dans la variante et `matiere_variante` dans la fiche (comme `produits/`), ou un `matieres` complet par variante (comme `aliments/`). Une même texture de couleur va toujours avec le même ORM et le même relief.
- Emplacement translucide sans texture : `{"teinte" ou "couleur", "opacite", "rugosite"}`.
- Les couleurs de sommets multiplient la texture : blanc là où il n'y a pas d'ombrage.
- Couleur en sRGB, avec l'alpha pour le masque. Normales au format OpenGL (vert vers le haut) : le script retourne le vert. ORM : R = occlusion, G = rugosité, B = métal, sans sRGB.

## Squelettes et animations

- Un squelette par famille d'animaux (quadrupède moyen, oiseau, poisson, etc.), partagé par tous les modèles qui ont les mêmes os, les mêmes noms et la même hiérarchie. Le dire dans la fiche : `squelette_de` = nom de l'asset qui crée le squelette.
- Un seul os racine, à l'origine. Pas d'échelle animée sur les os. 4 influences par sommet, 8 au plus.
- Une animation par fichier `A_<id>_<Nom>.fbx`, 30 images par seconde, première image à 0. Une boucle finit exactement sur sa première pose.
- Poses clés (morph targets) : mêmes noms d'un modèle à l'autre.

## Avant de prévenir

Relire avec `python3 -I audit.py <dossier fbx> <sortie.json>` (dans ce dossier) : 0 alerte. Pour les animations : `audit_animations.py`.

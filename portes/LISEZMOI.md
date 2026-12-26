# Portes d'immeubles et interface d'interaction

56 portes, 181 coloris. Tout est décrit dans `catalogue.json`. Les fichiers ont été relus dans Blender, jamais essayés dans Unreal.

## Fichiers

- `fbx/SM_<id>.fbx` : porte fixe, avec collisions (`UCX_`) et points (`SOCKET_`).
- `fbx/SK_<id>.fbx` : porte animable, un os par partie mobile.
- `fbx/A_<id>_Ouvrir.fbx` et `A_<id>_Fermer.fbx` : les animations, à 30 images par seconde.
- `glb/` pour le web, `vignettes/` pour les aperçus, `scripts/` pour refabriquer.

Matières `zone_1` à `zone_3` : couleurs du coloris (`variantes`). Les autres sont fixes.

## Poser une porte

L'origine est au sol, au centre du trou. La rue est du côté -Y dans Blender, l'intérieur du côté +Y. Le mur fait 20 cm.

| `ouverture.type` | Trou, en cm |
| --- | --- |
| simple | 100 x 220 |
| large | 120 x 220 |
| double | 180 x 230 |
| monumentale | 240 x 300 |
| automatique | 240 x 250 |
| ascenseur | 120 x 220 |
| rideau | 300 x 250 |

Les battants s'ouvrent vers l'intérieur, sauf le coffre-fort qui s'ouvre vers la rue. Les ascenseurs demandent 50 cm de mur plein de chaque côté. `ouverture.passage` donne la largeur et la hauteur libres une fois la porte ouverte.

## Ouvrir une porte

Deux façons au choix :

- jouer `Ouvrir` puis `Fermer` ;
- faire tourner ou glisser les os avec les images clés `cles_ouvrir` et `cles_fermer` de chaque partie mobile (seconde, puis degrés ou mètres).

Dans le catalogue, `points`, `collisions` et `axe` suivent le repère du GLB : mètres, Y vers le haut, rue vers +Z. Dans les FBX, les points sont déjà en place. Les collisions sont données par partie (`sur`) : celles des battants doivent suivre leur os.

Repères utiles : `interagir_1` (où afficher l'invite), `debout_1` (joueur côté rue), `debout_2` (joueur à l'intérieur), `prise_*` (poignées, pour la main).

## L'interface, la même pour toutes les interactions

Exemple jouable : dossier `portes/` du repo astropolis-autre. Les règles sont dans `portes/js/regles.js`. À refaire en UMG.

- De loin : un point blanc sur l'objet. De près (environ 2 m dans le jeu) et devant soi : l'invite, à côté du point, toujours entière dans l'écran.
- Une invite contient la touche, le verbe, et le nom du lieu ou de l'objet dessous.
- Un seul objet à la fois : le plus centré dans le regard.
- Deux choix au plus : E pour le premier, F pour le second. Au doigt, on touche l'invite.

| Mode | Quand | Ce qui se passe |
| --- | --- | --- |
| appui | porte normale, s'asseoir, lire, allumer | action immédiate |
| maintien | porte à volant, prendre un objet | un anneau se remplit en 0,9 s ; relâcher annule |
| refus | fermée à clé, hors horaires | cadenas ou horloge, raison écrite, petite secousse |
| auto | porte automatique | aucune invite, la porte s'ouvre à l'approche |

L'invite disparaît pendant le mouvement. Une porte ouverte propose « Fermer », sauf les portes automatiques et les ascenseurs. Une porte ne se referme jamais sur le joueur.

# Livres animés, pour Unreal Engine 5.9

12 livres, 12 pages chacun. Tout est décrit dans `catalogue.json`. Unité : 1 = 1 cm. Fichiers relus dans Blender, jamais essayés dans Unreal.

| Dossier | Contenu |
| --- | --- |
| `fbx/SM_livre_<id>.fbx` | livre fermé, pour décorer, avec collision |
| `fbx/SK_livre_<id>.fbx` | livre à squelette (36 os), à lire |
| `fbx/A_livre_<id>_<clip>.fbx` | une animation par fichier, 30 images par seconde |
| `textures/<id>/` | couverture, garde, tranche et les 12 pages |
| `contenu/<id>.json` | textes, chapitres, texture de chaque page |
| `glb/` | version web, en mètres |

## Faire marcher un livre

Un livre a 7 écrans, numérotés de 0 à 6 (champ `ecrans` : page de gauche, page de droite ; 0 = `T_livre_<id>_garde_page`).

1. **Animations.** Chaque clip existe en `_Debut` (livre ouvert au début) et `_Fin` (à la fin). Jouer les deux en même temps dans un Blend, avec Alpha = écran / 6. L'épaisseur des pages à gauche et à droite suit alors la lecture.
2. **Ouvrir.** Poser les images de l'écran, jouer `Ouvrir`, puis `Lecture` en boucle.
3. **Page suivante**, de l'écran n à n + 1. Avant de jouer `PageSuivante` : `page_gauche` = gauche de n, `feuille_recto` = droite de n, `feuille_verso` = gauche de n + 1, `page_droite` = droite de n + 1. Pendant le clip, faire glisser Alpha de n / 6 à (n + 1) / 6.
4. **Page précédente**, de n à n - 1. `page_gauche` = gauche de n - 1, `feuille_recto` = droite de n - 1, `feuille_verso` = gauche de n, `page_droite` = droite de n. Jouer `PagePrecedente`.
5. **Après chaque page**, poser les images au repos : `page_gauche` et `feuille_verso` = gauche, `page_droite` et `feuille_recto` = droite. Puis `Lecture`.
6. **Fermer.** Jouer `Fermer` avec le même Alpha.

Les images de pages sont étirées en puissance de deux : le modèle les remet aux bonnes proportions. Dans un écran 2D (UMG), utiliser le rapport `page_cm`.
Le site `livres/` du repo montre le résultat attendu ; `js/livre3d.js` applique exactement ces règles.

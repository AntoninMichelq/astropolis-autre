# Importer Astropolis dans Unreal Engine 5.9

## Télécharger les fichiers

Télécharger [toute la branche `unreal` en ZIP](https://github.com/AntoninMichelq/astropolis-autre/archive/refs/heads/unreal.zip) et la décompresser dans un dossier au chemin court, par exemple `C:/astropolis`. Prévoir 15 Go libres pour le ZIP et les fichiers, plus la place du projet Unreal.

Avec Git, les mises à jour suivantes sont plus légères : `git clone --depth 1 --branch unreal https://github.com/AntoninMichelq/astropolis-autre.git C:/astropolis`, puis `git pull` à chaque nouveau lot.

Le ZIP crée un dossier `astropolis-autre-unreal` : adapter les chemins des commandes ci-dessous.

## Importer

1. Dans Unreal, Edit > Plugins : activer **Python Editor Script Plugin** et **Editor Scripting Utilities**, puis redémarrer.
2. Ouvrir un niveau vide.
3. En bas de l'écran, dans la barre de commande (mode « Cmd »), lancer l'essai avec les vrais chemins :

   `py "C:/astropolis/import/importer_astropolis.py" essai "C:/astropolis"`

   57 assets, pris dans chaque sorte, s'importent, sont contrôlés et se posent en ligne dans le niveau.
4. Si l'essai donne « 0 avec défaut » et que l'aspect te va, enregistrer le niveau (Ctrl + S), puis lancer la même commande avec `stable` à la place de `essai` : tout s'importe à la suite. Pour aller par étapes, lancer plutôt une sorte à la fois, dans cet ordre : `habits`, `persos`, `meubles`, `exterieur`, `portes`, `livres`, `produits`, `aliments`, `animaux`, `vegetation`, `interieurs`, puis `coloris`.
5. S'il y a des défauts, envoyer le fichier `Saved/Astropolis/bilan_essai.json` du projet. Pour comparer avec l'ancien importeur, supprimer le dossier Astropolis du Content Browser et ajouter `ancien` à la fin de la commande.

On peut arrêter et relancer : ce qui est déjà importé est sauté, et ce dont le FBX a changé est réimporté. Ajouter `lod` à la fin crée des versions allégées des habits et des persos pour la distance.

## Ce que le script règle

- Un seul squelette pour toutes les femmes, un seul pour tous les hommes : une animation sert à tous les habits.
- Une matière par couleur, partagée (plusieurs centaines au total), au lieu d'une copie par objet.
- Les textures des deux persos, que les FBX ne contiennent pas.
- Les points d'accroche des meubles et des objets de rue, recréés si l'import les oublie.
- Les 680 hauts que le pantalon traversait sous une veste : leurs FBX sont corrigés sur place, dans ton dossier, avant l'import.
- Les pièces meublées : un niveau par pièce dans `/Game/Astropolis/Interieurs`, avec un acteur par meuble, à déplacer librement. Les livres et les articles en rayon sont des instances regroupées dans l'acteur « Articles en rayon », pour rester légers : pour en prendre un, le jeu retire l'instance et crée l'objet à sa place. Quand une pièce change, son niveau est refait, sauf si tu l'as modifié : il est alors laissé tel quel et cité dans le journal. Les niveaux importés le 27 décembre sont aussi laissés : supprimer `L_laverie`, `L_bibliotheque` et `L_epicerie` pour avoir leur nouvelle version. La lumière, le ciel et le soleil (ou la nuit) sont une estimation à ajuster. Enregistrer le niveau ouvert avant de lancer `interieurs`.

## Données pour le jeu

`donnees_unreal.json` donne pour chaque asset ses coloris, ses parties à cacher, ses morph targets et, pour les objets animables, les os qui bougent avec leur axe et leurs limites, déjà dans le repère d'Unreal (centimètres, degrés).
L'axe des rotations suit la formule de FQuat (axe, angle).

## Portes

Chaque porte existe en version fixe (`SM_`, avec collisions) et en version animée (`SK_`, avec les animations `Ouvrir` et `Fermer`). Les niveaux des pièces utilisent la version animée, qui n'a pas de collision : les blocs à placer sont dans `portes/catalogue.json`, champ `collisions`. Le déclenchement et l'interface d'ouverture restent à brancher dans le jeu.

## Végétation et animaux

Pour peindre une forêt, glisser les arbres et les fleurs dans le mode Foliage. Le vent coûte cher de loin : régler « World Position Offset Disable Distance » sur chaque type de feuillage.
Les animaux ont chacun leurs animations, à brancher dans le jeu ; `vitesse_cm_s` dans `donnees_unreal.json` donne la vitesse d'avance qui évite le glissement des pattes.

## Livres

Le script importe les livres, leurs animations et toutes leurs pages. La lecture (tourner les pages, écran de lecture) reste à brancher dans le jeu : la marche à suivre est dans `livres/LISEZMOI.md`. Le paramètre à changer sur les matières de pages s'appelle `Page`.

## Ajouter de nouveaux assets

Relancer `outils/audit.py` sur les FBX (et `outils/audit_animations.py` pour les animations), puis `outils/preparer_donnees.py`, puis `outils/essai_import.py`.

# Inventaire Astropolis

Site d'inventaire des assets du jeu : habits, chaussures, accessoires, personnages, textures, références et fichiers.
Chaque asset a une fiche modifiable (nom, statut, catégorie, style, coloris, notes) et un aperçu ; les habits se tournent en 3D et se combinent en tenues.

## Lancer le site

```
npm install
npm start          # puis ouvrir http://localhost:8080
npm test
```

Il n'y a rien à compiler. Le site doit passer par un serveur : ouvrir `index.html` directement ne marche pas.

## Où sont les modifications

- Version en ligne sur claude.ai : dans la base du site, retrouvée sur tous les appareils.
- Site public (GitHub Pages) ou lancé depuis ce repo : dans le navigateur seulement. En bas de la liste, « Sauvegarder » et « Restaurer » passent les modifications d'un appareil à l'autre. Les deux versions ne se synchronisent pas.

Une modification ne touche jamais `donnees/catalogue.json`. Elle se pose par-dessus, reliée par l'identifiant de l'asset. On peut donc refaire le catalogue sans rien perdre, tant que les identifiants ne changent pas.

## Ajouter les nouveaux assets du projet

```
npm run donnees -- /mnt/project-files                  # catalogue et images
node outils/modeles.mjs /mnt/project-files      # modèles 3D, compressés par paquets de 6
node outils/modeles.mjs /mnt/project-files --leger ../astropolis-leger/modeles   # version claude.ai (256 Mio au plus)
python3 outils/leger.py ../astropolis-leger   # suite de la version claude.ai : catalogue et images allégés
npm test                                               # vérifie que chaque fichier est là
```

`construire.py` range aussi les fichiers pour Unreal dans `../astropolis-unreal`, copie de travail de la branche `unreal` : les y enregistrer et les envoyer avant le site.

- Les habits viennent de `habits/catalogue.json`, les meubles et bâtiments de `meubles/catalogue.json`, les objets d'extérieur de `exterieur/catalogue.json`, les portes de `portes/catalogue.json` (dossier du projet).
- Les modes (Habits, Meubles, Bâtiments, Extérieur…) et leurs catégories sont dans `js/fiches.js`.
- Les autres assets sont listés à la main dans `outils/autres.json`, les tenues de départ dans `outils/tenues.json`.

## Importer dans Unreal Engine 5.9

Les FBX, les textures et l'add-on Blender sont sur la branche [`unreal`](https://github.com/AntoninMichelq/astropolis-autre/tree/unreal), car ils pèsent trop lourd pour le site. Chaque fiche a ses boutons de téléchargement.

Le script de [`import/`](https://github.com/AntoninMichelq/astropolis-autre/blob/unreal/import/LISEZMOI.md) importe tout, pose les couleurs et contrôle chaque asset. Son mode d'emploi commence par un essai.

Pour habiller un corps dans le jeu, assembler les pièces avec un Leader Pose Component.

Les règles d'affichage (parties du corps à cacher, morph targets à activer) sont dans `assembler()`, dans `js/fiches.js`.
Les coloris sont des couleurs à mettre sur les matériaux `zone_1`, `zone_2` et `zone_3` : elles sont dans `donnees/catalogue.json`.
Les fichiers ont été réouverts dans Blender et le script essayé sur une imitation d'Unreal, mais rien n'a encore été essayé dans Unreal.

## Livres

`livres/` est une page à part : 12 livres en 3D qui s'ouvrent, se feuillettent et se lisent. Lien direct vers une page : `livres/#ramen_minuit/4`.
Les textes sont dans `outils/livres/contenu/`, les dessins dans `dessins.mjs`, les couvertures dans `styles.mjs`, les tailles dans `formats.json`.
Après un changement, `outils/livres/tout.sh <dossier de travail>` refait les pages, les modèles et les animations, puis relit chaque FBX. Le script s'arrête si un texte déborde de sa page.

`portes/` est une page à part : 56 portes d'immeubles à ouvrir en vue à la première personne, avec l'interface d'interaction commune au jeu. Lien direct vers une porte : `portes/#laverie`.
Les règles de l'interface sont dans `portes/js/regles.js`. Après un changement des modèles, `node outils/portes/site.mjs <dossier des portes> <dossier des meubles>` refait `portes/modeles/`, `portes/vignettes/` et `portes/donnees.json`.

## Organisation

| Dossier | Contenu |
| --- | --- |
| `js/fiches.js` | règles des fiches, des filtres et de l'assemblage des habits |
| `js/magasin.js` | enregistrement et annulation |
| `js/scene3d.js` | visionneuse 3D |
| `js/app.js` | interface |
| `outils/` | préparation des données |
| `livres/` | livres animés et leur interface de lecture |
| `portes/` | portes d'immeubles et interface d'interaction |
| `images/`, `modeles/`, `donnees/` | fichiers produits par `outils/` |

Les fichiers Blender (.blend) ne sont pas dans ce repo, car GitHub refuse les fichiers de plus de 100 Mo. Chaque fiche donne leur chemin dans le dossier du projet.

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
node outils/modeles.mjs /mnt/project-files/habits      # modèles 3D (seuls ceux qui ont changé)
npm test                                               # vérifie que chaque fichier est là
```

- Les habits viennent de `habits/catalogue.json`.
- Les autres assets sont listés à la main dans `outils/autres.json`, les tenues de départ dans `outils/tenues.json`.

## Importer dans Unreal Engine 5.9

Le dossier `unreal/` contient les FBX, les textures et l'add-on Blender. Chaque fiche du site a ses boutons de téléchargement.

1. Importer d'abord `SK_Femme_Corps.fbx` ou `SK_Homme_Corps.fbx` comme Skeletal Mesh. Il crée le squelette.
2. Importer les habits du même corps en choisissant ce squelette, avec « Import Morph Targets » activé.
3. Assembler les pièces sur le corps avec un Leader Pose Component.

Les règles d'affichage (parties du corps à cacher, morph targets à activer) sont dans `assembler()`, dans `js/fiches.js`.
Les coloris sont des couleurs à mettre sur les matériaux `zone_1`, `zone_2` et `zone_3` : elles sont dans `donnees/catalogue.json`.
Ces fichiers ont été réouverts dans Blender, mais pas encore essayés dans Unreal.

## Organisation

| Dossier | Contenu |
| --- | --- |
| `js/fiches.js` | règles des fiches, des filtres et de l'assemblage des habits |
| `js/magasin.js` | enregistrement et annulation |
| `js/scene3d.js` | visionneuse 3D |
| `js/app.js` | interface |
| `outils/` | préparation des données |
| `images/`, `modeles/`, `donnees/`, `unreal/` | fichiers produits par `outils/` |

Les fichiers Blender (.blend) ne sont pas dans ce repo, car GitHub refuse les fichiers de plus de 100 Mo. Chaque fiche donne leur chemin dans le dossier du projet.

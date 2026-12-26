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
- Site lancé depuis ce repo : dans la mémoire du navigateur seulement. Les deux ne se synchronisent pas.

Une modification ne touche jamais `donnees/catalogue.json`. Elle se pose par-dessus, reliée par l'identifiant de l'asset. On peut donc refaire le catalogue sans rien perdre, tant que les identifiants ne changent pas.

## Ajouter les nouveaux assets du projet

```
npm run donnees -- /mnt/project-files                  # catalogue et images
node outils/modeles.mjs /mnt/project-files/habits      # modèles 3D (seuls ceux qui ont changé)
npm test                                               # vérifie que chaque fichier est là
```

- Les habits viennent de `habits/catalogue.json`.
- Les autres assets sont listés à la main dans `outils/autres.json`, les tenues de départ dans `outils/tenues.json`.

## Organisation

| Dossier | Contenu |
| --- | --- |
| `js/fiches.js` | règles des fiches, des filtres et de l'assemblage des habits |
| `js/magasin.js` | enregistrement et annulation |
| `js/scene3d.js` | visionneuse 3D |
| `js/app.js` | interface |
| `outils/` | préparation des données |
| `images/`, `modeles/`, `donnees/` | fichiers produits par `outils/` |

Les FBX pour Unreal et les fichiers Blender ne sont pas dans ce repo : chaque fiche donne leur chemin dans le dossier du projet.

# Articles des magasins

Format : `unreal/outils/FORMAT_LOTS.md`. `catalogue.json` (version 2) fait foi.

- `magasin` : boutique ; `lieux` : rayon (onglet de l'inventaire) ; `pieces` : lieux du jeu où poser l'article.
- Une variante = une étiquette entière (`texture_pleine`, 2048 px : PNG pour le premier lot, JPG pour les autres) sur la matière `emballage`. ORM et relief communs aux variantes. `verre` : translucide, réglages dans `matieres.verre`.
- `glb/leger/` : version légère pour les rayons. `marques/` et `marques.json` : logos et phrases.
- Refaire un lot : `scripts/GUIDE.md`, puis `scripts/tout.sh <lot>` et `scripts/catalogue.py`.

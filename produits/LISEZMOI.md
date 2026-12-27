# Articles des magasins

Premier lot : 12 modèles, 35 références, 12 marques inventées. Fichiers relus dans Blender, jamais essayés dans Unreal.

- `catalogue.json` : dimensions en cm (largeur, profondeur, hauteur), prix, rayon (`lieux`), variantes. Une variante change seulement l'étiquette : `texture_pleine` (Unreal, 2048 px) ou `texture` (web, 512 px) sur la matière `emballage`.
- `fbx/SM_<id>.fbx` : collision `UCX_`, point `prise_1`, origine sous l'article, face vers -Y.
- `glb/` complet, `glb/leger/` pour les rayons pleins (2000 triangles au plus).
- `textures/` : couleur sRGB ; ORM et N (OpenGL) sans sRGB. `verre` : matière translucide sans texture (thé, confiture).
- `scripts/` : aliments.py (images d'aliments), dessins.mjs et base.mjs (étiquettes), etiquettes.mjs (rendu), modeles.py et fabrique.py (3D), livre_produits.py, leger.py, vignettes.py, catalogue.py. Chemins à adapter (/home/user/w/p).

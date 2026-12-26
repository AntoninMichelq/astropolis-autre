#!/bin/sh
# Refait tous les livres. Usage : outils/livres/tout.sh <dossier de travail> (python avec bpy 4.2 et Pillow dans $PYTHON, polices @fontsource dans <travail>/node_modules)
set -e
I=$(cd "$(dirname "$0")" && pwd); S="$I/../../livres"; T=$1; P=${PYTHON:-python3}
mkdir -p "$T/rendu" "$T/livres"
node "$I/pages.mjs" "$T/rendu" "$T/node_modules"
"$P" "$I/preparer_textures.py" "$T/rendu" "$T/livres" "$S"
for g in "dernier_metro guide_toits ramen_minuit" "carnet_nell atlas_lignes chats_gouttiere" "manuel_mk7 magazine_nuit poemes_balcon" "botanique_beton contes_grue histoire_ville"; do
  ("$P" "$I/exporter.py" "$T/rendu" "$T/livres" $g 2>&1 | grep '^fait'; "$P" "$I/verifier.py" "$T/livres" $g | grep -v '^$\|^FBX v') &
done
wait
node "$I/alleger.mjs" "$T/livres/glb" "$S/modeles" 2>/dev/null >&2
"$P" "$I/donnees.py" "$T/rendu" "$T/livres" "$S"

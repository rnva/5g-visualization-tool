#!/usr/bin/env bash
# Rebuilds everything the page needs from the Blender scripts.
# PYTHON must have the bpy package (Blender as a Python module), for example: PYTHON=~/bpy/bin/python bash tools/build.sh
set -euo pipefail
cd "$(dirname "$0")"
PYTHON=${PYTHON:-python3}; mkdir -p build
"$PYTHON" ../blender/core_board.py
"$PYTHON" ../blender/export_core_board.py
"$PYTHON" ../blender/insides.py
"$PYTHON" ../blender/closeups.py
"$PYTHON" ../blender/layers.py
"$PYTHON" ../blender/city.py
T=node_modules/.bin/gltf-transform
step() { local s=$1 n=$2; shift 2; $T "$s" "build/$n.in.glb" "build/$n.out.glb" "$@" >/dev/null; mv "build/$n.out.glb" "build/$n.in.glb"; }
shrink() { # keeps materials apart, because the page recolours some of them
  local n=$1; cp "build/raw-$n.glb" "build/$n.in.glb"; shift
  for s in "$@"; do if [ "$s" = dedup ]; then step dedup "$n" --materials false; else step "$s" "$n"; fi; done
  mv "build/$n.in.glb" "build/$n.glb"; }
for n in core-board phone radio; do shrink $n dedup resample flatten join weld prune quantize & done
for n in city insides closeups layers; do shrink $n weld prune quantize & done
wait
python3 pack.py
npm run --silent bundle

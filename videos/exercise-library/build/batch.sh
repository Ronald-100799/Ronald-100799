#!/bin/bash
# Render every plan (skipping ones already rendered), make its 720p Drive copy, then free the originals.
cd "$(dirname "$0")/.."; R=$PWD/renders; mkdir -p $R/out/drive
for p in build/plans/*.json; do
  name=$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['name'])" "$p")
  [ -f "$R/out/drive/$name.mp4" ] && continue
  python3 -I build/render.py "$p" || { echo "FAIL $p"; continue; }
  bash build/drive_copy.sh "$R/out/$name.mp4" "$R/out/drive/$name.mp4"
  rm -rf "$R/raw"/* "$R/out/$name"
  echo "DONE $name"
done

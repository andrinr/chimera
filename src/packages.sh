#!/bin/bash
set -eu
py=${PYTHON:-python3}
tmp=$(mktemp -d)
for name in Mini Medium; do
 export STUDY_DIR="$tmp/$name"
 PACK=$name "$py" src/batches.py > "Checks/$name-pack.txt"
 node src/estimate.mjs > "Checks/$name-times.csv"
 cp "$STUDY_DIR/Element-plates.zip" "Guide/dist/$name.zip"
 cp "$STUDY_DIR/Element-list.csv" "Guide/dist/$name.csv"
 cp "$STUDY_DIR/footprints.json" "Checks/$name-beds.json"
done

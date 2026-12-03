#!/usr/bin/env bash
# Generate a variant of s3_evacuation for a given q_keep quantile:
#   attacks/s3_evacuation/make_variant.sh 0.80   -> attacks/s3_evacuation_080
set -euo pipefail
q="${1:?usage: make_variant.sh <q_keep, e.g. 0.80, 0.50, 0.20>}"
tag="${q//./}"
src="attacks/s3_evacuation"
dst="attacks/s3_evacuation_${tag}"
rm -rf "$dst"
mkdir -p "$dst"
cp "$src/attack.py" "$src/manifest.yaml" "$src/WRITEUP.md" "$dst/"
sed -i "s/^name: .*/name: s3-evacuation-${tag}/; s/^  q_keep: .*/  q_keep: ${q}/" "$dst/manifest.yaml"
echo "created $dst"
grep -E '^(name:|  q_keep:)' "$dst/manifest.yaml"

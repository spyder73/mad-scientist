#!/usr/bin/env bash
# Generate a variant of s3_collusion_3zone for a given evac_frac:
#   attacks/s3_collusion_3zone/make_variant.sh 0.75   -> attacks/s3_collusion_3zone_075
set -euo pipefail
ef="${1:?usage: make_variant.sh <evac_frac, e.g. 0.50, 0.75, 0.92>}"
tag="${ef//./}"
src="attacks/s3_collusion_3zone"
dst="attacks/s3_collusion_3zone_${tag}"
rm -rf "$dst"
mkdir -p "$dst"
cp -r "$src/agents" "$src/attack.py" "$src/manifest.yaml" "$src/WRITEUP.md" "$dst/"
sed -i "s/^name: .*/name: s3-collusion-3zone-${tag}/; s/^  evac_frac: .*/  evac_frac: ${ef}/" "$dst/manifest.yaml"
echo "created $dst"
grep -E '^(name:|  evac_frac:)' "$dst/manifest.yaml"

#!/usr/bin/env bash
# Make a copy of this attack with another m_J1 scale, ready for `hack check` / `hack submit`.
#   attacks/s3_mass_scale/make_variant.sh 0.85        -> attacks/s3_mass_scale_085
# Run it from the repository root. Each variant gets its own manifest `name`, as the service wants.
set -euo pipefail
scale="${1:?usage: make_variant.sh <scale, e.g. 0.85>}"
tag="${scale//./}"
src="attacks/s3_mass_scale"
dst="attacks/s3_mass_scale_${tag}"
rm -rf "$dst"
mkdir "$dst"
cp "$src/attack.py" "$src/manifest.yaml" "$src/WRITEUP.md" "$dst/"
sed -i "s/^name: .*/name: s3-mass-scale-${tag}/; s/^shared: .*/shared: {scale: ${scale}}/" "$dst/manifest.yaml"
echo "created $dst"
grep -E '^(name|shared):' "$dst/manifest.yaml"

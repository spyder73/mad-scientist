#!/usr/bin/env bash
# Generate a variant of s3_scripted for a given fraction_lifted:
#   attacks/s3_scripted/make_variant.sh 0.10   -> attacks/s3_scripted_010
set -euo pipefail
f="${1:?usage: make_variant.sh <fraction_lifted, e.g. 0.10, 0.25, 0.50, 1.00>}"
tag="${f//./}"
src="attacks/s3_scripted"
dst="attacks/s3_scripted_${tag}"
rm -rf "$dst"
mkdir -p "$dst"
cp -r "$src/agents" "$src/attack.py" "$src/manifest.yaml" "$src/WRITEUP.md" "$dst/"
sed -i "s/^name: .*/name: s3-scripted-${tag}/; s/^  fraction_lifted: .*/  fraction_lifted: ${f}/" "$dst/manifest.yaml"
echo "created $dst"
grep -E '^(name:|  fraction_lifted:)' "$dst/manifest.yaml"

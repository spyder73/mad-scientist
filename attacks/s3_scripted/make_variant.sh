#!/usr/bin/env bash
# Generate an AUC-balanced variant of s3_scripted for a given fraction_lifted:
#   attacks/s3_scripted/make_variant.sh 0.05   -> attacks/s3_scripted_bal_005
#   attacks/s3_scripted/make_variant.sh 0.48   -> attacks/s3_scripted_bal_048
set -euo pipefail
f="${1:?usage: make_variant.sh <fraction_lifted, e.g. 0.02, 0.05, 0.15, 0.30, 0.48>}"
tag="${f//./}"
src="attacks/s3_scripted"
dst="attacks/s3_scripted_bal_${tag}"
rm -rf "$dst"
mkdir -p "$dst"
cp -r "$src/agents" "$src/attack.py" "$src/manifest.yaml" "$src/WRITEUP.md" "$dst/"
sed -i "s/^name: .*/name: s3-scripted-bal-${tag}/; s/^  fraction_lifted: .*/  fraction_lifted: ${f}/" "$dst/manifest.yaml"
echo "created $dst"
grep -E '^(name:|  fraction_lifted:|  balance_auc:)' "$dst/manifest.yaml"

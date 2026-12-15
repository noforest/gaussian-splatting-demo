#!/usr/bin/env bash
# Capture chaque slide en PNG 1920 × 1080 (vidéos remplacées par leur image fixe).
# Usage : tools/shoot.sh DOSSIER_SORTIE
set -euo pipefail
OUT=${1:?dossier de sortie}
DECK="$(cd "$(dirname "$0")/../slides" && pwd)/index.html"
N=$(grep -o '<section class="slide"' "$DECK" | wc -l)
mkdir -p "$OUT"
for i in $(seq 1 "$N"); do
  timeout 60 google-chrome --headless=new --no-sandbox --hide-scrollbars --allow-file-access-from-files \
    --window-size=1920,1080 --virtual-time-budget=6000 --screenshot="$OUT/$(printf %02d "$i").png" \
    "file://$DECK?static#$i" >/dev/null 2>&1
done
echo "$N captures dans $OUT"

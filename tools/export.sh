#!/usr/bin/env bash
# Régénère export/deck.pptx (source pour Google Slides), notes.md et export/deck.pdf, puis vérifie.
# Captures de relecture : export/build/p-NN.png (slide masquée 12b absente du PDF).
set -euo pipefail
cd "$(dirname "$0")/.."
B=export/build
rm -rf "$B" && mkdir -p "$B"
python3 tools/build_pptx.py
python3 tools/check_pptx.py
soffice -env:UserInstallation="file://$PWD/$B/lo" --headless --convert-to pdf --outdir export export/deck.pptx >/dev/null
rm -rf "$B/lo"
pdftoppm -r 96 -png export/deck.pdf "$B/p"
echo "PDF : $(pdfinfo export/deck.pdf | awk '/Pages/ {print $2}') pages"

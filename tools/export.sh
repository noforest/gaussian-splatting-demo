#!/usr/bin/env bash
# Régénère tout le deck : slides/index.html, notes.md, export/deck.pdf, export/deck.pptx.
# Vérifie aussi les règles (titres, tirets, polices, débordements, lignes de code).
set -euo pipefail
cd "$(dirname "$0")/.."
CHROME="google-chrome --headless=new --no-sandbox --allow-file-access-from-files --window-size=1920,1080"
DECK="file://$PWD/slides/index.html"
B=export/build; mkdir -p $B
dump() { $CHROME --virtual-time-budget=8000 --dump-dom "$DECK?$1" 2>/dev/null \
  | python3 -c "import sys,re,html; print(html.unescape(re.search(r'<pre id=\"check\">(.*?)</pre>', sys.stdin.read(), re.S).group(1)))"; }

python3 tools/build_deck.py
dump check | python3 -c "
import sys, json
bad = [(r['slide'], i) for r in json.load(sys.stdin) for i in r['issues']]
for s, i in bad: print('  slide', s, ':', i)
print('règles :', 'OK' if not bad else f'{len(bad)} problème(s)')"
dump "export&static" > $B/layout.json
N=$(python3 -c "import json; print(len(json.load(open('$B/layout.json'))))")
for i in $(seq 1 "$N"); do
  $CHROME --hide-scrollbars --force-device-scale-factor=2 --virtual-time-budget=6000 \
    --screenshot="$B/bare_$i.png" "$DECK?static&bare#$i" >/dev/null 2>&1
done
python3 tools/build_pptx.py
$CHROME --no-pdf-header-footer --virtual-time-budget=10000 --print-to-pdf=export/deck.pdf "$DECK?static" 2>/dev/null
echo "PDF : $(pdfinfo export/deck.pdf | awk '/Pages/ {print $2}') pages"

#!/usr/bin/env bash
# Démo 3DGS avec le code officiel (graphdeco-inria/gaussian-splatting).
#   ./demo.sh prepare   la veille : entraîne et garde des instantanés (~30 min)
#   ./demo.sh           pendant l'exposé : rejoue la construction, puis navigation libre
#   HEIGHT=1080 QUALITY=95 ./demo.sh   image plus belle, si l'écran est branché sur le PC (trop lourd pour un tunnel SSH)
# Affichage : sur le portable, ssh -L 8080:localhost:8080 <pc>, puis http://localhost:8080
set -euo pipefail
cd "$(dirname "$0")"
DEMO=$PWD
SCENE=${SCENE:-$DEMO/data/tandt/truck}
MODEL=$DEMO/results/$(basename "$SCENE")
RES=${RES:-1}   # facteur de réduction des photos
SNAPS="1 10 30 100 200 300 500 700 1000 1500 2000 3000 4000 5000 7000 10000 15000 20000 30000"
PY=$DEMO/.env/bin/python

case "${1:-demo}" in
  prepare)
    cd gaussian-splatting
    "$PY" train.py -s "$SCENE" -m "$MODEL" -r "$RES" --disable_viewer \
      --iterations 30000 --save_iterations $SNAPS --test_iterations -1 ;;
  demo)
    exec "$PY" viewer.py "$MODEL" "$SCENE" "${HEIGHT:-540}" "${QUALITY:-85}" ;;
  *) sed -n 2,6p "$0"; exit 1 ;;
esac

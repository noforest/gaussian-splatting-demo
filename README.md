# Démo 3D Gaussian Splatting : mode d'emploi

Le code d'entraînement est celui des auteurs (`demo/gaussian-splatting`, graphdeco-inria, commit 54c035f).
Nos seules modifications sont les 5 commentaires repères et le compteur de gaussiennes : voir `demo/patches/`.
L'entraînement est fait **à l'avance**. Pendant l'exposé, on rejoue ses instantanés.

## Installation (une fois, sur le PC avec GPU NVIDIA)

```bash
git clone --recursive git@github.com:noforest/gaussian-splatting-demo.git
cd gaussian-splatting-demo/demo && ./install.sh   # env CUDA local, extensions des auteurs, scène truck
```

## Préparation (la veille, sur le PC RTX 3060)

```bash
cd demo
./demo.sh prepare          # 30 000 itérations + 19 instantanés, durée mesurée dans demo/timings.md
```
Autre scène : `SCENE=/chemin/vers/scene ./demo.sh prepare`. La scène doit contenir `images/` et `sparse/0`, au format COLMAP.

## Pendant l'exposé (depuis le portable)

```bash
ssh -L 8080:localhost:8080 nforest001@<adresse-du-pc>    # le tunnel
cd ~/sync-enseirb/s9/deep_learning/projet-gaussian-splatting-git/demo
./demo.sh                                                # attendre « Visionneuse prête »
```
Ensuite, ouvrir **http://localhost:8080** dans le navigateur du portable.

1. **Photos d'entrée** : les petites caméras autour de la scène.
2. **Rejouer la construction** : on passe de l'itération 1 à 30 000 en 45 s, avec la loss et le nombre de gaussiennes.
3. **Modèle final** : navigation libre à la souris. On peut décocher « Photos d'entrée ».

Le portable ne fait qu'afficher des images JPEG, et tout le rendu se fait sur le GPU du PC. La visionneuse n'écoute que sur `127.0.0.1` : elle n'est accessible que par le tunnel.

## Si ça plante

| Symptôme | Action |
|---|---|
| Page blanche ou « Connection refused » | La visionneuse n'est pas lancée, ou le tunnel est fermé. Relancer `ssh -L …` puis `./demo.sh` |
| « Address already in use » | Une ancienne visionneuse tourne encore : `pkill -f "viewer.py results"`, puis relancer |
| Image figée | Recharger la page (F5) |
| SSH impossible (réseau de l'école, sous-réseau différent) | Passer par **Tailscale** : `ssh -L 8080:localhost:8080 nforest001@sas`, puis le partage 4G, puis la **vidéo de secours** (slide 12b, touche V) |
| Bloqué plus de 10 s | Ne pas déboguer en direct : lancer la vidéo de secours |

Plan B machine : deepeirb [À COMPLÉTER].

## Supports

- Diapos : ouvrir `slides/index.html` (hors ligne). Flèches pour naviguer, **N** pour les notes, **V** pour la vidéo de secours.
- `export/deck.pdf` (une slide par page) et `export/deck.pptx` (pour Google Slides : Fichier → Importer des diapositives). Notes orateur : `notes.md`.
- Tout est généré par `tools/export.sh`, à partir de `tools/build_deck.py`. Les extraits de code sont relus dans le vrai `train.py`.

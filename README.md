# Démo 3D Gaussian Splatting

La démo (slide 12, 1:30) rejoue un entraînement fait à l'avance : le camion passe du flou au net, puis on tourne autour.
Chacun la prépare sur son propre PC : Linux, carte NVIDIA (`nvidia-smi` doit répondre), environ 18 Go libres, sans sudo.

## Préparer (une fois, la veille)

```bash
git clone --recursive https://github.com/noforest/gaussian-splatting-demo.git
cd gaussian-splatting-demo/demo
./install.sh          # environnement CUDA local, code des auteurs, scène « truck » ; finit par « Installation OK »
./demo.sh prepare     # entraînement, 45 min sur une RTX 3060 ; si « CUDA out of memory » : RES=2 ./demo.sh prepare
./demo.sh             # 1er lancement : cache créé en ≈ 3 min ; vérifier http://localhost:8080 puis Ctrl+C
```

## Lancer (avant l'exposé)

```bash
cd gaussian-splatting-demo/demo && ./demo.sh     # attendre « Visionneuse prête »
```

**Netteté** : groupe **Affichage** de la visionneuse, curseurs « Hauteur (px) » et « Qualité JPEG ».
Écran branché sur le PC avec la carte graphique : 1080 et 95, image bien plus nette. À travers un tunnel SSH : garder 540 et 85 (défaut).
On peut aussi fixer la valeur de départ : `HEIGHT=1080 QUALITY=95 ./demo.sh`.

Si le PC est ailleurs et qu'on présente avec un portable, lancer d'abord sur le portable : `ssh -L 8080:localhost:8080 <utilisateur>@<votre-pc>`, puis `./demo.sh` sans réglage.
Ouvrir **http://localhost:8080**. Garder le terminal ouvert : le fermer arrête la démo.

## Piloter (pendant l'oral)

| Temps | Clic | À dire |
|---|---|---|
| 0:00 | Rien (case **Photos d'entrée** cochée) | Les 251 photos, chacune à sa position |
| 0:10 | **Rejouer la construction** (45 s) | Le flou devient net, la loss baisse, les gaussiennes augmentent ; en bas, photo et rendu |
| 1:00 | **Modèle final**, décocher **Photos d'entrée**, tourner | Rendu en temps réel, sous des angles jamais photographiés |

Souris : clic gauche pour tourner, clic droit pour se déplacer, molette pour zoomer.

## Si ça plante

Bloqué plus de 10 s : ne pas déboguer, passer à la **vidéo de secours** `slides/media/secours.mp4` (41 s).
À mettre sur le Drive du groupe et à insérer dans la slide masquée 12b (Insertion → Vidéo → Google Drive).

| Symptôme | Action |
|---|---|
| Page blanche, « Connection refused » | Relancer `./demo.sh` (et le tunnel SSH) |
| « Port 8080 déjà pris » | `pkill -f viewer.py`, puis `./demo.sh` |
| Image figée | F5 |

## Détails

- Code d'entraînement des auteurs (graphdeco-inria, commit 54c035f), modifié seulement par `demo/patches/` : 5 commentaires repères et le compteur de gaussiennes. Mesures : `demo/timings.md`.
- Slides : `export/deck.pptx`, à importer dans Google Slides. Notes orateur : `notes.md`. Tout se régénère avec `tools/export.sh` (textes dans `tools/content.py`).

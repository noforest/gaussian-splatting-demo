# Démo 3D Gaussian Splatting : mode d'emploi

La démo **rejoue** un entraînement déjà fait : on voit le camion passer du flou au net, puis on tourne autour.
Rien n'est entraîné pendant l'exposé. Durée : 1:30, slide 12.

Chacun peut faire la démo avec **son propre PC** (Linux + carte graphique NVIDIA) : on installe, on entraîne une fois
la veille (section 1), et le jour J on lance une commande (section 2). Le pilotage pendant l'oral, ce ne sont que des
clics dans le navigateur (section 3).

---

## 1. Préparer son PC (une fois, la veille au plus tard)

**Il faut** : Linux, une carte graphique NVIDIA avec son pilote installé (`nvidia-smi` doit répondre), environ
**18 Go libres** sur le disque et une bonne connexion (PyTorch, CUDA et la scène de 683 Mo sont téléchargés). Pas besoin de sudo.
Testé sur une RTX 3060 12 Go. Windows et Mac ne sont pas pris en charge.

```bash
git clone --recursive https://github.com/noforest/gaussian-splatting-demo.git
cd gaussian-splatting-demo/demo
./install.sh          # environnement CUDA local, code des auteurs, scène « truck »
./demo.sh prepare     # entraînement complet : 30 000 itérations, 19 étapes gardées (45 min sur une RTX 3060)
./demo.sh             # premier lancement : prépare un cache (≈ 3 min), puis « Visionneuse prête »
```

Si le dépôt n'est pas public, Noah doit d'abord vous ajouter comme collaborateur sur GitHub.
`install.sh` se termine par **« Installation OK : »** suivi du nom de la carte graphique. Après le dernier
`./demo.sh`, ouvrir http://localhost:8080 pour vérifier que le camion s'affiche, puis Ctrl+C pour arrêter.

- **Mémoire de la carte graphique insuffisante** (« CUDA out of memory ») : entraîner avec des photos deux fois plus
  petites, `RES=2 ./demo.sh prepare`. C'est plus rapide, un peu moins net.
- Les fichiers produits restent sur votre PC (`demo/results/`, ≈ 7 Go) et ne vont pas sur GitHub.
- Place prise sur le disque, mesurée : environnement 9 Go, scène 0,7 Go, modèle 7,4 Go.

---

## 2. Avant l'exposé : lancer la démo (2 min)

**Cas A : le PC avec la carte graphique est celui branché au vidéoprojecteur.**

```bash
cd gaussian-splatting-demo/demo
./demo.sh
```

**Cas B : le PC avec la carte graphique est ailleurs** (chez soi), et on présente avec un portable.
Sur le portable, se connecter à **son propre PC** avec un tunnel :

```bash
ssh -L 8080:localhost:8080 <votre-utilisateur>@<adresse-de-votre-pc>
cd gaussian-splatting-demo/demo
./demo.sh
```

Dans les deux cas, attendre la ligne **« Visionneuse prête : http://localhost:8080 »** (5 à 6 s), puis :

1. Ouvrir **http://localhost:8080** dans le navigateur. Le camion apparaît, avec un panneau de réglages à droite.
2. Cliquer une fois sur **Rejouer la construction** pour vérifier que ça bouge, puis sur **Modèle final**.
3. **Laisser le terminal et l'onglet ouverts.** Fermer le terminal arrête la démo.
4. Ouvrir les slides à côté (Google Slides). Pendant l'exposé, on passe d'une fenêtre à l'autre avec Alt+Tab.

---

## 3. Pendant l'oral : piloter la démo (slide 12, 1:30)

Tout se fait à la souris, dans l'onglet http://localhost:8080.

| Temps | Clic | Ce qu'on dit |
|---|---|---|
| 0:00 à 0:10 | Rien. La case **Photos d'entrée** est cochée : les petites vignettes autour du camion sont les photos de départ. | « Voici les 251 photos, chacune à sa position. » |
| 0:10 à 1:00 | **Rejouer la construction** (la lecture dure 45 s). | « Le flou devient net. En haut : l'itération, le nombre de gaussiennes, la loss qui baisse. En bas : la photo à gauche, notre rendu à droite. » |
| 1:00 à 1:30 | **Modèle final**, décocher **Photos d'entrée**, puis tourner autour du camion. | « C'est le modèle final, rendu en temps réel. On peut le voir sous des angles qu'aucune photo n'a pris. » |

**Souris** : clic gauche maintenu pour tourner, clic droit maintenu pour se déplacer, molette pour zoomer.
Le curseur **Instantané** permet aussi de choisir une étape à la main (19 étapes, de l'itération 1 à 30 000).

**Règle d'or** : si rien ne répond pendant 10 s, on ne débogue pas. On passe à la vidéo de secours (section 4).

---

## 4. Plan B : la vidéo de secours

La vidéo `slides/media/secours.mp4` (41 s, dans ce dépôt) montre exactement la même démo.

- **Dans Google Slides** : la slide 12b, masquée, est faite pour elle. Une fois pour toutes, mettre `secours.mp4` sur le Drive du groupe, puis sur la slide 12b : Insertion → Vidéo → Google Drive. Le jour J, si la démo bloque : aller sur la slide 12b et lancer la vidéo.
- **Sans Google Slides** : ouvrir directement `secours.mp4`, téléchargée la veille sur l'ordinateur de présentation.

On la commente comme la démo en direct (tableau de la section 3).

### Si ça plante

| Symptôme | Action |
|---|---|
| Page blanche ou « Connection refused » | La visionneuse n'est pas lancée, ou le tunnel est fermé : refaire la section 2 |
| « Port 8080 déjà pris » | Une ancienne visionneuse tourne encore : `pkill -f viewer.py`, puis relancer `./demo.sh` |
| « bind: Address already in use » sur le portable (cas B) | Un autre programme utilise le port 8080 : remplacer `-L 8080:` par `-L 8081:` et ouvrir http://localhost:8081 |
| Image figée | Recharger la page (F5) |
| SSH ne se connecte pas (Wi-Fi de l'école, cas B) | Partage de connexion 4G, sinon vidéo de secours |
| Bloqué plus de 10 s | Vidéo de secours, sans déboguer |

Le jour J, sur le PC qui calcule : **veille et mises à jour automatiques désactivées**, aucun autre programme lourd sur la carte graphique.

---

## 5. Détails techniques

- Le code d'entraînement est celui des auteurs (`demo/gaussian-splatting`, graphdeco-inria, commit 54c035f). Nos seules modifications sont les 5 commentaires repères et le compteur de gaussiennes : voir `demo/patches/`, appliqué par `install.sh`.
- Autre scène : `SCENE=/chemin/vers/scene ./demo.sh prepare`. La scène doit contenir `images/` et `sparse/0` (format COLMAP).
- La visionneuse (`demo/viewer.py`) n'écoute que sur `127.0.0.1` : depuis une autre machine, on ne l'atteint que par un tunnel SSH.
- Mesures (durées, mémoire) : `demo/timings.md`. Plan B machine : deepeirb [À COMPLÉTER].

## Supports

- **`export/deck.pptx`** est le deck de référence, à importer dans Google Slides (Fichier → Importer des diapositives). Tous les schémas sont des formes natives, modifiables. Notes orateur dans le PPTX et dans `notes.md`, avec la répartition des 4 parties.
- `export/deck.pdf` : export LibreOffice (la slide masquée 12b n'y figure pas).
- Tout est généré par `tools/export.sh` : textes dans `tools/content.py`, mise en page dans `tools/build_pptx.py`, vérifications dans `tools/check_pptx.py`. Police de code : Roboto Mono (Google Fonts), à installer en local pour l'export PDF.

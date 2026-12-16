# Démo 3D Gaussian Splatting : mode d'emploi

La démo **rejoue** un entraînement déjà fait : on voit le camion passer du flou au net, puis on tourne autour.
Rien n'est entraîné pendant l'exposé. Durée : 1:30, slide 12.

**Comment ça marche, en une phrase.** Le PC de Noah (GPU RTX 3060) calcule les images. Le portable de présentation
ne fait que les afficher dans un navigateur, via un tunnel SSH. On n'installe rien sur le portable.

```
PC de Noah (GPU) ── tunnel SSH ──> portable de présentation ──> navigateur http://localhost:8080
```

Il y a deux rôles bien séparés :
- **Lancer** la démo : une commande, à faire avant l'exposé (section 1). Il faut un accès SSH au PC (section 4).
- **Piloter** la démo pendant l'oral : seulement des clics dans le navigateur (section 2). **N'importe qui peut le faire.**

---

## 1. Avant l'exposé : lancer la démo (5 min, au plus tard pendant la pause)

Sur le portable de présentation, dans un terminal :

```bash
ssh -t -L 8080:localhost:8080 <utilisateur>@<adresse-du-pc>
```

- **Noah** arrive dans son terminal sur le PC. Il tape ensuite :
  ```bash
  cd ~/sync-enseirb/s9/deep_learning/projet-gaussian-splatting-git/demo
  ./demo.sh
  ```
- **Les autres** (accès préparé comme en section 4) : la démo démarre toute seule, il n'y a rien à taper.

Attendre la ligne **« Visionneuse prête : http://localhost:8080 »** (5 à 6 s). Puis :

1. Ouvrir **http://localhost:8080** dans le navigateur du portable. Le camion apparaît, avec un panneau de réglages à droite.
2. Cliquer une fois sur **Rejouer la construction** pour vérifier que ça bouge, puis sur **Modèle final**.
3. **Laisser ce terminal et cet onglet ouverts.** Fermer le terminal arrête la démo.
4. Ouvrir les slides à côté (Google Slides). Pendant l'exposé, on passe d'une fenêtre à l'autre avec Alt+Tab.

> Adresse du PC et nom d'utilisateur : Noah vous les donne. On ne les écrit pas ici, le dépôt est sur GitHub.

---

## 2. Pendant l'oral : piloter la démo (slide 12, 1:30)

Tout se fait à la souris, dans l'onglet http://localhost:8080.

| Temps | Clic | Ce qu'on dit |
|---|---|---|
| 0:00 à 0:10 | Rien. La case **Photos d'entrée** est cochée : les petites vignettes autour du camion sont les photos de départ. | « Voici les 251 photos, chacune à sa position. » |
| 0:10 à 1:00 | **Rejouer la construction** (la lecture dure 45 s). | « Le flou devient net. En haut : l'itération, le nombre de gaussiennes, la loss qui baisse. En bas : la photo à gauche, notre rendu à droite. » |
| 1:00 à 1:30 | **Modèle final**, décocher **Photos d'entrée**, puis tourner autour du camion. | « C'est le modèle final, rendu en temps réel. On peut le voir sous des angles qu'aucune photo n'a pris. » |

**Souris** : clic gauche maintenu pour tourner, clic droit maintenu pour se déplacer, molette pour zoomer.
Le curseur **Instantané** permet aussi de choisir une étape à la main (19 étapes, de l'itération 1 à 30 000).

**Règle d'or** : si rien ne répond pendant 10 s, on ne débogue pas. On passe à la vidéo de secours (section 3).

---

## 3. Plan B : la vidéo de secours

La vidéo `slides/media/secours.mp4` (41 s) montre exactement la même démo, enregistrée avec le même modèle.

- **Dans Google Slides** : la slide 12b, masquée, est faite pour elle. Une fois pour toutes, mettre `secours.mp4` sur le Drive du groupe, puis sur la slide 12b : Insertion → Vidéo → Google Drive. Le jour J, si la démo bloque : aller sur la slide 12b et lancer la vidéo.
- **Sans Google Slides** : ouvrir directement `secours.mp4` (téléchargée sur le portable la veille).

On la commente comme la démo en direct (tableau de la section 2).

### Si ça plante

| Symptôme | Action |
|---|---|
| Page blanche ou « Connection refused » | La visionneuse n'est pas lancée, ou le tunnel est fermé : refaire la section 1 |
| « Port 8080 déjà pris » sur le PC | Une ancienne visionneuse tourne encore. Noah : `pkill -f viewer.py`, puis relancer |
| « bind: Address already in use » sur le portable | Un autre programme du portable utilise le port 8080 : remplacer `-L 8080:` par `-L 8081:` et ouvrir http://localhost:8081 |
| Image figée | Recharger la page (F5) |
| SSH ne se connecte pas (Wi-Fi de l'école) | Utiliser l'adresse **Tailscale** du PC (section 4), sinon un partage de connexion 4G |
| Bloqué plus de 10 s | Vidéo de secours, sans déboguer |

---

## 4. Donner l'accès à quelqu'un d'autre (à faire une fois, avant le jour J)

Sans cette étape, seul Noah peut **lancer** la démo. La clé donnée ici ne permet **que** de lancer la démo :
pas de terminal sur le PC, pas d'accès aux fichiers.

**La personne qui veut l'accès** (Linux, macOS ou Windows 10/11 : `ssh` y est déjà installé) :
1. Créer une clé : `ssh-keygen -t ed25519` (appuyer sur Entrée à chaque question).
2. Envoyer à Noah le contenu du fichier **`.pub`** : `~/.ssh/id_ed25519.pub`. C'est la partie publique, elle peut circuler sans risque.
3. Installer Tailscale (tailscale.com/download), se connecter, puis accepter l'invitation de Noah.

**Noah**, sur le PC :
1. Ajouter **une ligne** par personne dans `~/.ssh/authorized_keys` :
   ```
   restrict,port-forwarding,pty,permitopen="localhost:8080",command="cd ~/sync-enseirb/s9/deep_learning/projet-gaussian-splatting-git/demo && ./demo.sh" ssh-ed25519 AAAA…clé reçue… prénom
   ```
   Avec ces options, la connexion lance la démo et ouvre seulement le port 8080. Pour retirer l'accès, il suffit de supprimer la ligne.
2. Tailscale : console d'administration → Machines → le PC → **Share** → inviter l'adresse e-mail de la personne.
3. Lui donner son adresse de connexion : `<utilisateur>@<adresse-du-pc>` (sur place) et l'adresse Tailscale du PC (ailleurs).

**Test, la veille, depuis le Wi-Fi de l'école si possible** : la personne lance la section 1, voit « Visionneuse prête » et le camion. Ctrl+C arrête la démo.

---

## 5. Pour Noah : installation et préparation (déjà faites)

L'installation et l'entraînement sont **déjà faits** sur le PC : les 19 instantanés sont dans `demo/results/truck/`.
On ne refait cette section que si `demo/results/` est effacé ou pour une autre scène.

```bash
git clone --recursive git@github.com:noforest/gaussian-splatting-demo.git
cd gaussian-splatting-demo/demo && ./install.sh   # env CUDA local, extensions des auteurs, scène truck (une fois)
./demo.sh prepare                                  # 30 000 itérations + 19 instantanés, 45 min 34 s mesurées
```
Autre scène : `SCENE=/chemin/vers/scene ./demo.sh prepare`. La scène doit contenir `images/` et `sparse/0` (format COLMAP).

Le jour J : PC allumé, **veille et mises à jour automatiques désactivées**, personne d'autre n'utilise le GPU.

Le code d'entraînement est celui des auteurs (`demo/gaussian-splatting`, graphdeco-inria, commit 54c035f).
Nos seules modifications sont les 5 commentaires repères et le compteur de gaussiennes : voir `demo/patches/`.
La visionneuse (`demo/viewer.py`) n'écoute que sur `127.0.0.1` du PC : on ne peut l'atteindre que par le tunnel.
Mesures : `demo/timings.md`. Plan B machine : deepeirb [À COMPLÉTER].

---

## Supports

- **`export/deck.pptx`** est le deck de référence, à importer dans Google Slides (Fichier → Importer des diapositives). Tous les schémas sont des formes natives, modifiables. Notes orateur dans le PPTX et dans `notes.md`, avec la répartition des 4 parties.
- `export/deck.pdf` : export LibreOffice (la slide masquée 12b n'y figure pas).
- Tout est généré par `tools/export.sh` : textes dans `tools/content.py`, mise en page dans `tools/build_pptx.py`, vérifications dans `tools/check_pptx.py`. Police de code : Roboto Mono (Google Fonts), à installer en local pour l'export PDF.

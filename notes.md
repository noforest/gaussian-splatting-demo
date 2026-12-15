# Notes orateur

Généré par tools/build_deck.py, à partir des mêmes textes que les slides.

## 1. Quelques photos, une scène 3D

*Noah FOREST · 0:30 · cumul 0:30*

Accroche. Laisser tourner la vidéo quelques secondes avant de parler. Ce camion n'a jamais été modélisé à la main : on a seulement 251 photos prises autour de lui. À partir de ces photos, un programme a reconstruit une scène 3D dans laquelle on peut se déplacer librement, y compris là où aucune photo n'a été prise. C'est notre propre reconstruction, faite sur une RTX 3060. Annoncer le plan : l'idée, les deux méthodes NeRF et 3D Gaussian Splatting, le code, puis la démo.

## 2. À quoi ça sert

*Noah FOREST · 0:30 · cumul 1:00*

Dès qu'on sait capturer une scène réelle et la revoir sous n'importe quel angle, les usages suivent : décors de jeux et de films, visites en réalité virtuelle, simulation pour robots, numérisation de monuments, cartes 3D. [À COMPLÉTER : un exemple réel et sourcé par usage.]

## 3. Où se situe-t-on dans l'IA

*Noah FOREST · 0:55 · cumul 1:55*

Les deux méthodes viennent de la vision par ordinateur et de l'infographie. NeRF est du deep learning au sens strict : la scène est stockée dans un réseau de neurones. 3D Gaussian Splatting n'a aucun réseau : les auteurs écrivent qu'ils obtiennent un rendu plus rapide et de meilleure qualité « without neural components ». Ce qu'ils gardent du deep learning, ce sont les outils : différentiation automatique, descente de gradient, optimiseur Adam. Point commun : les deux apprennent la scène uniquement à partir de photos.

## 4. Programmer ou apprendre la scène

*Noah FOREST · 0:50 · cumul 2:45*

En infographie classique, un artiste décrit la scène : formes, matériaux, lumières, et un moteur calcule l'image. Ici on inverse le problème : on donne des photos et la position de l'appareil pour chacune (les poses, obtenues par structure from motion avec COLMAP), et on cherche la scène qui explique ces photos. Le vrai test, c'est de produire une vue qu'aucune photo n'a vue.

## 5. Rendre, comparer, corriger

*Noah FOREST · 0:55 · cumul 3:40*

C'est le cœur de l'exposé, et vous connaissez déjà cette boucle. On part d'une scène approximative. On calcule l'image qu'on verrait depuis la position d'une photo : c'est le rendu. On la compare à la vraie photo : c'est la loss. On calcule le gradient de cette loss par rapport aux paramètres de la scène et on les corrige. On recommence des milliers de fois. Seule différence : ce que θ désigne. Chez NeRF, ce sont les poids d'un réseau. Chez 3DGS, directement les gaussiennes. Les loss diffèrent un peu : erreur quadratique pour NeRF, L1 plus D-SSIM avec λ = 0,2 pour 3DGS.

## 6. NeRF : la scène dans un réseau

*Noah FOREST · 1:05 · cumul 4:45*

NeRF représente la scène par une fonction : on lui donne un point de l'espace et une direction d'observation, elle répond une couleur et une densité. Cette fonction est un MLP de 8 couches de 256 neurones. La densité ne dépend que de la position, la couleur dépend aussi de la direction, ce qui rend les reflets. Toute la scène est cachée dans les poids, et il faut un réseau par scène : les auteurs entraînent un réseau séparé pour chaque scène. Transition vers Alexandre : « Comment passe-t-on de ce réseau à une image ? »

## 7. NeRF : un rendu coûteux

*Alexandre DE GENDRE · 0:50 · cumul 5:35*

Pour colorer un pixel, NeRF lance un rayon depuis la caméra et interroge le réseau en de nombreux points le long de ce rayon : 64 points pour un réseau grossier, puis 64 + 128 pour un réseau fin, soit 256 appels. Sur une image entière, cela fait 150 à 200 millions d'appels, environ 30 secondes par image sur une V100. Très loin du temps réel, et c'est ce que 3DGS va changer.

## 8. Une gaussienne 3D

*Alexandre DE GENDRE · 0:55 · cumul 6:30*

3DGS remplace le réseau par des millions de petites ellipsoïdes floues. Chacune a un centre, une forme donnée par sa covariance, une opacité et une couleur. La covariance n'est pas apprise directement : on apprend une échelle S et une rotation R, puis Σ = R S Sᵀ Rᵀ, ce qui garantit une matrice valide. La couleur est codée en harmoniques sphériques, donc elle change avec l'angle de vue. Tous ces nombres sont les paramètres appris : il n'y a pas de poids de réseau.

## 9. Le pipeline 3DGS

*Alexandre DE GENDRE · 1:00 · cumul 7:30*

Le pipeline complet. Les photos passent dans COLMAP, qui donne les poses des caméras et un nuage de points. Chaque point devient une gaussienne. Pour rendre une image, on projette les gaussiennes sur l'écran, on les trie par profondeur par tuiles de 16 × 16 pixels, et on mélange leurs couleurs de l'avant vers l'arrière. Ce rastériseur est différentiable : on retrouve exactement notre boucle rendre, comparer, corriger, mais sans aucun appel à un réseau.

## 10. Densification

*Alexandre DE GENDRE · 0:40 · cumul 8:10*

Le nuage de départ est trop pauvre. Toutes les 100 itérations, on regarde les gaussiennes dont la position reçoit un fort gradient : ce sont les zones mal reconstruites. Petite gaussienne : on la clone. Grande gaussienne : on la divise en deux, échelle divisée par 1,6. Gaussienne presque transparente : on la supprime. C'est ce qui fait passer notre scène de 136 000 à 2 millions de gaussiennes.

## 11a. Les paramètres dans le code

*Alexandre DE GENDRE · 0:30 · cumul 8:40*

On ouvre le vrai code des auteurs, utilisé tel quel. On y a seulement ajouté 5 commentaires numérotés. Repère 1 : les paramètres. Ce sont six tenseurs déclarés comme nn.Parameter : position, deux parties de couleur, échelle, rotation, opacité. Pas de nn.Linear, pas de couches : PyTorch optimise directement ces nombres.

## 11b. La boucle dans le code

*Alexandre DE GENDRE · 1:00 · cumul 9:40*

La boucle d'entraînement, ligne par ligne. Repère 2 : render, qui projette les gaussiennes. Repère 3 : la loss, L1 et SSIM pondérées comme dans l'article. Repère 4 : loss.backward(), le même appel que dans n'importe quel réseau, puis optimizer.step(). Repère 5 : densify_and_prune, qui clone, divise et supprime. Les numéros de ligne sont ceux du fichier. Transition vers Yoann : « Maintenant, on le lance. »

## 12. Démo en direct

*Yoann MORESCO · 2:15 · cumul 11:55*

Ouvrir http://localhost:8080 (tunnel SSH lancé avant l'exposé). 0:15 : montrer les photos d'entrée (petites caméras autour du camion). 1:15 : bouton « Rejouer la construction » : commenter le passage du flou au net, la loss qui baisse, le nombre de gaussiennes qui monte, la comparaison photo | rendu. 0:45 : bouton « Modèle final », décocher « Photos d'entrée », tourner autour du camion à la souris. Si rien ne répond pendant 10 s : touche V, vidéo de secours, sans déboguer.

## 12b. Démo enregistrée

*Yoann MORESCO · secours*

Vidéo de secours, 41 s : photos d'entrée, construction de l'itération 1 à 30 000, puis tour du modèle final. Commenter comme la démo en direct.

## 13. Ce qu'on vient de voir

*Yoann MORESCO · 0:35 · cumul 12:30*

Ce sont nos propres mesures, à ne pas confondre avec celles de l'article. Au départ, les gaussiennes sont les points de COLMAP : l'image est une bouillie grise. Après 1 000 itérations, le camion est reconnaissable. À 30 000, il est net. La loss, mesurée sur une photo d'entraînement, passe de 0,29 à 0,09. La densification fait passer de 136 029 à 2 058 688 gaussiennes, puis s'arrête à 15 000 itérations. Entraînement complet : 45 min 34 s sur une RTX 3060.

## 14. NeRF ou Gaussian Splatting

*Yoann MORESCO · 1:10 · cumul 13:40*

Chiffres de l'article 3DGS, pas de notre démo. La colonne de gauche est Mip-NeRF360, la version de NeRF la plus forte à l'époque. Qualité presque égale en PSNR, 27,69 contre 27,21 dB, et 3DGS est même meilleur en SSIM (0,815 contre 0,792) et en LPIPS (0,214 contre 0,237). Entraînement : 48 h contre 41 min. Rendu : 0,06 contre 134 images par seconde, c'est le temps réel. Le prix : 734 Mo contre 8,6 Mo. Attention, le matériel diffère : 3DGS sur A6000, Mip-NeRF360 sur 4 A100 pendant 12 h.

## 15. Limites et conclusion

*Yoann MORESCO · 0:50 · cumul 14:30*

Les limites citées par les auteurs. Là où la scène a été peu photographiée, la reconstruction invente des artefacts : on le voit sur notre propre camion, dans le ciel. La méthode suppose une scène immobile, comme NeRF. Les gaussiennes peuvent former des taches allongées et des sauts visuels quand l'ordre de tri change. Et la mémoire est bien plus élevée que NeRF. Conclusion : en remplaçant le réseau par des gaussiennes, on garde la boucle rendre, comparer, corriger, et on gagne le temps réel. Revenir sur la vidéo de la slide 1.

## R. Références

*Yoann MORESCO · hors temps*

Slide de références, montrée pendant les questions.

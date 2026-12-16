# Notes orateur

Généré par tools/build_pptx.py depuis tools/content.py (mêmes textes que le PPTX).

| Partie | Orateur | Slides | Durée |
|---|---|---|---|
| 1 Contexte et idée | Noah FOREST | 1, 2, 3, 4, 5 | 3:40 |
| 2 NeRF et gaussiennes | Alexandre DE GENDRE | 6, 7, 8, 9 | 3:50 |
| 3 Densification, code et démo | Yoann MORESCO | 10, 11a, 11b, 12 | 3:40 |
| 4 Résultats et bilan | Yani HAOUCHINE | 13, 14, 15 | 3:20 |

# Partie 1 : Contexte et idée (Noah FOREST)

## Slide 1 : Quelques photos, une scène 3D

*0:30, cumul 0:30*

Accroche. Laisser l'image quelques secondes avant de parler. Ce camion n'a jamais été modélisé à la main : on a seulement 251 photos prises autour de lui. À partir de ces photos, un programme a reconstruit une scène 3D dans laquelle on peut se déplacer librement, y compris là où aucune photo n'a été prise. C'est notre propre reconstruction, faite sur une RTX 3060. Annoncer le plan et les quatre parties : l'idée (Noah), NeRF et les gaussiennes (Alexandre), le code et la démo (Yoann), les résultats et le bilan (Yani).

## Slide 2 : À quoi ça sert

*0:30, cumul 1:00*

Dès qu'on sait capturer une scène réelle et la revoir sous n'importe quel angle, les usages suivent : décors de jeux et de films, visites en réalité virtuelle, simulation pour robots, numérisation de monuments, cartes 3D. [À COMPLÉTER : un exemple réel et sourcé par usage.]

## Slide 3 : Où se situe-t-on dans l'IA

*0:55, cumul 1:55*

Les deux méthodes viennent de la vision par ordinateur et de l'infographie. NeRF est du deep learning au sens strict : la scène est stockée dans un réseau de neurones. 3D Gaussian Splatting n'a aucun réseau : les auteurs écrivent qu'ils obtiennent un rendu plus rapide et de meilleure qualité « without neural components ». Ce qu'ils gardent du deep learning, ce sont les outils : différentiation automatique, descente de gradient, optimiseur Adam. Point commun : les deux apprennent la scène uniquement à partir de photos.

## Slide 4 : Programmer ou apprendre la scène

*0:50, cumul 2:45*

En infographie classique, un artiste décrit la scène : formes, matériaux, lumières, et un moteur calcule l'image. Ici on inverse le problème : on donne des photos et la position de l'appareil pour chacune (les poses, obtenues par structure from motion avec COLMAP), et on cherche la scène qui explique ces photos. Le vrai test, c'est de produire une vue qu'aucune photo n'a vue.

## Slide 5 : Rendre, comparer, corriger

*0:55, cumul 3:40*

C'est le cœur de l'exposé, et vous connaissez déjà cette boucle. On part d'une scène approximative. Étape 1 : on calcule l'image qu'on verrait depuis la position d'une photo, c'est le rendu. Étape 2 : on la compare à la vraie photo, c'est la loss. Étape 3 : on calcule le gradient de cette loss par rapport aux paramètres de la scène et on les corrige. On recommence des milliers de fois. Seule différence : ce que θ désigne. Chez NeRF, ce sont les poids d'un réseau. Chez 3DGS, directement les gaussiennes. Les loss diffèrent un peu : erreur quadratique pour NeRF, L1 plus D-SSIM avec λ = 0,2 pour 3DGS. Transition vers Alexandre : « Voyons d'abord ce que θ veut dire chez NeRF. »

# Partie 2 : NeRF et gaussiennes (Alexandre DE GENDRE)

## Slide 6 : NeRF : la scène dans un réseau

*1:05, cumul 4:45*

NeRF représente la scène par une fonction : on lui donne un point de l'espace et une direction d'observation, elle répond une couleur et une densité. Cette fonction est un MLP de 8 couches de 256 neurones. La densité ne dépend que de la position, la couleur dépend aussi de la direction, ce qui rend les reflets. Toute la scène est cachée dans les poids, et il faut un réseau par scène : les auteurs entraînent un réseau séparé pour chaque scène. Question de transition : « Comment passe-t-on de ce réseau à une image ? »

## Slide 7 : NeRF : un rendu coûteux

*0:50, cumul 5:35*

Pour colorer un pixel, NeRF lance un rayon depuis la caméra et interroge le réseau en de nombreux points le long de ce rayon : 64 points pour un réseau grossier, puis 64 + 128 pour un réseau fin, soit 256 appels. Sur une image entière, cela fait 150 à 200 millions d'appels, environ 30 secondes par image sur une V100. Très loin du temps réel, et c'est ce que 3DGS va changer.

## Slide 8 : Une gaussienne 3D

*0:55, cumul 6:30*

3DGS remplace le réseau par des millions de petites ellipsoïdes floues. Chacune a un centre, une forme donnée par sa covariance, une opacité et une couleur. La covariance n'est pas apprise directement : on apprend une échelle S et une rotation R, puis Σ = R S Sᵀ Rᵀ, ce qui garantit une matrice valide. La couleur est codée en harmoniques sphériques, donc elle change avec l'angle de vue. Tous ces nombres sont les paramètres appris : il n'y a pas de poids de réseau.

## Slide 9 : Le pipeline 3DGS

*1:00, cumul 7:30*

Le pipeline complet. Les photos passent dans COLMAP, qui donne les poses des caméras et un nuage de points. Chaque point devient une gaussienne. Pour rendre une image, on projette les gaussiennes sur l'écran, on les trie par profondeur par tuiles de 16 × 16 pixels, et on mélange leurs couleurs de l'avant vers l'arrière. Ce rastériseur est différentiable : on retrouve exactement notre boucle rendre, comparer, corriger, mais sans aucun appel à un réseau. Transition vers Yoann : « Reste à savoir combien de gaussiennes il faut. »

# Partie 3 : Densification, code et démo (Yoann MORESCO)

## Slide 10 : Densification

*0:40, cumul 8:10*

Le nuage de départ est trop pauvre. Toutes les 100 itérations, on regarde les gaussiennes dont la position reçoit un fort gradient : ce sont les zones mal reconstruites. Petite gaussienne : on la clone. Grande gaussienne : on la divise en deux, échelle divisée par 1,6. Gaussienne presque transparente : on la supprime. C'est ce qui fait passer notre scène de 136 000 à 2 millions de gaussiennes.

## Slide 11a : Les paramètres dans le code

*0:30, cumul 8:40*

On ouvre le vrai code des auteurs, utilisé tel quel : on y a seulement ajouté 5 commentaires repères. Ici, le repère 1 : les paramètres. Ce sont six tenseurs déclarés comme nn.Parameter : position, couleur de base, couleur selon la vue, échelle, rotation, opacité. Pas de nn.Linear, pas de couches : l'optimiseur Adam met directement à jour ces nombres.

## Slide 11b : La boucle dans le code

*1:00, cumul 9:40*

La boucle d'entraînement, avec les mêmes numéros que le schéma de la slide 5. 1, rendre : render projette les gaussiennes en image. 2, comparer : la loss, L1 et D-SSIM pondérées comme dans l'article. 3, corriger : loss.backward(), le même appel que pour n'importe quel réseau, puis le pas d'Adam. 4, densifier : densify_and_prune clone, divise et supprime. Dans le fichier, ces étapes portent les repères 2 à 5. Transition : « Maintenant, on le lance. »

## Slide 12 : Démo en direct

*1:30, cumul 11:10*

Ouvrir http://localhost:8080 (tunnel SSH lancé avant l'exposé). 0:10 : montrer les photos d'entrée (petites caméras autour du camion). 0:50 : bouton « Rejouer la construction » : le flou devient net, la loss baisse, le nombre de gaussiennes monte, comparaison photo et rendu. 0:30 : bouton « Modèle final », décocher « Photos d'entrée », tourner autour du camion à la souris. Si rien ne répond pendant 10 s : passer à la slide 12b, vidéo de secours, sans déboguer. Transition vers Yani : « Qu'est-ce qu'on vient de voir, en chiffres ? »

## Slide 12b : Démo enregistrée

*secours*

Slide masquée. Vidéo de secours, 41 s : photos d'entrée, construction de l'itération 1 à 30 000, puis tour du modèle final. Fichier : slides/media/secours.mp4 (dans Google Slides : Insertion, Vidéo, depuis Drive). Commenter comme la démo en direct.

# Partie 4 : Résultats et bilan (Yani HAOUCHINE)

## Slide 13 : Ce qu'on vient de voir

*0:50, cumul 12:00*

Ce sont nos propres mesures, à ne pas confondre avec celles de l'article. Au départ, les gaussiennes sont les points de COLMAP : l'image est une bouillie grise. Après 1 000 itérations, le camion est reconnaissable. À 30 000, il est net. La loss, mesurée sur une photo d'entraînement, passe de 0,29 à 0,09. La densification fait passer de 136 029 à 2 058 688 gaussiennes, puis s'arrête à 15 000 itérations. Entraînement complet : 45 min 34 s sur une RTX 3060.

## Slide 14 : NeRF ou Gaussian Splatting

*1:20, cumul 13:20*

Chiffres de l'article 3DGS, pas de notre démo. La colonne de gauche est Mip-NeRF360, la version de NeRF la plus forte à l'époque. Qualité presque égale en PSNR, 27,69 contre 27,21 dB, et 3DGS est même meilleur en SSIM (0,815 contre 0,792) et en LPIPS (0,214 contre 0,237). Entraînement : 48 h contre 41 min. Rendu : 0,06 contre 134 images par seconde, c'est le temps réel. Le prix : 734 Mo contre 8,6 Mo. Attention, le matériel diffère : 3DGS sur A6000, Mip-NeRF360 sur 4 A100 pendant 12 h.

## Slide 15 : Limites et conclusion

*1:10, cumul 14:30*

Les limites citées par les auteurs. Là où la scène a été peu photographiée, la reconstruction invente des artefacts : on le voit sur notre propre camion, dans le ciel. La méthode suppose une scène immobile, comme NeRF. Les gaussiennes peuvent former des taches allongées et des sauts visuels quand l'ordre de tri change. Et la mémoire est bien plus élevée que NeRF. Conclusion : en remplaçant le réseau par des gaussiennes, on garde la boucle rendre, comparer, corriger, et on gagne le temps réel. Revenir à la photo du camion de la slide 1.

## Slide R : Références

*hors temps*

Slide de références, montrée pendant les questions.

## Slide Q1 : Question : pourquoi certaines zones sont floues ?

*questions*

Slide masquée, à montrer seulement si la question est posée. Question : donc c'est normal que la carrosserie du truck c'est bien fait (détaillé) mais par exemple la remoque ou le bois c'est flou car on a pas pris bcp de photos de ça ? pareil pour l'autre truck blanc en fond, il est flou car il n'avit pas bcp de photos ? Réponse : Oui, en gros c'est ça. Mais ce n'est pas tant le nombre de photos qui compte que l'angle sous lequel chaque zone a été vue. J'ai vérifié les positions des 251 photos dans cameras.json : elles forment un anneau autour du camion, toutes prises à peu près à hauteur d'homme. Leur hauteur varie d'environ 1 unité de la scène, alors qu'elles sont entre 1,8 et 5,3 unités du centre. La carrosserie est nette parce qu'elle a été vue de près, sous des dizaines d'angles différents tout autour. Chaque gaussienne y est contrainte par beaucoup de photos, elle a dû devenir petite et précise. Le plancher de la remorque est flou à cause de ton point de vue, qui est au-dessus du camion. Aucune photo n'a été prise de là-haut : le plancher n'était vu que de côté, de façon très rasante. Plusieurs gaussiennes grosses et floues suffisaient à reproduire ces photos-là, et l'optimisation ne demande rien d'autre. Les ridelles en bois, vues de face par les photos, sont bien plus propres que le plancher. Le camion blanc du fond est flou pour deux raisons : - il était loin, donc il ne couvre que quelques pixels dans chaque photo ; - il était toujours vu à peu près de la même direction, depuis l'anneau. Les gaussiennes s'y sont donc étirées dans le sens des rayons de vue. Depuis un autre angle, on voit ces aiguilles et ces traînées : ce sont les « taches et sauts visuels » de la slide 15. Le sol et les barrières orange au loin s'expliquent de la même façon. La règle à retenir : le rendu est net près des points de vue des photos, et se dégrade dès qu'on s'en éloigne. Le panneau « Photo | rendu » est parfait parce qu'il est calculé exactement depuis une photo. C'est aussi le meilleur exemple pour la slide 15 : pendant la démo, monter au-dessus du camion montre en direct les « artefacts dans les zones peu photographiées ».

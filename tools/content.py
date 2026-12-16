"""Textes du deck : titres, tirets, sources, phrase à retenir, notes orateur, durées.

Seule source des textes : tools/build_pptx.py les met en page, notes.md en est généré.
Règle : jamais de « · » comme séparateur.
"""

SPEAKERS = {1: "Noah FOREST", 2: "Alexandre DE GENDRE", 3: "Yoann MORESCO", 4: "Yani HAOUCHINE"}
PARTS = {1: "Contexte et idée", 2: "NeRF et gaussiennes", 3: "Densification, code et démo", 4: "Résultats et bilan"}

REFS = [
    "Mildenhall B., Srinivasan P. P., Tancik M., Barron J. T., Ramamoorthi R., Ng R. NeRF: Representing Scenes "
    "as Neural Radiance Fields for View Synthesis. ECCV 2020. arXiv:2003.08934",
    "Kerbl B., Kopanas G., Leimkühler T., Drettakis G. 3D Gaussian Splatting for Real-Time Radiance Field "
    "Rendering. ACM Transactions on Graphics 42(4), 2023. arXiv:2308.04079",
    "Méthode comparée (chiffres repris de Kerbl et al., Table 1) : Barron J. T. et al. Mip-NeRF 360: "
    "Unbounded Anti-Aliased Neural Radiance Fields. CVPR 2022",
    "Scène de la démo : Knapitsch A., Park J., Zhou Q.-Y., Koltun V. Tanks and Temples: Benchmarking "
    "Large-Scale Scene Reconstruction. ACM Transactions on Graphics 36(4), 2017, via la page du projet 3DGS",
    "Code : github.com/graphdeco-inria/gaussian-splatting (commit 54c035f), utilisé tel quel avec 5 commentaires",
]

SLIDES = [
    dict(n="1", part=1, time="0:30", title="De NeRF à 3D Gaussian Splatting",
         subtitle="Quelques photos, une scène 3D",
         bullets=["Photos d'un vrai camion", "Reconstruit par optimisation"],
         source="Scène Tanks and Temples (Knapitsch et al., 2017), notre reconstruction",
         notes="Accroche. Laisser l'image quelques secondes avant de parler. Ce camion n'a jamais été modélisé à "
               "la main : on a seulement 251 photos prises autour de lui. À partir de ces photos, un programme a "
               "reconstruit une scène 3D dans laquelle on peut se déplacer librement, y compris là où aucune photo "
               "n'a été prise. C'est notre propre reconstruction, faite sur une RTX 3060. Annoncer le plan et les "
               "quatre parties : l'idée (Noah), NeRF et les gaussiennes (Alexandre), le code et la démo (Yoann), "
               "les résultats et le bilan (Yani)."),
    dict(n="2", part=1, time="0:30", title="À quoi ça sert",
         bullets=["Jeux vidéo, cinéma, réalité virtuelle", "Robotique, patrimoine, cartographie"],
         source="[À COMPLÉTER] une source par exemple",
         notes="Dès qu'on sait capturer une scène réelle et la revoir sous n'importe quel angle, les usages "
               "suivent : décors de jeux et de films, visites en réalité virtuelle, simulation pour robots, "
               "numérisation de monuments, cartes 3D. [À COMPLÉTER : un exemple réel et sourcé par usage.]"),
    dict(n="3", part=1, time="0:55", title="Où se situe-t-on dans l'IA",
         bullets=["NeRF : réseau de neurones", "3DGS : optimisation, sans réseau",
                  "Point commun : apprendre depuis des photos"],
         source="(Mildenhall et al., 2020) ; (Kerbl et al., 2023, §2.2)",
         notes="Les deux méthodes viennent de la vision par ordinateur et de l'infographie. NeRF est du deep "
               "learning au sens strict : la scène est stockée dans un réseau de neurones. 3D Gaussian Splatting "
               "n'a aucun réseau : les auteurs écrivent qu'ils obtiennent un rendu plus rapide et de meilleure "
               "qualité « without neural components ». Ce qu'ils gardent du deep learning, ce sont les outils : "
               "différentiation automatique, descente de gradient, optimiseur Adam. Point commun : les deux "
               "apprennent la scène uniquement à partir de photos."),
    dict(n="4", part=1, time="0:50", title="Programmer ou apprendre la scène",
         bullets=["Classique : objets, matériaux, lumières", "Appris : photos et poses caméra",
                  "But : des vues jamais photographiées"],
         source="",
         notes="En infographie classique, un artiste décrit la scène : formes, matériaux, lumières, et un moteur "
               "calcule l'image. Ici on inverse le problème : on donne des photos et la position de l'appareil "
               "pour chacune (les poses, obtenues par structure from motion avec COLMAP), et on cherche la scène "
               "qui explique ces photos. Le vrai test, c'est de produire une vue qu'aucune photo n'a vue."),
    dict(n="5", part=1, time="0:55", title="Rendre, comparer, corriger",
         bullets=["Loss : écart avec la photo", "Gradient : correction de la scène", "Boucle commune aux deux méthodes"],
         takeaway="Une seule boucle de gradient pour les deux méthodes",
         source="(Mildenhall et al., 2020, éq. 6) ; (Kerbl et al., 2023, éq. 7)",
         notes="C'est le cœur de l'exposé, et vous connaissez déjà cette boucle. On part d'une scène approximative. "
               "Étape 1 : on calcule l'image qu'on verrait depuis la position d'une photo, c'est le rendu. Étape 2 : "
               "on la compare à la vraie photo, c'est la loss. Étape 3 : on calcule le gradient de cette loss par "
               "rapport aux paramètres de la scène et on les corrige. On recommence des milliers de fois. Seule "
               "différence : ce que θ désigne. Chez NeRF, ce sont les poids d'un réseau. Chez 3DGS, directement les "
               "gaussiennes. Les loss diffèrent un peu : erreur quadratique pour NeRF, L1 plus D-SSIM avec λ = 0,2 "
               "pour 3DGS. Transition vers Alexandre : « Voyons d'abord ce que θ veut dire chez NeRF. »"),
    dict(n="6", part=2, time="1:05", title="NeRF : la scène dans un réseau",
         bullets=["Scène stockée dans les poids", "Une scène, un entraînement"],
         source="(Mildenhall et al., 2020, §4 et §5.3)",
         notes="NeRF représente la scène par une fonction : on lui donne un point de l'espace et une direction "
               "d'observation, elle répond une couleur et une densité. Cette fonction est un MLP de 8 couches de "
               "256 neurones. La densité ne dépend que de la position, la couleur dépend aussi de la direction, "
               "ce qui rend les reflets. Toute la scène est cachée dans les poids, et il faut un réseau par scène : "
               "les auteurs entraînent un réseau séparé pour chaque scène. Question de transition : « Comment "
               "passe-t-on de ce réseau à une image ? »"),
    dict(n="7", part=2, time="0:50", title="NeRF : un rendu coûteux",
         bullets=["Un rayon par pixel", "256 appels au réseau par rayon", "≈ 30 s par image (V100)"],
         source="(Mildenhall et al., 2020, §5.3 et annexe)",
         notes="Pour colorer un pixel, NeRF lance un rayon depuis la caméra et interroge le réseau en de nombreux "
               "points le long de ce rayon : 64 points pour un réseau grossier, puis 64 + 128 pour un réseau fin, "
               "soit 256 appels. Sur une image entière, cela fait 150 à 200 millions d'appels, environ 30 secondes "
               "par image sur une V100. Très loin du temps réel, et c'est ce que 3DGS va changer."),
    dict(n="8", part=2, time="0:55", title="Une gaussienne 3D",
         bullets=["Position μ du centre", "Covariance : échelle et rotation", "Opacité α entre 0 et 1",
                  "Couleur selon l'angle de vue", "Paramètres appris directement"],
         source="(Kerbl et al., 2023, §4, éq. 6)",
         notes="3DGS remplace le réseau par des millions de petites ellipsoïdes floues. Chacune a un centre, une "
               "forme donnée par sa covariance, une opacité et une couleur. La covariance n'est pas apprise "
               "directement : on apprend une échelle S et une rotation R, puis Σ = R S Sᵀ Rᵀ, ce qui garantit une "
               "matrice valide. La couleur est codée en harmoniques sphériques, donc elle change avec l'angle de "
               "vue. Tous ces nombres sont les paramètres appris : il n'y a pas de poids de réseau."),
    dict(n="9", part=2, time="1:00", title="Le pipeline 3DGS",
         bullets=["Départ : nuage de points", "Projection des gaussiennes en 2D", "Même boucle que NeRF"],
         takeaway="Projeter, empiler, comparer : la même boucle",
         source="(Kerbl et al., 2023, §5 et §6)",
         notes="Le pipeline complet. Les photos passent dans COLMAP, qui donne les poses des caméras et un nuage "
               "de points. Chaque point devient une gaussienne. Pour rendre une image, on projette les gaussiennes "
               "sur l'écran, on les trie par profondeur par tuiles de 16 × 16 pixels, et on mélange leurs couleurs "
               "de l'avant vers l'arrière. Ce rastériseur est différentiable : on retrouve exactement notre boucle "
               "rendre, comparer, corriger, mais sans aucun appel à un réseau. Transition vers Yoann : « Reste à "
               "savoir combien de gaussiennes il faut. »"),
    dict(n="10", part=3, time="0:40", title="Densification",
         bullets=["Plus de détails où nécessaire", "Moins de gaussiennes inutiles"],
         source="(Kerbl et al., 2023, §5.2, fig. 4)",
         notes="Le nuage de départ est trop pauvre. Toutes les 100 itérations, on regarde les gaussiennes dont la "
               "position reçoit un fort gradient : ce sont les zones mal reconstruites. Petite gaussienne : on la "
               "clone. Grande gaussienne : on la divise en deux, échelle divisée par 1,6. Gaussienne presque "
               "transparente : on la supprime. C'est ce qui fait passer notre scène de 136 000 à 2 millions de "
               "gaussiennes."),
    dict(n="11a", part=3, time="0:30", title="Les paramètres dans le code",
         takeaway="Les gaussiennes sont les paramètres : aucun réseau",
         source="Code des auteurs : scene/gaussian_model.py, lignes 166 à 171 (repère 1)",
         notes="On ouvre le vrai code des auteurs, utilisé tel quel : on y a seulement ajouté 5 commentaires "
               "repères. Ici, le repère 1 : les paramètres. Ce sont six tenseurs déclarés comme nn.Parameter : "
               "position, couleur de base, couleur selon la vue, échelle, rotation, opacité. Pas de nn.Linear, pas "
               "de couches : l'optimiseur Adam met directement à jour ces nombres."),
    dict(n="11b", part=3, time="1:00", title="La boucle dans le code",
         takeaway="La boucle de la slide 5, répétée 30 000 fois",
         source="Code des auteurs : train.py, lignes 113 à 190 (repères 2 à 5)",
         notes="La boucle d'entraînement, avec les mêmes numéros que le schéma de la slide 5. 1, rendre : render "
               "projette les gaussiennes en image. 2, comparer : la loss, L1 et D-SSIM pondérées comme dans "
               "l'article. 3, corriger : loss.backward(), le même appel que pour n'importe quel réseau, puis le pas "
               "d'Adam. 4, densifier : densify_and_prune clone, divise et supprime. Dans le fichier, ces étapes "
               "portent les repères 2 à 5. Transition : « Maintenant, on le lance. »"),
    dict(n="12", part=3, time="1:30", title="Démo en direct",
         takeaway="On voit la boucle converger",
         source="Notre démo ; en cas de blocage : slide 12b, vidéo de secours",
         notes="Ouvrir http://localhost:8080 (tunnel SSH lancé avant l'exposé). 0:10 : montrer les photos d'entrée "
               "(petites caméras autour du camion). 0:50 : bouton « Rejouer la construction » : le flou devient net, "
               "la loss baisse, le nombre de gaussiennes monte, comparaison photo et rendu. 0:30 : bouton « Modèle "
               "final », décocher « Photos d'entrée », tourner autour du camion à la souris. Si rien ne répond "
               "pendant 10 s : passer à la slide 12b, vidéo de secours, sans déboguer. Transition vers Yani : "
               "« Qu'est-ce qu'on vient de voir, en chiffres ? »"),
    dict(n="12b", part=3, time="secours", title="Démo enregistrée", hidden=True,
         source="Notre démo, enregistrée avec le même modèle",
         notes="Slide masquée. Vidéo de secours, 41 s : photos d'entrée, construction de l'itération 1 à 30 000, "
               "puis tour du modèle final. Fichier : slides/media/secours.mp4 (dans Google Slides : Insertion, "
               "Vidéo, depuis Drive). Commenter comme la démo en direct."),
    dict(n="13", part=4, time="0:50", title="Ce qu'on vient de voir",
         takeaway="Loss en baisse, scène de plus en plus nette",
         source="Notre démo : 251 photos 979 × 546, RTX 3060, 30 000 itérations en 45 min 34 s",
         notes="Ce sont nos propres mesures, à ne pas confondre avec celles de l'article. Au départ, les "
               "gaussiennes sont les points de COLMAP : l'image est une bouillie grise. Après 1 000 itérations, le "
               "camion est reconnaissable. À 30 000, il est net. La loss, mesurée sur une photo d'entraînement, "
               "passe de 0,29 à 0,09. La densification fait passer de 136 029 à 2 058 688 gaussiennes, puis "
               "s'arrête à 15 000 itérations. Entraînement complet : 45 min 34 s sur une RTX 3060."),
    dict(n="14", part=4, time="1:20", title="NeRF ou Gaussian Splatting",
         takeaway="Temps réel, contre mémoire",
         source="(Kerbl et al., 2023, Table 1)",
         notes="Chiffres de l'article 3DGS, pas de notre démo. La colonne de gauche est Mip-NeRF360, la version "
               "de NeRF la plus forte à l'époque. Qualité presque égale en PSNR, 27,69 contre 27,21 dB, et 3DGS est "
               "même meilleur en SSIM (0,815 contre 0,792) et en LPIPS (0,214 contre 0,237). Entraînement : 48 h "
               "contre 41 min. Rendu : 0,06 contre 134 images par seconde, c'est le temps réel. Le prix : 734 Mo "
               "contre 8,6 Mo. Attention, le matériel diffère : 3DGS sur A6000, Mip-NeRF360 sur 4 A100 pendant 12 h."),
    dict(n="15", part=4, time="1:10", title="Limites et conclusion",
         bullets=["Artefacts dans les zones peu photographiées", "Scène supposée immobile",
                  "Temps réel, au prix de la mémoire", "Taches et sauts visuels"],
         takeaway="Gain en vitesse, coût en mémoire",
         source="(Kerbl et al., 2023, §3 et §7.4)",
         notes="Les limites citées par les auteurs. Là où la scène a été peu photographiée, la reconstruction "
               "invente des artefacts : on le voit sur notre propre camion, dans le ciel. La méthode suppose une "
               "scène immobile, comme NeRF. Les gaussiennes peuvent former des taches allongées et des sauts "
               "visuels quand l'ordre de tri change. Et la mémoire est bien plus élevée que NeRF. Conclusion : en "
               "remplaçant le réseau par des gaussiennes, on garde la boucle rendre, comparer, corriger, et on "
               "gagne le temps réel. Revenir à la photo du camion de la slide 1."),
    dict(n="R", part=4, time="hors temps", title="Références",
         takeaway="Merci, des questions ?",
         source="", notes="Slide de références, montrée pendant les questions."),
    dict(n="Q1", part=4, time="questions", title="Question : pourquoi certaines zones sont floues ?", hidden=True,
         question="donc c'est normal que la carrosserie du truck c'est bien fait (détaillé) mais par exemple la remoque ou le bois c'est flou car on a pas pris bcp de photos de ça ?\n\npareil pour l'autre truck blanc en fond, il est flou car il n'avit pas bcp de photos ?",
         answer=(["Oui, en gros c'est ça. Mais ce n'est pas tant le nombre de photos qui compte que l'angle sous lequel chaque zone a été vue. J'ai vérifié les positions des 251 photos dans cameras.json : elles forment un anneau autour du camion, toutes prises à peu près à hauteur d'homme. Leur hauteur varie d'environ 1 unité de la scène, alors qu'elles sont entre 1,8 et 5,3 unités du centre.", "La carrosserie est nette parce qu'elle a été vue de près, sous des dizaines d'angles différents tout autour. Chaque gaussienne y est contrainte par beaucoup de photos, elle a dû devenir petite et précise.", "Le plancher de la remorque est flou à cause de ton point de vue, qui est au-dessus du camion. Aucune photo n'a été prise de là-haut : le plancher n'était vu que de côté, de façon très rasante. Plusieurs gaussiennes grosses et floues suffisaient à reproduire ces photos-là, et l'optimisation ne demande rien d'autre. Les ridelles en bois, vues de face par les photos, sont bien plus propres que le plancher."], ['Le camion blanc du fond est flou pour deux raisons :', '- il était loin, donc il ne couvre que quelques pixels dans chaque photo ;', "- il était toujours vu à peu près de la même direction, depuis l'anneau.", "Les gaussiennes s'y sont donc étirées dans le sens des rayons de vue. Depuis un autre angle, on voit ces aiguilles et ces traînées : ce sont les « taches et sauts visuels » de la slide 15. Le sol et les barrières orange au loin s'expliquent de la même façon.", "La règle à retenir : le rendu est net près des points de vue des photos, et se dégrade dès qu'on s'en éloigne. Le panneau « Photo | rendu » est parfait parce qu'il est calculé exactement depuis une photo. C'est aussi le meilleur exemple pour la slide 15 : pendant la démo, monter au-dessus du camion montre en direct les « artefacts dans les zones peu photographiées »."]),
         source="Positions des photos : demo/results/truck/cameras.json",
         notes="Slide masquée, à montrer seulement si la question est posée. Question : " + "donc c'est normal que la carrosserie du truck c'est bien fait (détaillé) mais par exemple la remoque ou le bois c'est flou car on a pas pris bcp de photos de ça ? pareil pour l'autre truck blanc en fond, il est flou car il n'avit pas bcp de photos ?"
               + " Réponse : " + " ".join(["Oui, en gros c'est ça. Mais ce n'est pas tant le nombre de photos qui compte que l'angle sous lequel chaque zone a été vue. J'ai vérifié les positions des 251 photos dans cameras.json : elles forment un anneau autour du camion, toutes prises à peu près à hauteur d'homme. Leur hauteur varie d'environ 1 unité de la scène, alors qu'elles sont entre 1,8 et 5,3 unités du centre.", "La carrosserie est nette parce qu'elle a été vue de près, sous des dizaines d'angles différents tout autour. Chaque gaussienne y est contrainte par beaucoup de photos, elle a dû devenir petite et précise.", "Le plancher de la remorque est flou à cause de ton point de vue, qui est au-dessus du camion. Aucune photo n'a été prise de là-haut : le plancher n'était vu que de côté, de façon très rasante. Plusieurs gaussiennes grosses et floues suffisaient à reproduire ces photos-là, et l'optimisation ne demande rien d'autre. Les ridelles en bois, vues de face par les photos, sont bien plus propres que le plancher."] + ['Le camion blanc du fond est flou pour deux raisons :', '- il était loin, donc il ne couvre que quelques pixels dans chaque photo ;', "- il était toujours vu à peu près de la même direction, depuis l'anneau.", "Les gaussiennes s'y sont donc étirées dans le sens des rayons de vue. Depuis un autre angle, on voit ces aiguilles et ces traînées : ce sont les « taches et sauts visuels » de la slide 15. Le sol et les barrières orange au loin s'expliquent de la même façon.", "La règle à retenir : le rendu est net près des points de vue des photos, et se dégrade dès qu'on s'en éloigne. Le panneau « Photo | rendu » est parfait parce qu'il est calculé exactement depuis une photo. C'est aussi le meilleur exemple pour la slide 15 : pendant la démo, monter au-dessus du camion montre en direct les « artefacts dans les zones peu photographiées »."])),
]

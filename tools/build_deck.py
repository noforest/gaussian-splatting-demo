"""Génère slides/index.html et notes.md depuis une seule description des slides.

Les extraits de code sont lus dans le vrai code (demo/gaussian-splatting), avec leurs
numéros de ligne : si le code change, les slides suivent.
Usage : python3 tools/build_deck.py
"""
import html
import json
import re
from pathlib import Path

import figures as F

ROOT = Path(__file__).resolve().parents[1]
GS = ROOT / "demo/gaussian-splatting"
SPEAKERS = {1: "Noah FOREST", 2: "Alexandre DE GENDRE", 3: "Yoann MORESCO"}


def code(parts, highlight=(), max_chars=80):
    """parts = [(fichier, [numéros de ligne])]. Retourne le HTML et le texte brut des lignes."""
    rows, plain = [], []
    for fname, nums in parts:
        src = (GS / fname).read_text().split("\n")
        rows.append(f'<div class="file">{fname}</div>')
        for n in nums:
            line = src[n - 1].strip()
            plain.append((fname, n, line))
            if len(line) > max_chars:  # élision signalée par « … », jamais de code inventé
                cut = line.rfind(", ", 0, max_chars - 3)
                line = line[:cut] + ", …)" if cut > line.find("(") > 0 else line[:line.find("(") + 1] + "…)"
            cls = "hl" if n in highlight else ("mk" if re.match(r"# \d\.", line) else "")
            rows.append(f'<div class="ln {cls}"><span class="no">{n}</span>{html.escape(line)}</div>')
    return '<div class="code">' + "".join(rows) + "</div>", plain


def ul(items):
    return '<ul class="bullets">' + "".join(f"<li>{html.escape(i)}</li>" for i in items) + "</ul>"


def video(name, controls=False):
    c = " controls" if controls else " autoplay muted loop playsinline"
    return f'<video src="media/{name}.mp4" poster="media/{name}.png"{c} preload="auto"></video>'


CODE_11A, PLAIN_11A = code([("train.py", [50, 51]), ("scene/gaussian_model.py", [166, 167, 168, 169, 170, 171])],
                           highlight={166}, max_chars=44)
CODE_11B, PLAIN_11B = code([("train.py", [106, 113, 120, 123, 129, 145, 146, 167, 176, 190])], highlight={146})

LABELS_11A = '<div class="code-labels">' + "".join(
    f'<div>{s}</div>' for s in ["", "", "", "", "μ position", "c couleur (moyenne)", "c selon la vue",
                                "S échelle", "R rotation", "α opacité"]) + "</div>"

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

TABLE_14 = """<table class="cmp"><thead><tr><th></th><th class="nerf">Mip-NeRF360</th><th class="gs">3DGS 30K</th></tr></thead>
<tbody>
<tr><td>Représentation</td><td>réseau (MLP)</td><td>gaussiennes</td></tr>
<tr><td>Qualité PSNR</td><td>27,69 dB</td><td>27,21 dB</td></tr>
<tr><td>Entraînement</td><td>48 h</td><td>41 min 33 s</td></tr>
<tr><td>Rendu</td><td>0,06 image/s</td><td>134 images/s</td></tr>
<tr><td>Mémoire</td><td>8,6 Mo</td><td>734 Mo</td></tr>
</tbody></table>"""

SLIDES = [
    dict(n="1", part=1, time="0:30", title="Quelques photos, une scène 3D", layout="A",
         bullets=["Photos d'un vrai camion", "Reconstruit par optimisation"],
         extra='<p class="byline"><span>Noah FOREST</span><span>Alexandre DE GENDRE</span><span>Yoann MORESCO</span>'
               '<br><span>3A IA · ENSEIRB-MATMECA</span></p>',
         fig=video("orbite"), source="Scène Tanks and Temples (Knapitsch et al., 2017), notre reconstruction",
         notes="Accroche. Laisser tourner la vidéo quelques secondes avant de parler. Ce camion n'a jamais été "
               "modélisé à la main : on a seulement 251 photos prises autour de lui. À partir de ces photos, un "
               "programme a reconstruit une scène 3D dans laquelle on peut se déplacer librement, y compris là où "
               "aucune photo n'a été prise. C'est notre propre reconstruction, faite sur une RTX 3060. Annoncer le "
               "plan : l'idée, les deux méthodes NeRF et 3D Gaussian Splatting, le code, puis la démo."),
    dict(n="2", part=1, time="0:30", title="À quoi ça sert", layout="A",
         bullets=["Jeux vidéo, cinéma, réalité virtuelle", "Robotique, patrimoine, cartographie"],
         fig='<div class="todo-grid">' + "".join(
             f'<div class="todo"><b>{u}</b><span>[À COMPLÉTER] capture réelle et source</span></div>'
             for u in ["Jeux vidéo", "Cinéma", "Réalité virtuelle", "Robotique", "Patrimoine", "Cartographie"]) + "</div>",
         source="[À COMPLÉTER] une source par exemple",
         notes="Dès qu'on sait capturer une scène réelle et la revoir sous n'importe quel angle, les usages "
               "suivent : décors de jeux et de films, visites en réalité virtuelle, simulation pour robots, "
               "numérisation de monuments, cartes 3D. [À COMPLÉTER : un exemple réel et sourcé par usage.]"),
    dict(n="3", part=1, time="0:55", title="Où se situe-t-on dans l'IA", layout="A",
         bullets=["NeRF : réseau de neurones", "3DGS : optimisation, sans réseau", "Point commun : apprendre depuis des photos"],
         fig=F.ia_map(), source="(Mildenhall et al., 2020) · (Kerbl et al., 2023, §2.2)",
         notes="Les deux méthodes viennent de la vision par ordinateur et de l'infographie. NeRF est du deep "
               "learning au sens strict : la scène est stockée dans un réseau de neurones. 3D Gaussian Splatting "
               "n'a aucun réseau : les auteurs écrivent qu'ils obtiennent un rendu plus rapide et de meilleure "
               "qualité « without neural components ». Ce qu'ils gardent du deep learning, ce sont les outils : "
               "différentiation automatique, descente de gradient, optimiseur Adam. Point commun : les deux "
               "apprennent la scène uniquement à partir de photos."),
    dict(n="4", part=1, time="0:50", title="Programmer ou apprendre la scène", layout="A",
         bullets=["Classique : objets, matériaux, lumières", "Appris : photos et poses caméra",
                  "But : des vues jamais photographiées"],
         fig=F.program_vs_learn(), source="",
         notes="En infographie classique, un artiste décrit la scène : formes, matériaux, lumières, et un moteur "
               "calcule l'image. Ici on inverse le problème : on donne des photos et la position de l'appareil "
               "pour chacune (les poses, obtenues par structure from motion avec COLMAP), et on cherche la scène "
               "qui explique ces photos. Le vrai test, c'est de produire une vue qu'aucune photo n'a vue."),
    dict(n="5", part=1, time="0:55", title="Rendre, comparer, corriger", layout="A",
         bullets=["Loss : écart avec la photo", "Gradient : correction de la scène", "Boucle commune aux deux méthodes"],
         fig=F.loop(), source="(Mildenhall et al., 2020, éq. 6) · (Kerbl et al., 2023, éq. 7)",
         notes="C'est le cœur de l'exposé, et vous connaissez déjà cette boucle. On part d'une scène approximative. "
               "On calcule l'image qu'on verrait depuis la position d'une photo : c'est le rendu. On la compare à "
               "la vraie photo : c'est la loss. On calcule le gradient de cette loss par rapport aux paramètres de "
               "la scène et on les corrige. On recommence des milliers de fois. Seule différence : ce que θ "
               "désigne. Chez NeRF, ce sont les poids d'un réseau. Chez 3DGS, directement les gaussiennes. Les loss "
               "diffèrent un peu : erreur quadratique pour NeRF, L1 plus D-SSIM avec λ = 0,2 pour 3DGS."),
    dict(n="6", part=1, time="1:05", title="NeRF : la scène dans un réseau", layout="A",
         bullets=["Scène stockée dans les poids", "Une scène, un entraînement"],
         fig=F.nerf_mlp(), source="(Mildenhall et al., 2020, §4, §5.3)",
         notes="NeRF représente la scène par une fonction : on lui donne un point de l'espace et une direction "
               "d'observation, elle répond une couleur et une densité. Cette fonction est un MLP de 8 couches de "
               "256 neurones. La densité ne dépend que de la position, la couleur dépend aussi de la direction, "
               "ce qui rend les reflets. Toute la scène est cachée dans les poids, et il faut un réseau par scène : "
               "les auteurs entraînent un réseau séparé pour chaque scène. Transition vers Alexandre : « Comment "
               "passe-t-on de ce réseau à une image ? »"),
    dict(n="7", part=2, time="0:50", title="NeRF : un rendu coûteux", layout="A",
         bullets=["Un rayon par pixel", "256 appels au réseau par rayon", "≈ 30 s par image (V100)"],
         fig=F.nerf_ray(), source="(Mildenhall et al., 2020, §5.3 et annexe)",
         notes="Pour colorer un pixel, NeRF lance un rayon depuis la caméra et interroge le réseau en de nombreux "
               "points le long de ce rayon : 64 points pour un réseau grossier, puis 64 + 128 pour un réseau fin, "
               "soit 256 appels. Sur une image entière, cela fait 150 à 200 millions d'appels, environ 30 secondes "
               "par image sur une V100. Très loin du temps réel, et c'est ce que 3DGS va changer."),
    dict(n="8", part=2, time="0:55", title="Une gaussienne 3D", layout="A",
         bullets=["Position μ du centre", "Covariance : échelle et rotation", "Opacité α entre 0 et 1",
                  "Couleur selon l'angle de vue", "Paramètres appris directement"],
         fig=F.gaussian(), source="(Kerbl et al., 2023, §4, éq. 6)",
         notes="3DGS remplace le réseau par des millions de petites ellipsoïdes floues. Chacune a un centre, une "
               "forme donnée par sa covariance, une opacité et une couleur. La covariance n'est pas apprise "
               "directement : on apprend une échelle S et une rotation R, puis Σ = R S Sᵀ Rᵀ, ce qui garantit une "
               "matrice valide. La couleur est codée en harmoniques sphériques, donc elle change avec l'angle de "
               "vue. Tous ces nombres sont les paramètres appris : il n'y a pas de poids de réseau."),
    dict(n="9", part=2, time="1:00", title="Le pipeline 3DGS", layout="W",
         bullets=["Départ : nuage de points", "Projection des gaussiennes en 2D", "Même boucle que NeRF"],
         fig=F.pipeline(), source="(Kerbl et al., 2023, §5 et §6)",
         notes="Le pipeline complet. Les photos passent dans COLMAP, qui donne les poses des caméras et un nuage "
               "de points. Chaque point devient une gaussienne. Pour rendre une image, on projette les gaussiennes "
               "sur l'écran, on les trie par profondeur par tuiles de 16 × 16 pixels, et on mélange leurs couleurs "
               "de l'avant vers l'arrière. Ce rastériseur est différentiable : on retrouve exactement notre boucle "
               "rendre, comparer, corriger, mais sans aucun appel à un réseau."),
    dict(n="10", part=2, time="0:40", title="Densification", layout="A",
         bullets=["Plus de détails où nécessaire", "Moins de gaussiennes inutiles"],
         fig=F.densification(), source="(Kerbl et al., 2023, §5.2, fig. 4)",
         notes="Le nuage de départ est trop pauvre. Toutes les 100 itérations, on regarde les gaussiennes dont la "
               "position reçoit un fort gradient : ce sont les zones mal reconstruites. Petite gaussienne : on la "
               "clone. Grande gaussienne : on la divise en deux, échelle divisée par 1,6. Gaussienne presque "
               "transparente : on la supprime. C'est ce qui fait passer notre scène de 136 000 à 2 millions de "
               "gaussiennes."),
    dict(n="11a", part=2, time="0:30", title="Les paramètres dans le code", layout="C",
         bullets=["Repère 1 : les gaussiennes", "Aucun réseau de neurones"],
         fig='<div class="code-wrap">' + CODE_11A + LABELS_11A + "</div>",
         source="Code des auteurs : train.py l. 50–51 · scene/gaussian_model.py l. 166–171",
         notes="On ouvre le vrai code des auteurs, utilisé tel quel. On y a seulement ajouté 5 commentaires "
               "numérotés. Repère 1 : les paramètres. Ce sont six tenseurs déclarés comme nn.Parameter : position, "
               "deux parties de couleur, échelle, rotation, opacité. Pas de nn.Linear, pas de couches : PyTorch "
               "optimise directement ces nombres."),
    dict(n="11b", part=2, time="1:00", title="La boucle dans le code", layout="C",
         bullets=["Rendu, loss, gradient, densification", "Réseau chez NeRF, gaussiennes ici"],
         fig=CODE_11B + F.loop_strip(),
         source="Code des auteurs : train.py, extraits des l. 106 à 190",
         notes="La boucle d'entraînement, ligne par ligne. Repère 2 : render, qui projette les gaussiennes. "
               "Repère 3 : la loss, L1 et SSIM pondérées comme dans l'article. Repère 4 : loss.backward(), le même "
               "appel que dans n'importe quel réseau, puis optimizer.step(). Repère 5 : densify_and_prune, qui "
               "clone, divise et supprime. Les numéros de ligne sont ceux du fichier. Transition vers Yoann : "
               "« Maintenant, on le lance. »"),
    dict(n="12", part=3, time="2:15", title="Démo en direct", layout="D",
         bullets=[], fig=F.demo_steps() + '<div class="code cmd"><div class="ln"><span class="no">$</span>'
                                          'ssh -L 8080:localhost:8080 pc</div><div class="ln"><span class="no">$</span>'
                                          './demo.sh</div></div>',
         source="Notre démo · touche V : vidéo de secours",
         notes="Ouvrir http://localhost:8080 (tunnel SSH lancé avant l'exposé). 0:15 : montrer les photos d'entrée "
               "(petites caméras autour du camion). 1:15 : bouton « Rejouer la construction » : commenter le "
               "passage du flou au net, la loss qui baisse, le nombre de gaussiennes qui monte, la comparaison "
               "photo | rendu. 0:45 : bouton « Modèle final », décocher « Photos d'entrée », tourner autour du "
               "camion à la souris. Si rien ne répond pendant 10 s : touche V, vidéo de secours, sans déboguer."),
    dict(n="12b", part=3, time="secours", title="Démo enregistrée", layout="V", hidden=True,
         bullets=[], fig=video("secours", controls=True), source="Notre démo, enregistrée avec le même modèle",
         notes="Vidéo de secours, 41 s : photos d'entrée, construction de l'itération 1 à 30 000, puis tour du "
               "modèle final. Commenter comme la démo en direct."),
    dict(n="13", part=3, time="0:35", title="Ce qu'on vient de voir", layout="E",
         bullets=["Loss en baisse", "Scène de plus en plus nette"],
         fig='<div class="stages">' + "".join(
             f'<figure><img src="media/etape_{it}.png" alt=""><figcaption>{cap}</figcaption></figure>'
             for it, cap in ((1, "Itération 1 · 136 029 gaussiennes"), (1000, "Itération 1 000 · 204 940"),
                             (30000, "Itération 30 000 · 2 058 688"))) + "</div>" + F.demo_curves(ROOT / "slides/media/courbe.json"),
         source="Notre démo : 251 photos 979 × 546 · RTX 3060 · 30 000 itérations en 45 min 34 s",
         notes="Ce sont nos propres mesures, à ne pas confondre avec celles de l'article. Au départ, les "
               "gaussiennes sont les points de COLMAP : l'image est une bouillie grise. Après 1 000 itérations, le "
               "camion est reconnaissable. À 30 000, il est net. La loss, mesurée sur une photo d'entraînement, "
               "passe de 0,29 à 0,09. La densification fait passer de 136 029 à 2 058 688 gaussiennes, puis "
               "s'arrête à 15 000 itérations. Entraînement complet : 45 min 34 s sur une RTX 3060."),
    dict(n="14", part=3, time="1:10", title="NeRF ou Gaussian Splatting", layout="T",
         bullets=[], fig=TABLE_14,
         extra='<p class="tnote">Dataset Mip-NeRF360 · 3DGS sur A6000 · Mip-NeRF360 : 4 × A100 pendant 12 h, '
               'soit ≈ 48 h sur un GPU · PSNR de Mip-NeRF360 repris de son article</p>',
         source="(Kerbl et al., 2023, Table 1)",
         notes="Chiffres de l'article 3DGS, pas de notre démo. La colonne de gauche est Mip-NeRF360, la version "
               "de NeRF la plus forte à l'époque. Qualité presque égale en PSNR, 27,69 contre 27,21 dB, et 3DGS est "
               "même meilleur en SSIM (0,815 contre 0,792) et en LPIPS (0,214 contre 0,237). Entraînement : 48 h "
               "contre 41 min. Rendu : 0,06 contre 134 images par seconde, c'est le temps réel. Le prix : 734 Mo "
               "contre 8,6 Mo. Attention, le matériel diffère : 3DGS sur A6000, Mip-NeRF360 sur 4 A100 pendant 12 h."),
    dict(n="15", part=3, time="0:50", title="Limites et conclusion", layout="A",
         bullets=["Artefacts dans les zones peu photographiées", "Scène supposée immobile",
                  "Temps réel, au prix de la mémoire", "Taches et sauts visuels"],
         fig='<figure class="artefact"><img src="media/artefact.png" alt="">'
             '<svg viewBox="0 0 1040 585"><ellipse cx="510" cy="40" rx="420" ry="62" fill="none" stroke="#1F3A5F" '
             'stroke-width="5"/></svg><figcaption>Notre scène : le ciel, peu photographié, garde des taches '
             'sombres</figcaption></figure>',
         source="(Kerbl et al., 2023, §3 et §7.4)",
         notes="Les limites citées par les auteurs. Là où la scène a été peu photographiée, la reconstruction "
               "invente des artefacts : on le voit sur notre propre camion, dans le ciel. La méthode suppose une "
               "scène immobile, comme NeRF. Les gaussiennes peuvent former des taches allongées et des sauts "
               "visuels quand l'ordre de tri change. Et la mémoire est bien plus élevée que NeRF. Conclusion : en "
               "remplaçant le réseau par des gaussiennes, on garde la boucle rendre, comparer, corriger, et on "
               "gagne le temps réel. Revenir sur la vidéo de la slide 1."),
    dict(n="R", part=3, time="hors temps", title="Références", layout="R",
         bullets=[], fig='<ol class="refs">' + "".join(f"<li>{html.escape(r)}</li>" for r in REFS) + "</ol>",
         source="", notes="Slide de références, montrée pendant les questions."),
]


CSS = (ROOT / "tools/deck.css").read_text()
JS = (ROOT / "tools/deck.js").read_text()
BASE = (Path.home() / ".agents/skills/frontend-slides/viewport-base.css").read_text()


def render_slide(s):
    body = f'<h2>{html.escape(s["title"])}</h2>'
    bl = (ul(s["bullets"]) if s["bullets"] else "") + (s.get("extra", "") if s["layout"] != "T" else "")
    body += f'<div class="content {s["layout"]}"><div class="text">{bl}</div><div class="figure">{s["fig"]}</div></div>'
    if s["layout"] == "T":
        body += s.get("extra", "")
    if s["source"]:
        body += f'<p class="source">{html.escape(s["source"])}</p>'
    body += f'<p class="num">{s["n"]}</p>'
    body += f'<aside class="notes">{html.escape(s["notes"])}</aside>'
    hidden = ' data-hidden="1"' if s.get("hidden") else ""
    return f'<section class="slide" data-n="{s["n"]}"{hidden}>{body}</section>'


def main():
    page = f"""<!DOCTYPE html>
<html lang="fr"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>De NeRF à 3D Gaussian Splatting</title>
<style>{BASE}
{CSS}</style></head>
<body><div class="deck-viewport"><main class="deck-stage" id="deckStage">
{"".join(render_slide(s) for s in SLIDES)}
</main></div><div id="notesPanel"></div><pre id="check"></pre>
<script>{JS}</script></body></html>"""
    (ROOT / "slides/index.html").write_text(page)

    md = ["# Notes orateur\n", "Généré par tools/build_deck.py, à partir des mêmes textes que les slides.\n"]
    cum = 0
    for s in SLIDES:
        if ":" in s["time"]:
            m, sec = s["time"].split(":")
            cum += int(m) * 60 + int(sec)
            timing = f'{s["time"]} · cumul {cum // 60}:{cum % 60:02d}'
        else:
            timing = s["time"]
        md.append(f'## {s["n"]}. {s["title"]}\n\n*{SPEAKERS[s["part"]]} · {timing}*\n\n{s["notes"]}\n')
    (ROOT / "notes.md").write_text("\n".join(md))
    (ROOT / "slides/deck.json").write_text(json.dumps(
        [dict(n=s["n"], part=s["part"], time=s["time"], title=s["title"], bullets=s["bullets"], source=s["source"],
              notes=s["notes"], hidden=s.get("hidden", False)) for s in SLIDES], ensure_ascii=False, indent=1))
    print(f"{len(SLIDES)} slides, durée parlée {cum // 60}:{cum % 60:02d}")


if __name__ == "__main__":
    main()

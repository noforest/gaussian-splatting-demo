"""Figures SVG du deck. Unité = 1 px de la slide 1920 × 1080 (texte ≥ 24 px).

Conventions : 3DGS = accent ACC, NeRF = gris NERF, texte = INK, secondaire = GREY.
"""
import json
import math
from pathlib import Path

INK, ACC, NERF, GREY, RULE, BAND = "#1A1A1A", "#1F3A5F", "#8A8F98", "#5F6670", "#C9CDD3", "#EEF1F5"
_n = [0]


def svg(w, h, body):
    _n[0] += 1
    p = f"m{_n[0]}"
    defs = "".join(
        f'<marker id="{p}{k}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" '
        f'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="{c}"/></marker>'
        for k, c in (("i", INK), ("a", ACC), ("g", NERF)))
    return (f'<svg class="fig" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'xmlns="http://www.w3.org/2000/svg"><defs>{defs}</defs>{body.replace("#M", "#" + p)}</svg>')


def t(x, y, s, size=30, fill=INK, weight=400, anchor="start", italic=False):
    st = ' font-style="italic"' if italic else ""
    return (f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" '
            f'text-anchor="{anchor}"{st}>{s}</text>')


def box(x, y, w, h, lines, color=INK, dashed=False, size=30, sub_color=GREY):
    """Nœud de schéma : contour fin, 1re ligne en gras, suivantes en secondaire."""
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    out = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6" fill="#fff" stroke="{color}" stroke-width="2.5"{dash}/>'
    n = len(lines)
    for i, s in enumerate(lines):
        yy = y + h / 2 + (i - (n - 1) / 2) * (size + 6) + size * 0.35
        out += t(x + w / 2, yy, s, size, color if i == 0 else sub_color, 600 if i == 0 else 400, "middle")
    return out


def arrow(x1, y1, x2, y2, color="i", width=2.5, dashed=False):
    c = {"i": INK, "a": ACC, "g": NERF}[color]
    dash = ' stroke-dasharray="8 6"' if dashed else ""
    return (f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{c}" stroke-width="{width}"{dash} '
            f'marker-end="url(#M{color})"/>')


def path_arrow(d, color="i", width=2.5):
    c = {"i": INK, "a": ACC, "g": NERF}[color]
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="{width}" marker-end="url(#M{color})"/>'


# ---------------------------------------------------------------- slide 3
def ia_map():
    b = f'<rect x="380" y="330" width="400" height="290" fill="{BAND}"/>'
    b += t(606, 370, "Vision et", 28, GREY, 600) + t(606, 402, "infographie", 28, GREY, 600)
    for x, y, w, h, label in ((10, 10, 1020, 680, "Intelligence artificielle"),
                              (50, 90, 940, 590, "Apprentissage automatique"),
                              (90, 170, 500, 490, "Deep learning")):
        b += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="none" stroke="{INK}" stroke-width="2"/>'
        b += t(x + 24, y + 44, label, 30, INK, 600)
    b += f'<circle cx="480" cy="450" r="16" fill="{NERF}"/>' + t(480, 510, "NeRF", 34, NERF, 700, "middle")
    b += t(480, 545, "réseau", 26, NERF, 400, "middle") + t(480, 577, "de neurones", 26, NERF, 400, "middle")
    b += f'<circle cx="680" cy="450" r="16" fill="{ACC}"/>' + t(680, 510, "3DGS", 34, ACC, 700, "middle")
    b += t(680, 545, "gradient", 26, ACC, 400, "middle") + t(680, 577, "sans réseau", 26, ACC, 400, "middle")
    return svg(1040, 700, b)


# ---------------------------------------------------------------- slide 4
def program_vs_learn():
    b = t(0, 40, "Classique", 30, INK, 700)
    b += box(0, 64, 400, 130, ["Scène écrite à la main", "objets, matériaux, lumières"], size=28)
    b += arrow(400, 129, 476, 129) + box(480, 64, 260, 130, ["Moteur de rendu"], size=28)
    b += arrow(740, 129, 816, 129) + box(820, 64, 210, 130, ["Image"], size=28)
    b += t(0, 290, "Appris", 30, ACC, 700)
    b += box(0, 314, 250, 130, ["Photos", "et poses caméra"], size=28)
    b += arrow(250, 379, 306, 379, "a") + box(310, 314, 400, 130, ["Optimisation", "rendre, comparer, corriger"], ACC, size=28)
    b += arrow(710, 379, 736, 379, "a") + box(740, 314, 290, 130, ["Scène apprise"], ACC, size=28)
    b += arrow(885, 444, 885, 520, "a") + box(600, 524, 430, 130, ["Vue nouvelle", "jamais photographiée"], ACC, size=28)
    return svg(1040, 700, b)


# ---------------------------------------------------------------- slides 5 et 11b
def loop():
    """Boucle de référence rendre → comparer → corriger (même dessin partout)."""
    b = box(40, 450, 320, 130, ["Scène", "paramètres θ"], size=32)
    b += box(360, 70, 320, 130, ["Image rendue", "Î"], size=32)
    b += box(740, 70, 290, 130, ["Photo", "I"], NERF, dashed=True, size=32)
    b += box(710, 450, 320, 130, ["Loss", "L(Î, I)"], size=32)
    b += arrow(200, 450, 440, 204, "a", 3) + t(180, 300, "1 · rendre", 34, ACC, 700, "end")
    b += arrow(600, 204, 800, 446, "a", 3) + t(745, 300, "2 · comparer", 34, ACC, 700, "start")
    b += arrow(885, 200, 885, 446, "g", 2.5, True)
    b += arrow(710, 515, 364, 515, "a", 3) + t(537, 495, "3 · corriger", 34, ACC, 700, "middle")
    b += t(537, 556, "gradient ∂L/∂θ", 28, GREY, 400, "middle")
    b += t(40, 650, "NeRF : θ = poids du MLP", 30, NERF, 600)
    b += t(560, 650, "3DGS : θ = gaussiennes", 30, ACC, 600)
    return svg(1040, 700, b)


def loop_strip():
    """Bande numérotée reliant les repères du code à la boucle (slide 11b)."""
    b = ""
    steps = ["2 · rendre", "3 · comparer", "4 · corriger", "5 · densifier"]
    for i, s in enumerate(steps):
        x = i * 250
        b += box(x, 20, 210, 90, [s], ACC, size=30)
        if i < 3:
            b += arrow(x + 210, 65, x + 246, 65, "a")
    b += path_arrow("M 855 110 L 855 140 L 105 140 L 105 114", "a")
    b += t(1010, 80, "× 30 000 itérations", 28, GREY, 400)
    return svg(1300, 150, b)


# ---------------------------------------------------------------- slide 6
def nerf_mlp():
    b = t(0, 230, "position x", 32, INK, 600) + t(0, 268, "(x, y, z)", 28, GREY)
    b += t(0, 470, "direction d", 32, INK, 600) + t(0, 508, "(θ, φ)", 28, GREY)
    b += arrow(200, 240, 376, 300, "g")
    b += path_arrow("M 200 480 L 600 480 L 600 434", "g")
    b += f'<rect x="380" y="150" width="300" height="280" rx="8" fill="none" stroke="{NERF}" stroke-width="2.5"/>'
    for i in range(8):
        b += f'<rect x="{400 + i * 26}" y="180" width="14" height="190" fill="{NERF}"/>'
    b += f'<rect x="{400 + 8 * 26 + 18}" y="230" width="14" height="110" fill="{NERF}"/>'
    b += t(530, 135, "MLP", 34, NERF, 700, "middle") + t(530, 405, "8 couches × 256", 26, GREY, 400, "middle")
    b += arrow(680, 240, 796, 240, "g") + t(810, 230, "couleur c", 32, INK, 600) + t(810, 268, "RVB", 28, GREY)
    b += arrow(680, 340, 796, 380, "g") + t(810, 380, "densité σ", 32, INK, 600) + t(810, 418, "opacité locale", 28, GREY)
    b += (f'<text x="0" y="620" font-size="44" fill="{INK}">F<tspan font-size="30" dy="10">Θ</tspan>'
          f'<tspan dy="-10">(x, d) = (c, σ)</tspan></text>')
    b += t(0, 672, "Θ : poids du réseau, appris pour une seule scène", 28, GREY)
    return svg(1040, 700, b)


# ---------------------------------------------------------------- slide 7
def nerf_ray():
    b = f'<path d="M 30 330 L 90 300 L 90 360 z" fill="{INK}"/>' + t(20, 410, "caméra", 26, GREY)
    b += f'<line x1="200" y1="230" x2="200" y2="430" stroke="{INK}" stroke-width="3"/>'
    b += f'<rect x="192" y="320" width="16" height="20" fill="{NERF}"/>' + t(200, 470, "pixel", 26, GREY, 400, "middle")
    b += f'<line x1="90" y1="330" x2="1010" y2="330" stroke="{NERF}" stroke-width="3"/>'
    b += f'<rect x="270" y="70" width="740" height="80" rx="8" fill="none" stroke="{NERF}" stroke-width="2.5"/>'
    b += t(640, 122, "MLP", 34, NERF, 700, "middle")
    for i in range(16):
        x = 290 + i * 46
        b += f'<line x1="{x}" y1="324" x2="{x}" y2="154" stroke="{NERF}" stroke-width="1.5"/>'
        b += f'<circle cx="{x}" cy="330" r="8" fill="{NERF}"/>'
    b += t(640, 380, "un appel au réseau par point", 28, GREY, 400, "middle")
    b += t(270, 520, "64 + 192 = 256 appels par rayon", 36, INK, 700)
    b += t(270, 570, "150 à 200 millions d'appels par image", 30, INK)
    b += t(270, 620, "≈ 30 s par image sur GPU V100", 30, INK)
    return svg(1040, 700, b)


# ---------------------------------------------------------------- slide 8
def gaussian():
    cx, cy, a = 320, 330, -22
    r = math.radians(a)
    ux, uy, vx, vy = math.cos(r), math.sin(r), -math.sin(r), math.cos(r)
    b = (f'<ellipse cx="{cx}" cy="{cy}" rx="300" ry="125" transform="rotate({a} {cx} {cy})" '
         f'fill="{ACC}" fill-opacity="0.28" stroke="{ACC}" stroke-width="3"/>')
    b += arrow(cx, cy, cx + 296 * ux, cy + 296 * uy, "a") + arrow(cx, cy, cx + 121 * vx, cy + 121 * vy, "a")
    b += f'<circle cx="{cx}" cy="{cy}" r="9" fill="{INK}"/>' + t(cx - 20, cy + 45, "μ", 36, INK, 700, "end")
    b += t(cx + 200 * ux + 10, cy + 200 * uy - 18, "S", 34, ACC, 700)
    b += path_arrow("M 580 470 A 260 260 0 0 1 630 330", "a") + t(640, 470, "R", 34, ACC, 700)
    rows = [("μ", "position du centre"), ("S", "échelle des 3 axes"), ("R", "rotation"),
            ("α", "opacité"), ("c", "couleur selon la vue")]
    for i, (s, d) in enumerate(rows):
        y = 120 + i * 62
        b += t(700, y, s, 34, ACC, 700) + t(745, y, d, 28, INK)
    b += (f'<text x="0" y="640" font-size="44" fill="{INK}">Σ = R S S<tspan font-size="28" dy="-18">T</tspan>'
          f'<tspan dy="18"> R</tspan><tspan font-size="28" dy="-18">T</tspan></text>')
    b += t(0, 688, "covariance Σ : forme et orientation, toujours valide", 28, GREY)
    return svg(1040, 700, b)


# ---------------------------------------------------------------- slide 9
def pipeline():
    xs = [0, 285, 570, 855, 1140, 1425]
    nodes = [(["Photos", "251 vues"], INK), (["SfM", "poses (COLMAP)"], INK), (["Nuage", "de points"], INK),
             (["Gaussiennes", "paramètres θ"], ACC), (["Rastérisation", "projection 2D"], ACC), (["Image", "rendue Î"], INK)]
    b = ""
    for i, (x, (lines, c)) in enumerate(zip(xs, nodes)):
        b += box(x, 40, 240, 130, lines, c, size=30)
        if i < 5:
            b += arrow(x + 240, 105, x + 281, 105, "a" if i >= 3 else "i")
    b += t(1260, 210, "1 · rendre", 30, ACC, 700, "middle")
    b += box(1140, 330, 240, 130, ["Photo", "I"], NERF, dashed=True, size=30)
    b += box(1425, 330, 240, 130, ["Loss", "L(Î, I)"], INK, size=30)
    b += arrow(1545, 170, 1545, 326) + arrow(1380, 395, 1421, 395, "g", 2.5, True)
    b += t(1530, 260, "2 · comparer", 30, ACC, 700, "end")
    b += path_arrow("M 1545 460 L 1545 500 L 975 500 L 975 174", "a", 3)
    b += t(955, 380, "3 · corriger", 30, ACC, 700, "end") + t(955, 418, "gradient et densification", 28, GREY, 400, "end")
    return svg(1680, 520, b)


# ---------------------------------------------------------------- slide 10
def densification():
    b = ""
    cols = [("Cloner", "petite, gradient fort"), ("Diviser", "grande, gradient fort"), ("Supprimer", "opacité α < ε")]
    for i, (h, s) in enumerate(cols):
        x = i * 355
        b += t(x, 50, h, 36, ACC, 700) + t(x, 92, s, 26, GREY)
        b += arrow(x + 150, 320, x + 150, 396)
        b += t(x + 170, 366, "après", 24, GREY)
    e = lambda cx, cy, rx, ry, op=0.35, dash="": (
        f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" transform="rotate(-20 {cx} {cy})" fill="{ACC}" '
        f'fill-opacity="{op}" stroke="{ACC}" stroke-width="2.5"{dash}/>')
    b += e(150, 220, 45, 22) + e(115, 510, 45, 22) + e(195, 480, 45, 22)
    b += e(505, 220, 130, 55) + e(455, 520, 81, 34) + e(560, 480, 81, 34) + t(505, 600, "échelle ÷ 1,6", 26, GREY, 400, "middle")
    b += e(860, 220, 90, 40, 0.06, ' stroke-dasharray="6 6"')
    b += (f'<line x1="820" y1="460" x2="900" y2="540" stroke="{INK}" stroke-width="4"/>'
          f'<line x1="900" y1="460" x2="820" y2="540" stroke="{INK}" stroke-width="4"/>')
    b += t(0, 685, "test toutes les 100 itérations · seuil de gradient 0,0002", 26, GREY)
    return svg(1040, 700, b)


# ---------------------------------------------------------------- slide 12
def demo_steps():
    steps = [("0:15", "Photos d'entrée", "caméras autour du camion"),
             ("1:15", "Rejouer la construction", "itération 1 à 30 000"),
             ("0:45", "Modèle final", "navigation libre à la souris")]
    b = ""
    for i, (tm, h, s) in enumerate(steps):
        x = i * 570
        b += t(x, 50, tm, 32, GREY, 600) + box(x, 70, 500, 150, [h, s], ACC, size=32)
        if i < 2:
            b += arrow(x + 500, 145, x + 566, 145, "a")
    return svg(1680, 230, b)


# ---------------------------------------------------------------- slide 13
def demo_curves(curve_file):
    data = json.loads(Path(curve_file).read_text())
    its = [d["iteration"] for d in data]
    lx = lambda it: math.log10(it) / math.log10(30000)

    def chart(x0, key, ymax, ticks, label, fmt):
        w, h, y0 = 700, 200, 250
        b = t(x0, 30, label, 28, INK, 600)
        b += f'<line x1="{x0 + 70}" y1="{y0}" x2="{x0 + 70 + w}" y2="{y0}" stroke="{RULE}" stroke-width="2"/>'
        for v in ticks:
            y = y0 - v / ymax * h
            b += f'<line x1="{x0 + 70}" y1="{y}" x2="{x0 + 70 + w}" y2="{y}" stroke="{RULE}" stroke-width="1"/>'
            b += t(x0 + 58, y + 9, fmt(v), 24, GREY, 400, "end")
        for it, s in ((1, "1"), (10, "10"), (100, "100"), (1000, "1 000"), (30000, "30 000")):
            b += t(x0 + 70 + lx(it) * w, y0 + 34, s, 24, GREY, 400, "middle")
        pts = " ".join(f"{x0 + 70 + lx(d['iteration']) * w:.1f},{y0 - d[key] / ymax * h:.1f}" for d in data)
        b += f'<polyline points="{pts}" fill="none" stroke="{ACC}" stroke-width="4"/>'
        for d in data:
            b += f'<circle cx="{x0 + 70 + lx(d["iteration"]) * w:.1f}" cy="{y0 - d[key] / ymax * h:.1f}" r="5" fill="{ACC}"/>'
        return b

    b = chart(0, "loss", 0.3, (0.1, 0.2, 0.3), "Loss sur une photo", lambda v: f"{v:.1f}".replace(".", ","))
    b += chart(860, "gaussiennes", 2.2e6, (1e6, 2e6), "Nombre de gaussiennes", lambda v: f"{v / 1e6:.0f} M")
    b += t(840, 330, "itération (échelle log)", 24, GREY, 400, "middle")
    assert its[0] == 1 and its[-1] == 30000
    return svg(1680, 340, b)

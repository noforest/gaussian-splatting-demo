"""Construit export/deck.pptx et notes.md à partir de tools/content.py.

Style des decks de référence (Google Slides) : 10 × 5,625 po, Arial, titre bleu marine souligné d'un filet,
tirets « - ». Tous les schémas sont des formes natives (rectangles, ellipses, connecteurs), modifiables
dans Google Slides et LibreOffice. Seules images : photos et captures de la démo (slides 1, 12b, 13, 15).
Usage : python3 tools/build_pptx.py
"""
import json
import math
import sys
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.chart.data import XyChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_MARKER_STYLE
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from content import PARTS, REFS, SLIDES, SPEAKERS  # noqa: E402

MEDIA = ROOT / "slides/media"
SANS, MONO = "Arial", "Roboto Mono"
NAVY, INK, GREY, LIGHT, CODEBG, FILL, NERF = "1F3A5F", "202020", "595959", "A6A6A6", "F2F2F2", "DCE3EC", "8A8F98"
W, H, M = 10.0, 5.625, 0.45          # taille de slide et marge, en pouces
FIG_X = 3.9                           # début de la zone schéma quand les tirets sont à gauche


def I(v):
    return Emu(int(round(v * 914400)))


def rgb(c):
    return RGBColor.from_string(c)


def no_style(shape):
    """Retire le style du thème (ombre, couleurs par défaut) : tout est réglé explicitement."""
    st = shape._element.find(qn("p:style"))
    if st is not None:
        shape._element.remove(st)


# ---------- texte ----------

def text(slide, x, y, w, h, lines, size=14, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, font=SANS, spacing=None, wrap=True):
    """lines : liste de paragraphes ; un paragraphe est une chaîne ou une liste de runs
    (texte, options) ; options : size, color, bold, font, base ('sub' ou 'sup')."""
    tb = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    fill_paragraphs(tf, lines, size, color, bold, align, font, spacing)
    return tb


def fill_paragraphs(tf, lines, size, color, bold, align, font=SANS, spacing=None):
    if isinstance(lines, str):
        lines = lines.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if spacing:
            p.space_after = Pt(spacing)
        runs = [(line, {})] if isinstance(line, str) else line
        for t, o in runs:
            r = add_run(p, t, o.get("size", size), o.get("color", color), o.get("bold", bold), o.get("font", font),
                        o.get("base"))
            r.font.italic = o.get("italic") or None


def add_run(p, t, size, color, bold=False, font=SANS, base=None):
    r = p.add_run()
    r.text = t
    f = r.font
    f.name, f.size, f.bold = font, Pt(size), bold
    f.color.rgb = rgb(color)
    if base:
        r._r.get_or_add_rPr().set("baseline", "-25000" if base == "sub" else "30000")
    return r


def bullets(slide, x, y, w, h, items, size=15):
    tb = slide.shapes.add_textbox(I(x), I(y), I(w), I(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(9)
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(I(0.2)))
        pPr.set("indent", str(-I(0.2)))
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", SANS)
        etree.SubElement(pPr, qn("a:buChar")).set("char", "-")
        add_run(p, item, size, INK)
    return tb


def bullet_row(slide, y, items, xs, size=14):
    ends = list(xs[1:]) + [W - M]
    for x, end, it in zip(xs, ends, items):
        bullets(slide, x, y, end - x - 0.1, 0.4, [it], size)


# ---------- formes ----------

def box(slide, x, y, w, h, lines="", size=12, fill=None, line=NAVY, color=INK, bold=False, dash=False,
        shape=MSO_SHAPE.RECTANGLE, lw=1.0, align=PP_ALIGN.CENTER):
    s = slide.shapes.add_shape(shape, I(x), I(y), I(w), I(h))
    no_style(s)
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = rgb(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = rgb(line)
        s.line.width = Pt(lw)
        if dash:
            s.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    else:
        s.line.fill.background()
    tf = s.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = I(0.05)
    tf.margin_top = tf.margin_bottom = I(0.02)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    if lines:
        fill_paragraphs(tf, lines, size, color, bold, align)
    return s


def node(slide, x, y, w, h, title, sub="", key=False, dash=False):
    """Boîte de schéma : titre en gras + sous-titre gris ; key = boîte pleine bleu marine."""
    tc, sc = ("FFFFFF", "FFFFFF") if key else ((LIGHT, LIGHT) if dash else (INK, GREY))
    lines = [[(title, {"bold": True, "color": tc})]]
    if sub:
        lines.append([(sub, {"size": 10, "color": sc})])
    return box(slide, x, y, w, h, lines, 12, fill=NAVY if key else "FFFFFF", line=LIGHT if dash else NAVY,
               dash=dash)


def seg(slide, x1, y1, x2, y2, color=NAVY, width=1.25, head=True, dash=False):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, I(x1), I(y1), I(x2), I(y2))
    no_style(c)
    c.line.color.rgb = rgb(color)
    c.line.width = Pt(width)
    if dash:
        c.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    if head:
        t = etree.SubElement(c.line._get_or_add_ln(), qn("a:tailEnd"))
        t.set("type", "triangle")
        t.set("w", "med")
        t.set("len", "med")
    return c


def step(slide, x, y, num, label="", sub="", d=0.28, size=12, left=False):
    """Cercle numéroté bleu marine (centré en x, y) + verbe à droite."""
    box(slide, x - d / 2, y - d / 2, d, d, [[(str(num), {"bold": True, "color": "FFFFFF", "size": 11})]],
        fill=NAVY, line=None, shape=MSO_SHAPE.OVAL)
    if label:
        lines = [[(label, {"bold": True, "color": NAVY, "size": size})]]
        if sub:
            lines.append([(sub, {"size": 10, "color": GREY})])
        if left:
            text(slide, x - d / 2 - 0.06 - 2.2, y - size / 120, 2.2, 0.5, lines, align=PP_ALIGN.RIGHT)
        else:
            text(slide, x + d / 2 + 0.06, y - size / 120, 2.2, 0.5, lines)


def code_block(slide, x, y, w, lines, size=12, lh=0.27, pad=0.12):
    h = len(lines) * lh + 2 * pad
    box(slide, x, y, w, h, fill=CODEBG, line=None)
    for i, ln in enumerate(lines):
        text(slide, x + pad, y + pad + i * lh, w - 2 * pad, lh, ln, size=size, font=MONO,
             anchor=MSO_ANCHOR.MIDDLE, wrap=False)
    return h


def picture(slide, name, x, y, w, h=None):
    return slide.shapes.add_picture(str(MEDIA / name), I(x), I(y), I(w), I(h) if h else None)


# ---------- habillage commun ----------

def header(slide, s):
    text(slide, M, 0.26, W - 2 * M, 0.48, s["title"], 24, NAVY, True, anchor=MSO_ANCHOR.MIDDLE)
    seg(slide, M, 0.94, W - M, 0.94, NAVY, 1.5, head=False)


def footer(slide, s):
    if s.get("source"):
        text(slide, M, 5.27, 7.8, 0.22, s["source"], 9, GREY, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, W - M - 0.9, 5.27, 0.9, 0.22, s["n"], 9, GREY, align=PP_ALIGN.RIGHT, anchor=MSO_ANCHOR.MIDDLE)


def takeaway(slide, s, y=4.82):
    if s.get("takeaway"):
        text(slide, M, y, W - 2 * M, 0.36, s["takeaway"], 15, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)


def left_bullets(slide, s, w=3.2, y=1.3, size=15):
    bullets(slide, M, y, w, 3.3, s["bullets"], size)


# ---------- slides ----------

def s1(slide, s):
    text(slide, M, 1.35, 4.5, 0.9, s["title"], 26, NAVY, True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE)
    text(slide, M, 2.3, 4.5, 0.35, s["subtitle"], 14, GREY, align=PP_ALIGN.CENTER)
    text(slide, M, 2.95, 4.5, 0.6,
         ["Noah Forest - Alexandre De Gendre", "Yoann Moresco - Yani Haouchine",
          "ENSEIRB-MATMECA - 3A IA, deep learning"], 10, GREY, align=PP_ALIGN.CENTER, spacing=3)
    picture(slide, "orbite.png", 5.15, 1.25, 4.4)
    text(slide, 5.15, 3.8, 4.4, 0.5, ["Photos d'un vrai camion, reconstruit par optimisation",
                                      "(notre démo, 251 photos)"], 10, GREY, align=PP_ALIGN.CENTER)


def s2(slide, s):
    left_bullets(slide, s)
    uses = ["Jeux vidéo", "Cinéma", "Réalité virtuelle", "Robotique", "Patrimoine", "Cartographie"]
    bw, bh, gx, gy = 1.8, 1.55, 0.13, 0.15
    for i, u in enumerate(uses):
        x, y = FIG_X + (i % 3) * (bw + gx), 1.3 + (i // 3) * (bh + gy)
        box(slide, x, y, bw, bh, line=LIGHT, dash=True)
        text(slide, x + 0.12, y + 0.1, bw - 0.24, 0.3, u, 12, INK, True)
        text(slide, x + 0.12, y + bh - 0.55, bw - 0.24, 0.45, "[À COMPLÉTER] capture réelle et source", 10, GREY)


def s3(slide, s):
    left_bullets(slide, s)
    x0 = FIG_X + 0.05
    box(slide, x0, 1.2, 5.55, 3.55)
    text(slide, x0 + 0.12, 1.28, 3, 0.25, "Intelligence artificielle", 11, INK, True)
    box(slide, x0 + 0.2, 1.6, 5.15, 3.0)
    text(slide, x0 + 0.32, 1.68, 3, 0.25, "Apprentissage automatique", 11, INK, True)
    box(slide, x0 + 2.25, 2.5, 2.9, 1.95, fill=CODEBG, line=None)                      # vision et infographie
    text(slide, x0 + 3.55, 2.58, 1.5, 0.45, ["Vision et", "infographie"], 10, GREY, True, PP_ALIGN.RIGHT)
    box(slide, x0 + 0.4, 2.0, 2.9, 2.45)                                               # deep learning
    text(slide, x0 + 0.52, 2.08, 2, 0.25, "Deep learning", 11, INK, True)
    for cx, sub, col in ((x0 + 2.77, ("NeRF", "réseau de", "neurones"), NERF),
                               (x0 + 4.3, ("3DGS", "gradient,", "sans réseau"), NAVY)):
        box(slide, cx - 0.09, 3.1, 0.18, 0.18, fill=col, line=None, shape=MSO_SHAPE.OVAL)
        text(slide, cx - 0.5, 3.35, 1.0, 0.6, [[(sub[0], {"bold": True, "color": col, "size": 12})],
                                              [(sub[1], {"size": 10, "color": col})],
                                              [(sub[2], {"size": 10, "color": col})]], align=PP_ALIGN.CENTER)


def s4(slide, s):
    left_bullets(slide, s)
    x = FIG_X
    text(slide, x, 1.2, 2, 0.25, "Classique", 12, NAVY, True)
    node(slide, x, 1.5, 1.95, 0.6, "Scène écrite à la main", "objets, matériaux, lumières")
    node(slide, x + 2.35, 1.5, 1.4, 0.6, "Moteur de rendu")
    node(slide, x + 4.15, 1.5, 1.45, 0.6, "Image")
    seg(slide, x + 1.95, 1.8, x + 2.35, 1.8)
    seg(slide, x + 3.75, 1.8, x + 4.15, 1.8)
    text(slide, x, 2.5, 2, 0.25, "Appris", 12, NAVY, True)
    node(slide, x, 2.8, 1.5, 0.6, "Photos", "et poses caméra")
    node(slide, x + 1.9, 2.8, 1.85, 0.6, "Optimisation", "rendre, comparer, corriger", key=True)
    node(slide, x + 4.15, 2.8, 1.45, 0.6, "Scène apprise")
    seg(slide, x + 1.5, 3.1, x + 1.9, 3.1)
    seg(slide, x + 3.75, 3.1, x + 4.15, 3.1)
    node(slide, x + 3.85, 3.9, 1.75, 0.6, "Vue nouvelle", "jamais photographiée")
    seg(slide, x + 4.875, 3.4, x + 4.875, 3.9)


def s5(slide, s):
    left_bullets(slide, s)
    node(slide, 5.45, 1.25, 1.7, 0.62, "Image rendue", "Î")
    node(slide, 8.0, 1.25, 1.4, 0.62, "Photo", "I", dash=True)
    node(slide, 4.15, 3.35, 1.7, 0.62, "Scène", "paramètres θ", key=True)
    node(slide, 7.55, 3.35, 1.7, 0.62, "Loss", "L(Î, I)")
    seg(slide, 5.0, 3.35, 5.85, 1.87)
    step(slide, 5.25, 2.45, 1, "rendre", left=True)
    seg(slide, 6.75, 1.87, 7.95, 3.35)
    step(slide, 7.6, 2.45, 2, "comparer")
    seg(slide, 8.7, 1.87, 8.7, 3.35, LIGHT, dash=True)
    seg(slide, 7.55, 3.66, 5.85, 3.66)
    step(slide, 6.2, 3.38, 3, "corriger")
    text(slide, 5.9, 3.75, 1.6, 0.25, "gradient ∂L/∂θ", 10, GREY, align=PP_ALIGN.CENTER)
    text(slide, 4.15, 4.2, 2.6, 0.3, "NeRF : θ = poids du MLP", 11, NERF)
    text(slide, 7.0, 4.2, 2.5, 0.3, "3DGS : θ = gaussiennes", 11, NAVY, True, PP_ALIGN.RIGHT)
    takeaway(slide, s)


def s6(slide, s):
    left_bullets(slide, s)
    mx, my, mw, mh = 6.2, 1.45, 1.45, 1.5
    text(slide, mx, my - 0.3, mw, 0.25, "MLP", 12, NAVY, True, PP_ALIGN.CENTER)
    box(slide, mx, my, mw, mh)
    for k in range(8):
        box(slide, mx + 0.15 + k * 0.13, my + 0.2, 0.07, 1.0, fill=NAVY, line=None)
    box(slide, mx + 0.15 + 8 * 0.13 + 0.06, my + 0.45, 0.07, 0.5, fill=NERF, line=None)
    text(slide, mx, my + mh + 0.05, mw, 0.25, "8 couches × 256", 10, GREY, align=PP_ALIGN.CENTER)
    text(slide, FIG_X + 0.1, 1.55, 1.6, 0.5, [[("position x", {"bold": True})],
                                             [("(x, y, z)", {"size": 10, "color": GREY})]], 12)
    seg(slide, FIG_X + 1.4, 1.75, mx, 1.95)
    text(slide, FIG_X + 0.1, 2.5, 1.6, 0.5, [[("direction d", {"bold": True})],
                                            [("(θ, φ)", {"size": 10, "color": GREY})]], 12)
    seg(slide, FIG_X + 1.5, 2.7, mx, 2.55)
    seg(slide, mx + mw, 1.85, 8.05, 1.7)
    text(slide, 8.12, 1.5, 1.5, 0.5, [[("couleur c", {"bold": True})], [("RVB", {"size": 10, "color": GREY})]], 12)
    seg(slide, mx + mw, 2.55, 8.05, 2.7)
    text(slide, 8.12, 2.55, 1.5, 0.5, [[("densité σ", {"bold": True})],
                                      [("opacité locale", {"size": 10, "color": GREY})]], 12)
    text(slide, FIG_X + 0.6, 3.6, 4.5, 0.45,
         [[("F", {}), ("Θ", {"base": "sub"}), ("(x, d) = (c, σ)", {})]], 20, INK, align=PP_ALIGN.CENTER)
    text(slide, FIG_X + 0.1, 4.15, 5.5, 0.3, "Θ : poids du réseau, appris pour une seule scène", 11, GREY,
         align=PP_ALIGN.CENTER)


def s7(slide, s):
    left_bullets(slide, s)
    y = 2.75
    box(slide, 5.2, 1.3, 4.3, 0.45, "MLP", 12, line=LIGHT, color=GREY, bold=True)
    box(slide, FIG_X + 0.1, y - 0.15, 0.3, 0.3, fill=NAVY, line=None,
        shape=MSO_SHAPE.ISOSCELES_TRIANGLE).rotation = 90
    text(slide, FIG_X - 0.1, y + 0.22, 0.7, 0.25, "caméra", 10, GREY, align=PP_ALIGN.CENTER)
    seg(slide, 4.75, y - 0.3, 4.75, y + 0.3, INK, 2, head=False)
    text(slide, 4.45, y + 0.33, 0.6, 0.25, "pixel", 10, GREY, align=PP_ALIGN.CENTER)
    seg(slide, FIG_X + 0.45, y, 9.5, y, INK, 1.25)
    for k in range(16):
        px = 5.35 + k * 0.26
        seg(slide, px, 1.75, px, y - 0.05, LIGHT, 0.75, head=False)
        box(slide, px - 0.045, y - 0.045, 0.09, 0.09, fill=GREY, line=None, shape=MSO_SHAPE.OVAL)
    text(slide, 5.2, y + 0.12, 4.3, 0.25, "un appel au réseau par point", 10, GREY, align=PP_ALIGN.CENTER)
    text(slide, 5.2, 3.45, 4.3, 0.9, [[("64 + 192 = 256 appels par rayon", {"bold": True, "size": 14})],
                                     "150 à 200 millions d'appels par image", "≈ 30 s par image sur GPU V100"],
         12, INK, spacing=3)


def s8(slide, s):
    left_bullets(slide, s)
    cx, cy, a, b, ang = 5.75, 2.55, 1.3, 0.62, 20
    box(slide, cx - a, cy - b, 2 * a, 2 * b, fill=FILL, shape=MSO_SHAPE.OVAL).rotation = -ang
    t = math.radians(ang)
    seg(slide, cx, cy, cx + a * 0.95 * math.cos(t), cy - a * 0.95 * math.sin(t), INK, 1.25)
    seg(slide, cx, cy, cx + b * 0.9 * math.sin(t), cy + b * 0.9 * math.cos(t), INK, 1.25)
    text(slide, cx + 0.75, cy - 0.62, 0.3, 0.25, "S", 12, NAVY, True)
    box(slide, cx - 0.05, cy - 0.05, 0.1, 0.1, fill=INK, line=None, shape=MSO_SHAPE.OVAL)
    text(slide, cx - 0.35, cy - 0.12, 0.25, 0.25, "μ", 13, NAVY, True)
    box(slide, cx + 1.25, cy + 0.15, 0.5, 0.5, fill=NAVY, line=None, shape=MSO_SHAPE.CIRCULAR_ARROW).rotation = 200
    text(slide, cx + 1.8, cy + 0.3, 0.3, 0.25, "R", 12, NAVY, True)
    legend = [("μ", "position du centre"), ("S", "échelle des 3 axes"), ("R", "rotation"),
              ("α", "opacité"), ("c", "couleur selon la vue")]
    text(slide, 8.0, 1.5, 1.6, 1.8, [[(k, {"bold": True, "color": NAVY}), ("   " + v, {"color": GREY, "size": 10})]
                                     for k, v in legend], 12, spacing=5)
    text(slide, FIG_X + 0.2, 3.75, 4.0, 0.4,
         [[("Σ = R S S", {}), ("T", {"base": "sup"}), (" R", {}), ("T", {"base": "sup"})]], 20)
    text(slide, FIG_X + 0.2, 4.2, 5.4, 0.3, "covariance Σ : forme et orientation, toujours valide", 11, GREY)


def s9(slide, s):
    names = [("Photos", "251 vues"), ("SfM", "poses (COLMAP)"), ("Nuage", "de points"),
             ("Gaussiennes", "paramètres θ"), ("Rastérisation", "projection 2D"), ("Image", "rendue Î")]
    bw, gap, y = 1.3, 0.25, 1.3
    xs = [M + i * (bw + gap) for i in range(6)]
    for i, (t, sub) in enumerate(names):
        node(slide, xs[i], y, bw, 0.68, t, sub, key=(i == 3))
        if i:
            seg(slide, xs[i - 1] + bw, y + 0.34, xs[i], y + 0.34)
    step(slide, xs[4] - gap / 2 - 0.05, y + 0.95, 1, "rendre")
    lx, ly = xs[5], 2.75
    node(slide, lx, ly, bw, 0.62, "Loss", "L(Î, I)")
    node(slide, xs[4], ly, bw, 0.62, "Photo", "I", dash=True)
    seg(slide, lx + bw / 2, y + 0.68, lx + bw / 2, ly)
    step(slide, lx + bw / 2 - 0.25, 2.3, 2, "comparer", left=True)
    seg(slide, xs[4] + bw, ly + 0.31, lx, ly + 0.31, LIGHT, dash=True)
    gx = xs[3] + bw / 2
    seg(slide, lx + bw / 2, ly + 0.62, lx + bw / 2, 3.75, head=False)
    seg(slide, lx + bw / 2, 3.75, gx, 3.75, head=False)
    seg(slide, gx, 3.75, gx, y + 0.68)
    step(slide, 5.9, 3.75, 3)
    text(slide, 6.1, 3.82, 2.4, 0.4, [[("corriger", {"bold": True, "color": NAVY})],
                                     [("gradient et densification", {"size": 10, "color": GREY})]], 12)
    bullet_row(slide, 4.3, s["bullets"], (M, 3.15, 6.75), 14)
    takeaway(slide, s)


def s10(slide, s):
    left_bullets(slide, s)
    cols = [("Cloner", "petite, gradient fort"), ("Diviser", "grande, gradient fort"), ("Supprimer", "opacité α < ε")]
    cw = 1.9
    for i, (t, sub) in enumerate(cols):
        x = FIG_X + i * cw
        cx = x + cw / 2 - 0.1
        text(slide, x, 1.2, cw, 0.5, [[(t, {"bold": True, "color": NAVY, "size": 13})],
                                     [(sub, {"size": 10, "color": GREY})]], 12)
        seg(slide, cx, 2.55, cx, 3.05, INK, 1)
        text(slide, cx + 0.08, 2.7, 0.6, 0.2, "après", 9, GREY)
        if i == 0:
            box(slide, cx - 0.25, 2.05, 0.5, 0.26, fill=FILL, shape=MSO_SHAPE.OVAL).rotation = -15
            for dx in (-0.32, 0.07):
                box(slide, cx + dx - 0.02, 3.35, 0.5, 0.26, fill=FILL, shape=MSO_SHAPE.OVAL).rotation = -15
        elif i == 1:
            box(slide, cx - 0.6, 1.9, 1.2, 0.55, fill=FILL, shape=MSO_SHAPE.OVAL).rotation = -20
            for dx, dy in ((-0.55, 3.45), (-0.05, 3.25)):
                box(slide, cx + dx, dy, 0.65, 0.32, fill=FILL, shape=MSO_SHAPE.OVAL).rotation = -20
            text(slide, cx - 0.7, 3.85, 1.4, 0.25, "échelle ÷ 1,6", 10, GREY, align=PP_ALIGN.CENTER)
        else:
            box(slide, cx - 0.5, 1.95, 1.0, 0.42, line=LIGHT, dash=True, shape=MSO_SHAPE.OVAL).rotation = -15
            seg(slide, cx - 0.25, 3.25, cx + 0.25, 3.75, INK, 1.5, head=False)
            seg(slide, cx - 0.25, 3.75, cx + 0.25, 3.25, INK, 1.5, head=False)
    text(slide, FIG_X, 4.35, 5.6, 0.3, "Test toutes les 100 itérations, seuil de gradient 0,0002", 10, GREY)


def s11a(slide, s):
    code = ["self._xyz = nn.Parameter(…)", "self._features_dc = nn.Parameter(…)",
            "self._features_rest = nn.Parameter(…)", "self._scaling = nn.Parameter(…)",
            "self._rotation = nn.Parameter(…)", "self._opacity = nn.Parameter(…)"]
    labels = ["position μ", "couleur de base", "couleur selon la vue", "échelle S", "rotation R", "opacité α"]
    lh, y0, pad = 0.31, 1.2, 0.14
    code_block(slide, M, y0, 5.6, code, size=14, lh=lh, pad=pad)
    for i, lab in enumerate(labels):
        yy = y0 + pad + i * lh
        seg(slide, M + 5.7, yy + lh / 2, M + 6.05, yy + lh / 2, LIGHT, 1)
        text(slide, M + 6.15, yy, 2.8, lh, lab, 14, NAVY, True, anchor=MSO_ANCHOR.MIDDLE)
    cols = [("nn.Parameter", "un tenseur appris"), ("pas de nn.Linear", "aucune couche"),
            ("Adam", "met à jour ces 6 tenseurs")]
    cw = (W - 2 * M) / 3
    for i, (k, v) in enumerate(cols):
        x = M + i * cw
        seg(slide, x, 3.5, x + cw - 0.25, 3.5, INK, 0.75, head=False)
        text(slide, x, 3.6, cw - 0.25, 0.65, [[(k, {"bold": True})], v], 14, spacing=2)
    takeaway(slide, s)


def s11b(slide, s):
    rows = [("Rendre", ["render_pkg = render(viewpoint_cam, gaussians, …)"], "projette les gaussiennes en image"),
            ("Comparer", ["Ll1 = l1_loss(image, gt_image)", "loss = (1.0 - opt.lambda_dssim) * Ll1 + …"],
             "L1 + D-SSIM, λ = 0,2"),
            ("Corriger", ["loss.backward()", "gaussians.optimizer.step()"], "gradient, puis un pas d'Adam"),
            ("Densifier", ["gaussians.densify_and_prune(…)"], "cloner, diviser, supprimer")]
    y, lh, pad = 1.15, 0.27, 0.1
    for i, (verb, code, why) in enumerate(rows):
        h = len(code) * lh + 2 * pad
        rh = max(h, 0.62)
        step(slide, M + 0.14, y + rh / 2, i + 1, verb, size=14)
        code_block(slide, 2.05, y + (rh - h) / 2, 5.25, code, size=12, lh=lh, pad=pad)
        text(slide, 7.45, y, 2.1, rh, why, 12, GREY, anchor=MSO_ANCHOR.MIDDLE)
        y += rh + 0.14
    takeaway(slide, s)


def s12(slide, s):
    steps = [("0:10", "Photos d'entrée", "caméras autour du camion"),
             ("0:50", "Rejouer la construction", "itération 1 à 30 000"),
             ("0:30", "Modèle final", "navigation libre à la souris")]
    bw, gap = 2.75, 0.3
    for i, (t, title, sub) in enumerate(steps):
        x = M + i * (bw + gap)
        text(slide, x, 1.25, bw, 0.25, t, 12, NAVY, True)
        node(slide, x, 1.55, bw, 0.7, title, sub, key=(i == 1))
        if i:
            seg(slide, x - gap, 1.9, x, 1.9)
    code_block(slide, M, 2.75, 4.6, ["$ ssh -L 8080:localhost:8080 pc", "$ ./demo.sh"], size=13, lh=0.3)
    text(slide, 5.35, 2.75, 4.2, 0.8, ["Navigateur : http://localhost:8080",
                                       "Bloqué plus de 10 s : slide 12b, vidéo de secours"], 12, GREY, spacing=6)
    takeaway(slide, s)


def s12b(slide, s):
    picture(slide, "secours.png", 1.75, 1.15, 6.5)
    text(slide, 1.75, 4.85, 6.5, 0.3, "Vidéo : slides/media/secours.mp4 (41 s)", 11, GREY, align=PP_ALIGN.CENTER)


def s13(slide, s):
    caps = ["Itération 1 : 136 029 gaussiennes", "Itération 1 000 : 204 940", "Itération 30 000 : 2 058 688"]
    iw, gap = 2.9, 0.2
    for i, (it, cap) in enumerate(zip((1, 1000, 30000), caps)):
        x = M + i * (iw + gap)
        picture(slide, f"etape_{it}.png", x, 1.1, iw)
        text(slide, x, 1.1 + iw * 9 / 16 + 0.03, iw, 0.22, cap, 10, GREY)
    data = json.loads((MEDIA / "courbe.json").read_text())
    for i, (key, title, fmt, k) in enumerate((("loss", "Loss sur une photo", "0.0", 1),
                                              ("gaussiennes", "Nombre de gaussiennes", '0" M"', 1e6))):
        cd = XyChartData()
        ser = cd.add_series(title)
        for d in data:
            ser.add_data_point(d["iteration"], d[key] / k)
        gf = slide.shapes.add_chart(XL_CHART_TYPE.XY_SCATTER_LINES_NO_MARKERS, I(M + i * 4.6), I(2.98),
                                    I(4.45), I(1.8), cd)
        style_chart(gf.chart, title, fmt)
        if k > 1:
            gf.chart.value_axis.major_unit = 1
    takeaway(slide, s, y=4.85)


def style_chart(ch, title, fmt):
    ch.has_legend = False
    ch.has_title = True
    ch.chart_title.text_frame.text = title
    for r in ch.chart_title.text_frame.paragraphs[0].runs:
        r.font.size, r.font.bold, r.font.name = Pt(11), True, SANS
        r.font.color.rgb = rgb(INK)
    ser = ch.plots[0].series[0]
    ser.format.line.color.rgb = rgb(NAVY)
    ser.format.line.width = Pt(1.75)
    ser.smooth = False
    ser.marker.style = XL_MARKER_STYLE.NONE
    xa, ya = ch.category_axis, ch.value_axis
    for ax in (xa, ya):
        ax.tick_labels.font.size = Pt(9)
        ax.tick_labels.font.name = SANS
        ax.tick_labels.font.color.rgb = rgb(GREY)
        ax.format.line.color.rgb = rgb(LIGHT)
        ax.has_major_gridlines = False
    ya.tick_labels.number_format, ya.tick_labels.number_format_is_linked = fmt, False
    xa.tick_labels.number_format, xa.tick_labels.number_format_is_linked = "0", False
    xa.minimum_scale, xa.maximum_scale = 1, 30000
    scaling = xa._element.find(qn("c:scaling"))
    lb = etree.Element(qn("c:logBase"))
    lb.set("val", "10")
    scaling.insert(0, lb)


def s14(slide, s):
    rows = [["", "Mip-NeRF360", "3DGS 30K"], ["Représentation", "réseau (MLP)", "gaussiennes"],
            ["Qualité PSNR", "27,69 dB", "27,21 dB"], ["Entraînement", "48 h", "41 min 33 s"],
            ["Rendu", "0,06 image/s", "134 images/s"], ["Mémoire", "8,6 Mo", "734 Mo"]]
    cw, rh = 2.0, 0.48
    tbl = slide.shapes.add_table(len(rows), 3, I(M), I(1.2), I(3 * cw), I(rh * len(rows))).table
    tbl.first_row = tbl.horz_banding = False
    for j in range(3):
        tbl.columns[j].width = I(cw)
    for i, row in enumerate(rows):
        tbl.rows[i].height = I(rh)
        for j, t in enumerate(row):
            c = tbl.cell(i, j)
            c.margin_left, c.margin_right = I(0.1), I(0.1)
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            c.fill.solid()
            if i == 0:
                c.fill.fore_color.rgb = rgb(NAVY)
                color, bold = "FFFFFF", True
            else:
                c.fill.fore_color.rgb = rgb("FFFFFF" if i % 2 else CODEBG)
                color, bold = (GREY, False) if j == 0 else ((NAVY, True) if j == 2 else (INK, False))
            add_run(c.text_frame.paragraphs[0], t, 14, color, bold)
    note = box(slide, 7.0, 1.2, 2.55, 2.88, size=11, align=PP_ALIGN.LEFT, lines=[
        [("Conditions", {"bold": True, "color": NAVY})], "Dataset Mip-NeRF360", "3DGS : une A6000",
        "Mip-NeRF360 : 4 × A100 pendant 12 h, soit ≈ 48 h sur un GPU",
        [("PSNR de Mip-NeRF360 repris de son article", {"color": GREY})]])
    note.text_frame.margin_left = note.text_frame.margin_right = I(0.15)
    for p in note.text_frame.paragraphs:
        p.space_after = Pt(8)
    takeaway(slide, s)


def s15(slide, s):
    left_bullets(slide, s, w=3.6)
    pw = 5.0
    picture(slide, "artefact.png", 4.55, 1.15, pw)
    box(slide, 4.55 + 0.6, 1.08, pw - 1.4, 0.5, shape=MSO_SHAPE.OVAL, lw=2)
    text(slide, 4.55, 1.15 + pw * 9 / 16 + 0.04, pw, 0.25,
         "Notre scène : le ciel, peu photographié, garde des taches sombres", 10, GREY)
    takeaway(slide, s, y=4.85)


def sR(slide, s):
    tb = slide.shapes.add_textbox(I(M), I(1.2), I(W - 2 * M), I(3.4))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, r in enumerate(REFS):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(8)
        add_run(p, f"[{i + 1}]  {r}", 11, INK)
    takeaway(slide, s, y=4.75)


def sQ(slide, s):
    q = box(slide, M, 1.08, W - 2 * M, 0.92, fill=CODEBG, line=None, align=PP_ALIGN.LEFT, size=11,
            lines=[[("Question", {"bold": True, "color": NAVY})]] + [[(l, {"italic": True})] for l in s["question"].split("\n\n")])
    q.text_frame.margin_left = q.text_frame.margin_right = I(0.12)
    cw = (W - 2 * M - 0.3) / 2
    for k, col in enumerate(s["answer"]):
        tb = slide.shapes.add_textbox(I(M + k * (cw + 0.3)), I(2.1), I(cw), I(3.1))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
        for i, line in enumerate(col):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(5)
            if line.startswith("- "):
                pPr = p._p.get_or_add_pPr()
                pPr.set("marL", str(I(0.18)))
                pPr.set("indent", str(-I(0.18)))
                etree.SubElement(pPr, qn("a:buFont")).set("typeface", SANS)
                etree.SubElement(pPr, qn("a:buChar")).set("char", "-")
                line = line[2:]
            add_run(p, line, 10.5, INK)


LAYOUT = {"1": s1, "2": s2, "3": s3, "4": s4, "5": s5, "6": s6, "7": s7, "8": s8, "9": s9, "10": s10,
          "11a": s11a, "11b": s11b, "12": s12, "12b": s12b, "13": s13, "14": s14, "15": s15, "R": sR, "Q1": sQ}


def seconds(t):
    m, s = t.split(":")
    return int(m) * 60 + int(s)


def notes_md():
    md = ["# Notes orateur\n", "Généré par tools/build_pptx.py depuis tools/content.py (mêmes textes que le PPTX).\n",
          "| Partie | Orateur | Slides | Durée |", "|---|---|---|---|"]
    for part in PARTS:
        ss = [s for s in SLIDES if s["part"] == part and ":" in s["time"]]
        tot = sum(seconds(s["time"]) for s in ss)
        md.append(f"| {part} {PARTS[part]} | {SPEAKERS[part]} | {', '.join(s['n'] for s in ss)} | "
                  f"{tot // 60}:{tot % 60:02d} |")
    md.append("")
    cum, cur = 0, None
    for s in SLIDES:
        if s["part"] != cur:
            cur = s["part"]
            md.append(f"# Partie {cur} : {PARTS[cur]} ({SPEAKERS[cur]})\n")
        if ":" in s["time"]:
            cum += seconds(s["time"])
            timing = f'{s["time"]}, cumul {cum // 60}:{cum % 60:02d}'
        else:
            timing = s["time"]
        title = s.get("subtitle", s["title"])
        md.append(f'## Slide {s["n"]} : {title}\n\n*{timing}*\n\n{s["notes"]}\n')
    (ROOT / "notes.md").write_text("\n".join(md))
    return cum


def main():
    prs = Presentation()
    prs.slide_width, prs.slide_height = I(W), I(H)
    blank = prs.slide_layouts[6]
    for s in SLIDES:
        slide = prs.slides.add_slide(blank)
        if s.get("hidden"):
            slide._element.set("show", "0")
        if s["n"] != "1":
            header(slide, s)
        LAYOUT[s["n"]](slide, s)
        footer(slide, s)
        slide.notes_slide.notes_text_frame.text = f'{SPEAKERS[s["part"]]}, {s["time"]}.\n\n{s["notes"]}'
    cp = prs.core_properties
    cp.title = "De NeRF à 3D Gaussian Splatting"
    cp.author = ", ".join(SPEAKERS.values())
    cp.last_modified_by, cp.comments = "", ""
    out = ROOT / "export/deck.pptx"
    out.parent.mkdir(exist_ok=True)
    prs.save(out)
    cum = notes_md()
    print(f"{len(SLIDES)} slides -> {out.relative_to(ROOT)}, durée parlée {cum // 60}:{cum % 60:02d}")


if __name__ == "__main__":
    main()

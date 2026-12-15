"""Construit export/deck.pptx (pour Google Slides) à partir du deck HTML.

Textes, code et tableau restent modifiables ; figures SVG et images en PNG 2x.
Entrées (produites par tools/export.sh) : export/build/layout.json et export/build/bare_N.png.
Usage : python3 tools/build_pptx.py
"""
import json
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

ROOT = Path(__file__).resolve().parents[1]
B = ROOT / "export/build"
PX = 6350  # EMU par px de la slide 1920 × 1080 (13,333 × 7,5 pouces)
SANS, MONO = "Source Sans 3", "Source Code Pro"
INK, ACC, GREY, NERF, RULE, HL = "1A1A1A", "1F3A5F", "5F6670", "8A8F98", "C9CDD3", "E4EAF2"
VIDEOS = {"1": "orbite.mp4", "12b": "secours.mp4"}


def px(v):
    return Emu(int(round(v * PX)))


def textbox(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(px(x), px(y), px(w), px(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    return tf


def run(p, text, size_px, color=INK, bold=False, font=SANS):
    r = p.add_run()
    r.text = text
    r.font.name, r.font.size, r.font.bold = font, Pt(size_px / 2), bold
    r.font.color.rgb = RGBColor.from_string(color)
    return r


def para(tf, first):
    return tf.paragraphs[0] if first else tf.add_paragraph()


def bullet(p, char="–", auto=False, indent_px=44):
    pPr = p._p.get_or_add_pPr()
    pPr.set("marL", str(px(indent_px)))
    pPr.set("indent", str(-px(indent_px)))
    for tag in ("a:buClr", "a:buFont", "a:buChar", "a:buAutoNum", "a:buNone"):
        for e in pPr.findall(qn(tag)):
            pPr.remove(e)
    clr = etree.SubElement(pPr, qn("a:buClr"))
    etree.SubElement(clr, qn("a:srgbClr")).set("val", GREY)
    if auto:
        etree.SubElement(pPr, qn("a:buAutoNum")).set("type", "arabicPeriod")
    else:
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", SANS)
        etree.SubElement(pPr, qn("a:buChar")).set("char", char)


def crop(item, n_index):
    img = Image.open(B / f"bare_{n_index}.png")
    pad = 4
    box = [int((item["x"] - pad) * 2), int((item["y"] - pad) * 2),
           int((item["x"] + item["w"] + pad) * 2), int((item["y"] + item["h"] + pad) * 2)]
    out = B / f"img_{item['id']}.png"
    img.crop(box).save(out)
    return out, pad


def add_table(slide, it):
    rows, cols = it["rows"], it["cols"]
    rh = it["h"] / len(rows)
    shape = slide.shapes.add_table(len(rows), len(cols), px(it["x"]), px(it["y"]), px(sum(cols)), px(it["h"]))
    tbl = shape.table
    tbl.first_row = tbl.horz_banding = False
    shape._element.graphic.graphicData.tbl.tblPr.find(qn("a:tableStyleId")).text = "{2D5ABB26-0587-4C30-8999-92F81FD0307C}"
    for j, w in enumerate(cols):
        tbl.columns[j].width = px(w)
    for i, row in enumerate(rows):
        tbl.rows[i].height = px(rh)
        for j, text in enumerate(row):
            cell = tbl.cell(i, j)
            cell.fill.background()
            cell.margin_left = cell.margin_right = 0
            cell.margin_top = cell.margin_bottom = px(8)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            tcPr = cell._tc.get_or_add_tcPr()
            for side in ("a:lnL", "a:lnR", "a:lnT", "a:lnB"):
                ln = etree.SubElement(tcPr, qn(side))
                if side == "a:lnB":
                    ln.set("w", str(px(2)))
                    etree.SubElement(etree.SubElement(ln, qn("a:solidFill")), qn("a:srgbClr")).set("val", RULE)
                else:
                    ln.set("w", "0")
                    etree.SubElement(ln, qn("a:noFill"))
            color, bold = INK, i == 0
            if j == 0 and i > 0:
                color = GREY
            if j == 1 and i == 0:
                color = NERF
            if j == 2:
                color, bold = ACC, True
            p = cell.text_frame.paragraphs[0]
            run(p, text, 40, color, bold)


def main():
    layout = json.loads((B / "layout.json").read_text())
    prs = Presentation()
    prs.slide_width, prs.slide_height = px(1920), px(1080)
    blank = prs.slide_layouts[6]
    for k, s in enumerate(layout, start=1):
        slide = prs.slides.add_slide(blank)
        if s["hidden"]:
            slide._element.set("show", "0")
        for it in s["items"]:
            kind = it["kind"]
            if kind == "image":
                path, pad = crop(it, k)
                slide.shapes.add_picture(str(path), px(it["x"] - pad), px(it["y"] - pad),
                                         px(it["w"] + 2 * pad), px(it["h"] + 2 * pad))
            elif kind == "title":
                run(para(textbox(slide, it["x"], it["y"], 1680, it["h"]), True), it["text"], 56, INK, True)
            elif kind in ("source", "tnote"):
                run(para(textbox(slide, it["x"], it["y"], 1680, it["h"]), True), it["text"],
                    24 if kind == "source" else 26, GREY)
            elif kind == "num":
                p = para(textbox(slide, 1600, it["y"], 200, it["h"]), True)
                p.alignment = PP_ALIGN.RIGHT
                run(p, it["text"], 24, GREY)
            elif kind == "byline":
                tf = textbox(slide, it["x"], it["y"], it["w"] + 40, it["h"] + 10)
                for i, line in enumerate(it["text"].split("\n")):
                    run(para(tf, i == 0), line, 28, GREY)
            elif kind == "bullets":
                boxes = it["items"] if it["row"] else [it]
                for b in boxes:
                    lines = [b["text"]] if it["row"] else [li["text"] for li in it["items"]]
                    tf = textbox(slide, b["x"], b["y"], b["w"] + 40, b["h"] + 20)
                    for i, line in enumerate(lines):
                        p = para(tf, i == 0)
                        bullet(p)
                        p.line_spacing = 1.0
                        p.space_after = Pt(13)
                        run(p, line, 40)
            elif kind == "refs":
                tf = textbox(slide, it["x"], it["y"], it["w"], it["h"] + 20)
                for i, line in enumerate(it["items"]):
                    p = para(tf, i == 0)
                    bullet(p, auto=True, indent_px=40)
                    p.space_after = Pt(11)
                    run(p, line, 28)
            elif kind == "code":
                for i, ln in enumerate(it["lines"]):
                    if "hl" in ln["cls"]:
                        r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, px(it["x"]), px(it["y"] + i * 46), px(it["w"]), px(46))
                        r.fill.solid()
                        r.fill.fore_color.rgb = RGBColor.from_string(HL)
                        r.line.fill.background()
                tf = textbox(slide, it["x"], it["y"], it["w"] + 60, it["h"] + 10)
                tf.word_wrap = False
                for i, ln in enumerate(it["lines"]):
                    p = para(tf, i == 0)
                    p.line_spacing = Pt(23)
                    if ln["cls"] == "file":
                        run(p, ln["text"], 26, GREY)
                        continue
                    run(p, ln["no"].ljust(5) + " ", 32, NERF, font=MONO)
                    color, bold = GREY, False
                    if "mk" in ln["cls"]:
                        color, bold = INK, True
                    if "hl" in ln["cls"]:
                        color, bold = ACC, True
                    if "cmd" in it.get("cls", "") or ln["no"] == "$":
                        color = INK
                    run(p, ln["text"], 32, color, bold, MONO)
            elif kind == "labels":
                tf = textbox(slide, it["x"], it["y"], it["w"] + 60, it["h"] + 10)
                for i, line in enumerate(it["lines"]):
                    p = para(tf, i == 0)
                    p.line_spacing = Pt(23)
                    run(p, line or " ", 30, ACC, True)
            elif kind == "table":
                add_table(slide, it)
        notes = s["notes"]
        if s["n"] in VIDEOS:
            notes += f"\n\nVidéo : slides/media/{VIDEOS[s['n']]} (image fixe ici ; dans Google Slides, l'insérer depuis Drive si besoin)."
        slide.notes_slide.notes_text_frame.text = notes
    cp = prs.core_properties
    cp.title, cp.author, cp.last_modified_by = "De NeRF à 3D Gaussian Splatting", "Noah FOREST, Alexandre DE GENDRE, Yoann MORESCO", ""
    cp.comments = ""
    out = ROOT / "export/deck.pptx"
    prs.save(out)
    print(f"{len(layout)} slides -> {out}")


if __name__ == "__main__":
    main()

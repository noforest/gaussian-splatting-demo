"""Vérifie export/deck.pptx et notes.md : séparateurs, polices, tailles, code, images, durées."""
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Pt

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from content import SLIDES, SPEAKERS  # noqa: E402

PICTURES_OK = {"1", "12b", "13", "15"}
EXPECTED = {1: 220, 2: 230, 3: 220, 4: 200}          # secondes par partie
bad = []
prs = Presentation(ROOT / "export/deck.pptx")
for s, slide in zip(SLIDES, prs.slides):
    n = s["n"]
    mono = 0
    for sh in slide.shapes:
        if sh.shape_type == MSO_SHAPE_TYPE.PICTURE and n not in PICTURES_OK:
            bad.append((n, "image hors photos de la démo"))
        if not sh.has_text_frame:
            continue
        for p in sh.text_frame.paragraphs:
            for r in p.runs:
                if "·" in r.text:
                    bad.append((n, f"séparateur « · » : {r.text!r}"))
                if r.font.name not in ("Arial", "Roboto Mono"):
                    bad.append((n, f"police {r.font.name} : {r.text!r}"))
                if r.font.size is not None and r.font.size < Pt(9):
                    bad.append((n, f"taille {r.font.size.pt} pt : {r.text!r}"))
                if r.font.name == "Roboto Mono" and r.text.strip():
                    mono += 1
    if mono > 12:
        bad.append((n, f"{mono} lignes de code (max 12)"))
    if "·" in slide.notes_slide.notes_text_frame.text:
        bad.append((n, "« · » dans les notes"))
if "·" in (ROOT / "notes.md").read_text():
    bad.append(("notes.md", "« · »"))
for part, exp in EXPECTED.items():
    tot = sum(int(t.split(":")[0]) * 60 + int(t.split(":")[1])
              for t in (s["time"] for s in SLIDES if s["part"] == part) if ":" in t)
    if tot != exp:
        bad.append((SPEAKERS[part], f"durée {tot} s au lieu de {exp} s"))
for where, msg in bad:
    print(f"  {where} : {msg}")
print("vérifications :", "OK" if not bad else f"{len(bad)} problème(s)")
sys.exit(1 if bad else 0)

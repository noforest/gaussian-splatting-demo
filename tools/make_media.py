"""Produit les médias du deck à partir du vrai modèle (rendu officiel via demo/viewer.py).

Usage (depuis demo/) : ./.env/bin/python ../tools/make_media.py
Sorties dans slides/media/ :
  etape_<it>.png       rendus début / milieu / fin (slide 13)
  photo_reference.png  la photo comparée
  courbe.json          itération, gaussiennes, loss des 19 instantanés (slide 13)
  orbite.mp4 + .png    tour du modèle final (slides 1 et 15)
  secours.mp4 + .png   démo complète enregistrée (slide 12b)
"""
import json
import subprocess
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "demo"))
import viewer  # noqa: E402  (rendu officiel + cache des instantanés)

MODEL, SCENE, OUT = ROOT / "demo/results/truck", ROOT / "demo/data/tandt/truck", ROOT / "slides/media"
W, H, FPS = 1280, 720, 25
FONT = ImageFont.truetype(str(ROOT / "slides/fonts/SourceSans3.ttf"), 34)
FONT.set_variation_by_axes([600])


def caption(img, text):
    """Bandeau de texte en bas de l'image (pour la vidéo de secours)."""
    im = Image.fromarray(img)
    d = ImageDraw.Draw(im)
    d.rectangle([0, H - 64, W, H], fill=(255, 255, 255))
    d.text((32, H - 56), text, font=FONT, fill=(26, 26, 26))
    return np.asarray(im)


def encode(frames, path):
    """Images RGB → MP4 H.264 lisible partout (navigateur, Google Slides)."""
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "23",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(path)], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    assert p.wait() == 0, f"ffmpeg a échoué pour {path}"


def fmt(n):
    return f"{n:,}".replace(",", " ")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cams, c2ws, fovy, snaps, ref, ref_c2w, photo = viewer.load_scene(MODEL, SCENE)
    order = np.argsort([c["img_name"] for c in cams])  # ordre de prise de vue, pour l'orbite
    cv2.imwrite(str(OUT / "photo_reference.png"), photo[..., ::-1])

    def shot(params, c2w):
        return viewer.to_jpeg_ready(viewer.draw(viewer.on_gpu(params), c2w, fovy, W, H))

    # 1. Instantanés : courbe + images début / milieu / fin + séquence de construction
    curve, build = [], []
    for s in snaps:
        it, params = int(s.name.split("_")[1]), viewer.load_snapshot(s)
        img = shot(params, ref_c2w)
        loss = viewer.compare(params, ref, ref_c2w, fovy, photo)[1]  # même mesure que la visionneuse
        curve.append(dict(iteration=it, gaussiennes=len(params["_xyz"]), loss=round(loss, 4)))
        if it in (1, 1000, 30000):
            cv2.imwrite(str(OUT / f"etape_{it}.png"), img[..., ::-1])
        build += [caption(img, f"Itération {fmt(it)}  ·  {fmt(curve[-1]['gaussiennes'])} gaussiennes  ·  "
                               f"loss {loss:.3f}")] * int(1.5 * FPS)
        print(curve[-1], flush=True)
    (OUT / "courbe.json").write_text(json.dumps(curve, indent=1))

    # 2. Orbite du modèle final le long des caméras d'entrée (positions lissées)
    final = viewer.load_snapshot(snaps[-1])
    path = c2ws[order, :3, 3]
    pos = np.stack([np.convolve(np.r_[path[-7:, i], path[:, i], path[:7, i]], np.ones(15) / 15, "valid")
                    for i in range(3)], 1)
    centre, up = c2ws[:, :3, 3].mean(0), -c2ws[:, :3, 1].mean(0)
    orbit = []
    for p in pos:
        fwd = (centre - p) / np.linalg.norm(centre - p)
        right = np.cross(fwd, up)
        right /= np.linalg.norm(right)
        c2w = np.eye(4)
        c2w[:3, :3], c2w[:3, 3] = np.stack([right, np.cross(fwd, right), fwd], 1), p
        orbit.append(shot(final, c2w))
    orbit = orbit[15:]  # les premières vues sont prises dans la benne du camion
    encode(orbit, OUT / "orbite.mp4")
    cv2.imwrite(str(OUT / "orbite.png"), orbit[0][..., ::-1])
    cv2.imwrite(str(OUT / "artefact.png"), orbit[5 * FPS - 15][..., ::-1])  # ciel peu photographié (slide 15)

    # 3. Vidéo de secours : photos d'entrée, construction, modèle final
    grid = []
    for c in [cams[i] for i in order][::len(cams) // 12][:12]:
        im = cv2.cvtColor(cv2.imread(str(SCENE / "images" / c["img_name"])), cv2.COLOR_BGR2RGB)
        grid.append(cv2.resize(im, (W // 4, (H - 64) // 3)))
    mosaic = np.zeros((H, W, 3), np.uint8)
    mosaic[:H - 64 - (H - 64) % 3] = np.vstack([np.hstack(grid[r * 4:r * 4 + 4]) for r in range(3)])
    intro = [caption(mosaic, f"{len(cams)} photos d'entrée et leurs poses (COLMAP)")] * (3 * FPS)
    tail = [caption(f, f"Modèle final  ·  {fmt(curve[-1]['gaussiennes'])} gaussiennes  ·  vue libre") for f in orbit]
    encode(intro + build + tail, OUT / "secours.mp4")
    cv2.imwrite(str(OUT / "secours.png"), intro[0][..., ::-1])
    print("médias écrits dans", OUT)


if __name__ == "__main__":
    main()

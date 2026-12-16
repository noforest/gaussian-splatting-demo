"""Visionneuse web légère : rejoue un entraînement 3DGS déjà fait (Kerbl et al., 2023).

Charge les instantanés point_cloud/iteration_*/point_cloud.ply enregistrés par le
train.py officiel et les rend avec le rendu officiel (gaussian_renderer.render) sur
le GPU du PC. Le navigateur ne reçoit que des images JPEG : l'écran ne calcule rien.

Usage : python viewer.py MODEL_DIR SCENE_DIR [HAUTEUR=540] [QUALITE_JPEG=85]
Affichage : ssh -L 8080:localhost:8080 <pc>, puis http://localhost:8080
"""
import json
import socket
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import cv2
import numpy as np
import torch
import viser
import viser.transforms as tf

sys.path.insert(0, str(Path(__file__).parent / "gaussian-splatting"))
from gaussian_renderer import render  # code des auteurs
from scene.cameras import MiniCam
from scene.gaussian_model import GaussianModel
from utils.graphics_utils import getProjectionMatrix
from utils.loss_utils import l1_loss, ssim

PIPE = SimpleNamespace(convert_SHs_python=False, compute_cov3D_python=False, debug=False, antialiasing=False)
BG = torch.zeros(3, device="cuda")


@torch.no_grad()
def draw(g, c2w, fovy, W, H):
    """Rendu officiel depuis une caméra c2w (convention OpenCV) → image [3, H, W]."""
    fovx = 2 * np.arctan(np.tan(fovy / 2) * W / H)
    wvt = torch.tensor(np.linalg.inv(c2w).T, dtype=torch.float32, device="cuda")
    proj = wvt @ getProjectionMatrix(0.01, 100.0, fovx, fovy).T.cuda()
    return render(MiniCam(W, H, fovy, fovx, 0.01, 100.0, wvt, proj), g, PIPE, BG)["render"].clamp(0, 1)


def to_jpeg_ready(img):
    return (img.permute(1, 2, 0) * 255).byte().cpu().numpy()


FIELDS = ["_xyz", "_features_dc", "_features_rest", "_scaling", "_rotation", "_opacity"]


def load_snapshot(snap):
    """Paramètres d'un instantané en RAM. load_ply (code des auteurs) est lent : cache .pt."""
    cache = snap / "viewer_cache.pt"
    if not cache.exists():
        g = GaussianModel(3)
        g.load_ply(str(snap / "point_cloud.ply"))
        torch.save({f: getattr(g, f).detach().cpu() for f in FIELDS}, cache)
    return torch.load(cache)


_gpu = {}


def on_gpu(params):
    """Un seul instantané sur le GPU à la fois (2 M de gaussiennes ≈ 0,5 Go chacun)."""
    if _gpu.get("src") is not params:
        _gpu.clear()
        torch.cuda.empty_cache()
        g = GaussianModel(3)
        for f in FIELDS:
            setattr(g, f, params[f].cuda())
        g.active_sh_degree = 3
        _gpu.update(src=params, g=g)
    return _gpu["g"]


def load_scene(model_dir, scene_dir):
    """Caméras d'entraînement, instantanés triés, et la photo de référence pour « comparer »."""
    cams = json.loads((Path(model_dir) / "cameras.json").read_text())
    c2ws = np.stack([np.vstack([np.c_[c["rotation"], c["position"]], [0, 0, 0, 1]]) for c in cams])
    fovy = 2 * np.arctan(cams[0]["height"] / 2 / cams[0]["fy"])
    snaps = sorted(Path(model_dir).glob("point_cloud/iteration_*"), key=lambda p: int(p.name.split("_")[1]))
    ref = cams[len(cams) // 2]
    photo = cv2.cvtColor(cv2.imread(str(Path(scene_dir) / "images" / ref["img_name"])), cv2.COLOR_BGR2RGB)
    photo = cv2.resize(photo, (ref["width"], ref["height"]), interpolation=cv2.INTER_AREA)
    return cams, c2ws, fovy, snaps, ref, c2ws[len(cams) // 2], photo


@torch.no_grad()
def compare(params, ref, ref_c2w, fovy, photo):
    """Rendu depuis la caméra de la photo et loss de l'entraînement (Kerbl 2023, éq. 7)."""
    out = draw(on_gpu(params), ref_c2w, fovy, ref["width"], ref["height"])
    photo_t = torch.tensor(photo, device="cuda").permute(2, 0, 1).float() / 255
    loss = 0.8 * l1_loss(out, photo_t) + 0.2 * (1 - ssim(out, photo_t))
    return out, loss.item()


def main(model_dir, scene_dir, height=540, quality=85, play_seconds=45):
    height, quality = int(height), int(quality)
    with socket.socket() as sock:  # viser passerait en silence sur 8081 : le tunnel ne verrait rien
        if sock.connect_ex(("127.0.0.1", 8080)) == 0:
            sys.exit('Port 8080 déjà pris (ancienne visionneuse ?) : pkill -f "viewer.py" puis relancer')
    cams, c2ws, fovy, snaps, ref, ref_c2w, photo = load_scene(model_dir, scene_dir)
    scene_dir = Path(scene_dir)
    models = []
    for s in snaps:
        g = load_snapshot(s)
        out, loss = compare(g, ref, ref_c2w, fovy, photo)
        models.append(dict(g=g, it=int(s.name.split("_")[1]), n=len(g["_xyz"]),
                           loss=loss, compare=np.hstack([photo, to_jpeg_ready(out)])))
        print(f"itération {models[-1]['it']:>6} · {models[-1]['n']:>9,} gaussiennes · loss {loss:.3f}", flush=True)

    server = viser.ViserServer(host="127.0.0.1", port=8080, verbose=False)
    server.gui.configure_theme(show_logo=False)
    status = server.gui.add_markdown("")
    slider = server.gui.add_slider("Instantané", 0, len(models) - 1, 1, 0)
    play = server.gui.add_button("Rejouer la construction")
    final = server.gui.add_button("Modèle final")
    show = server.gui.add_checkbox("Photos d'entrée", True)
    panel = server.gui.add_image(models[0]["compare"], label="Photo | rendu")
    with server.gui.add_folder("Affichage"):  # net sur le PC, léger à travers un tunnel SSH
        res = server.gui.add_slider("Hauteur (px)", 360, 1440, 180, min(max(round(height / 180) * 180, 360), 1440))
        jpeg = server.gui.add_slider("Qualité JPEG", 50, 100, 5, min(max(round(quality / 5) * 5, 50), 100))
    frusta = []
    for c, c2w in list(zip(cams, c2ws))[::5]:
        thumb = cv2.resize(photo if c is ref else cv2.cvtColor(
            cv2.imread(str(scene_dir / "images" / c["img_name"])), cv2.COLOR_BGR2RGB), (96, 54))
        frusta.append(server.scene.add_camera_frustum(
            f"/photos/{c['img_name']}", fovy, c["width"] / c["height"], scale=0.15,
            wxyz=tf.SO3.from_matrix(c2w[:3, :3]).wxyz, position=c2w[:3, 3], image=thumb))
    show.on_update(lambda _: [setattr(f, "visible", show.value) for f in frusta])
    final.on_click(lambda _: setattr(slider, "value", len(models) - 1))
    state = dict(play_from=None)
    play.on_click(lambda _: state.update(play_from=time.time()))

    @server.on_client_connect
    def _(client):  # vue de départ : une photo d'entrée, tournée vers le centre
        client.camera.up_direction = -c2ws[:, :3, 1].mean(0)
        client.camera.position, client.camera.look_at = c2ws[0, :3, 3], c2ws[:, :3, 3].mean(0)
        client.camera.fov = fovy

    print("Visionneuse prête : http://localhost:8080  (Ctrl+C pour quitter)", flush=True)
    seen = {}
    while True:
        if state["play_from"] is not None:  # lecture : tous les instantanés en play_seconds
            k = int((time.time() - state["play_from"]) / play_seconds * len(models))
            slider.value = min(k, len(models) - 1)
            state["play_from"] = None if k >= len(models) - 1 else state["play_from"]
        m = models[int(slider.value)]
        if seen.get("snap") != int(slider.value):  # n'envoie le panneau qu'au changement
            seen["snap"] = int(slider.value)
            status.content = (f"**Itération {m['it']:,}** · {m['n']:,} gaussiennes · "
                              f"loss {m['loss']:.3f}").replace(",", " ")
            panel.image = m["compare"]
        for cid, client in server.get_clients().items():
            key = (int(slider.value), res.value, jpeg.value, *client.camera.wxyz, *client.camera.position)
            if seen.get(cid) == key:
                continue  # rien n'a bougé : pas de nouveau rendu
            seen[cid] = key
            c2w = np.eye(4)
            c2w[:3, :3], c2w[:3, 3] = tf.SO3(client.camera.wxyz).as_matrix(), client.camera.position
            h = int(res.value)
            img = draw(on_gpu(m["g"]), c2w, client.camera.fov, int(h * client.camera.aspect), h)
            client.scene.set_background_image(to_jpeg_ready(img), format="jpeg", jpeg_quality=int(jpeg.value))
        time.sleep(0.03)


if __name__ == "__main__":
    main(*sys.argv[1:5])

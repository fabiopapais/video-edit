"""Parede listrada de escritório de detetive, com luz de luminária. Feita em código."""
import numpy as np
from pathlib import Path
from PIL import Image
A = Path(__file__).resolve().parent / "arte"; A.mkdir(exist_ok=True)
W, H = 1080, 1920; yy, xx = np.mgrid[0:H, 0:W].astype(float); rng = np.random.default_rng(4)
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
def parede(nome, claro, meio, escuro, cx, cy, raio):
    d = np.clip(np.hypot((xx - cx) / 1.0, (yy - cy) / 1.25) / raio, 0, 1)[..., None]
    im = np.where(d < .5, rgb(claro) + (rgb(meio) - rgb(claro)) * d * 2, rgb(meio) + (rgb(escuro) - rgb(meio)) * (d * 2 - 1))
    f = ((xx + yy * .14) % 104 < 46)[..., None]; im = im * np.where(f, 1.13, 1.0) + rng.normal(0, 1.6, (H, W, 1))
    Image.fromarray(np.clip(im, 0, 255).astype("u1")).save(A / f"{nome}.jpg", quality=92)
parede("parede-noite", "#3d6379", "#1c323f", "#0b1620", 560, 470, 1250)
parede("parede-alerta", "#8f3a2c", "#4a1d1c", "#170b10", 560, 470, 1250)
parede("parede-luz", "#f0bb58", "#b0742a", "#4a2c14", 560, 470, 1450)

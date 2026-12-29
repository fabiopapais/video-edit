"""Vitral gótico verde (rosácea com luz por trás), próprio, feito em código."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageFilter
A = Path(__file__).resolve().parent / "arte"
W, H, CX, CY = 1080, 1920, 486, 760
rng = np.random.default_rng(12)
pts = []
for i, r in enumerate([60, 190, 330, 470, 620, 780, 950, 1130, 1320]):   # anéis da rosácea
    n = [6, 12, 16, 20, 26, 30, 34, 38, 42][i]
    j = .0 if i < 4 else .035 * (i - 3)
    for k in range(n):
        a = 2 * np.pi * (k + (i % 2) / 2) / n + rng.normal(0, j)
        rr = r + rng.normal(0, 60 * j)
        pts.append((CX + rr * np.cos(a), CY + rr * np.sin(a)))
pts = np.array(pts)
yy, xx = np.mgrid[0:H, 0:W]
D, I = [], []
for y in range(H):
    q = np.hypot(np.arange(W)[:, None] - pts[:, 0], y - pts[:, 1]); o = np.argpartition(q, 1, 1)[:, :2]
    v = np.take_along_axis(q, o, 1); s = np.argsort(v, 1); D.append(np.take_along_axis(v, s, 1)); I.append(np.take_along_axis(o, s, 1))
d, ix = np.concatenate(D), np.concatenate(I)
borda = np.clip((d[:, 1] - d[:, 0]).reshape(H, W) / 7 - .55, 0, 1)
ix = ix[:, 0].reshape(H, W)
r = np.hypot(xx - CX, yy - CY)
luz = np.clip(1.15 - r / 1250, .06, 1) ** 1.7
raios = .82 + .18 * np.sin(np.arctan2(yy - CY, xx - CX) * 14) ** 2
textura = np.asarray(Image.fromarray((rng.random((H // 6, W // 6)) * 255).astype("u1")).resize((W, H), 3), float) / 255 * .22 + .86
def vitral(nome, cores, ganho):
    c = np.array([[int(h[i:i + 2], 16) for i in (1, 3, 5)] for h in cores], float)
    cel = c[rng.integers(0, len(c), len(pts))] * rng.uniform(.55, 1.15, (len(pts), 1))
    im = cel[ix] * (luz * raios * textura * ganho)[..., None]
    im = im * borda[..., None] + np.array([3, 9, 6]) * (1 - borda[..., None])
    im = Image.fromarray(np.clip(im, 0, 255).astype("u1"))
    br = np.asarray(im.filter(ImageFilter.GaussianBlur(22)), float) * .5     # brilho da luz atravessando o vidro
    im = np.clip(np.asarray(im, float) + br, 0, 255).astype("u1")
    Image.fromarray(im).save(A / f"{nome}.jpg", quality=92)
vitral("vitral-verde", ["#0f7a45", "#1fae62", "#0b5a3c", "#3fd486", "#12694f", "#7f9c62"], .72)
vitral("vitral-luz", ["#1fae62", "#4fe598", "#17925a", "#a8f5b8", "#d9c26a", "#2cc27a"], 1.0)
vitral("vitral-rubro", ["#8f1420", "#c4242f", "#5e0f1c", "#e04a3a", "#1c5a3c", "#7a1a2a"], .85)

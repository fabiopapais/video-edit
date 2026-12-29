"""Litoral neon ao pôr do sol: céu, sol, mar, prédios e palmeiras, próprio, feito em código."""
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
A = Path(__file__).resolve().parent / "arte"
W, H = 1080, 1920
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float)
HZ = 1180
def fundo(nome, ceu, sol, sx, sy, sr, predio, janela, mar, seed):
    rng = np.random.default_rng(seed)
    t = np.linspace(0, 1, HZ)
    p = np.linspace(0, 1, len(ceu)); c = np.array([rgb(x) for x in ceu])
    im = np.zeros((H, W, 3))
    im[:HZ] = np.stack([np.interp(t, p, c[:, k]) for k in range(3)], 1)[:, None]
    m = np.array([rgb(x) for x in mar]); im[HZ:] = np.stack([np.interp(np.linspace(0, 1, H - HZ), np.linspace(0, 1, len(m)), m[:, k]) for k in range(3)], 1)[:, None]
    yy, xx = np.mgrid[0:H, 0:W]; r = np.hypot(xx - sx, yy - sy)
    halo = np.clip(1 - r / (sr * 3.6), 0, 1)[..., None] ** 2 * .55
    im = im * (1 - halo) + rgb(sol) * halo
    # nuvens em faixas
    n = np.asarray(Image.fromarray((rng.random((26, 5)) * 255).astype("u1")).resize((W, HZ), 3), float) / 255
    nv = np.clip((n - .58) * 2.6, 0, 1)[..., None] * .5 * np.linspace(.3, 1, HZ)[:, None, None]
    im[:HZ] = im[:HZ] * (1 - nv) + (rgb(sol) * .55 + c[1] * .45) * nv
    disco = np.clip(sr - r, 0, 1)[..., None] * (yy < HZ)[..., None]
    im = im * (1 - disco) + rgb(sol) * disco
    # reflexo
    for y in range(HZ + 6, H, 13):
        k = (y - HZ) / (H - HZ); w = int((60 + 330 * k) * rng.uniform(.5, 1.1)); x = int(sx + rng.normal(0, 26))
        im[y:y + 5, max(0, x - w):x + w] = im[y:y + 5, max(0, x - w):x + w] * .55 + rgb(sol) * .45
    im = Image.fromarray(np.clip(im, 0, 255).astype("u1")); d = ImageDraw.Draw(im)
    x = -20
    while x < W:   # prédios altos nas pontas, baixos no meio (atrás da pessoa)
        w = int(rng.integers(54, 120)); lado = abs(x + w / 2 - 480) / 540
        h = int(120 + 380 * lado ** 1.3 * rng.uniform(.55, 1.1)); y = HZ - h
        d.rectangle([x, y, x + w, HZ], fill=predio)
        if rng.random() < .6: d.rectangle([x + w * .25, y - 26, x + w * .75, y], fill=predio)
        if rng.random() < .4: d.line([x + w / 2, y - 80, x + w / 2, y], fill=predio, width=4)
        for wy in range(y + 16, HZ - 16, 26):
            for wx in range(x + 10, x + w - 12, 20):
                if rng.random() < .38: d.rectangle([wx, wy, wx + 9, wy + 12], fill=janela[int(rng.integers(len(janela)))])
        x += w + int(rng.integers(0, 14))
    im.save(A / f"{nome}.jpg", quality=93)
fundo("ceu-poente", ["#3b1a78", "#a02a9a", "#ff4f8b", "#ff9a5a", "#ffd07a"], "#ffe39a", 800, 830, 170, "#3a1160", ["#ffd36b", "#ff7ab0"], ["#d1487f", "#5a1d78", "#260a45"], 3)
fundo("ceu-dia", ["#178fb8", "#3cc3c9", "#ffb0a8", "#ff8fb0", "#ffd9a0"], "#fff2c4", 170, 420, 110, "#8a3c86", ["#ffe9a8", "#7fe9e4"], ["#27b3b8", "#13748f", "#0d3a5e"], 8)
fundo("ceu-noite", ["#0d0b36", "#2c1468", "#7a1f94", "#e83a9c", "#ff7a8a"], "#ffb3d2", 850, 700, 95, "#160a38", ["#40f0e0", "#ff5fc0", "#ffd36b"], ["#8a2390", "#2b0f58", "#0e0628"], 5)
def palmeira(nome, w, h, cor, curva, seed):
    s = 2; rng = np.random.default_rng(seed); im = Image.new("RGBA", (w * s, h * s)); d = ImageDraw.Draw(im)
    bx, by, tx, ty = w * .5, h, w * .5 + curva, h * .3
    for i in range(240):
        t = i / 239; x = bx + (tx - bx) * t ** 1.8; y = by + (ty - by) * t; r = 19 - 9 * t + (2.4 if i % 12 < 3 else 0)
        d.ellipse([(x - r) * s, (y - r) * s, (x + r) * s, (y + r) * s], fill=cor)
    for a, L, q in [(172, 1, .55), (150, 1.05, .5), (126, .95, .42), (100, .8, .3), (74, .85, .34), (48, 1, .45), (24, 1.05, .52), (4, 1, .6), (196, .78, .5), (-18, .78, .5)]:
        a = np.radians(a + rng.normal(0, 4)); L *= w * .47; pts = []
        for i in range(61):
            t = i / 60; pts.append((tx + np.cos(a) * L * t, ty - np.sin(a) * L * .8 * t + L * q * t ** 2.2))
        for i in range(1, 61):
            t = i / 60; (x0, y0), (x, y) = pts[i - 1], pts[i]
            d.line([x0 * s, y0 * s, x * s, y * s], fill=cor, width=int((7 * (1 - t) + 2) * s))
            if i % 2 == 0 and t > .1:
                n = np.hypot(x - x0, y - y0); ux, uy = (x - x0) / n, (y - y0) / n; f = 74 * np.sin(np.pi * (t * .86 + .1)) ** .8
                for l in (1, -1):   # cada folíolo é um triângulo fino caindo
                    ex, ey = x + ux * f * .75 - l * uy * f * .42, y + uy * f * .75 + l * ux * f * .42 + f * .22
                    d.polygon([((x - ux * 4) * s, (y - uy * 4) * s), ((x + ux * 4) * s, (y + uy * 4) * s), (ex * s, ey * s)], fill=cor)
    im.resize((w, h), 1).save(A / f"{nome}.png")
palmeira("palma-e", 620, 1500, "#24083f", 70, 1)
palmeira("palma-d", 560, 1250, "#24083f", -60, 4)

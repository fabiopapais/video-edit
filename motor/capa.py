"""Capa 1080x1920 no estilo do vídeo, com um quadro real do vídeo. O texto fica dentro do 3:4 central, que é o que a grade do perfil mostra."""
import glob, tempfile
from comum import *
import numpy as np
from PIL import Image

MODELO = ("face_landmarker.task", "https://storage.googleapis.com/mediapipe-models/face_landmarker/face_landmarker/float16/latest/face_landmarker.task")


def candidatas(p):
    with quieto(): return _candidatas(p)


def _candidatas(p):
    """Mede cada meio segundo: olhos abertos, rosto de frente, boca tranquila e nitidez. Só quadros que existem no vídeo."""
    f = p.comum / "capa-candidatas.json"
    if f.exists(): return ler(f)
    import cv2, depthkit as dk, mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    det = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=str(dk._model(*MODELO))), output_face_blendshapes=True, num_faces=1))
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(p.comum / "camera-hd.mp4"), "-vf", "fps=10,scale=540:960", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, check=True).stdout
    out = []
    for i, q in enumerate(np.frombuffer(raw, "u1").reshape(-1, 960, 540, 3)):
        r = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(q)))
        if not r.face_landmarks: continue
        b = {c.category_name: c.score for c in r.face_blendshapes[0]}; L = r.face_landmarks[0]
        lado = abs((L[1].x - L[234].x) - (L[454].x - L[1].x)) / max(1e-3, L[454].x - L[234].x)
        x0, x1, y0, y1 = (int(v) for v in (L[234].x * 540, L[454].x * 540, L[10].y * 960, L[152].y * 960))
        nit = float(cv2.Laplacian(cv2.cvtColor(q[max(0, y0):y1, max(0, x0):x1], cv2.COLOR_RGB2GRAY), cv2.CV_64F).var()) if x1 > x0 and y1 > y0 else 0
        olho = max(b["eyeBlinkLeft"], b["eyeBlinkRight"]); olhar = max(b[k] for k in b if k.startswith("eyeLook"))
        out.append({"t": round(i / 10, 2), "olho": olho, "lado": lado, "boca": b["jawOpen"], "sorriso": (b["mouthSmileLeft"] + b["mouthSmileRight"]) / 2, "olhar": olhar, "nitidez": nit})
    det.close()
    if not out: raise Erro("Não achei o rosto para a capa.")
    n = np.median([o["nitidez"] for o in out]) or 1
    for o in out:
        o["nota"] = round(-3 * max(0, o["olho"] - .15) - 1.5 * o["lado"] - 1.2 * max(0, o["boca"] - .08) - .8 * o["olhar"] + .8 * o["sorriso"] + .4 * min(1.5, o["nitidez"] / n), 3)
    esc = []
    for o in sorted(out, key=lambda o: -o["nota"]):
        if all(abs(o["t"] - e["t"]) > 1.5 for e in esc): esc.append(o)
        if len(esc) == 6: break
    gravar(f, esc)
    return esc


def folha_candidatas(p, saida):
    C = candidatas(p); s = Image.new("RGB", (6 * 270, 480))
    for i, c in enumerate(C):
        t = p.trab / "capa-q.png"; rodar(["ffmpeg", "-v", "error", "-y", "-ss", c["t"], "-i", p.comum / "camera-hd.mp4", "-frames:v", "1", "-vf", "scale=270:480", t]); s.paste(Image.open(t), (i * 270, 0)); t.unlink()
    s.save(saida, quality=88)
    return [c["t"] for c in C]


def _chrome():
    c = glob.glob(str(Path.home() / ".cache/hyperframes/chrome/chrome-headless-shell/*/*/chrome-headless-shell"))
    if not c: raise Erro("Não achei o navegador do render. Rode ./instalar.sh.")
    return sorted(c)[-1]


def fazer(p, saida, estilo=None):
    import construir, roteiro, base, marca
    estilo = estilo or p.estilo; E = dados_estilo(estilo); w = construir.preparar(p, estilo); T = construir.tema(estilo, p.desenho); R = roteiro.resolver(p)
    a = w / "composition/assets"; tmp = Path(tempfile.mkdtemp(dir=p.trab)); C = base.Cena(w, R, ler(p.comum / "rosto.json"), T); cp = R["capa"]
    peq, gra = cp.get("pequena", R["gancho"].get("pequena", "")), cp.get("grande", R["gancho"]["grande"]); apoio = cp.get("apoio", "")
    t = float(cp.get("tempo") or candidatas(p)[0]["t"])
    if not 0 <= t < R["ve"]: raise Erro("capa.tempo está fora do vídeo.")
    motor = E["motor"]; rec = motor != "classico"
    # o decodificador libvpx é o único que lê a transparência; -ss depois da entrada garante o quadro exato
    rodar(["ffmpeg", "-v", "error", "-y", *(["-c:v", "libvpx-vp9"] if rec else []), "-i", a / ("camera-alpha.webm" if rec else "camera-hd.mp4"), "-ss", f"{t:.3f}", "-frames:v", "1", "-pix_fmt", "rgba" if rec else "rgb24", tmp / "q.png"])
    topo = C.topo(max(0, t - .1), t + .1, 50); esc = base.esc; peso = getattr(T, "PESO", 800)
    def tx(s, y, z, st, cls=""): return f'<div class="{cls}" style="position:absolute;opacity:1;left:0;width:1080px;top:{y:.0f}px;font-size:{z}px;text-align:center;line-height:1.1;white-space:nowrap;{st}">{s}</div>'
    claro = motor == "heditor" and T.LOGO in ("claro", "cor")   # logo para fundo claro só se o desenho pedir
    logo = "" if C.marca == "sem" else f'<img src="assets/logo-horizontal{"" if claro else "-escuro"}.svg" style="position:absolute;z-index:9;top:1610px;left:350px;width:380px">'
    css = C.letra_css() + base.FONTES
    if motor == "classico":
        K = marca.cores(C.marca == "sem"); veu = marca.rgba(K["escura"], .96); g = gra; pz = min(230, int(960 / C.larg(g, 800))); _, z = C.cabe(peq, 940, 100, 50, 600, 1); _, z2 = C.cabe(apoio or " a", 940, 84, 40, 600, 1)
        dy = min(0, 760 - (topo + 620)) if topo + 620 > 960 else 0
        yy = 1560 - z - pz * 1.12 - (z2 * 1.1 if apoio else 0)
        corpo = (f'<img src="{tmp}/q.png" style="position:absolute;left:0;top:{dy:.0f}px;width:1080px"><div style="position:absolute;left:0;top:760px;width:1080px;height:1160px;background:linear-gradient(180deg,transparent,{veu} 40%)"></div>'
                 + tx(esc(peq), yy, z, f"font-weight:600;color:{K['claro']}") + tx(esc(g), yy + z, pz, f"font-weight:800;color:{K['realce']}") + (tx(esc(apoio), yy + z + pz * 1.08, z2, f"font-weight:600;color:{K['claro']}") if apoio else "") + logo); fundo = K["escura"]
    else:
        s = gra.upper() if getattr(T, "CAIXA", False) else gra; ital = getattr(T, "ITALICO", False)
        pz = min(290, int(980 / (C.larg(s, peso, ital) * 1.03))); _, z = C.cabe(peq or "a", 960, 108, 50, 800, 1); y0 = 290 if peq else 200
        base_txt = y0 + (z * 1.12 if peq else 60) + pz * .98; dy = base_txt - .10 * pz - topo   # o cabelo encosta na base da palavra
        pes = f'<img src="{tmp}/q.png" style="position:absolute;z-index:5;left:0;top:{dy:.0f}px;width:1080px">'
        _, za = C.cabe(apoio or "a", 940, 104, 50, 800, 1); desce = base.limpa(s) and any(c in "çgjpqyÇQ" for c in s)
        gz = f"z-index:{6 if desce else 4};line-height:1.25"
        if motor == "karaoke":
            fundo = "#5b2bff"; rep = esc(" ".join([gra.strip("?!.")] * 6)); css += ".x{}"
            corpo = "".join(tx(rep, 760 + i * 240, 250, f"font-weight:900;color:#4a1fe0;left:{-120 - i * 170}px;width:4000px;text-align:left") for i in range(4)) + (tx(esc(peq), y0, z, "font-weight:900;color:#ffe100;z-index:4") if peq else "") + tx(esc(s), y0 + (z * 1.0 if peq else 60), pz, f"font-weight:900;letter-spacing:-.02em;color:#ffe100;{gz}") + pes
            corpo += (f'<div style="position:absolute;z-index:8;left:0;width:1080px;top:1440px;text-align:center"><span style="display:inline-block;background:#120a24;color:#c6ff1a;font-size:{za}px;font-weight:900;line-height:1.1;padding:10px 40px 26px;transform:rotate(-2.5deg)">{esc(apoio)}</span></div>' if apoio else "") + logo
        else:
            f = T.FUNDOS[cp.get("clima", "destaque")][0]; css += __import__("palco").CSS + T.CSS + "#pe{top:1240px}"; fundo = T.CONTORNO if f[-4:] != ".jpg" else "#000"
            corpo = (f'<img src="assets/{f}" style="position:absolute;left:-60px;top:0;width:1200px;height:2130px;object-fit:cover">' if f[-4:] == ".jpg" else f'<div style="position:absolute;inset:0;background:{f}"></div>')
            corpo += (tx(esc(peq), y0, z, "z-index:4", "chapeu") if peq else "") + tx(f"<span>{esc(s)}</span>", y0 + (z * .98 if peq else 60), pz, gz, f"titulo {cp.get('clima', 'destaque')}") + pes.replace("<img ", '<img id="pessoa" ', 1) + '<div id="pe"></div>'
            corpo += (tx(esc(apoio), 1460, za, f"z-index:8;font-weight:800;color:#fff8f2;text-shadow:0 0 14px {T.CONTORNO},0 4px 0 {T.CONTORNO}") if apoio else "") + logo
    h = w / "composition/capa.html"
    h.write_text(f'<!doctype html><meta charset="utf-8"><style>*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:1080px;height:1920px;overflow:hidden}}{css}</style><body style="background:{fundo}"><div style="position:relative;width:1080px;height:1920px;overflow:hidden">{corpo}</div>')
    rodar([_chrome(), "--no-sandbox", "--hide-scrollbars", "--allow-file-access-from-files", "--window-size=1080,1920", "--virtual-time-budget=5000", f"--screenshot={tmp}/c.png", f"file://{h}"])
    Image.open(tmp / "c.png").convert("RGB").save(saida, quality=94, subsampling=0)
    import shutil; shutil.rmtree(tmp); h.unlink()
    return t

"""Demonstração sem vídeo: uma pessoa desenhada "fala" um texto pronto, e o estilo é montado de verdade em cima dela.
Serve para ver a marca aplicada, para as imagens do catálogo e para conferir o motor depois de uma mudança."""
import shutil, tempfile
from comum import *
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

FALA = "Seu café está sempre amargo? A culpa pode ser da água fervendo. Você só precisa de três coisas: água, moagem e tempo. Aqui na torrefação a gente ensina tudo. Me chama no direct."
CORTES = ["A culpa", "Você só", "Aqui na", "Me chama"]
ROTEIRO = {"titulo": "Demonstração", "gancho": {"pequena": "Seu café está", "grande": "amargo?"}, "virada_em": "fervendo", "fortes": ["amargo", "fervendo", "água", "moagem", "tempo", "direct"], "cenas": [
    {"de": "Seu café", "chapeu": "Seu café está", "palavras": [{"texto": "amargo?", "em": "amargo"}]},
    {"de": "A culpa pode", "clima": "alerta", "chapeu": "A culpa pode ser da água", "palavras": [{"texto": "fervendo"}]},
    {"de": "Você só precisa", "chapeu": "Três coisas", "itens": [{"texto": "Água", "icone": "droplets", "em": "água, moagem"}, {"texto": "Moagem", "icone": "coffee"}, {"texto": "Tempo", "icone": "timer"}]},
    {"de": "Aqui na torrefação", "marca": True},
    {"de": "Me chama", "clima": "destaque", "mensagem": {"texto": "Me chama no direct"}}], "final": {"frase": "Me chama no direct"}, "capa": {"apoio": "Três ajustes simples", "tempo": 1.0}}
TOPO, ROSTO = 560, (486, 860)


def pessoa():
    """Busto desenhado, sem rosto definido: (sala com a pessoa, só a pessoa)."""
    k = 2; W, H = 1080 * k, 1920 * k; im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); x, y = ROSTO[0] * k, ROSTO[1] * k
    pele, sombra, cabelo, roupa = "#c98f6b", "#b27a58", "#8a4b2a", "#2f6f73"
    d.ellipse([x - 88 * k, TOPO * k, x + 88 * k, (TOPO + 170) * k], fill=cabelo); d.ellipse([x - 226 * k, (TOPO + 70) * k, x + 226 * k, y + 190 * k], fill=cabelo)   # cabelo preso
    d.rounded_rectangle([x - 470 * k, y + 480 * k, x + 470 * k, H + 300 * k], 250 * k, fill=roupa)
    d.rounded_rectangle([x - 92 * k, y + 200 * k, x + 92 * k, y + 560 * k], 80 * k, fill=sombra); d.pieslice([x - 170 * k, y + 380 * k, x + 170 * k, y + 640 * k], 0, 180, fill=sombra)
    d.ellipse([x - 192 * k, y - 220 * k, x + 192 * k, y + 280 * k], fill=pele)
    d.chord([x - 206 * k, y - 236 * k, x + 206 * k, y + 60 * k], 200, 340, fill=cabelo)
    for s in (-1, 1): d.ellipse([x + s * 78 * k - 15 * k, y - 10 * k, x + s * 78 * k + 15 * k, y + 24 * k], fill="#2b211d"); d.arc([x + s * 78 * k - 40 * k, y - 66 * k, x + s * 78 * k + 40 * k, y - 10 * k], 205, 335, fill="#5a3220", width=9 * k)
    d.arc([x - 70 * k, y + 80 * k, x + 70 * k, y + 170 * k], 20, 160, fill="#8d4a3c", width=11 * k)
    so = im.resize((1080, 1920), Image.LANCZOS)
    g = np.linspace(0, 1, 1920)[:, None, None]; sala = Image.fromarray((np.array([198, 190, 178]) * (1 - g) + np.array([128, 116, 104]) * g).repeat(1080, 1).astype("u1")); s = ImageDraw.Draw(sala)
    s.rectangle([700, 250, 1010, 760], fill="#dfe7ea"); s.rectangle([846, 250, 862, 760], fill="#a99c8c"); s.rectangle([40, 620, 330, 640], fill="#7b6550")
    for i, c in enumerate(("#8c5a3c", "#51685a", "#b98b4e", "#5b5f70")): s.rectangle([64 + i * 58, 470 + i * 14, 108 + i * 58, 620], fill=c)
    sala = sala.filter(ImageFilter.GaussianBlur(9)); sala.paste(so, (0, 0), so); return sala, so


def projeto(d, estilo, marca):
    """Projeto completo em 'd', como se o corte já tivesse sido feito."""
    c = d / "trabalho/comum"; c.mkdir(parents=True); (d / "fotos").mkdir(); ws = FALA.split(); W, t = [], .1
    for w in ws:
        W.append({"word": w, "start": round(t, 3), "end": round(t + .32, 3), "p": .95}); t += .38 + (.8 if w[-1] in ".?" else 0)
    dur = round(int((t + .2) * FPS) / FPS, 4); emendas = [0.0]
    for x in CORTES:
        i = next(i for i in range(len(ws)) if " ".join(ws[i:i + len(x.split())]) == x); emendas.append(round(int((W[i]["start"] - .06) * FPS) / FPS, 4))
    gravar(d / "pedido.json", {"estilo": estilo, **({"marca": marca} if marca else {}), "musica": "sem", "sha256": ""})
    for f in (d / "palavras.json", d / "trabalho/palavras-asr.json"): gravar(f, W)
    gravar(d / "roteiro.json", ROTEIRO); gravar(c / "corte-medido.json", {"duracao": dur, "quadros": round(dur * FPS), "original_s": dur, "emendas": emendas, "trechos": [], "pausas_longas": []})
    gravar(c / "rosto.json", {"faces": [{"t": round(i * .2, 1), "x": ROSTO[0] / 1080, "y": ROSTO[1] / 1920} for i in range(int(dur * 5) + 1)], "topo": [TOPO] * (int(dur * 5) + 1), "passo": .2})
    com, so = pessoa(); com.save(c / "com.png"); so.save(c / "so.png")
    laco = lambda f, *o: rodar(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", FPS, "-i", c / f, "-t", dur, *o])
    laco("com.png", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", c / "camera-hd.mp4"); shutil.copy(c / "camera-hd.mp4", c / "camera-src.mp4")
    laco("so.png", "-c:v", "libvpx-vp9", "-deadline", "realtime", "-cpu-used", "8", "-crf", "20", "-b:v", "0", "-pix_fmt", "yuva420p", "-auto-alt-ref", "0", c / "camera-alpha.webm")
    rodar(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"anoisesrc=a=0.01:r={SR}:d={dur}", "-ac", "1", c / "voice-raw.wav"])
    return Projeto(str(d))


def gerar(estilo, marca=None, amostra=False):
    """Folha com a capa, três momentos e o encerramento. Devolve o caminho da imagem."""
    import capa, cli, construir, roteiro
    confere_marca(marca, estilo); d = Path(tempfile.mkdtemp(prefix="demonstracao."))
    try:
        p = projeto(d / "p", estilo, marca); w = construir.preparar(p); construir.montar(w); shutil.copy(p.comum / "voice-raw.wav", w / "composition/assets/master.wav"); dur = ler(w / "plan.json")["duration"]
        cli.exige(cli.heditor("lint", w), "A conferência da página"); C = roteiro.resolver(p)["cenas"]
        ts = [round(x, 2) for x in (C[1]["palavras"][0]["t"] + .5, C[2]["itens"][-1]["t"] + .35, (C[3]["marca"] or C[3]["t0"]) + 1.2, dur - .4)]   # palavra grande, lista, logo, fim
        cli._quadros(p, w, ts, d / "q"); capa.fazer(p, d / "capa.jpg"); fs = [d / "capa.jpg", *(d / "q" / f"{t:06.2f}.jpg" for t in ts)]
        o = Image.new("RGB", (364 * len(fs) - 4, 640), "#ffffff")
        for i, f in enumerate(fs): o.paste(Image.open(f).convert("RGB").resize((360, 640), Image.LANCZOS), (364 * i, 0))
        s = (ESTILOS / estilo / "amostra.jpg") if amostra else VIDEOS / "demonstracao" / f"{estilo}{'-sem-marca' if marca == 'sem' else ''}.jpg"
        s.parent.mkdir(parents=True, exist_ok=True); o.save(s, quality=88); return s
    finally: shutil.rmtree(d, ignore_errors=True)

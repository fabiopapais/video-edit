"""Litoral neon: pôr do sol, palmeiras e placas acesas. Clima de jogo de mundo aberto, sem nada de nenhuma franquia."""
ID, PESO, ITALICO, CAIXA = "litoral", 900, True, False
CONTORNO, PILULA = "#2a0838", ("#2a0838", "#ffd24a")
FUNDOS = {"normal": ["ceu-poente.jpg", "ceu-dia.jpg"], "alerta": ["ceu-noite.jpg"], "destaque": ["ceu-poente.jpg"]}
LOGO_PLACA, CARTAO_ENTRA, SOM_ITEM = "logo-horizontal.svg", "y:44", "pop"
CSS = """
#bg{background:#260a45}
#pessoa{filter:saturate(1.08) contrast(1.03)}
.chapeu{color:#fff;-webkit-text-stroke:11px #3a0d52;paint-order:stroke fill;font-weight:800;text-shadow:0 0 5px #3a0d52,0 4px 0 #3a0d52,0 0 22px rgba(58,13,82,.9)}
.titulo{font-style:italic;font-weight:900;filter:drop-shadow(0 0 3px #3a0d52) drop-shadow(0 0 2px #3a0d52) drop-shadow(0 7px 0 #3a0d52)}
.titulo span{background:linear-gradient(180deg,#fff3b0 24%,#ffc64a 44%,#ff5f9e 66%,#c931b8 84%);-webkit-background-clip:text;background-clip:text;color:transparent}
.palma{position:absolute;z-index:2;transform-origin:50% 100%}.palma img{display:block}
.cartao{background:#2a0838;color:#fff;border:5px solid #ff5fb0;border-radius:26px;box-shadow:0 0 26px rgba(255,95,176,.75)}
.cartao svg{color:#ffd24a}.cartao.k1{border-color:#40e8dc;box-shadow:0 0 26px rgba(64,232,220,.7)}.cartao.k2{border-color:#ffc64a;box-shadow:0 0 26px rgba(255,198,74,.7)}
.cartao.off{border-color:#8a6a9c!important;box-shadow:none!important;color:#d9c8e4}.cartao.off svg{color:#a88bb8}
.cartao.nao{border-color:#ff4b5c;background:#4a0618}.cartao.nao svg{color:#ff8a94}.cartao.ok svg{color:#40e8dc}
.placa{background:#fff8f2;border:6px solid #ff5fb0;border-radius:28px;box-shadow:0 0 30px rgba(255,95,176,.8)}
.msg{background:#fff8ec;color:#3a0d52;border-radius:36px;box-shadow:0 10px 0 rgba(58,13,82,.55)}.msg svg{color:#e0317f}
#pe{background:linear-gradient(180deg,rgba(38,10,69,0),rgba(38,10,69,.42) 30%,rgba(38,10,69,.58) 60%,#260a45 100%)}
"""


def troca(r, novo, t, clima):
    lado = 1160 if r.n % 2 else -1160
    r.ft(f"#{novo}", f"x:{lado}", "x:0", t, .3); r.som("whoosh", t - .05, -13, .4)


def enfeites(r):
    for i, (img, x, y, g) in enumerate([("palma-e.png", -290, 520, 1.4), ("palma-d.png", 740, 640, -1.6)]):
        r.html.append(f'<div class="palma" id="pm{i}" style="left:{x}px;top:{y}px"><img src="assets/{img}" alt=""></div>')
        r.js.append(f'tl.fromTo("#pm{i}",{{rotation:{-g}}},{{rotation:{g},duration:2.4,ease:"sine.inOut",repeat:{int(r.ve // 2.4)},yoyo:true}},0);')


def final(r, frase, perfil):
    for s, t in (("#f1", .1), ("#f2", 1.0), ("#f3", 1.4)): r.entra(s, r.ve + t, "y:40", .45, "back.out(1.3)")
    r.som("magic_sparkle", r.ve + .3, -14, .9)
    _, px = r.cabe(r.R["final"]["frase"], 920, 80, 40, 800, 1)
    return ('<img class="f" src="assets/ceu-poente.jpg" alt=""><img src="assets/palma-e.png" alt="" style="position:absolute;left:-290px;top:520px"><img src="assets/palma-d.png" alt="" style="position:absolute;left:740px;top:640px">'
            f'<div class="c" id="f1" style="top:430px;left:130px;width:820px;padding:56px 0 48px;background:#fff8f2;border:6px solid #ff5fb0;border-radius:40px;box-shadow:0 0 44px rgba(255,95,176,.85)"><img src="assets/logo-central.svg" alt="{r.alt}" style="width:640px"></div>'
            f'<div class="c" id="f2" style="top:1010px;font-size:{px}px;font-weight:800;color:#fff;-webkit-text-stroke:12px #3a0d52;paint-order:stroke fill;text-shadow:0 0 5px #3a0d52,0 5px 0 #3a0d52,0 0 26px #3a0d52">{frase}</div>'
            f'<div class="c" id="f3" style="top:1160px"><span style="display:inline-block;padding:20px 54px 26px;border-radius:999px;background:#ffd24a;color:#2a0838;font-size:50px;font-weight:700;letter-spacing:.03em">{perfil}</span></div>')

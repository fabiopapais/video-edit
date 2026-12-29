"""Suspense bem-humorado: mural de detetive, fichas de papel com alfinete, luz que acende na resposta."""
ID, PESO, ITALICO, CAIXA = "suspense", 900, False, False
CONTORNO, PILULA = "#0a121a", ("#1b2229", "#ffc247")
MUSICA_DB = -18.0
FUNDOS = {"normal": ["parede-noite.jpg"], "alerta": ["parede-alerta.jpg"], "destaque": ["parede-luz.jpg"]}
LOGO_PLACA, CARTAO_ENTRA, SOM_ITEM = "logo-descricao.svg", "scale:1.5,rotation:7", "page_turn"
CSS = """
#bg{background:#0b1620}
.chapeu{color:#f6ecd8;-webkit-text-stroke:10px #1a1006;paint-order:stroke fill;font-weight:800;text-shadow:0 0 5px #1a1006,0 2px 4px #1a1006,0 0 20px rgba(20,12,6,.95)}
.titulo{font-weight:900;letter-spacing:-.02em;color:#ffc247;filter:drop-shadow(0 6px 0 rgba(5,11,17,.75))}
.titulo.destaque{color:#fff8ec;-webkit-text-stroke:14px #1a1006;paint-order:stroke fill}
.cartao{top:392px;height:166px;background:#f6ecd8;color:#1b2229;font-weight:800;box-shadow:0 14px 26px rgba(0,0,0,.42);border-radius:3px}
.cartao svg{color:#2d5468;width:64px;height:64px}
.cartao:before{content:"";position:absolute;left:50%;top:-13px;width:26px;height:26px;margin-left:-13px;border-radius:50%;background:#e4482d;box-shadow:3px 5px 5px rgba(0,0,0,.4)}
.cartao.off{background:#22384a;color:#9fb2bd;box-shadow:none}.cartao.off:before{display:none}.cartao.off svg{color:#6e8796}
.cartao.nao svg{color:#e4482d}.cartao.ok svg{color:#2c7a4b}
.placa{background:#fff8f2;box-shadow:0 14px 26px rgba(0,0,0,.42);border-radius:4px}
.msg{background:#fff8f2;color:#1b2229;box-shadow:0 14px 26px rgba(0,0,0,.42);border-radius:4px}
#pe{background:linear-gradient(180deg,rgba(6,12,18,0),rgba(6,12,18,.5) 35%,rgba(6,12,18,.85))}
"""


def troca(r, novo, t, clima):
    r.som({"normal": "whoosh", "alerta": "bass_impact", "destaque": "lightbulb_ding"}[clima], t, {"normal": -15, "alerta": -9, "destaque": -14}[clima], .5)
    if clima == "destaque":
        r.ft(f"#{novo}", "opacity:0", "opacity:1", t, .25)


def final(r, frase, perfil):
    r.ft("#pasta", "y:1700,rotation:4", "y:0,rotation:0", r.ve - .1, .55)
    r.entra("#f2", r.ve + .6, "y:30", .3); r.entra("#f3", r.ve + .9, "y:30", .3); r.entra("#f4", r.ve + 1.4, "scale:1.8", .15, "power4.in")
    r.som("page_turn", r.ve - .05, -10, .5); r.som("stamp", r.ve + 1.5, -8, .5)
    ex = r.R["final"]["extra"] or "Caso resolvido"; _, px = r.cabe(r.R["final"]["frase"], 780, 78, 40, 900, 1)
    return ('<div style="position:absolute;inset:0;background:#e9a83c"></div><div id="pasta" style="position:absolute;inset:0">'
            '<div style="position:absolute;left:90px;top:292px;width:420px;height:80px;border-radius:18px 18px 0 0;background:#fff8f2"></div>'
            '<div style="position:absolute;left:90px;top:350px;width:900px;height:1050px;background:#fff8f2;border-radius:6px;box-shadow:0 30px 60px rgba(70,35,0,.35)"></div>'
            f'<img src="assets/logo-central.svg" alt="{r.alt}" style="position:absolute;left:220px;top:450px;width:640px">'
            f'<div class="c" id="f2" style="top:930px;font-size:{px}px;font-weight:900;color:#1b2229">{frase}</div>'
            f'<div class="c" id="f3" style="top:1060px"><span style="display:inline-block;padding:18px 48px 24px;border-radius:10px;background:#1b2229;color:#fff8f2;font-size:50px;font-weight:700">{perfil}</span></div></div>'
            f'<div class="c" id="f4" style="top:1230px"><span style="display:inline-block;transform:rotate(-6deg);padding:12px 36px 22px;border:8px solid #e4482d;border-radius:16px;color:#e4482d;background:rgba(246,236,216,.94);font-size:66px;font-weight:900">{ex}</span></div>')

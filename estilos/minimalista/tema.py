"""Minimalista: papel branco, tinta preta e um só vermelho, usado onde importa. Não tem nada da marca."""
ID, PESO, ITALICO, CAIXA = "minimalista", 900, False, False
CONTORNO, PILULA = "#111111", ("#ffffff", "#d92b0b")
FUNDOS = {"normal": ["#f1f1ee"], "alerta": ["#111111"], "destaque": ["#d92b0b"]}
LOGO_PLACA, CARTAO_ENTRA, SOM_ITEM = "logo-horizontal.svg", "x:-36", "click"
CSS = """
#bg{background:#f1f1ee}
.chapeu{color:#111;font-weight:500;letter-spacing:-.03em}.chapeu.alerta,.chapeu.destaque{color:#fff}
.titulo{color:#111;font-weight:900;letter-spacing:-.05em}.titulo.alerta,.titulo.destaque{color:#fff}
.cartao{background:none;color:#111;align-items:flex-start;padding:0 0 0 22px;border-left:8px solid #111;font-weight:700;letter-spacing:-.03em;text-align:left}
.cartao svg{color:#111}.cartao.off{color:#b4b4ae;border-color:#d8d8d3}.cartao.off svg{color:#b4b4ae}
.cartao.nao{color:#d92b0b;border-color:#d92b0b}.cartao.nao svg{color:#d92b0b}
.msg{background:#fff;color:#111;border-radius:0;letter-spacing:-.03em}.msg svg{color:#d92b0b}
#pe{background:linear-gradient(180deg,rgba(17,17,17,0) 0,rgba(17,17,17,.5) 45%,rgba(17,17,17,.75))}
"""


def troca(r, novo, t, clima):
    """O fundo novo desce reto, como uma folha: chega primeiro atrás das letras, que mudam de cor com ele."""
    r.ft(f"#{novo}", 'clipPath:"inset(0% 0% 100% 0%)"', 'clipPath:"inset(0% 0% 0% 0%)"', t, .16, "power3.out")
    r.js.append(f'tl.set(".chapeu",{{color:"{"#111111" if clima == "normal" else "#ffffff"}"}},{t + .03:.3f});')   # a frase de cima pode continuar na tela quando o fundo muda
    r.som("swipe", t - .04, -15, .3)


def final(r, frase, perfil):
    """Folha branca, a frase alinhada à esquerda e o ponto vermelho."""
    s, px = r.cabe(r.R["final"]["frase"].rstrip(".!"), 900, 210, 150, 900)
    r.entra("#f1", r.ve + .1, "x:-60", .45); r.entra("#f2", r.ve + .55, "scale:0", .3, "back.out(2)"); r.som("pop", r.ve + .55, -12, .2)
    ex = r.R["final"]["extra"] or ""; r.entra("#f3", r.ve + .9, "y:24", .4)
    return ('<div style="position:absolute;inset:0;background:#f1f1ee"></div>'
            f'<div class="c" id="f1" style="left:90px;width:960px;top:700px;text-align:left;color:#111;font-size:{px}px;font-weight:900;line-height:.98;letter-spacing:-.05em">{s}</div>'
            '<div class="c" id="f2" style="left:90px;width:84px;height:84px;top:1160px;border-radius:50%;background:#d92b0b"></div>'
            f'<div class="c" id="f3" style="left:90px;width:900px;top:1290px;text-align:left;color:#111;font-size:54px;font-weight:500;letter-spacing:-.03em">{ex}</div>')

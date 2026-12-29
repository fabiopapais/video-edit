"""Marca viva: as cores da marca em blocos cheios, palavras atrás da cabeça e o ambiente real ao fundo."""
from marca import cores, rgba
C = cores()
ID, PESO, ITALICO, CAIXA = "marca-viva", 800, False, False
CONTORNO, PILULA = C["escura"], (C["escura"], C["realce"])
CAMERA_REAL, MUSICA_DB = True, -19.0
FUNDOS = {"normal": [rgba(C["escura"], .42)], "alerta": [C["destaque"]], "destaque": [C["principal"]]}
LOGO_PLACA, CARTAO_ENTRA, SOM_ITEM = "logo-horizontal.svg", "y:40", "pop"
CSS = f"""
#bg{{background:{C['escura']}}}
.chapeu{{color:{C['claro']};font-weight:700;text-shadow:0 0 18px {rgba(C['escura'], .75)}}}
.chapeu.alerta{{color:{C['sobre_destaque']};text-shadow:none}}.chapeu.destaque{{color:{C['sobre_principal']}}}
.titulo{{font-weight:800;letter-spacing:-.02em;color:{C['claro']}}}.titulo.alerta{{color:{C['sobre_destaque']}}}.titulo.destaque{{color:{C['sobre_principal']}}}
.cartao{{background:{C['claro']};color:{C['forte']};border-radius:0 60px 0 0}}.cartao svg{{color:{C['icone']}}}
.cartao.off{{background:{rgba(C['escura'], .92)};color:{C['claro']}}}.cartao.off svg{{color:{C['suave']}}}
.cartao.nao{{background:{C['destaque']};color:{C['sobre_destaque']}}}.cartao.nao svg{{color:{C['sobre_destaque']}}}
.placa{{left:0;width:900px;background:{C['claro']};border-radius:0 72px 0 0}}
.msg{{background:{C['claro']};color:{C['escura']};border-radius:0 60px 0 0}}.msg svg{{color:{C['icone']}}}
#pe{{background:linear-gradient(180deg,{rgba(C['escura'], 0)},{rgba(C['escura'], .5)} 45%,{rgba(C['escura'], .8)})}}
"""


def troca(r, novo, t, clima):
    if clima == "normal":
        r.js.append(f'tl.set("#{novo}",{{opacity:1}},{t:.3f});'); return
    r.ft(f"#{novo}", 'clipPath:"circle(0% at 45% 48%)"', 'clipPath:"circle(125% at 45% 48%)"', t, .32, "power2.out"); r.som("whoosh", t - .06, -12, .4)


def final(r, frase, perfil):
    r.entra("#f2", r.ve + r.t_final, "y:24", .45); r.entra("#f3", r.ve + r.t_final + .3, "y:24", .45); r.som("magic_sparkle", r.ve + .5, -14, .9)
    return (f'<div style="position:absolute;inset:0;background:{C["claro"]}"></div>{r.logo_final(3)}'
            f'<div class="c" id="f2" style="top:1140px;color:{C["forte"]};font-size:58px;font-weight:600">{frase}</div>'
            f'<div class="c" id="f3" style="top:1250px"><span style="display:inline-block;padding:22px 52px 26px;border-radius:999px;background:{C["escura"]};color:{C["claro"]};font-size:46px;font-weight:600;letter-spacing:.04em">{perfil}</span></div>')

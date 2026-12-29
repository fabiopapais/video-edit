"""Lousa de aula (heditor): quadro verde com moldura de madeira; tudo é escrito a giz enquanto a pessoa explica."""
from pathlib import Path
from tela import Tela


class Lousa(Tela):
    ID = "lousa-de-aula"
    C = {"lousa": "#1d2f27", "lousa2": "#2a4337", "madeira": "#7a5634", "madeira2": "#4a321d", "parede": "#191a16", "giz": "#f1eee3", "amarelo": "#f4dc72", "azul": "#9fd2ee", "rosa": "#f2a7bd", "tinta": "#13221b"}
    COMPLETA = {"lousa": "escura", "lousa2": "escura2", "amarelo": "destaque_claro", "azul": "suave", "tinta": "escura"}
    FONTES = {"Caveat": "Caveat-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Caveat", 700, 92), ("Caveat", 700, 104), ("Caveat", 700, 230), ("Caveat", 700, 108), ("Caveat", 700, 150)
    LEGENDA = {"caixa": (90, 1398, 900, 140), "letra": ("Caveat", 700, 82), "grupo": (4, 24), "ativa": {"color": "#13221b", "backgroundColor": "#f6dd6a"}, "dita": {"color": "#f1eee3", "backgroundColor": "rgba(246,221,106,0)"}}
    ONDE = {"fala": {"cam": (230, 690, 620, 620), "titulo": (90, 290, 900, 110), "quadro": (90, 420, 900, 240)}, "lista": {"cam": (640, 300, 340, 440), "titulo": (90, 300, 500, 230), "quadro": (90, 780, 900, 560)}, "so": {"cam": (130, 420, 820, 890), "titulo": (90, 290, 900, 110), "quadro": (90, 780, 900, 560)}}
    DUAS_LINHAS = True; VAO = 14; FOLGA = {"titulo": 0, "item": 270, "palavra": 120, "msg": 260}
    SONS = {"item": ("pen_write", -13, .5), "palavra": ("pen_write", -11, .6), "golpe": ("pen_write", -8, .7), "logo": ("pen_write", -14, .5), "troca": ("swipe", -20, .3), "errado": ("pen_write", -13, .5)}

    @property
    def CSS(self):
        C = self.C
        return f"""
#bg{{background:linear-gradient(90deg,{C['parede']},#26261f 50%,{C['parede']})}}
.quadro{{position:absolute;left:20px;top:226px;width:1040px;height:1344px;border:26px solid;border-color:{C['madeira']} {C['madeira2']} {C['madeira2']} {C['madeira']};border-radius:8px;background:radial-gradient(ellipse at 30% 25%,{C['lousa2']} 0%,transparent 55%),radial-gradient(ellipse at 75% 80%,{C['lousa2']}bb 0%,transparent 50%),{C['lousa']};box-shadow:0 30px 70px rgba(0,0,0,.7),inset 0 0 60px rgba(0,0,0,.45)}}
.calha{{position:absolute;left:0;top:1562px;width:1080px;height:34px;background:linear-gradient({C['madeira']},{C['madeira2']});border-radius:4px}}.calha i{{position:absolute;top:-14px;height:16px;border-radius:7px}}
.risca{{position:absolute;left:90px;width:900px;top:1378px;border-top:4px dashed {C['giz']}55}}
#frame{{border:12px solid {C['madeira2']};box-shadow:0 16px 40px rgba(0,0,0,.55)}}
.titulo,.item,.palavra{{color:{C['giz']};text-shadow:0 0 2px {C['giz']}66}}.titulo span{{border-bottom:6px solid {C['amarelo']};border-radius:0 0 60px 4px;padding-bottom:4px}}.titulo.alerta span{{border-color:{C['rosa']}}}
.item{{gap:34px;padding-left:16px}}.item .ic{{width:92px;height:92px;stroke-width:1.7;color:{C['azul']}}}.item.n1 .ic{{color:{C['rosa']}}}.item.n2 .ic{{color:{C['amarelo']}}}
.item .num{{flex:none;width:92px;height:92px;position:relative;text-align:center;line-height:88px;font-style:normal}}.item .num svg,.palavra svg{{position:absolute;inset:0;width:100%;height:100%;overflow:visible}}
.palavra b{{position:relative;color:{C['amarelo']};padding:0 .2em}}.palavra.alerta b{{color:{C['rosa']}}}.palavra svg{{inset:-6% -4%;width:108%;height:112%}}
.msg{{color:{C['tinta']};background:{C['amarelo']};border-radius:26px 34px 22px 38px}}
.cap .w{{color:{C['giz']};padding:0 10px;margin:0;border-radius:12px 16px 10px 18px}}
#fim{{background:{C['parede']};color:{C['giz']}}}#fim .quadro,#fim .calha{{opacity:1;left:20px;width:1040px}}#fim .calha{{left:0;width:1080px}}#f-frase span{{border-bottom:8px solid {C['amarelo']};border-radius:0 0 90px 6px}}#f-perfil span{{background:{C['amarelo']};color:{C['tinta']};border-radius:26px 34px 22px 38px;font-size:72px;padding:10px 56px 18px}}
"""

    def cenario(self):
        gizes = "".join(f'<i style="left:{x}px;width:{w}px;background:{c}"></i>' for x, w, c in ((140, 90, self.C["giz"]), (260, 66, self.C["amarelo"]), (350, 74, self.C["azul"]), (800, 150, "#3b3f3a")))
        self.lousa = f'<div class="quadro"></div><div class="calha">{gizes}</div>'; return self.lousa + '<div class="risca"></div>'

    def fundo_fim(self): return self.lousa
    def alto_item(self, n): return 175

    def html_item(self, it, m, ic):
        return f'<i class="num"><svg viewBox="0 0 100 100"><path class="volta" d="M58 6 C20 2 2 34 6 58 C12 96 62 104 86 74 C104 44 84 6 44 8" fill="none" stroke="{self.C["amarelo"]}" stroke-width="5" stroke-linecap="round"/></svg>{m + 1}</i>{super().html_item(it, m, ic)}'

    def html_palavra(self, x):
        cor = self.C["amarelo"]; return f'<b><svg viewBox="0 0 100 100" preserveAspectRatio="none"><path class="volta" vector-effect="non-scaling-stroke" d="M62 3 C22 -3 0 24 2 52 C5 92 60 106 88 84 C108 62 98 8 48 6" fill="none" stroke="{cor}" stroke-width="7" stroke-linecap="round"/></svg>{self.tx("palavra", x["texto"])}</b>'

    def escreve(self, i, t, d):   # aparece da esquerda para a direita, como quem escreve
        self.FT(i, "opacity:1,clipPath:'inset(-20% 104% -20% -4%)'", "opacity:1,clipPath:'inset(-20% -6% -20% -4%)'", t, d, "power1.inOut")
    def entra_titulo(self, i, t): self.escreve(i, t - .04, .4)
    def entra_item(self, i, t, m, it): self.escreve(i, t - .12, .45)
    def entra_palavra(self, i, t, golpe, clima): self.escreve(i, t - .1, .32); self.desenha(f"{i} .volta", t + .1, .28, 2600)


def build(track, drop): return Lousa(Path(__file__).resolve().parent).monta(track, drop)

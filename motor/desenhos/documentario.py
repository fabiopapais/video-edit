"""Documentário (heditor): faixa de cinema, títulos em itálico dourado, legenda sublinhada e aproximação lenta."""
from pathlib import Path
from tela import Tela


class Documentario(Tela):
    ID = "documentario"
    C = {"preto": "#000000", "ouro": "#e2b866", "ouro2": "#f7d993", "marfim": "#f6efe1", "apagado": "#cdc6b9", "alerta": "#e58a72"}
    COMPLETA = {"ouro": "destaque_claro", "ouro2": "destaque_claro", "marfim": "claro", "apagado": "suave"}
    FONTES = {"Playfair": "PlayfairDisplay-Italic-VF.ttf", "Fraunces": "Fraunces-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Fraunces", 500, 58), ("Playfair", 500, 84), ("Playfair", 500, 170), ("Playfair", 500, 100), ("Playfair", 500, 124)
    LEGENDA = {"caixa": (70, 1320, 940, 220), "letra": ("Fraunces", 430, 66), "grupo": (7, 34), "ativa": {"color": "#ffffff", "borderBottomColor": "#e2b866"}, "dita": {"color": "#e8e2d6", "borderBottomColor": "rgba(226,184,102,0)"}}
    ONDE = {"fala": {"cam": (0, 590, 1080, 700), "titulo": (70, 290, 940, 90), "quadro": (70, 380, 940, 200)}, "lista": {"cam": (560, 420, 520, 870), "titulo": (70, 290, 940, 100), "quadro": (70, 440, 440, 830)}, "so": {"cam": (0, 420, 1080, 870), "titulo": (70, 290, 940, 100), "quadro": (70, 440, 440, 830)}}
    VAO = 0; ROSTO_ALTURA = .46; FOLGA = {"titulo": 0, "item": 40, "palavra": 0, "msg": 210}
    SONS = {"item": ("pen_write", -17, .4), "palavra": ("page_turn", -17, .5), "golpe": ("cymbal_swell", -14, 1.2), "troca": None, "logo": ("page_turn", -18, .5), "msg": ("page_turn", -17, .5), "errado": ("pen_write", -17, .4)}

    @property
    def CSS(self):
        C = self.C
        return f"""
#bg{{background:{C['preto']}}}#frame video{{filter:sepia(.28) saturate(.82) contrast(1.06) brightness(.97)}}#border{{background:radial-gradient(ellipse at 50% 45%,transparent 52%,rgba(0,0,0,.6));box-shadow:inset 0 3px 0 {C['ouro']}55,inset 0 -3px 0 {C['ouro']}55}}
.titulo{{justify-content:center;color:{C['ouro']};gap:26px}}.titulo:before,.titulo:after{{content:"";height:2px;flex:1;max-width:90px;background:{C['ouro']}}}
.item{{color:{C['marfim']};border-top:2px solid {C['ouro']}66;padding-left:4px}}.item .ic{{position:absolute;right:14px;top:18px;width:44px;height:44px;color:{C['ouro']};stroke-width:1.5}}.item.nao{{color:{C['alerta']}}}
.palavra b{{color:{C['marfim']};letter-spacing:-.02em;padding-bottom:.08em}}.palavra.destaque b{{color:{C['ouro2']}}}.palavra.alerta b{{color:{C['alerta']}}}
.msg{{color:{C['marfim']};border-top:2px solid {C['ouro']};border-bottom:2px solid {C['ouro']}}}.msg .ic{{color:{C['ouro']};stroke-width:1.4}}
.cap{{word-spacing:0;text-wrap:balance;line-height:1.28}}.cap .w{{color:{C['apagado']};border-bottom:5px solid rgba(226,184,102,0);margin:0 .02em}}
#fim{{background:{C['preto']};color:{C['marfim']}}}#f-perfil span{{border:3px solid {C['ouro']};color:{C['ouro2']};font-family:Fraunces}}#fim .regua{{left:390px;width:300px;height:3px;background:{C['ouro']};opacity:1}}
"""

    def fundo_fim(self): return "".join(f'<div class="regua" style="top:{y}px"></div>' for y in ((900,) if self.tem_marca else (770, 1030)))
    def alto_item(self, n): return 200
    def cena(self, k, s): self.FT("#cam-breath", "scale:1", "scale:1.035", s["t0"], round(max(.3, s["t1"] - s["t0"]), 3), "sine.inOut")   # aproximação lenta
    def entra_titulo(self, i, t): self.FT(i, "opacity:0", "opacity:1", t, .5, "sine.out")
    def entra_item(self, i, t, m, it): self.FT(i, "opacity:0,x:-18", "opacity:1,x:0", t - .08, .45, "sine.out")
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, "opacity:0,filter:'blur(14px)'", "opacity:1,filter:'blur(0px)'", t - .12, .4, "sine.out")


def build(track, drop): return Documentario(Path(__file__).resolve().parent).monta(track, drop)

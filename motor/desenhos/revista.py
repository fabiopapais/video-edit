"""Revista (heditor): páginas escuras, palavra enorme no alto, linha em itálico e a pessoa em uma janela arredondada."""
from pathlib import Path
from tela import Tela


class Revista(Tela):
    ID = "revista"
    C = {"pagina": "#17171b", "pagina2": "#24242a", "claro": "#f3efe6", "serifa": "#d9d4c7", "lilas": "#cdbcff", "menta": "#bff5d8", "pessego": "#ffd2bd", "luz": "#c6ff3d", "tinta": "#111111"}
    COMPLETA = {"pagina": "escura", "pagina2": "escura2", "claro": "claro", "luz": "destaque_claro", "lilas": "suave"}
    FONTES = {"Bebas": "BebasNeue-Regular.ttf", "Playfair": "PlayfairDisplay-Italic-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Playfair", 500, 76), ("Geist", 800, 66), ("Bebas", 400, 320), ("Bebas", 400, 130), ("Bebas", 400, 190)
    LEGENDA = {"caixa": (90, 1400, 900, 140), "letra": ("Geist", 800, 70), "grupo": (3, 20), "ativa": {"color": "#c6ff3d"}, "dita": {"color": "#ffffff"}}
    ONDE = {"fala": {"cam": (90, 710, 900, 640), "titulo": (90, 290, 900, 110), "quadro": (90, 410, 900, 280)}, "lista": {"cam": (620, 300, 370, 1050), "titulo": (90, 300, 490, 230), "quadro": (90, 560, 490, 790)}, "so": {"cam": (90, 430, 900, 920), "titulo": (90, 290, 900, 110), "quadro": (90, 560, 490, 790)}}
    CAIXA_ALTA = ("palavra", "msg", "frase"); DUAS_LINHAS = True; VAO = 34; CABECA = .5; FOLGA = {"titulo": 0, "item": 190, "palavra": 10, "msg": 260}
    SONS = {"item": ("swipe", -16, .3), "palavra": ("page_turn", -13, .5), "golpe": ("page_turn", -8, .6), "troca": ("page_turn", -16, .5)}

    @property
    def CSS(self):
        C = self.C
        return f"""
#bg{{background:radial-gradient(ellipse at 25% 20%,{C['pagina2']},transparent 60%),{C['pagina']}}}#cenario i{{position:absolute;background:{C['claro']}22}}
#frame{{border-radius:44px;box-shadow:0 26px 60px rgba(0,0,0,.5)}}
.titulo{{color:{C['serifa']}}}.titulo.alerta{{color:{C['pessego']}}}
.item{{gap:20px;padding-left:36px;border-radius:32px;background:{C['lilas']};color:{C['tinta']};letter-spacing:-.03em}}.item.n1{{background:{C['menta']}}}.item.n2{{background:{C['pessego']}}}.item.n3{{background:{C['claro']}}}.item .ic{{width:76px;height:76px;stroke-width:1.9}}.item.nao span{{text-decoration:line-through}}
.palavra{{justify-content:flex-start}}.palavra b{{color:{C['claro']};letter-spacing:-.01em;line-height:.9;padding-top:.09em}}.palavra.destaque b{{color:{C['luz']}}}.palavra.alerta b{{color:{C['pessego']}}}
.msg{{background:{C['luz']};color:{C['tinta']};border-radius:40px;padding-top:.08em}}.logo img{{object-position:0 50%}}
.cap{{text-shadow:0 3px 14px rgba(0,0,0,.5);letter-spacing:-.03em}}
#fim{{background:radial-gradient(ellipse at 25% 20%,{C['pagina2']},transparent 60%),{C['pagina']};color:{C['claro']}}}#fim>i{{left:90px;width:900px;top:300px;height:2px;background:{C['claro']}44;opacity:1}}#f-perfil span{{background:{C['luz']};color:{C['tinta']};border-radius:60px}}
"""

    def cenario(self): return '<i style="left:90px;right:90px;top:276px;height:2px"></i><i style="left:90px;right:90px;top:1376px;height:2px"></i>'
    def fundo_fim(self): return '<i></i><i style="top:1376px"></i>'
    def alto_item(self, n): return 190
    def entra_item(self, i, t, m, it): g = (-3, 2.5, -2, 3)[m % 4]; self.FT(i, f"opacity:0,x:-60,rotation:{g * 3}", f"opacity:1,x:0,rotation:{g}", t - .08, .35)
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, "opacity:1,clipPath:'inset(0% 0% 100% 0%)',y:40", "opacity:1,clipPath:'inset(0% 0% 0% 0%)',y:0", t - .08, .3, "power4.out")


def build(track, drop): return Revista(Path(__file__).resolve().parent).monta(track, drop)

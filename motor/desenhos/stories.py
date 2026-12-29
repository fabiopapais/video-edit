"""Bastidores (heditor: stories): barras de progresso, fundos coloridos que mudam a cada assunto e adesivos ao lado da pessoa."""
from pathlib import Path
import reelkit as rk
from tela import Tela, e


class Stories(Tela):
    ID = "stories"
    FUNDOS = [("#ff4d6d", "#ff9f43"), ("#5b2bff", "#e23fd8"), ("#0fa968", "#b6e534"), ("#141420", "#3a2a5c")]
    C = {"papel": "#ffffff", "tinta": "#111111", "luz": "#d7ff3a", "alerta": "#ff3040"}
    COMPLETA = {"luz": "destaque_claro", "tinta": "escura"}
    FONTES = {"Fredoka": "Fredoka-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Fredoka", 700, 74), ("Fredoka", 600, 70), ("Fredoka", 700, 200), ("Fredoka", 700, 92), ("Fredoka", 700, 116)
    LEGENDA = {"caixa": (60, 1400, 960, 140), "letra": ("Geist", 900, 58), "grupo": (3, 20), "ativa": {"backgroundColor": "#d7ff3a"}, "dita": {"backgroundColor": "rgba(215,255,58,0)"}}
    ONDE = {"fala": {"cam": (0, 760, 1080, 1160), "titulo": (70, 384, 940, 120), "quadro": (70, 515, 940, 230)}, "lista": {"cam": (0, 640, 1080, 1280, .7), "titulo": (70, 384, 940, 120), "quadro": (60, 560, 450, 780)}, "so": {"cam": (0, 520, 1080, 1400), "titulo": (70, 384, 940, 120), "quadro": (60, 560, 450, 780)}}
    CAIXA_ALTA = ("palavra",); RECORTE = SOLTA = True; VAO = 34; CABECA = .43; ROSTO_ALTURA = .29; FOLGA = {"titulo": 90, "item": 150, "palavra": 110, "msg": 170}
    SONS = {"item": ("pop", -13, .2), "palavra": ("pop", -10, .3), "golpe": ("camera_shutter", -9, .5), "troca": ("swipe", -13, .3)}

    @property
    def CSS(self):
        C = self.C
        return f"""
#cenario div{{position:absolute;inset:0;opacity:0}}#cenario div:first-child{{opacity:1}}
#frame{{overflow:hidden;-webkit-mask:linear-gradient(#000 78%,transparent)}}#frame video{{-webkit-mask:linear-gradient(90deg,transparent,#000 14%,#000 86%,transparent);filter:drop-shadow(0 0 3px #fff) drop-shadow(0 16px 30px rgba(0,0,0,.35))}}
#barras{{position:absolute;left:24px;top:282px;width:1032px;height:8px;display:flex;gap:8px}}#barras i{{flex:1;background:rgba(255,255,255,.4);border-radius:4px;overflow:hidden}}#barras b{{display:block;height:8px;background:#fff;border-radius:4px;transform:scaleX(0);transform-origin:0 0}}
#dono{{position:absolute;left:34px;top:306px;display:flex;align-items:center;gap:18px;color:#fff;font:800 32px/1 Geist;text-shadow:0 2px 8px rgba(0,0,0,.3)}}#dono span{{width:62px;height:62px;border-radius:50%;padding:5px;background:conic-gradient(#ffd23f,#ff3d6e,#c13cff,#ffd23f)}}#dono span i{{display:flex;width:52px;height:52px;border-radius:50%;background:#fff;color:#111;align-items:center;justify-content:center}}#dono .ic{{width:32px;height:32px}}
.titulo{{justify-content:center;color:{C['tinta']}}}.titulo span{{background:{C['papel']};border-radius:26px;padding:10px 34px 16px;transform:rotate(-2deg);box-shadow:0 12px 26px rgba(0,0,0,.2)}}.titulo.alerta span{{background:{C['alerta']};color:#fff}}
.item{{gap:20px;padding-left:30px;background:{C['papel']};color:{C['tinta']};border-radius:36px;box-shadow:0 14px 30px rgba(0,0,0,.22)}}.item .ic{{width:78px;height:78px;stroke-width:2.2;color:#7a2ff0}}.item.n1 .ic{{color:#ff4d6d}}.item.n2 .ic{{color:#0fa968}}.item.nao .ic{{color:{C['alerta']}}}
.palavra b{{color:{C['tinta']};background:{C['luz']};border-radius:40px;padding:.02em .22em .1em;transform:rotate(-3deg);box-shadow:0 16px 34px rgba(0,0,0,.25)}}.palavra.alerta b{{background:{C['papel']};color:{C['alerta']}}}
.msg{{background:{C['papel']};color:{C['tinta']};border-radius:60px;box-shadow:0 16px 34px rgba(0,0,0,.25)}}
.cap{{display:inline-block;width:auto;white-space:nowrap;background:#fff;color:#111;border-radius:16px;padding:12px 16px;text-transform:uppercase;letter-spacing:-.02em}}.cap .w{{color:#111;padding:0 .14em;margin:0;border-radius:12px}}
#fim{{background:linear-gradient(160deg,#141420,#3a2a5c);color:#fff}}#fim .cheias{{left:24px;top:282px;width:1032px;display:flex;gap:8px;opacity:1}}.cheias i{{flex:1;height:8px;border-radius:4px;background:#fff}}#f-perfil span{{background:{C['luz']};color:{C['tinta']};border-radius:60px}}
"""

    def cenario(self):
        n = len(self.R["cenas"]); K = self.obra["cores"] if self.obra["marca"] == "completa" else None; F = [(K["forte"], K["escura2"]), (K["escura2"], K["escura"])] if K else self.FUNDOS
        for k, s in enumerate(self.R["cenas"]):
            if k: self.FT(f"#fd{k}", "opacity:1,xPercent:100", "opacity:1,xPercent:0", s["t0"] - .08, .24)
            self.FT(f"#pr{k}", "scaleX:0", "scaleX:1", s["t0"], round(max(.1, s["t1"] - s["t0"]), 3), "none")
        return "".join(f'<div id="fd{k}" style="background:linear-gradient(165deg,{F[k % len(F)][0]},{F[k % len(F)][1]})"></div>' for k in range(n))

    def frente(self):
        rk.ensure_icons(["user"]); n = len(self.R["cenas"]); dono = f'<div id="dono"><span><i>{rk.icon("user")}</i></span>{e(self.marca["name"])}</div>' if self.tem_marca else ""
        return f'<div id="barras">{"".join(f"<i><b id=pr{k}></b></i>" for k in range(n))}</div>{dono}'

    def fundo_fim(self): return f'<div class="cheias">{"<i></i>" * len(self.R["cenas"])}</div>'
    def alto_item(self, n): return 180
    def entra_item(self, i, t, m, it): g = (-4, 3, -3, 4)[m % 4]; self.FT(i, f"opacity:0,scale:.4,rotation:{g - 12}", f"opacity:1,scale:1,rotation:{g}", t - .08, .28, "back.out(2)")
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, "opacity:0,scale:1.5", "opacity:1,scale:1", t - .07, .18, "back.out(1.6)")


def build(track, drop): return Stories(Path(__file__).resolve().parent).monta(track, drop)

"""Manual de montagem (heditor): folha técnica azul; a pessoa é a figura do desenho e cada assunto é uma peça numerada."""
from pathlib import Path
from tela import Tela


class Manual(Tela):
    ID = "manual-de-montagem"
    C = {"fundo": "#0f3f95", "fundo2": "#0a2c6e", "brilho": "#1b5cc0", "linha": "#ffffff", "destaque": "#ffd84d", "tinta": "#0a2050", "alerta": "#ff8f7d"}
    COMPLETA = {"fundo": "forte", "fundo2": "escura", "brilho": "forte", "linha": "claro", "destaque": "destaque_claro", "tinta": "escura"}
    FONTES = {"Anton": "Anton-Regular.ttf", "Inter": "Inter-VF.ttf", "B612": "B612Mono-Bold.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Anton", 400, 84), ("Inter", 800, 66), ("Anton", 400, 200), ("Anton", 400, 88), ("Anton", 400, 128)
    LEGENDA = {"caixa": (90, 1390, 900, 140), "letra": ("Inter", 800, 62), "grupo": (3, 20), "ativa": {"color": "#0a2050", "backgroundColor": "#ffd84d"}, "dita": {"color": "#ffffff", "backgroundColor": "rgba(255,216,77,0)"}}
    ONDE = {"fala": {"cam": (210, 690, 660, 640), "titulo": (90, 290, 900, 110), "quadro": (90, 420, 900, 240)}, "lista": {"cam": (610, 440, 380, 890), "titulo": (90, 290, 900, 110), "quadro": (90, 440, 480, 890)}, "so": {"cam": (150, 440, 780, 890), "titulo": (90, 290, 900, 110), "quadro": (90, 440, 480, 890)}}
    CAIXA_ALTA = ("titulo", "palavra", "msg", "frase"); RECORTE = True; VAO = 26; CABECA = .56
    FOLGA = {"titulo": 0, "item": 150, "palavra": 200, "msg": 200}
    SONS = {"item": ("stamp", -18, .3), "palavra": ("stamp", -14, .4), "golpe": ("stamp", -7, .5), "troca": ("page_turn", -17, .5)}

    @property
    def CSS(self):
        C = self.C; canto = lambda c: ",".join(f"linear-gradient({c},{c}) {p}/{t} no-repeat" for p in ("0 0", "100% 0", "0 100%", "100% 100%") for t in ("44px 6px", "6px 44px"))
        return f"""
#bg{{background:linear-gradient({C['linha']}24 2px,transparent 2px) 0 60px/100% 150px,linear-gradient(90deg,{C['linha']}24 2px,transparent 2px) 90px 0/150px 100%,linear-gradient({C['linha']}10 1px,transparent 1px) 0 0/100% 30px,linear-gradient(90deg,{C['linha']}10 1px,transparent 1px) 0 0/30px 100%,radial-gradient(ellipse at 50% 45%,{C['brilho']} 0%,transparent 62%),linear-gradient({C['fundo']},{C['fundo2']})}}
#frame{{background:linear-gradient(160deg,{C['brilho']}cc,{C['fundo2']}99)}}#frame video{{filter:drop-shadow(16px 0 0 {C['fundo2']}aa)}}
#border{{background:{canto(C['linha'])}}}
.cota{{position:absolute;background:{C['linha']}}}.cota.h{{left:0;right:0;bottom:-26px;height:3px}}.cota.v{{top:0;bottom:0;left:-26px;width:3px}}.cota:before,.cota:after{{content:"";position:absolute;background:{C['linha']}}}
.cota.h:before,.cota.h:after{{width:3px;height:23px;top:-10px}}.cota.h:before{{left:0}}.cota.h:after{{right:0}}.cota.v:before,.cota.v:after{{height:3px;width:23px;left:-10px}}.cota.v:before{{top:0}}.cota.v:after{{bottom:0}}
.titulo{{color:{C['linha']};letter-spacing:.01em}}.titulo.alerta{{color:{C['destaque']}}}
.item{{border:4px solid {C['linha']};background:{C['fundo2']}cc;color:{C['linha']};letter-spacing:-.03em;gap:22px;padding-left:46px}}.item .ic{{color:{C['destaque']};width:62px;height:62px}}
.item .num{{position:absolute;left:-30px;top:50%;margin-top:-32px;width:64px;height:64px;border-radius:50%;background:{C['destaque']};color:{C['tinta']};font:700 36px/64px B612;text-align:center;letter-spacing:0}}.item.nao .ic{{color:{C['alerta']}}}
.palavra b{{color:{C['destaque']};border:10px solid {C['destaque']};padding:.02em .22em .1em;transform:rotate(-3deg)}}.palavra.destaque b{{background:{C['destaque']};color:{C['tinta']}}}
.msg{{background:{C['destaque']};color:{C['tinta']}}}.logo{{background:{canto(C['destaque'])}}}.logo img{{padding:34px}}
.cap{{display:inline-block;width:auto;white-space:nowrap;letter-spacing:-.03em;padding:14px 20px;background:{canto(C['destaque'])},{C['fundo2']}}}.cap .w{{color:{C['linha']};padding:0 12px;margin:0}}
#fim{{background:linear-gradient({C['linha']}24 2px,transparent 2px) 0 60px/100% 150px,linear-gradient(90deg,{C['linha']}24 2px,transparent 2px) 90px 0/150px 100%,radial-gradient(ellipse at 50% 45%,{C['brilho']} 0%,transparent 62%),linear-gradient({C['fundo']},{C['fundo2']});color:{C['linha']}}}#f-perfil span{{background:{C['destaque']};color:{C['tinta']}}}#fim .cx{{left:90px;top:400px;width:900px;height:900px;background:{canto(C['destaque'])};opacity:1}}
"""

    def moldura(self): return '<i class="cota h"></i><i class="cota v"></i>'
    def fundo_fim(self): return '<div class="cx"></div>'
    def html_item(self, it, m, ic): return f'<i class="num">{m + 1}</i>{super().html_item(it, m, ic)}'
    def alto_item(self, n): return 200
    def entra_item(self, i, t, m, it): self.FT(i, "opacity:0,scale:1.14,x:-30", "opacity:1,scale:1,x:0", t - .1, .22, "power4.in")   # encaixa
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, f"opacity:0,scale:{1.5 if golpe else 1.25}", "opacity:1,scale:1", t - .09, .13, "power4.in")   # carimbo


def build(track, drop): return Manual(Path(__file__).resolve().parent).monta(track, drop)

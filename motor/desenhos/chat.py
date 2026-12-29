"""Chat (heditor): a pessoa em chamada de vídeo dentro de uma conversa; a fala vira mensagem e os assuntos viram figurinhas."""
from pathlib import Path
import reelkit as rk
from tela import Tela, e


class Chat(Tela):
    ID = "chat"
    C = {"papel": "#efe6da", "pontos": "#e1d3c0", "barra": "#0f5a49", "barra2": "#0a4337", "verde": "#1f9d6b", "minha": "#d9fdd3", "tinta": "#111111", "marca": "#ffe14d", "aviso": "#fff7d6", "alerta": "#8f1d1d", "visto": "#53bdeb"}
    COMPLETA = {"barra": "forte", "barra2": "escura", "verde": "forte"}
    FONTES = {"Inter": "Inter-VF.ttf", "Fredoka": "Fredoka-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Inter", 650, 46), ("Fredoka", 600, 56), ("Inter", 800, 150), ("Inter", 700, 64), ("Inter", 800, 96)
    LEGENDA = {"caixa": (90, 1370, 870, 200), "letra": ("Inter", 500, 60), "grupo": (5, 27), "ativa": {"color": "#000000", "backgroundColor": "#ffe14d"}, "dita": {"color": "#111111", "backgroundColor": "rgba(255,225,77,0)"}}
    ONDE = {"fala": {"cam": (150, 450, 780, 570), "titulo": (90, 1045, 900, 76), "quadro": (90, 1140, 870, 210)}, "lista": {"cam": (210, 440, 660, 440), "titulo": (90, 900, 900, 76), "quadro": (80, 1000, 920, 340)}, "so": {"cam": (110, 450, 860, 760), "titulo": (90, 1240, 900, 76), "quadro": (80, 1000, 920, 340)}}
    COLUNAS = 3; POR_PAGINA = 3; VAO = 26; LOGO_ESCURO = False; ROSTO_ALTURA = .5
    FOLGA = {"titulo": 80, "item": 44, "palavra": 120, "msg": 200}
    SONS = {"item": ("pop", -13, .2), "palavra": ("message_sent", -12, .4), "golpe": ("message_received", -9, .5), "troca": ("typing_fast", -22, .4)}

    @property
    def CSS(self):
        C = self.C
        return f"""
#bg{{background:radial-gradient({C['pontos']} 5px,transparent 6px) 0 0/64px 64px,radial-gradient({C['pontos']} 4px,transparent 5px) 32px 32px/64px 64px,{C['papel']}}}
#barra{{position:absolute;left:0;top:0;width:1080px;height:420px;background:linear-gradient({C['barra2']},{C['barra']});color:#fff}}#barra>*{{position:absolute}}#barra .ic{{width:50px;height:50px;stroke-width:2.2}}
#foto{{left:108px;top:300px;width:92px;height:92px;border-radius:50%;background:{C['verde']};border:3px solid #ffffff88;display:flex;align-items:center;justify-content:center}}#foto .ic{{width:54px;height:54px}}
#quem{{left:222px;top:300px;font:700 42px/1.2 Inter}}#estado{{left:222px;top:350px;font:500 32px/1.2 Inter;color:#dff5ea}}#digita{{left:222px;top:350px;font:italic 600 32px/1.2 Inter;color:#9ff0c9;opacity:0;background:{C['barra']}}}
#frame{{border-radius:38px;box-shadow:0 22px 44px rgba(30,25,15,.3)}}
#caixa{{position:absolute;left:40px;top:1606px;width:1000px;height:104px;z-index:2}}#caixa div{{position:absolute;left:0;top:0;width:872px;height:104px;border-radius:52px;background:#fff;box-shadow:0 3px 0 rgba(60,45,20,.1)}}#caixa .ic{{position:absolute;top:26px;color:#8a949c}}#caixa i{{position:absolute;right:0;top:0;width:104px;height:104px;border-radius:50%;background:{C['verde']}}}#caixa i .ic{{left:27px;color:#fff}}
.titulo{{justify-content:center;color:#3d3420}}.titulo span{{background:{C['aviso']};border-radius:26px;padding:12px 34px 14px;box-shadow:0 3px 0 rgba(60,45,20,.1)}}.titulo.alerta span{{background:#fde4e4;color:{C['alerta']}}}
.item{{flex-direction:column;justify-content:center;gap:14px;background:#fff;border:6px solid #fff;border-radius:40px;color:{C['tinta']};box-shadow:0 12px 26px rgba(60,45,20,.22)}}.item .ic{{width:128px;height:128px;color:{C['verde']};stroke-width:1.8}}.item.nao .ic{{color:{C['alerta']}}}
.palavra{{justify-content:flex-end}}.palavra b{{background:{C['minha']};color:{C['tinta']};border-radius:44px 44px 12px 44px;padding:.1em .34em .16em;letter-spacing:-.045em;box-shadow:0 5px 0 rgba(60,45,20,.12)}}.palavra.alerta b{{background:#fde4e4;color:{C['alerta']}}}
.msg{{background:{C['verde']};color:#fff;border-radius:44px;letter-spacing:-.03em}}.logo{{background:#fff;border-radius:44px 44px 44px 12px;padding:34px;box-shadow:0 5px 0 rgba(60,45,20,.12)}}
.caption{{justify-content:flex-end}}.cap{{position:relative;width:auto;max-width:870px;text-align:left;background:{C['minha']};border-radius:34px 34px 8px 34px;padding:18px 26px 40px;box-shadow:0 4px 0 rgba(60,45,20,.12);letter-spacing:-.03em;color:{C['tinta']}}}.cap .w{{color:{C['tinta']};padding:0 9px;margin:0 -2px;border-radius:12px}}
.cap:after{{content:"";position:absolute;right:26px;bottom:14px;width:44px;height:22px;background:linear-gradient({C['visto']},{C['visto']});clip-path:polygon(0 50%,8% 38%,20% 66%,46% 4%,56% 12%,36% 62%,42% 74%,72% 4%,82% 12%,46% 100%,34% 84%,24% 98%)}}
#fim{{background:radial-gradient({C['pontos']} 5px,transparent 6px) 0 0/64px 64px,{C['papel']};color:{C['tinta']}}}#fim .topo{{left:0;top:0;width:1080px;height:300px;background:linear-gradient({C['barra2']},{C['barra']});opacity:1}}#f-frase{{letter-spacing:-.045em}}#f-frase span{{display:inline-block;background:{C['minha']};border-radius:44px 44px 12px 44px;padding:26px 44px 34px;font-size:.88em}}#f-perfil{{margin-top:36px}}#f-perfil span{{background:{C['verde']};color:#fff;border-radius:60px}}
"""

    def frente(self):
        rk.ensure_icons(["arrow-left", "user", "video", "phone", "plus", "paperclip", "mic"]); ic = rk.icon; t = 1.2
        while t < self.ve - 1.5: self.S("#digita", "opacity:1", t); self.S("#digita", "opacity:0", t + 1.1); t += 5.3   # "digitando" de tempos em tempos
        return f'<div id="barra"><span style="left:40px;top:322px">{ic("arrow-left")}</span><div id="foto">{ic("user")}</div><div id="quem">{e(self.marca["name"] if self.tem_marca else "Conversa")}</div><div id="estado">online</div><div id="digita">digitando...</div><span style="right:140px;top:322px">{ic("video")}</span><span style="right:52px;top:322px">{ic("phone")}</span></div><div id="caixa"><div></div><span style="position:absolute;left:34px;top:0">{ic("plus")}</span><span style="position:absolute;left:780px;top:0">{ic("paperclip")}</span><i>{ic("mic")}</i></div>'

    def fundo_fim(self): return '<div class="topo"></div>'
    def alto_item(self, n): return 300
    def entra_item(self, i, t, m, it): g = (-5, 4, -3)[m % 3]; self.FT(i, f"opacity:0,scale:.3,rotation:{g - 12}", f"opacity:1,scale:1,rotation:{g}", t - .08, .3, "back.out(2.2)")
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, "opacity:0,scale:.7,y:40,transformOrigin:'100% 100%'", "opacity:1,scale:1,y:0", t - .06, .26, "back.out(1.8)")


def build(track, drop): return Chat(Path(__file__).resolve().parent).monta(track, drop)

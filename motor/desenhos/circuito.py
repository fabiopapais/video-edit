"""Circuito (heditor): a pessoa é o chip principal de uma placa; cada assunto é um componente soldado na hora da fala."""
import random
from pathlib import Path
from tela import Tela


class Circuito(Tela):
    ID = "circuito"
    C = {"fundo": "#061c14", "placa": "#0a110e", "borda": "#3b6a57", "trilha": "#1d5c46", "texto": "#e6f1ea", "cobre": "#d9a441", "luz": "#7dffb0", "risco": "#ff5c6c", "gelo": "#9fd2ee"}
    COMPLETA = {"fundo": "escura", "placa": "escura2", "luz": "suave", "cobre": "destaque_claro", "texto": "claro"}
    FONTES = {"JB": "JetBrainsMono-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("JB", 700, 58), ("JB", 700, 64), ("JB", 800, 170), ("JB", 800, 66), ("JB", 800, 92)
    LEGENDA = {"caixa": (90, 1400, 900, 130), "letra": ("JB", 800, 56), "grupo": (3, 20), "ativa": {"color": "#04140d", "backgroundColor": "#7dffb0"}, "dita": {"color": "#e6f1ea", "backgroundColor": "rgba(125,255,176,0)"}}
    ONDE = {"fala": {"cam": (190, 410, 700, 590), "titulo": (90, 296, 900, 90), "quadro": (120, 1070, 840, 270)}, "lista": {"cam": (300, 410, 480, 400), "titulo": (90, 296, 900, 90), "quadro": (100, 890, 880, 460)}, "so": {"cam": (130, 410, 820, 860), "titulo": (90, 296, 900, 90), "quadro": (100, 890, 880, 460)}}
    COLUNAS = 2; ADAPTA = True; VAO = 36; FOLGA = {"titulo": 60, "item": 150, "palavra": 120, "msg": 210}; ROSTO_ALTURA = .5
    SONS = {"item": ("padlock_unlock", -16, .3), "palavra": ("power_up", -18, .5), "troca": ("data_beep", -21, .3), "golpe": ("power_up", -10, .8)}

    @property
    def CSS(self):
        C = self.C; pino = f"{C['cobre']} 0 14px,transparent 14px 34px"
        return f"""
#bg{{background:radial-gradient(ellipse at 50% 36%,{C['trilha']}88 0%,transparent 60%),{C['fundo']}}}
#cenario svg{{position:absolute;inset:0}}.trilha{{fill:none;stroke:{C['trilha']};stroke-width:7;stroke-linejoin:round}}.pulso{{fill:none;stroke:{C['luz']};stroke-width:7;stroke-linecap:round;stroke-dasharray:46 3000}}.via{{fill:{C['fundo']};stroke:{C['cobre']};stroke-width:5}}
#frame{{border-radius:18px;border:10px solid {C['placa']};box-shadow:0 0 0 3px {C['borda']},0 24px 60px rgba(0,0,0,.6)}}
.pin{{position:absolute;background:repeating-linear-gradient(90deg,{pino})}}.pin.v{{background:repeating-linear-gradient(180deg,{pino})}}
.titulo{{color:{C['texto']};gap:22px;letter-spacing:-.03em}}.titulo span{{background:{C['fundo']};box-shadow:0 0 0 14px {C['fundo']}}}.titulo:before{{content:"";width:24px;height:24px;border-radius:50%;background:{C['luz']};box-shadow:0 0 26px {C['luz']};flex:none}}.titulo.alerta:before{{background:{C['risco']};box-shadow:0 0 26px {C['risco']}}}
.item,.palavra,.msg{{background:{C['placa']};border:3px solid {C['borda']};border-radius:14px;color:{C['texto']}}}
.item{{gap:24px;padding-left:34px;letter-spacing:-.03em}}.item .ic{{color:{C['gelo']};width:60px;height:60px}}.item.ok .ic{{color:{C['luz']}}}.item.nao .ic{{color:{C['risco']}}}
.item:before,.item:after,.palavra:before,.palavra:after{{content:"";position:absolute;top:18px;bottom:18px;width:16px;background:repeating-linear-gradient(180deg,{pino})}}.item:before,.palavra:before{{left:-19px}}.item:after,.palavra:after{{right:-19px}}
.palavra b{{color:{C['luz']};text-shadow:0 0 34px {C['luz']}88;letter-spacing:-.05em}}.palavra.alerta b{{color:{C['risco']};text-shadow:0 0 34px {C['risco']}88}}
.msg{{background:{C['luz']};border-color:{C['luz']};color:#04140d;letter-spacing:-.04em}}
.cap{{display:inline-block;width:auto;background:{C['placa']};border:2px solid {C['borda']};border-radius:12px;padding:12px 18px;white-space:nowrap;letter-spacing:-.03em}}.cap .w{{color:{C['texto']};padding:2px 12px;margin:0;border-radius:8px}}
#fim .placa{{inset:0;opacity:.5}}#fim .pulso{{display:none}}#fim{{background:radial-gradient(ellipse at 50% 40%,{C['trilha']} 0%,transparent 62%),{C['fundo']};color:{C['texto']}}}#f-frase{{letter-spacing:-.05em}}#f-perfil span{{background:{C['luz']};color:#04140d;border-radius:12px}}
"""

    def cenario(self):
        """Trilhas a 45 graus que saem do chip e somem nas bordas; pulsos de luz correm por elas."""
        g = random.Random(4); o = []
        for lado in (0, 1):
            for n in range(9):
                y = 440 + n * 58; d = g.choice((60, 100, 150)) * (1 if n > 4 else -1); x = 330 - n % 3 * 12; y2 = y + d * 3; pts = [(x, y), (x - 90 - n * 6, y), (x - 90 - n * 6 - abs(d), y + d), (x - 90 - n * 6 - abs(d), y2 + 400 * (1 if d > 0 else -1))]
                o.append(self._trilha([(1080 - a, b) if lado else (a, b) for a, b in pts], n + lado * 9))
        for n in range(8):
            x = 200 + n * 97; o.append(self._trilha([(x, 1380), (x, 1600 + n % 3 * 30), (x + (60 if n % 2 else -60), 1660 + n % 3 * 30), (x + (60 if n % 2 else -60), 1960)], 20 + n))
        self.placa = f'<svg width="1080" height="1920" viewBox="0 0 1080 1920">{"".join(o)}</svg>'; return self.placa

    def fundo_fim(self): return '<div class="placa">' + self.placa.replace(' id="pu', ' id="pf') + "</div>"

    def _trilha(self, p, n):
        d = "M" + " L".join(f"{a:.0f} {b:.0f}" for a, b in p); i = f"pu{n}"; t = .3 + (n * 1.37) % 4
        while t < self.dur - 1: self.FT(f"#{i}", "strokeDashoffset:46", "strokeDashoffset:-1500", t, 1.6, "none"); t += 4.7
        return f'<path class="trilha" d="{d}"/><path class="pulso" id="{i}" style="stroke-dashoffset:46" d="{d}"/><circle class="via" cx="{p[2][0]:.0f}" cy="{p[2][1]:.0f}" r="9"/>'

    def moldura(self):
        return '<div class="pin" style="left:30px;right:30px;top:-24px;height:22px"></div><div class="pin" style="left:30px;right:30px;bottom:-24px;height:22px"></div><div class="pin v" style="top:30px;bottom:30px;left:-24px;width:22px"></div><div class="pin v" style="top:30px;bottom:30px;right:-24px;width:22px"></div>'

    def entra_item(self, i, t, m, it): self.FT(i, "opacity:0,y:-46,scale:1.08", "opacity:1,y:0,scale:1", t - .1, .24, "power4.in")


def build(track, drop): return Circuito(Path(__file__).resolve().parent).monta(track, drop)

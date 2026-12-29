"""Podcast (heditor): câmera inclinada como uma foto colada, onda da voz de verdade e a fala em letras gigantes."""
import json, subprocess
from pathlib import Path
import numpy as np
from tela import Tela


class Podcast(Tela):
    ID = "podcast"
    FUNDOS = ["#ff5b35", "#7a2ff0", "#e8287f", "#ff9a1f"]
    C = {"sombra": "#2a0838", "tinta": "#111111", "a": "#ffe14d", "b": "#5ff3ff", "c": "#ff9be6", "ok": "#3dff8f", "ar": "#ff2d3d"}
    COMPLETA = {"sombra": "escura", "a": "destaque_claro"}
    FONTES = {"Bebas": "BebasNeue-Regular.ttf", "Anton": "Anton-Regular.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = ("Anton", 400, 66), ("Anton", 400, 72), ("Anton", 400, 170), ("Anton", 400, 92), ("Anton", 400, 132)
    LEGENDA = {"caixa": (80, 1250, 920, 310), "letra": ("Bebas", 400, 132), "grupo": (4, 18), "ativa": {"color": "#000000", "backgroundColor": "#ffe14d", "webkitTextStrokeColor": "#ffe14d", "boxShadow": "8px 8px 0px #111111"}, "dita": {"color": "#ffffff", "backgroundColor": "rgba(0,0,0,0)", "webkitTextStrokeColor": "#111111", "boxShadow": "0px 0px 0px rgba(0,0,0,0)"}}
    ONDE = {"fala": {"cam": (170, 430, 740, 590), "titulo": (90, 300, 900, 110), "quadro": (90, 1045, 900, 200)}, "lista": {"cam": (70, 440, 430, 590), "titulo": (90, 300, 900, 110), "quadro": (550, 440, 450, 590)}}
    CAIXA_ALTA = ("titulo", "item", "palavra", "msg", "frase"); VAO = 24; ROSTO_ALTURA = .5
    FOLGA = {"titulo": 60, "item": 150, "palavra": 90, "msg": 170}
    SONS = {"item": ("pop", -13, .2), "palavra": ("pop", -11, .3), "golpe": ("record_scratch", -10, .6), "troca": ("whoosh", -13, .35), "fim": ("applause_short", -15, 2.5)}

    @property
    def CSS(self):
        C = self.C
        if self.obra["marca"] == "completa": K = self.obra["cores"]; self.FUNDOS = [K["forte"], K["escura2"]]
        return f"""
#bg{{background:{self.FUNDOS[0]}}}.sol{{position:absolute;left:-700px;top:-480px;width:2480px;height:2480px;background:repeating-conic-gradient(#fff4d6 0 9deg,transparent 9deg 18deg);opacity:.15}}.pts{{position:absolute;inset:0;background:radial-gradient({C['sombra']} 5px,transparent 6px) 0 0/26px 26px;opacity:.2;-webkit-mask:linear-gradient(#000,transparent 32%,transparent 68%,#000)}}
.teto{{position:absolute;left:0;top:0;width:1080px;height:270px;background:linear-gradient({C['sombra']} 40%,transparent)}}
#squeeze{{transform:rotate(-3deg)}}#frame{{border:10px solid {C['tinta']};box-shadow:26px 26px 0 {C['sombra']}}}
#ar{{position:absolute;left:-30px;bottom:30px;background:{C['tinta']};color:#fff;font:400 40px/1 Anton;letter-spacing:.06em;padding:16px 24px 20px;border:5px solid {C['ar']};border-radius:14px;box-shadow:0 0 34px {C['ar']}}}#ar:before{{content:"";display:inline-block;width:22px;height:22px;border-radius:50%;background:{C['ar']};margin-right:14px}}
#onda{{position:absolute;left:150px;top:1060px;width:780px;height:170px;display:flex;align-items:center;justify-content:space-between}}#onda i{{width:15px;height:150px;border-radius:8px;background:#fff;border:3px solid {C['tinta']};transform:scaleY(.08)}}
.titulo{{justify-content:center;color:{C['tinta']}}}.titulo span{{background:{C['a']};padding:8px 28px 16px;transform:rotate(-1.5deg);box-shadow:9px 9px 0 {C['tinta']}}}.titulo.alerta span{{background:{C['b']}}}
.item{{gap:22px;padding-left:28px;background:{C['a']};color:{C['tinta']};border:6px solid {C['tinta']};box-shadow:10px 10px 0 {C['tinta']}}}.item.n1{{background:{C['b']}}}.item.n2{{background:{C['c']}}}.item.ok{{background:{C['ok']}}}.item .ic{{width:78px;height:78px;stroke-width:2.6}}.item.nao{{background:#fff;text-decoration:line-through}}
.palavra b{{background:{C['tinta']};color:{C['a']};padding:.02em .22em .12em;transform:rotate(-2deg);box-shadow:12px 12px 0 {C['sombra']}}}.palavra.destaque b{{background:{C['ok']};color:{C['tinta']}}}.palavra.alerta b{{color:#fff;background:{C['ar']}}}
.msg{{background:{C['tinta']};color:{C['a']};transform:rotate(-1.5deg);box-shadow:12px 12px 0 {C['sombra']}}}.logo{{background:{C['sombra']};padding:20px 40px;border:6px solid {C['tinta']}}}
.cap{{text-transform:uppercase;line-height:1.02;text-wrap:balance}}.cap .w{{color:#fff;-webkit-text-stroke:12px {C['tinta']};paint-order:stroke fill;padding:.06em .1em 0;margin:0 .06em .08em}}
#fim{{background:{self.FUNDOS[1]};color:#fff}}#fim .sol,#fim .pts{{opacity:.15}}#fim .sol{{left:-700px;width:2480px}}#f-frase span{{display:inline-block;background:{C['a']};color:{C['tinta']};padding:.06em .26em .16em;transform:rotate(-2deg);box-shadow:14px 14px 0 {C['tinta']};font-size:.86em}}#f-perfil{{margin-top:30px}}#f-perfil span{{background:{C['tinta']};color:#fff}}
"""

    def cenario(self):
        self.TO(".sol", "rotation:42", 0, self.dur, "none"); return '<div class="sol"></div><div class="pts"></div><div class="teto"></div>'

    def fundo_fim(self): return '<div class="sol"></div><div class="pts"></div>'

    def frente(self):
        """Trinta barras com a energia da voz deste vídeo, quadro a quadro."""
        n = 30; f = self.w / "composition/assets/voice-raw.wav"
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(f), "-ac", "1", "-ar", "15000", "-f", "f32le", "-"], capture_output=True, check=True).stdout, "f4"); passo = 15000 // 15; q = max(1, len(x) // passo)
        esp = np.abs(np.fft.rfft(x[:q * passo].reshape(q, passo) * np.hanning(passo), axis=1)); cortes = np.geomspace(6, esp.shape[1] - 1, n // 2 + 1).astype(int)
        b = np.log1p(np.stack([esp[:, a:max(a + 1, c)].mean(1) for a, c in zip(cortes, cortes[1:])], 1)); b = np.clip((b - np.percentile(b, 20, axis=0)) / (np.percentile(b, 97, axis=0) - np.percentile(b, 20, axis=0) + 1e-6), 0, 1); b = (np.concatenate([b[:, ::-1], b], 1) * 99).astype(int)
        self.js.append(f'const OV={json.dumps(b.tolist(), separators=(",", ":"))},OB=[...document.querySelectorAll("#onda i")],OP={{p:0}};const OD=()=>{{const l=OV[Math.min(OV.length-1,Math.floor(OP.p*15))];OB.forEach((o,i)=>o.style.transform="scaleY("+(.08+l[i]*.0092)+")")}};OD();tl.fromTo(OP,{{p:0}},{{p:{self.ve:.3f},duration:{self.ve:.3f},ease:"none",immediateRender:false,onUpdate:OD}},0);')
        return f'<div id="onda">{"<i></i>" * n}</div>'

    def moldura(self): return '<div id="ar">NO AR</div>'
    def alto_item(self, n): return 175

    def cena(self, k, s):
        if k: self.S("#bg", f"background:'{self.FUNDOS[k % len(self.FUNDOS)]}'", s["t0"])
        for t in ([x["t"] for x in s["palavras"]][:1] + ([s["marca"]] if s["marca"] else []) + ([s["mensagem"]["t"]] if s["mensagem"] else [])): self.S("#onda", "opacity:0", t - .05)
        self.S("#onda", "opacity:1", s["t1"])

    def entra_item(self, i, t, m, it): g = (-3, 2, -2, 3)[m % 4]; self.FT(i, f"opacity:0,scale:.3,rotation:{g + 14}", f"opacity:1,scale:1,rotation:{g}", t - .08, .26, "back.out(2.4)")
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, "opacity:0,scale:.4", "opacity:1,scale:1", t - .06, .2, "back.out(3)")


def build(track, drop): return Podcast(Path(__file__).resolve().parent).monta(track, drop)

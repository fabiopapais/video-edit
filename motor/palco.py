"""Motor PALCO: pessoa recortada na frente de um cenário, palavras grandes atrás da cabeça e cartões no alto.
Cada tema (estilos/<id>/tema.py) só define cores, cenário, letras e efeitos; a montagem é sempre esta."""
from base import *

CSS = FONTES + """
#frame{overflow:hidden;background:none}
#cam{z-index:0}#pessoa{z-index:5}
.fundo{position:absolute;left:-40px;top:-60px;width:1160px;height:2062px;z-index:1;opacity:0;overflow:hidden}
.fundo img{width:100%;height:100%;display:block}
.tras{position:absolute;left:0;width:1080px;z-index:4;opacity:0;text-align:center;white-space:nowrap}
.titulo{line-height:1}.titulo span{display:inline-block;padding:0 .08em .16em}.titulo.fr{z-index:6}
.chapeu{top:284px;font-size:60px;font-weight:700;line-height:1.15}
.cartao{position:absolute;z-index:4;opacity:0;height:176px;top:378px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8px;font-weight:700;line-height:1.02;text-align:center;white-space:nowrap}
.cartao svg{width:72px;height:72px;stroke-width:2;flex:none}.cartao b{font-weight:inherit}
.placa{z-index:4;opacity:0;position:absolute;left:130px;top:374px;width:820px;height:176px;display:flex;align-items:center;justify-content:center}
.placa img{width:690px}
.msg{position:absolute;z-index:6;opacity:0;left:130px;top:300px;width:820px;height:140px;display:flex;align-items:center;justify-content:center;gap:28px;padding:0 36px;font-size:58px;font-weight:800;white-space:nowrap}
.msg svg{width:80px;height:80px;stroke-width:2.2;flex:none}
#pe{position:absolute;left:0;top:1240px;width:1080px;height:680px;z-index:7}
.caption{top:1290px;height:240px;z-index:30}
.cap{font-family:"Letra";font-weight:800;font-size:88px;line-height:1.12;text-transform:none;letter-spacing:-.5px;text-shadow:none}
.cap.long{font-size:76px}.cap .w{opacity:1;border-radius:14px!important;padding:0 .12em;margin:0 .02em}
#fim{position:absolute;inset:0;z-index:50;opacity:0;overflow:hidden}
#fim img.f{position:absolute;left:0;top:0;width:1080px;height:1920px;object-fit:cover}
#fim .c{position:absolute;left:0;width:1080px;text-align:center;opacity:0}
"""
DESCE = set("çgjpqyÇQ")


class Palco(Cena):
    def camera(self):
        """Em cada trecho, desce a pessoa só o necessário para o texto caber acima do cabelo, e alterna um zoom leve nas emendas."""
        lim = self.R["emendas"] + [self.ve]; self.segs = []
        for i, (a, b) in enumerate(zip(lim, lim[1:])):
            z = 1.04 if i % 2 else 1.0
            falta = [0]
            for s in self.R["cenas"]:
                x, y = max(a, s["t0"]), min(b, s["t1"])
                if y - x < .15: continue
                h = self.topo(x, y, 25)
                if s["itens"] or s["marca"]: falta.append(548 - self.topo(x, y, 10))
                if s["palavras"]: falta.append(500 - h)
                if s["mensagem"]: falta.append(440 - self.topo(x, y, 10))
                if s["chapeus"]: falta.append(400 - h)
            dy = max(falta); dy = 0 if dy < 8 else min(430, round(dy))
            self.segs.append((a, b, z, dy))
            # o zoom vale para tudo (cenário, texto e pessoa); a descida, só para a imagem da pessoa
            for alvo, v in (("#cam-jump", f'transformOrigin:"45% 58%",scale:{z}'), ("#pessoa,#cam" if getattr(self.tema, "CAMERA_REAL", False) else "#pessoa", f"y:{dy}")):
                if i == 0: self.js.append(f'gsap.set("{alvo}",{{{v}}});')
                self.js.append(f'tl.set("{alvo}",{{{v}}},{a:.4f});')

    def legenda_y(self):
        """Quanto a legenda desce para não encostar no queixo quando o rosto está grande na tela (sem sair da área segura)."""
        q = []
        for a, b, z, dy in self.segs:
            ys = [f["y"] * 1920 for f in self.rosto["faces"] if a <= f["t"] < b]
            if ys: y = float(np.median(ys)); q.append(y + dy + .49 * (y - self.topo(a, b, 50)))
        return int(np.clip(max(q, default=0) + 15 - 1360, 0, 75))

    def cabelo(self, t0, t1, pct=20):
        """Topo do cabelo já com a descida da câmera."""
        v = [self.topo(max(a, t0), min(b, t1), pct) + dy for a, b, z, dy in self.segs if min(b, t1) - max(a, t0) > .1]
        return min(v) if v else 552

    def cenario(self):
        """Troca o fundo quando o clima muda; no clima normal, alterna entre os fundos do tema a cada cena."""
        T, seq = self.tema, []
        for s in self.R["cenas"]:
            seq.append((s["t0"], s["clima"], True))
            seq += [(x["t"] - .06, x["clima"], False) for x in s["palavras"] if x["clima"]]
        out, usados = [], {}
        for t, c, nova in seq:
            if out and out[-1][1] == c and not (nova and len(T.FUNDOS[c]) > 1): continue
            n = usados.get(c, 0); usados[c] = n + 1
            out.append([t, c, T.FUNDOS[c][n % len(T.FUNDOS[c])]])
        self.climas = [(t, c) for t, c, _ in out]
        for i, (t, c, img) in enumerate(out):
            fim = out[i + 1][0] if i + 1 < len(out) else self.ve
            k = self.id()
            corpo = f'<img src="assets/{img}" alt="">' if img[-4:] in (".jpg", ".png") else ""
            cor = "" if img[-4:] in (".jpg", ".png") else f' style="background:{img}"'
            self.html.append(f'<div class="fundo" id="{k}"{cor}>{corpo}</div>')
            self.mostra(f"#{k}", t)
            if i + 1 < len(out): self.js.append(f'tl.set("#{k}",{{opacity:0}},{fim + .34:.3f});')
            if corpo: self.ft(f"#{k} > img", "scale:1", "scale:1.07", t, max(.3, fim - t), "none")
            if i: T.troca(self, k, t, c)

    def chapeu(self, txt, t0, t1):
        i = self.id(); px = int(min(60, 960 / self.larg(txt, 800))); clima = [c for t, c in self.climas if t <= t0 + .1][-1]
        self.html.append(f'<div class="tras chapeu {clima}" id="{i}" style="font-size:{px}px">{esc(txt)}</div>')
        if t0 <= 0: self.mostra(f"#{i}", 0)
        else: self.entra(f"#{i}", t0, "y:18", .22)
        self.sai(f"#{i}", t1)

    def titulo(self, txt, t0, t1, tem_chapeu, clima):
        T = self.tema; s = txt.upper() if T.CAIXA else txt; topo = 374 if tem_chapeu else 290
        frente = bool(DESCE & set(s)); base = min(572, self.cabelo(t0, t1) + 14)
        acento = any(c in "ÁÉÍÓÚÂÊÔÃÕ" for c in s)
        px = min(int((base - topo) / (.86 if acento else .69 if T.CAIXA else .79)), int(900 / (self.larg(s, T.PESO, T.ITALICO) * 1.02)))
        i = self.id()
        self.html.append(f'<div class="tras titulo {clima} {"fr" if frente else ""}" id="{i}" style="font-size:{px}px;top:{round(base - .845 * px)}px"><span>{esc(s)}</span></div>')
        self.entra(f"#{i}", t0, "scale:1.22", .24)
        self.js.append(f'tl.to("#{i}",{{scale:1.04,duration:{max(.1, t1 - t0 - .4):.3f},ease:"none"}},{t0 + .25:.3f});'); self.sai(f"#{i}", t1)

    def cartao(self, x, n, qtd, t0, t1, fantasma=None):
        L = {1: (640, 0), 2: (472, 488), 3: (308, 326)}[qtd]; esq = 60 + n * L[1] if qtd > 1 else 220
        txt, px = self.cabe(x["texto"], L[0] - 30, 46, 36); ic = {"certo": "check", "errado": "x"}.get(x["estado"], x["icone"])
        rk.ensure_icons([ic]); i = self.id(); cls = {"certo": "ok", "errado": "nao"}.get(x["estado"], "")
        if fantasma is not None:
            g = self.id()
            self.html.append(f'<div class="cartao off k{n}" id="{g}" style="left:{esq}px;width:{L[0]}px;font-size:{px}px">{rk.icon(ic, "")}<b>{txt}</b></div>')
            self.mostra(f"#{g}", fantasma); self.js.append(f'tl.set("#{g}",{{opacity:0}},{t0:.3f});')
        self.html.append(f'<div class="cartao {cls} k{n}" id="{i}" style="left:{esq}px;width:{L[0]}px;font-size:{px}px">{rk.icon(ic, "")}<b>{txt}</b></div>')
        self.entra(f"#{i}", t0 - .06, self.tema.CARTAO_ENTRA, .28, "back.out(1.5)"); self.sai(f"#{i}", t1)
        self.som("wrong_buzzer" if x["estado"] == "errado" else self.tema.SOM_ITEM, t0 - .04, -20 if x["estado"] == "errado" else -15, .3 if x["estado"] == "errado" else .2, variant=n % 2)

    def conteudo(self):
        T = self.tema
        for s in self.R["cenas"]:
            fim = s["t1"] - .04; itens = s["itens"]
            por = {4: 2}.get(len(itens), 3); pags = [itens[i:i + por] for i in range(0, len(itens), por)]
            blocos = [(p[0]["t"], "itens", p) for p in pags] + [(x["t"], "palavra", x) for x in s["palavras"]] + ([(s["marca"], "marca", None)] if s["marca"] else [])
            blocos.sort(key=lambda b: b[0]); ch = list(s["chapeus"])
            msg = s["mensagem"]; lim = msg["t"] - .06 if msg else fim
            for j, (txt, t) in enumerate(ch):
                if txt: self.chapeu(txt, s["t0"] if j == 0 and t <= s["t0"] + .01 else t - .04, min(ch[j + 1][1] - .05 if j + 1 < len(ch) else lim, lim))
            for j, (t, tipo, x) in enumerate(blocos):
                ate = min(blocos[j + 1][0] - .07 if j + 1 < len(blocos) else lim, lim)
                if tipo == "itens":
                    for n, it in enumerate(x):
                        self.cartao(it, n, len(x), it["t"], ate, s["t0"] if s["ja_visiveis"] and x is pags[0] else None)
                elif tipo == "palavra":
                    tem = any(a and b <= t + .05 for a, b in ch); self.titulo(x["texto"], t - .05, ate, tem, x["clima"] or s["clima"])
                    forte = (x["clima"] or s["clima"]) != "normal"
                    self.som("bass_impact" if forte else "pop", t - .05, -9 if forte else -15, .5 if forte else .2)
                else:
                    i = self.id(); self.html.append(f'<div class="placa" id="{i}"><img src="assets/{T.LOGO_PLACA}" alt="{self.alt}"></div>')
                    self.entra(f"#{i}", t, "y:-50", .4, "back.out(1.4)"); self.sai(f"#{i}", ate); self.som("swipe", t - .05, -15, .3)
            if msg:
                rk.ensure_icons([msg["icone"]]); i = self.id(); _, px = self.cabe(msg["texto"], 640, 62, 30, 800, 1)
                self.html.append(f'<div class="msg" id="{i}" style="font-size:{px}px">{rk.icon(msg["icone"], "")}<span>{esc(msg["texto"])}</span></div>')
                self.entra(f"#{i}", msg["t"] - .05, "y:-60", .3, "back.out(1.5)"); self.sai(f"#{i}", s["t1"] - .02); self.som("message_sent", msg["t"] + .2, -13, .4)

    def final_generico(self):
        """Encerramento sem marca: o cenário de destaque do estilo e a frase, com as letras dele."""
        T, E = self.tema, self.R["final"]; f = T.FUNDOS["destaque"][0]; s = E["frase"].upper() if T.CAIXA else E["frase"]
        s, px = self.cabe(s, 900, 170, 118, T.PESO); self.entra("#f1", self.ve + .1, "scale:1.12", .45); self.som("bass_impact", self.ve + .05, -11, .8)
        ex = ""
        if E["extra"]: ex = f'<div class="c chapeu destaque" id="f2" style="top:1130px">{esc(E["extra"])}</div>'; self.entra("#f2", self.ve + .8, "y:30", .4)
        fundo = f'<img class="f" src="assets/{f}" alt="">' if f[-4:] in (".jpg", ".png") else f'<div style="position:absolute;inset:0;background:{f}"></div>'
        fundo += f'<div style="position:absolute;inset:0;opacity:.5;background:{T.CONTORNO}"></div>'   # a frase precisa ser lida sobre qualquer cenário
        return fundo + f'<div class="c titulo destaque" id="f1" style="top:780px;font-size:{px}px;line-height:1.08"><span>{s}</span></div>{ex}'

    def montar(self, pasta):
        T = self.tema
        self.camera(); self.cenario(); getattr(T, "enfeites", lambda r: None)(self); self.conteudo(); self.fotos(pasta)
        fim = self.final_generico() if self.generico else T.final(self, esc(self.R["final"]["frase"]), esc(self.perfil))
        self.js.append(f'tl.to("#fim",{{opacity:1,duration:.18,ease:"power1.out"}},{self.ve - .18:.3f});')
        caps = self.legendas()
        vids = [{"id": "pessoa", "start": 0, "duration": self.ve, "track": 1, "src": "camera-alpha.webm"}]
        if getattr(T, "CAMERA_REAL", False):
            vids.insert(0, {"id": "cam", "start": 0, "duration": self.ve, "track": 0, "src": "camera-hd.mp4"})
        m = self.pagina(videos=vids, scenes_html="", css=CSS + T.CSS + f".caption{{top:{1290 + self.legenda_y()}px}}" + ("#cam{-webkit-mask-image:linear-gradient(180deg,transparent 0,#000 200px);mask-image:linear-gradient(180deg,transparent 0,#000 200px)}" if any(s[3] for s in self.segs) else "") + f".cap{{-webkit-text-stroke:12px {T.CONTORNO}}}", caps=caps, caption_mode="pill", caption_pill=T.PILULA)
        m = m.replace('<video id="pessoa"', "".join(self.html) + '<video id="pessoa"', 1)
        m = m.replace('<div id="cam-tint">', '<div id="pe"></div><div id="cam-tint">', 1)
        m = m.replace('<div id="grain"></div>', "".join(self.html_fim) + f'<div id="fim">{fim}</div><div id="grain"></div>', 1)
        m = m.replace('webkitTextStrokeColor:"#050a14"', f'webkitTextStrokeColor:"{T.CONTORNO}"')
        return self.grava(m, caps)

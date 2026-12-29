"""Motor KARAOKÊ: a fala inteira vira tipografia grande, palavra por palavra, com blocos de cor trocando a cada frase."""
from base import *

ZOOM = [1.0, 1.12, 1.05, 1.1]
CSS = FONTES + """
#bg{background:#5b2bff}
#frame{background:none;overflow:visible}
.cor{position:absolute;inset:0;opacity:0;z-index:1;overflow:hidden}
.muro{position:absolute;left:-300px;white-space:nowrap;font-weight:900;font-size:250px;line-height:.98;letter-spacing:-.03em;opacity:.17}
.gig{position:absolute;left:0;width:1080px;text-align:center;z-index:5;opacity:0;font-weight:900;line-height:1;letter-spacing:-.03em;white-space:nowrap}
#chao{position:absolute;left:-60px;top:1690px;width:1200px;height:320px;background:#120a24;transform:rotate(-1.6deg);z-index:12}
.leg{position:absolute;left:0;width:1080px;top:1225px;height:335px;z-index:30;display:flex;flex-direction:column;align-items:center;justify-content:center}
#leg0{top:1262px;height:300px}
.ln{display:flex;justify-content:center;align-items:center;white-space:nowrap;line-height:1}
.w{display:inline-block;font-weight:900;opacity:0;color:#fff;-webkit-text-stroke:12px #120a24;paint-order:stroke fill;letter-spacing:-.015em;padding:0 .1em .04em}
.w.f{-webkit-text-stroke:0;padding:0 .14em .1em;border-radius:.06em;margin:0 .05em}
.gancho{position:absolute;left:0;width:1080px;text-align:center;z-index:5;font-weight:900;letter-spacing:-.035em;line-height:.9;color:#ffe100;white-space:nowrap}
#trilho{position:absolute;left:60px;top:284px;width:960px;height:10px;background:rgba(18,10,36,.35);border-radius:9px;z-index:40}
#barra{height:10px;width:960px;background:#fff;border-radius:9px;transform-origin:0 50%;transform:scaleX(0)}
.selo{position:absolute;left:60px;top:308px;z-index:40;height:62px;padding:0 24px 6px;display:flex;align-items:center;gap:14px;font-size:38px;font-weight:800;border-radius:10px;opacity:0;white-space:nowrap}
.selo svg{width:38px;height:38px;stroke-width:4;position:relative;top:3px}
#s1{background:#120a24;color:#fff}#s1 svg{color:#ff6b52}#s2{background:#c6ff1a;color:#120a24}
#fim{position:absolute;inset:0;background:#5b2bff;z-index:60;opacity:0;overflow:hidden}
#fim .faixa{position:absolute;left:-100px;top:1130px;width:1300px;height:900px;background:#ffd500;transform:rotate(-5deg)}
#cartao{position:absolute;left:110px;top:400px;width:860px;padding:80px 70px;background:#fff8f2;border-radius:28px;box-shadow:18px 18px 0 #120a24;opacity:0}
#cartao img{display:block;width:720px;margin:0 auto}
#convite{position:absolute;left:0;width:1080px;top:1205px;text-align:center;font-weight:900;letter-spacing:-.02em;color:#120a24;opacity:0}
#perfil{position:absolute;left:0;width:1080px;top:1375px;text-align:center;opacity:0}
#perfil b{display:inline-block;padding:18px 48px 26px;border-radius:18px;background:#120a24;color:#ffe100;font-size:60px;font-weight:800}
"""


class Karaoke(Cena):
    def rosto_grande(self):
        """Rosto muito próximo (comum em vídeo deitado): sem palavra atrás da cabeça, legenda mais baixa e menor, para livrar a boca."""
        ys = [f["y"] * 1920 for f in self.rosto["faces"]]; return float(np.median(ys)) - self.topo(0, self.ve, 50) > 560

    def desce_max(self, s, e):
        """Quanto dá para descer a imagem sem a boca chegar na legenda (rosto grande)."""
        ys = [f["y"] * 1920 for f in self.rosto["faces"] if s - .1 <= f["t"] < e + .1]; y = max(ys) if ys else 800
        return 1307 - (y + .31 * (y - self.topo(s, e, 50)))

    def frases(self):
        """Quebra a fala em frases curtas (pontuação, pausa e emenda) e marca as palavras fortes e as gigantes."""
        W, em = self.palavras, self.R["emendas"][1:]
        blocos, atual = [], []
        for w in W:
            if atual and any(atual[-1]["start"] < e - .05 <= w["start"] for e in em):
                blocos.append(atual); atual = []
            atual.append(w)
        blocos.append(atual)
        grupos = [c["words"] for b in blocos for c in rk.captions([dict(w) for w in b], self.ve, 6, 27)]
        gig = {}
        for s in self.R["cenas"]:   # uma palavra grande do roteiro que é dita sozinha vira gigante atrás da cabeça
            for x in s["palavras"]:
                a = limpa(x["em"]); gig[a] = x["t"]
        if self.rosto_grande(): gig = {}
        F, ultimo = [], -2
        for n, ws in enumerate(grupos):
            for w in ws:
                k = limpa(w["word"]); w["t"] = "f" if k in self.R["fortes"] else ""
                if n and k in gig and abs(gig[k] - w["start"]) < .1 and not any(x.get("t") == "g" for x in ws) and n - ultimo > 1 and len(ws) > 1:
                    w["t"] = "g"; ultimo = n
            if not any(w.get("t") for w in ws):   # toda frase precisa de um destaque
                max(ws, key=lambda w: len(limpa(w["word"])))["t"] = "f"
            linhas = [[]]
            for w in ws:
                if w["t"] == "f" and len(limpa(w["word"])) > 5: linhas += [[w], []]
                else:
                    if len(" ".join(x["word"] for x in linhas[-1] + [w])) > 17: linhas.append([])
                    linhas[-1].append(w)
            F.append([l for l in linhas if l])
        return F

    def montar(self, pasta):
        T, ve = self.tema, self.ve; js, ft, som = self.js, self.ft, self.som; fundo, frente, caps = [], [], []; emendas = self.R["emendas"]
        larg = lambda t: self.larg(t, 900); F = self.frases()
        ini = [f[0][0]["start"] - .04 for f in F]
        plano = [next((e for e in emendas if abs(e - s) < .3), max(0, s)) for s in ini]; plano[0] = 0
        for i in range(1, len(plano)): plano[i] = max(plano[i], plano[i - 1] + .2)
        nomes = list(T.CORES); grande = self.rosto_grande(); cabeca = 9999
        for n, ls in enumerate(F):
            s, e = plano[n], plano[n + 1] if n + 1 < len(F) else ve; ws = [w for l in ls for w in l]
            cor, cg, slab, st = T.CORES[nomes[n % len(nomes)]]
            gig = [w for w in ws if w["t"] == "g"]; muro = ""
            if not gig and n:
                rep = esc(" ".join([nua(max((w for w in ws if w["t"] == "f"), key=lambda w: len(w["word"]))["word"])] * 5))
                for r in range(4):
                    muro += f'<div class="muro" id="m{n}-{r}" style="top:{385 + r * 235}px;color:{cg}">{rep}</div>'
                    ft(f"#m{n}-{r}", f"x:{0 if r % 2 else -260}", f"x:{-260 if r % 2 else 0}", s, e - s + .2, "none")
            fundo.append(f'<div class="cor" id="c{n}" style="background:{cor}">{muro}</div>')
            if n:
                lado = ["inset(0% 100% 0% 0%)", "inset(100% 0% 0% 0%)", "inset(0% 0% 0% 100%)", "inset(0% 0% 100% 0%)"][n % 4]
                ft(f"#c{n}", f'opacity:1,clipPath:"{lado}"', 'opacity:1,clipPath:"inset(0% 0% 0% 0%)"', s, .16)
                js.append(f'tl.set("#c{n - 1}",{{opacity:0}},{s + .2:.3f});tl.set("#c{n - 1}",{{zIndex:2}},{s:.3f});')
                if n % 2: som("swipe" if n % 4 == 1 else "whoosh", s - .05, -12, .3, variant=n % 2)
            else: self.mostra("#c0", 0)
            js.append(f'tl.set("#c{n}",{{zIndex:3}},{s:.3f});')
            z = 1.0 if gig or n == 0 else ZOOM[n % 4]
            topo = self.topo(s, e, 20); dy = max(0, 652 - topo) if gig else max(0, 690 - topo) if n == 0 else max(45, 430 - topo)
            if grande: dy = max(0, min(dy, self.desce_max(s, e))); z = 1.0
            if grande and n == 0: cabeca = topo + dy
            v = f'transformOrigin:"{self.rosto_x(s, e):.1f}% 50%",scale:{z},x:{(z - 1) * 380 * (1 if n % 2 else -1):.0f},y:{min(dy, 420):.0f}'
            if n == 0: js.insert(0, f'gsap.set("#cam-jump",{{{v}}});')
            js.append(f'tl.set("#cam-jump",{{{v}}},{s:.4f});'); ft("#cam-breath", "scale:1", "scale:1.018", s, e - s, "none")
            for w in gig:
                t = nua(w["word"]); px = min(285, int(930 / (larg(t) * .97))); t0 = max(s, w["start"] - .05); x = 700 if n % 2 else -700
                fundo.append(f'<div class="gig" id="g{n}" style="font-size:{px}px;top:{602 - round(.86 * px)}px;color:{cg}">{esc(t)}</div>')
                js.append(f'tl.set("#g{n}",{{opacity:1}},{t0:.3f});tl.set("#g{n}",{{opacity:0}},{e:.3f});')
                ft(f"#g{n}", f"x:{x},skewX:{-14 if x > 0 else 14}", "x:0,skewX:0", t0, .2, "back.out(1.3)"); som("bass_impact", t0, -9, .45)
            meio = {id(w) for w in gig if w is not ws[0] and w is not ws[-1]}
            linhas = [[dict(w, t="") if id(w) in meio else w for w in l if w["t"] != "g" or id(w) in meio] for l in ls]; linhas = [l for l in linhas if l]
            tam = []
            for l in linhas:
                forte = any(w["t"] == "f" for w in l); tot = sum(larg(w["word"]) + (.38 if w["t"] == "f" else .2) for w in l)
                tam.append(min(200 if forte else 120 if gig else 92, int(900 / tot)))
            alt = sum(q * 1.14 for q in tam); teto = 240 if grande else 290 if n == 0 else 330
            if alt > teto: tam = [int(q * teto / alt) for q in tam]
            bloco, j = "", 0
            for l, q in zip(linhas, tam):
                bloco += f'<div class="ln" style="font-size:{q}px;margin:{q * .035:.0f}px 0">'
                for w in l:
                    i = f"p{n}-{j}"; j += 1; t = max(s, w["start"] - .04)
                    est = f"background:{slab};color:{st}" if w["t"] == "f" else ""
                    bloco += f'<span class="w {w["t"]}" id="{i}" style="{est}">{esc(w["shown"])}</span>'
                    if w["t"] == "f":
                        v = ["scale:.2,rotation:-9", "x:520,rotation:5", "y:190,scale:.8", "x:-520,rotation:-5"][(n + j) % 4]
                        ft(f"#{i}", f"opacity:0,{v}", f"opacity:1,x:0,y:0,scale:1,rotation:{[-2.2, 1.6, -1.2][(n + j) % 3]}", t, .17, "back.out(1.9)")
                        if not gig and n % 2 == 0: som("pop", t, -14, .2, variant=(n // 2) % 2)
                    else: ft(f"#{i}", "opacity:0,scale:.5,y:30", "opacity:1,scale:1,y:0", t, .1)
                bloco += "</div>"
            a, b = round(max(0, ini[n]), 4), round(max(ini[n] + .05, ini[n + 1]) if n + 1 < len(F) else ve - .1, 4)
            frente.append(f'<div class="clip leg" id="leg{n}" data-start="{s:.4f}" data-duration="{e - s:.4f}" data-track-index="50">{bloco}</div>')
            caps.append({"id": f"leg{n}", "start": a, "end": b, "text": " ".join(w["shown"] for w in ws), "words": ws})
        gan = ""; top = 318; gs = [x for x in (self.R["gancho"].get("pequena"), self.R["gancho"]["grande"]) if x]; ps = [min(230, int(960 / (larg(t) * .96))) for t in gs]
        k = min(1, (cabeca + 25 - top) / (.92 * sum(ps)))   # o gancho cabe acima do cabelo
        for i, (t, px) in enumerate(zip(gs, ps)):
            px = int(px * k)
            gan += f'<div class="gancho" id="gan{i}" style="font-size:{px}px;top:{top}px">{esc(t)}</div>'; top += int(px * .92)
            js.append(f'tl.fromTo("#gan{i}",{{scale:1}},{{scale:1.03,duration:1.9,ease:"none"}},0);tl.set("#gan{i}",{{opacity:0}},{plano[1] if len(plano) > 1 else ve:.3f});')
        selo = ""
        if S := self.R["selo"]:
            rk.ensure_icons(["x", "check"])
            ft("#s1", "opacity:0,x:-300", "opacity:1,x:0", S["inicio"] + .1, .25, "back.out(1.5)"); js.append(f'tl.set("#s1",{{opacity:0}},{S["t"] + .1:.3f});')
            ft("#s2", "opacity:0,scale:1.35", "opacity:1,scale:1", S["t"] + .1, .24, "back.out(2)"); som("success", S["t"] + .1, -12, .7)
            selo = f'<div class="selo" id="s1">{rk.icon("x", "")}{esc(S["antes"])}</div><div class="selo" id="s2">{rk.icon("check", "")}{esc(S["depois"])}</div>'
        js.append(f'tl.fromTo("#barra",{{scaleX:0}},{{scaleX:1,duration:{ve},ease:"none"}},0);tl.set("#fim",{{opacity:1}},{ve:.3f});')
        ft("#fim", 'clipPath:"inset(100% 0% 0% 0%)"', 'clipPath:"inset(0% 0% 0% 0%)"', ve - .001, .2)
        ft("#cartao", "opacity:0,scale:.6,rotation:-8", "opacity:1,scale:1,rotation:-2", ve + .12, .35, "back.out(1.5)")
        ft("#convite", "opacity:0,y:160", "opacity:1,y:0", ve + .55, .3, "back.out(1.6)"); ft("#perfil", "opacity:0,scale:.5", "opacity:1,scale:1", ve + .95, .3, "back.out(1.8)")
        som("whoosh", ve - .05, -12, .4); som("bass_impact", ve + .2, -13, .5); som("message_sent", ve + .95, -13, .4)
        frase = self.R["final"]["frase"]; px = min(104, int(980 / (larg(frase))))
        if self.marca == "sem":
            s, px = self.cabe(frase, 940, 190, 130, 900); ex = self.R["final"]["extra"]
            final = (f'<div id="fim"><div class="faixa"></div><div id="cartao" style="background:none;box-shadow:none;left:60px;width:960px;top:{860 - int(px * 1.1)}px;padding:0;text-align:center;color:#ffe100;font-size:{px}px;font-weight:900;line-height:1.02;letter-spacing:-.03em">{s}</div>'
                     f'<div id="convite" style="font-size:80px">{esc(ex or "")}</div><div id="perfil"></div></div>')
        else:
            final = (f'<div id="fim"><div class="faixa"></div><div id="cartao"><img src="assets/logo-central.svg" alt="{self.alt}"></div>'
                     f'<div id="convite" style="font-size:{px}px">{esc(frase)}</div><div id="perfil"><b>{esc(self.perfil)}</b></div></div>')
        self.fotos(pasta)
        m = self.pagina(videos=[{"id": "pessoa", "start": 0, "duration": ve, "track": 0, "src": "camera-alpha.webm"}], scenes_html='<div id="chao"></div>', css=CSS + (".leg,#leg0{top:1332px;height:240px}" if grande else ""), caps=[], world_back="".join(fundo) + gan)
        m = m.replace('<div id="grain"></div>', "".join(self.html_fim) + "".join(frente) + f'<div id="trilho"><div id="barra"></div></div>{selo}{final}<div id="grain"></div>', 1)
        return self.grava(m, caps)

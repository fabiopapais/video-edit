"""Motor CLÁSSICO: a imagem real, legenda nas cores da marca e peças discretas (tarja, lista, cartela)."""
from base import *

CSS = FONTES + """
#bg{background:var(--escura)}
.leg{position:absolute;left:0;width:1080px;bottom:380px;display:flex;justify-content:center;z-index:30}
.leg .cx{opacity:0;width:fit-content;max-width:800px;padding:16px 40px 24px;border-radius:20px;background:var(--escura);color:var(--claro);font-size:60px;line-height:1.2;font-weight:600;text-align:center;text-wrap:balance}
.leg b{color:var(--realce);font-weight:inherit}
.pc{position:absolute;opacity:0;z-index:12;background:var(--claro);color:var(--escura)}
.tarja{left:0;bottom:600px;display:flex;align-items:center;gap:40px;padding:28px 56px 28px 36px;border-radius:0 72px 0 0}
.tarja .mono{height:118px}.tarja .nome{display:block;height:46px}
.tarja p{color:var(--forte);font-size:32px;font-weight:600;letter-spacing:.09em;margin-top:14px;line-height:1.2}
.dest{left:0;right:96px;bottom:370px;padding:36px 80px 14px 96px;border-radius:0 120px 0 0}
.dest h1{position:relative;color:var(--forte);font-size:58px;font-weight:600;line-height:1.08;margin-bottom:20px}
.dest .li{position:relative;display:flex;align-items:center;gap:32px;padding:14px 0 18px;font-size:50px;line-height:1.2;font-weight:600;color:var(--forte);opacity:0}
.dest .li i{position:absolute;left:0;top:0;height:2px;width:100%;background:var(--destaque)}
.dest .li img,.dest .li svg{width:46px;height:46px;color:var(--icone);stroke-width:3;flex:none}
.dest .ap{opacity:0;font-size:42px;line-height:1.2;color:var(--escura);padding:0 0 18px 78px}
.fluxo{left:0;right:96px;bottom:596px;padding:26px 60px;border-radius:0 96px 0 0;display:flex;align-items:flex-start;justify-content:space-between}
.fluxo .et{width:236px;text-align:center;line-height:1.15;font-weight:600;color:var(--forte);opacity:0}
.fluxo .et svg{display:block;width:74px;height:74px;margin:0 auto 12px;stroke-width:1.6;color:var(--icone)}
.fluxo .fio{flex:1;height:3px;background:var(--destaque);margin-top:36px;transform-origin:0 50%}
#fim{position:absolute;inset:0;background:var(--claro);opacity:0;z-index:50}
#logo-anim{z-index:51}
#fim-txt{position:absolute;left:0;width:1080px;top:1140px;z-index:52;text-align:center}
#fim-txt p{opacity:0}
#fim-txt .ch{color:var(--forte);font-size:56px;font-weight:600;margin-bottom:34px}
#fim-txt .pf{display:inline-block;padding:22px 52px 26px;border-radius:999px;background:var(--escura);color:var(--claro);font-size:46px;line-height:1.2;font-weight:600;letter-spacing:.04em}
"""


def paleta(sem):
    """Cores da marca ou, sem ela, neutras."""
    c = marca.cores(sem); return ":root{" + ";".join(f"--{k}:{c[k]}" for k in ("claro", "destaque", "forte", "escura", "realce", "icone")) + "}"


class Classico(Cena):
    def montar(self, pasta):
        R, ve, js = self.R, self.ve, self.js; lim = R["emendas"] + [ve]
        for i, (a, b) in enumerate(zip(lim, lim[1:])):
            v = f'transformOrigin:"{self.rosto_x(a, b):.1f}% 45%",scale:{1.045 if i % 2 else 1}'
            if i == 0: js.append(f'gsap.set("#cam-jump",{{{v}}});')
            js.append(f'tl.set("#cam-jump",{{{v}}},{a:.4f});')
        ocultar = []   # enquanto a lista está na tela, ela mostra a fala e a legenda sai
        for n, s in enumerate(R["cenas"]):
            fim = s["t1"] - .22
            if s["marca"]:
                i = self.id(); mono = '<img class="mono" src="assets/logo-simbolo.svg" alt="">' if marca.tem("simbolo") else ""
                self.html.append(f'<div class="pc tarja" id="{i}">{mono}<div><img class="nome" src="assets/logo-nome.svg" alt="{self.nome}">{f"<p>{self.descricao}</p>" if self.descricao else ""}</div></div>')
                self.entra(f"#{i}", s["marca"], "x:-120", .5); self.sai(f"#{i}", min(fim, s["marca"] + 3.4), .3)
            I = s["itens"]
            if len(I) < 2 or s["ja_visiveis"]: continue
            titulo = lambda t: next((x for x, q in reversed(s["chapeus"]) if x and q <= t), "")
            if len(I) <= 3 and (fim - s["t0"]) / len(I) > 2.2:   # itens espaçados na fala: faixa de etapas, com a legenda junto
                i = self.id(); et = ""; rk.ensure_icons([x["icone"] for x in I] + ["check", "x"])
                for k, x in enumerate(I):
                    txt, px = self.cabe(x["texto"], 236, 38, 32, 600)
                    if k: et += f'<div class="fio" id="{i}f{k}"></div>'; self.ft(f"#{i}f{k}", "scaleX:0", "scaleX:1", x["t"] - .45, .45, "power2.out")
                    et += f'<div class="et" id="{i}-{k}" style="font-size:{px}px">{rk.icon({"certo": "check", "errado": "x"}.get(x["estado"], x["icone"]), "")}{txt}</div>'; self.entra(f"#{i}-{k}", x["t"] - .05, "y:20", .4)
                self.html.append(f'<div class="pc fluxo" id="{i}">{et}</div>'); self.entra(f"#{i}", I[0]["t"] - .35, "x:-80", .45); self.sai(f"#{i}", fim, .22); continue
            grupos = [I[k:k + 4] for k in range(0, len(I), 4)]
            for n_g, g in enumerate(grupos):
                ult = next(k for k, w in enumerate(self.palavras) if w["start"] >= g[-1]["t"] - .02)
                while self.palavras[ult]["word"][-1:] not in ".,?!;:" and ult + 1 < len(self.palavras) and self.palavras[ult + 1]["start"] < fim: ult += 1
                resto = []   # o fim da frase, quando é curto, entra como apoio da lista
                if self.palavras[ult]["word"][-1:] not in ".?!":
                    for w in self.palavras[ult + 1:]:
                        if w["start"] >= s["t1"] - .05: break
                        resto.append(w)
                        if w["word"][-1:] in ".?!": break
                apoio = nua(" ".join(w["shown"] for w in resto)) if n_g + 1 == len(grupos) else ""
                if len(apoio) > 34: apoio = ""
                t0 = s["t0"] if n_g == 0 else g[0]["t"] - .3
                t1 = grupos[n_g + 1][0]["t"] - .35 if n_g + 1 < len(grupos) else fim if apoio or not resto else resto[0]["start"] - .04
                i = self.id(); li = ""; rk.ensure_icons(["check", "x"])
                for k, x in enumerate(g):
                    sinal = rk.icon("check" if x["estado"] == "certo" else "x", "") if x["estado"] else ('<img src="assets/logo-marcador.svg" alt="">' if self.marca != "sem" and marca.tem("marcador") else rk.icon("check", ""))
                    li += f'<div class="li" id="{i}-{k}"><i></i>{sinal}<span>{esc(x["texto"])}</span></div>'; self.entra(f"#{i}-{k}", x["t"] - .08, "x:-24", .35)
                if apoio: li += f'<p class="ap" id="{i}-a">{esc(apoio)}</p>'; self.entra(f"#{i}-a", resto[0]["start"] - .08, "x:-24", .35)
                h = titulo(g[0]["t"])
                self.html.append(f'<div class="pc dest" id="{i}">{f"<h1>{esc(h)}</h1>" if h else ""}{li}</div>')
                self.entra(f"#{i}", t0, "x:-80", .45); self.sai(f"#{i}", t1, .2); ocultar.append((t0, t1))
        caps = self.legendas(9, 44)
        # a legenda só volta depois que a lista saiu
        leg = ""
        for c in caps:
            mostra = [w for w in c["words"] if not any(a - .1 <= w["start"] < b - .02 for a, b in ocultar)]
            if len(mostra) < len(c["words"]) and len(mostra) < 2: mostra = []
            if not mostra: continue
            ini = max([c["start"] if mostra[0] is c["words"][0] else mostra[0]["start"] - .04] + [b for a, b in ocultar if a <= mostra[0]["start"] < b + .3])
            fim = min([c["end"]] + [a for a, b in ocultar if a > ini])
            if fim - ini < .25: continue
            _, px = self.cabe(" ".join(w["shown"] for w in mostra), 700, 60, 60, 600)   # no máximo duas linhas, para não subir sobre as peças
            tam = f' style="font-size:{px}px"' if px < 60 else ""
            t = " ".join(f'<b>{esc(w["shown"])}</b>' if limpa(w["word"]) in R["fortes"] else esc(w["shown"]) for w in mostra)
            leg += f'<div id="{c["id"]}" class="clip leg" data-start="{ini:.4f}" data-duration="{fim - ini:.4f}" data-track-index="50"><div id="{c["id"]}-c" class="cx"{tam}>{t}</div></div>'
            self.ft(f'#{c["id"]}-c', "opacity:0,y:10", "opacity:1,y:0", ini, .14)
        self.fotos(pasta)
        js.append(f'tl.to("#fim",{{opacity:1,duration:.2,ease:"power1.out"}},{ve - .2:.3f});')
        if self.marca == "sem": self.entra("#fim-txt .ch", ve + .15, "y:24", .5)
        else: self.entra("#fim-txt .ch", ve + self.t_final, "y:24", .5); self.entra("#fim-txt .pf", ve + self.t_final + .3, "y:24", .5)
        if self.marca != "sem": final = f'<div id="fim"></div>{self.logo_final(2)}<div id="fim-txt"><p class="ch">{esc(R["final"]["frase"])}</p><p class="pf">{esc(self.perfil)}</p></div>'
        else:
            s, px = self.cabe(R["final"]["frase"], 860, 120, 84, 700); final = f'<div id="fim"></div><div id="fim-txt" style="top:800px"><p class="ch" style="font-size:{px}px;line-height:1.1;font-weight:700">{s}</p><p class="ch">{esc(R["final"]["extra"] or "")}</p></div>'
        m = self.pagina(videos=[{"id": "cam", "start": 0, "duration": ve, "track": 0, "src": "camera-hd.mp4"}], scenes_html="".join(self.html), css=paleta(self.marca == "sem") + CSS + getattr(self.tema, "CSS", ""), caps=[])
        m = m.replace('<div id="grain"></div>', "".join(self.html_fim) + leg + final + '<div id="grain"></div>', 1)
        return self.grava(m, caps)

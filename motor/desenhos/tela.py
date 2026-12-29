"""Base dos desenhos do heditor guiados pelo roteiro. Cada estilo diz onde ficam a pessoa, o título, o conteúdo e a legenda,
as cores e as formas; tempos, tamanhos de letra, câmera, sons e encerramento saem daqui. Exemplo pequeno: revista.py.

Coordenadas em pixels da tela de 1080x1920, sempre (x, y, largura, altura). Três arranjos: "fala" (palavra grande, logo ou mensagem), "lista" (itens ou foto) e "so" (a pessoa, sem nada mais)."""
import html, json, shutil
from pathlib import Path
from PIL import ImageFont
import reelkit as rk

e = html.escape
FPS = 30


def mistura(a, b, p):
    """Cor a, com a fração p de b."""
    return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - p) + int(b[i:i + 2], 16) * p):02x}" for i in (1, 3, 5))


CSS = """
.glow,.floor,#horizon,.speed,.conf,#rig-aura,#vignette,#cam-tint,#cam-scan,#grain{display:none}
#rig{width:1080px;height:1920px;z-index:10}#squeeze{inset:auto;transform-origin:50% 50%}#frame{border-radius:0;box-shadow:none;background:none}#border{border:0;border-radius:0;box-shadow:none;overflow:visible}
#cam-zoom{inset:auto;left:0;top:0;width:1080px;height:1920px;transform-origin:0 0}#cam-breath,#cam-jump{transform-origin:var(--rosto)}
#cenario{position:absolute;inset:0;z-index:1}#frente{position:absolute;inset:0;z-index:12}
.cena{position:absolute;inset:0;opacity:0}.cena>*{position:absolute;opacity:0}
.titulo,.palavra,.msg,.item{display:flex;align-items:center;white-space:nowrap;line-height:1.1}.titulo.duas{white-space:normal;text-wrap:balance}
.palavra,.msg{justify-content:center}.palavra b{display:inline-block;font-weight:inherit;line-height:1.05}
.item .ic{width:1.1em;height:1.1em;stroke-width:2}.msg{gap:.35em}.msg .ic{width:1.1em;height:1.1em;stroke-width:2.2}
.logo{display:flex;align-items:center;justify-content:center}.logo img{width:100%;height:100%;object-fit:contain}
.foto{display:flex;align-items:center;justify-content:center}.foto img{max-width:100%;max-height:100%}
.cap{width:100%;word-spacing:-.12em;text-transform:none;letter-spacing:0;-webkit-text-stroke:0;text-shadow:none;line-height:1.16}.cap .w{opacity:1}
#fim{position:absolute;inset:0;z-index:35;opacity:0}#fim>*{position:absolute;left:0;width:1080px;text-align:center;opacity:0}
#f-logo img{width:640px;height:440px;object-fit:contain}#f-frase{line-height:1.08;white-space:nowrap}#f-perfil span{display:inline-block;padding:22px 56px 26px;line-height:1.1}
"""


class Tela:
    ID = ""
    C = {}                  # cores do estilo, por papel
    COMPLETA = {}           # com a marca completa: papel -> cor da marca (motor/marca.py: escura, claro, forte, destaque_claro...)
    FONTES = {"Geist": "Geist-VF.ttf"}
    TITULO, ITEM, PALAVRA, MSG, FRASE = (("Geist", 700, px) for px in (64, 54, 170, 76, 104))   # letra, peso, tamanho máximo
    LEGENDA = {"caixa": (90, 1390, 900, 160), "letra": ("Geist", 700, 68), "grupo": (4, 22), "ativa": {"color": "#ffd84d"}, "dita": {"color": "#ffffff"}}
    ONDE = {"fala": {}, "lista": {}}    # cada um: cam, titulo, quadro
    COLUNAS, POR_PAGINA, VAO = 1, 4, 22
    FOLGA = {"titulo": 0, "item": 150, "palavra": 0, "msg": 150}   # largura gasta com ícone e margens
    CAIXA_ALTA = ()         # quais textos saem em maiúsculas: titulo, item, palavra, msg, frase
    DUAS_LINHAS = False
    ROSTO_ALTURA = .47      # onde o centro do rosto fica na janela (0 = topo)
    CABECA = .62            # quanto da altura da janela a cabeça ocupa
    RECORTE = False         # True: só a pessoa, sem a sala
    SOLTA = False           # True (com RECORTE): sem janela, a pessoa pode ficar mais estreita que a caixa
    LOGO_ESCURO = True      # o fundo é escuro (o logo clareia)
    SONS = {}
    CSS = ""

    # ---- o que cada estilo costuma trocar
    def cenario(self): return ""                          # atrás da pessoa
    def frente(self): return ""                           # na frente da pessoa, atrás dos textos
    def moldura(self): return ""                          # preso à janela da pessoa
    def fundo_fim(self): return ""
    def entra_titulo(self, i, t): self.FT(i, "opacity:0,y:16", "opacity:1,y:0", t - .04, .22)
    def entra_item(self, i, t, m, it): self.FT(i, "opacity:0,y:28", "opacity:1,y:0", t - .08, .28)
    def entra_palavra(self, i, t, golpe, clima): self.FT(i, f"opacity:.94,scale:{1.16 if golpe else 1.07}", "opacity:1,scale:1", t - .045, .22, "power4.out")
    def cena(self, k, s): pass                            # algo a mais em cada cena
    def html_item(self, it, m, ic): return f'{rk.icon(ic)}<span>{self.tx("item", it["texto"])}</span>'
    def html_palavra(self, x): return f'<b>{self.tx("palavra", x["texto"])}</b>'

    # ---- ferramentas
    def __init__(self, work):
        self.w = Path(work); self.obra, self.R = (json.loads((self.w / f).read_text()) for f in ("obra.json", "roteiro-resolvido.json"))
        self.marca = rk.load_brand(self.w); self.tem_marca = self.obra["marca"] != "sem"; self.C = dict(self.C)
        if self.obra["marca"] == "completa": self.C.update({k: self.obra["cores"][v] for k, v in self.COMPLETA.items()})
        self.js, self.som, self._n, self._f = [], [], 0, {}; self.ve = self.R["ve"]; self.dur = round(self.ve + 4.0, 3)
        r = json.loads((Path(self.obra["projeto"]) / "trabalho/comum/rosto.json").read_text()); meio = lambda v: sorted(v)[len(v) // 2]
        self.rosto = (meio([f["x"] for f in r["faces"]]) * 1080, meio([f["y"] for f in r["faces"]]) * 1920); self.meia = max(90, self.rosto[1] - meio(r["topo"])); self.faces = r["faces"]

    def nid(self): self._n += 1; return f"i{self._n}"
    def S(self, sel, v, t): self.js.append(f'S("{sel}",{{{v}}},{max(0, t):.3f});')
    def TO(self, sel, v, t, d, ease="power2.in"): self.js.append(f'TO("{sel}",{{{v},duration:{d},ease:"{ease}"}},{max(0, t):.3f});')
    def FT(self, sel, a, b, t, d, ease="power3.out"): self.js.append(f'FT("{sel}",{{{a}}},{{{b},duration:{d},ease:"{ease}"}},{max(0, t):.3f});')
    def some(self, sel, t): self.TO(sel, "opacity:0", t - .12, .1); self.S(sel, "opacity:0", t)
    def tx(self, papel, txt): return e(txt.upper() if papel in self.CAIXA_ALTA else txt)

    def toca(self, nome, t):
        """Som do estilo no papel 'nome' (troca, item, errado, palavra, golpe, logo, msg, fim)."""
        pad = {"troca": ("whoosh", -15, .35), "item": ("mouse_click", -16, .2), "errado": ("error_ding", -16, .3), "palavra": ("pop", -15, .2), "golpe": ("bass_impact", -6, .6), "logo": ("swipe", -15, .3), "msg": ("message_sent", -13, .4), "fim": ("magic_sparkle", -14, .9)}
        s = {**pad, **self.SONS}.get(nome)
        if s: self.som.append({"category": s[0], "time": round(min(max(0, t), self.dur - .1), 3), "gain_db": s[1], "length": s[2]})

    def larg(self, txt, px, letra):
        fam, peso = letra[0], letra[1]
        if (fam, peso) not in self._f:
            f = self._f[fam, peso] = ImageFont.truetype(str(rk.FONTS / self.FONTES.get(fam, "Geist-VF.ttf")), 200)
            if "-VF" in self.FONTES.get(fam, "Geist-VF.ttf"):
                ex = f.get_variation_axes(); f.set_variation_by_axes([peso if a["name"] in (b"Weight", "Weight") else a["default"] for a in ex])
        return self._f[fam, peso].getlength(txt) / 200 * px

    def cabe(self, txt, largura, letra, linhas=1):
        """Maior tamanho de letra em que o texto cabe na largura (em até duas linhas, se linhas=2)."""
        px = letra[2]; p = txt.split()
        if linhas == 2 and len(p) > 1: w = min(max(self.larg(" ".join(p[:i]), px, letra), self.larg(" ".join(p[i:]), px, letra)) for i in range(1, len(p)))
        else: w = self.larg(txt, px, letra)
        return int(min(px, px * largura / max(w, 1) * .985))

    def caixa(self, c, letra=None, px=None):
        x, y, w, h = c; s = f"left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;height:{h:.0f}px"
        return s + (f";font-family:{letra[0]};font-weight:{letra[1]};font-size:{px}px" if letra else "")

    def desenha(self, i, t, d, comprimento=1400):
        """Risca aos poucos um traço de SVG."""
        self.js.append(f'gsap.set("{i}",{{strokeDasharray:{comprimento},strokeDashoffset:{comprimento}}});'); self.FT(i, f"strokeDashoffset:{comprimento}", "strokeDashoffset:0", t, d, "power1.inOut")

    def grade(self, n, col=None):
        """Caixas dos itens dentro do quadro da lista."""
        x, y, w, h = self.ONDE["lista"]["quadro"]; col = min(col or self.COLUNAS, n); lin = -(-n // col); v = self.VAO; a = (w - v * (col - 1)) / col; b = min((h - v * (lin - 1)) / lin, self.alto_item(n))
        y += (h - (b * lin + v * (lin - 1))) / 2 if self.CENTRALIZA else 0
        return [(x + (m % col) * (a + v), y + (m // col) * (b + v), w if col == 2 and n % 2 and m == n - 1 else a, b) for m in range(n)]   # sobrou um: ocupa a linha
    CENTRALIZA = True
    ADAPTA = False          # True: usa uma coluna só quando o texto ficaria pequeno em duas

    def lista(self, x):
        """Caixas e tamanho de letra: a lista inteira no mesmo tamanho."""
        def tenta(col): cx = self.grade(len(x), col); return min(min(self.cabe(self.tx("item", it["texto"]), b[2] - self.FOLGA["item"], self.ITEM), int(b[3] * .55)) for it, b in zip(x, cx)), cx
        a = tenta(None); b = tenta(1) if self.ADAPTA else a; return b if b[0] > a[0] * 1.15 else a
    def alto_item(self, n): return 170

    def enquadra(self, c):
        """Escala e posição do vídeo para o rosto ficar bem na janela, sem sobrar borda."""
        w, h = c[2:4]; z = max(0 if self.SOLTA else w / 1080, h / 1920, min(1, self.CABECA * h / (2 * self.meia))); prende = lambda v, m: min(0, max(m, v))
        x = w * c[4] - self.rosto[0] * z if len(c) > 4 else w / 2 - self.rosto[0] * z if self.SOLTA else prende(w / 2 - self.rosto[0] * z, w - 1080 * z)   # quinto número: rosto fora do meio (só com RECORTE)
        return x, prende(h * self.ROSTO_ALTURA - self.rosto[1] * z, h - 1920 * z), z

    def fases(self, s):
        """Arranjos da cena no tempo: [(início, arranjo)]. A pessoa ocupa a tela até a palavra chegar; depois da lista, a palavra ganha o lugar dela."""
        t0 = s["t0"]; T = [x["t"] for x in s["palavras"]] + [t for t in (s["marca"], s["mensagem"] and s["mensagem"]["t"]) if t]; so = "so" in self.ONDE
        if s["itens"] or s["imagem"]: return [(t0, "lista"), (min(T) - .3, "fala")] if T and s["itens"] and not s["imagem"] and min(T) > s["itens"][-1]["t"] + .3 else [(t0, "lista")]
        if not T: return [(t0, "so" if so else "fala")]
        return [(t0, "so"), (min(T) - .3, "fala")] if so and min(T) - t0 > 1.2 else [(t0, "fala")]

    # ---- montagem
    def build(self, track, drop):
        R, C, ve = self.R, self.R["cenas"], self.ve; assets = rk.setup_assets(self.w); rk.prepare_voice(self.w)
        rk.ensure_icons(sorted({x["icone"] for s in C for x in s["itens"]} | {s["mensagem"]["icone"] for s in C if s["mensagem"]} | {"check", "x"}))
        (self.w / "qa").mkdir(exist_ok=True); (self.w / "qa/face-track.json").write_text(json.dumps(self.faces))
        P = [x for s in C for x in s["palavras"]]; golpe = min(P, key=lambda x: abs(x["t"] - R["virada"]))["t"] if P else None
        H, cam, ant = [], [], None
        for k, s in enumerate(C):
            F = self.fases(s); L = self.ONDE["lista" if s["imagem"] or F[-1][1] == "lista" else "fala"]; t0, t1 = s["t0"], s["t1"]; c = self.nid(); pec = []; lim = s["mensagem"]["t"] - .06 if s["mensagem"] else t1; qx, qy, qw, qh = L["quadro"]
            self.js.append(f'gsap.set("#{c}",{{opacity:1}});') if not k else self.S(f"#{c}", "opacity:1", t0); self.S(f"#{c}", "opacity:0", t1)
            for j, (t, ar) in enumerate(F):
                c4 = self.ONDE[ar]["cam"]
                if c4 != ant:
                    x, y, z = self.enquadra(c4); jan = "left:{},top:{},width:{},height:{}".format(*c4[:4]); ven = f"x:{x:.1f},y:{y:.1f},scale:{z:.4f}"
                    if ant is None: self.js.append(f'gsap.set("#squeeze",{{{jan}}});gsap.set("#cam-zoom",{{{ven}}});')
                    else: self.TO("#squeeze", jan, t - .1, .4, "power3.inOut"); self.TO("#cam-zoom", ven, t - .1, .4, "power3.inOut")
                    ant = c4; vista = (c4[0] + x, c4[1] + y, z)
                ate = F[j + 1][0] if j + 1 < len(F) else t1
                cam.append({"de": round(t + (.4 if k or j else 0), 3), "ate": round(ate - .12, 3), "x": round(vista[0], 1), "y": round(vista[1], 1), "z": round(vista[2], 4)})
            for j, (txt, t) in enumerate(s["chapeus"]):
                if not txt: continue
                fim = min(s["chapeus"][j + 1][1] - .05 if j + 1 < len(s["chapeus"]) else lim, lim); partes = []
                for m, (tf, ar) in enumerate(F):   # o título acompanha a pessoa quando ela muda de lugar no meio da cena
                    de, ate = max(t, tf), min(fim, F[m + 1][0] if m + 1 < len(F) else t1); b = self.ONDE[ar]["titulo"]
                    if ate - de < .15: continue
                    if partes and partes[-1][2] == b: partes[-1][1] = ate
                    else: partes.append([de, ate, b, self.DUAS_LINHAS and ar == "lista"])
                for m, (de, ate, b, duas) in enumerate(partes):
                    i = self.nid(); px = self.cabe(self.tx("titulo", txt), b[2] - self.FOLGA["titulo"], self.TITULO, 2 if duas else 1)
                    pec.append(f'<div class="titulo {s["clima"]}{" duas" if duas else ""}" id="{i}" style="{self.caixa(b, self.TITULO, px)}"><span>{self.tx("titulo", txt)}</span></div>')
                    self.js.append(f'gsap.set("#{i}",{{opacity:1}});') if de <= 0 else self.FT(f"#{i}", "opacity:0", "opacity:1", de + .12, .15) if m else self.entra_titulo(f"#{i}", de)
                    if ate < t1 - .02: self.some(f"#{i}", ate)
            pags = [s["itens"][a:a + self.POR_PAGINA] for a in range(0, len(s["itens"]), self.POR_PAGINA)]
            blocos = sorted([(p[0]["t"], 0, p) for p in pags] + [(x["t"], 1, x) for x in s["palavras"]] + ([(s["marca"], 2, None)] if s["marca"] else []), key=lambda b: b[0])
            for j, (t, tipo, x) in enumerate(blocos):
                ate = min(blocos[j + 1][0] - .07 if j + 1 < len(blocos) else lim, lim); ids = []
                if tipo == 0:
                    if F[0][1] == "lista" and len(F) > 1: ate = min(ate, F[1][0] - .05)   # a lista sai antes de a pessoa mudar de lugar
                    px, cx = self.lista(x)
                    for m, (it, b) in enumerate(zip(x, cx)):
                        ic = {"certo": "check", "errado": "x"}.get(it["estado"], it["icone"]); cl = {"certo": "ok", "errado": "nao"}.get(it["estado"], ""); i = self.nid(); ids.append(i)
                        dentro = f'style="{self.caixa(b, self.ITEM, px)}">{self.html_item(it, m, ic)}</div>'
                        if s["ja_visiveis"] and x is pags[0]: g = self.nid(); pec.append(f'<div class="item fantasma" id="{g}" {dentro}'); self.js.append(f'gsap.set("#{g}",{{opacity:.35}});'); self.S(f"#{g}", "opacity:0", it["t"])
                        pec.append(f'<div class="item {cl} n{m % 4}" id="{i}" {dentro}'); self.entra_item(f"#{i}", it["t"], m, it); self.toca("errado" if cl == "nao" else "item", it["t"] - .05)
                elif tipo == 1:
                    i = self.nid(); ids.append(i); clima = x["clima"] or s["clima"]; px = self.cabe(self.tx("palavra", x["texto"]), qw - self.FOLGA["palavra"], self.PALAVRA)
                    pec.append(f'<div class="palavra {clima}" id="{i}" style="{self.caixa(L["quadro"], self.PALAVRA, min(px, int(qh * .92)))}">{self.html_palavra(x)}</div>'); self.entra_palavra(f"#{i}", t, t == golpe, clima)
                    self.toca("golpe" if t == golpe else "palavra", t - .02)
                    if t == golpe: self.TO("#cam-breath", "scale:1.05", t - .06, .12, "power4.out"); self.TO("#cam-breath", "scale:1", t + .5, .6, "power3.out")
                else:
                    i = self.nid(); ids.append(i); a = min(qh, 300); pec.append(f'<div class="logo" id="{i}" style="{self.caixa((qx + qw * .1, qy + (qh - a) / 2, qw * .8, a))}"><img src="assets/logo-horizontal{"-escuro" if self.LOGO_ESCURO else ""}.svg" alt=""></div>'); self.FT(f"#{i}", "opacity:0,y:24", "opacity:1,y:0", t, .4); self.toca("logo", t - .05)
                if ate < t1 - .02: [self.some(f"#{i}", ate) for i in ids]
            if m := s["mensagem"]:
                i = self.nid(); a = min(qh, 190); px = self.cabe(self.tx("msg", m["texto"]), qw - self.FOLGA["msg"], self.MSG); pec.append(f'<div class="msg" id="{i}" style="{self.caixa((qx, qy + (qh - a) / 2, qw, a), self.MSG, px)}">{rk.icon(m["icone"])}<span>{self.tx("msg", m["texto"])}</span></div>'); self.FT(f"#{i}", "opacity:.95,scale:.88", "opacity:1,scale:1", m["t"] - .05, .3, "back.out(1.4)"); self.toca("msg", m["t"] + .05)
            if im := s["imagem"]:
                i = self.nid(); n = f"{i}{Path(im['arquivo']).suffix.lower()}"; shutil.copy(Path(self.obra["projeto"]) / "fotos" / im["arquivo"], assets / n)
                pec.append(f'<div class="foto" id="{i}" style="{self.caixa(L["quadro"])}"><img src="assets/{n}" alt=""></div>'); self.FT(f"#{i}", "opacity:0,scale:1.04", "opacity:1,scale:1", im["t"] - .05, .25); self.some(f"#{i}", im["ate"])
            if k: self.toca("troca", t0 - .1)
            H.append(f'<div class="cena" id="{c}">{"".join(pec)}</div>'); self.cena(k, s)
        for i, a in enumerate(R["emendas"]): self.js.append(f'S("#cam-jump",{{scale:{1.045 if i % 2 else 1}}},{a:.4f});')   # zoom mínimo: o corte parece outra tomada

        lg = self.LEGENDA; x, y, w, h = lg["caixa"]; fam, peso, px = lg["letra"]; caps = rk.captions(rk.load_words(self.w / "words-reviewed.json"), ve, *lg["grupo"]); caps[-1]["end"] = min(caps[-1]["end"], ve - .12)
        rk.captions_js = lambda caps, **_: self.legenda_js(caps)
        fontes = "".join(f"@font-face{{font-family:{n};src:url('assets/{f}');{'font-weight:100 900;' if '-VF' in f else ''}font-display:block}}" for n, f in self.FONTES.items() if n != "Geist")
        css = f":root{{--rosto:{self.rosto[0]:.0f}px {self.rosto[1]:.0f}px}}{fontes}{CSS}.caption{{left:{x}px;top:{y}px;width:{w}px;height:{h}px}}.cap,.cap.long{{font-family:{fam};font-weight:{peso};font-size:{px}px}}{self.CSS}"
        fim = self.fim(); keys = {"voice_end": ve, "duration": self.dur, "seed": 1, "rigStates": {"hero": {"x": 0, "y": 0, "scale": 1}}, "rig": [[0.0, "hero"]]}
        pag = rk.page(title=R["titulo"], duration=self.dur, card_w=1080, card_h=1920, face_origin="50% 40%", videos=[{"id": "cam", "start": 0, "duration": ve, "track": 0, "src": "camera-alpha.webm" if self.RECORTE else "camera-hd.mp4"}], css=css, js="".join(self.js), keys=keys, caps=caps, brand_work=self.w,
                      world_back=f'<div id="cenario">{self.cenario_pronto}</div>', scenes_html=f'<div id="frente">{self.frente_pronta}{"".join(H)}</div>{fim}').replace('<div id="border"></div>', f'<div id="border">{self.moldura()}</div>')
        (self.w / "composition/index.html").write_text(pag)
        musica = [{"start": 0.0, "end": self.dur, "mode": "full", "gain_db": 0, "track": str(track), "src": round(max(0, drop - R["virada"]), 3), "fade_in": .3, "fade_out": 1.0}] if track and track != "none" else []
        plan = {"style": self.ID, "duration": self.dur, "voice_end": ve, "max_duration": 180, "keys": keys, "captions": caps, "sound_events": sorted(self.som, key=lambda x: x["time"]), "music": musica, "cta_boost_db": 3, "mix": "voice", "camera": cam}
        for a, d in (("plan.json", plan), ("captions.json", caps)): (self.w / a).write_text(json.dumps(d, ensure_ascii=False, indent=1))
        return plan

    def monta(self, track, drop):
        self.cenario_pronto, self.frente_pronta = self.cenario(), self.frente(); return self.build(track, drop)   # o cenário pode criar animações

    def legenda_js(self, caps):
        lg = self.LEGENDA; on, off = json.dumps(lg["ativa"]), json.dumps(lg["dita"]); o = []
        for c in caps:
            i = f'#{c["id"]}-c'; o.append(f'S("{i}",{{visibility:"visible",opacity:1}},{c["start"]:.4f});FT("{i}",{{y:10}},{{y:0,duration:.1,ease:"power2.out"}},{c["start"]:.4f});')
            for j, w in enumerate(c["words"]):
                n = f'#{c["id"]}-w{j}'; t = max(c["start"], w["start"] - .02); o.append(f'S("{n}",{on},{t:.4f});')
                if j + 1 < len(c["words"]) and (p := c["words"][j + 1]["start"] - .02) > t: o.append(f'S("{n}",{off},{p:.4f});')
            o.append(f'S("{i}",{{visibility:"hidden",opacity:0}},{c["end"]:.4f});')
        return "".join(o)

    def fim(self):
        """Encerramento: logo, frase final e @ (sem marca, só a frase)."""
        f, ve = self.R["final"], self.ve; frase = self.tx("frase", f["frase"]); px = self.cabe(html.unescape(frase), 920, self.FRASE); y = 960 if self.tem_marca else 830; txt = self.marca["handle"] if self.tem_marca else f["extra"]
        pt = ([("f-logo", 440, f'<img src="assets/logo-central{"-escuro" if self.LOGO_ESCURO else ""}.svg" alt="">')] if self.tem_marca else []) + [("f-frase", y, f"<span>{frase}</span>")] + ([("f-perfil", y + 190, f"<span>{e(txt)}</span>")] if txt else [])
        self.TO("#fim", "opacity:1", ve - .08, .25, "power2.out"); self.toca("fim", ve + .2)
        for (i, _, _), t in zip(pt, (.12, .4, .8)): self.FT(f"#{i}", "opacity:0,y:26", "opacity:1,y:0", ve + t, .4)
        d = {"f-frase": f";font-family:{self.FRASE[0]};font-weight:{self.FRASE[1]};font-size:{px}px", "f-perfil": f";font-family:{self.ITEM[0]};font-weight:{self.ITEM[1]};font-size:52px"}
        return f'<div id="fim">{self.fundo_fim()}' + "".join(f'<div id="{i}" style="top:{y}px{d.get(i, "")}">{x}</div>' for i, y, x in pt) + "</div>"

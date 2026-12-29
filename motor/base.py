"""Base dos três motores visuais: linha do tempo, sons, legendas, foto em tela cheia, página e plano."""
import html, shutil
from comum import *
import numpy as np
from PIL import Image, ImageFont, ImageOps
import reelkit as rk
import marca

rk.VOICE_CHAIN = "anull"  # a voz já sai tratada do corte
FIM = 4.0
FONTES = """
html,body{font-family:"Letra"}
.glow,.floor,#horizon,.speed,.conf,#border,#rig-aura,#vignette,#cam-tint,#cam-scan,#cam-over,#grain,#flash{display:none}
#frame{border-radius:0;box-shadow:none}
#fim span:empty,#fim b:empty,#fim-txt p:empty{display:none!important}
.foto{position:absolute;inset:0;z-index:20;opacity:0;overflow:hidden}.foto img{width:100%;height:100%;object-fit:cover;display:block}.foto.inteira:before{content:"";position:absolute;inset:-60px;background:var(--f) center/cover;filter:blur(38px) brightness(.72)}.foto.inteira img{position:absolute;inset:0;object-fit:contain}
.foto:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,transparent 55%,rgba(0,0,0,.55))}
"""
esc = html.escape


class Cena:
    """Uma obra (um estilo aplicado a um corte)."""

    def __init__(self, work, R, rosto, tema):
        self.w, self.R, self.rosto, self.tema = Path(work), R, rosto, tema
        o = ler(self.w / "obra.json", {}); self.marca = o.get("marca", "assinatura"); self.fonte = o.get("fonte"); self.generico = o.get("final_generico", False)
        com = self.marca != "sem"; self.nome, self.descricao, self.alt = (esc(x()) if com else "" for x in (marca.nome, marca.descricao, marca.legenda)); self.perfil = marca.perfil() if com else ""
        self.animado = com and marca.tem("animacao"); self.t_final = 1.9 if self.animado else .7   # o texto do encerramento espera o logo animado
        self.a = rk.setup_assets(self.w); self.da_marca = None if self.fonte or not com else marca.letra(); self.f_fonte = self._fonte()
        if com: marca.logos(self.a)
        for f in [self.da_marca["normal"], self.da_marca["italico"]] if self.da_marca else []:
            if f: shutil.copy(f, self.a / f.name)
        for f in (ESTILOS / tema.ID / "arte").glob("*"):
            shutil.copy(f, self.a / f.name)
        rk.prepare_voice(self.w)
        self.ve, self.dur = R["ve"], round(R["ve"] + FIM, 3)
        self.palavras = rk.load_words(self.w / "words-reviewed.json")
        self.js, self.html, self.html_fim, self.sons, self.n = [], [], [], [], 0
        self._fontes = {}

    # ---- letra e marca
    def _fonte(self):
        """Letra própria do estilo: arquivo em estilos/<id>/arte/ ou uma das letras livres do heditor. Vazio quando a letra é a da marca."""
        if self.da_marca: return None
        self.fonte = self.fonte or "Geist-VF.ttf"
        f = next((d / self.fonte for d in (ESTILOS / self.tema.ID / "arte", rk.FONTS) if (d / self.fonte).exists()), None)
        if not f: raise Erro(f"Não achei a letra '{self.fonte}'. Disponíveis: {', '.join(sorted(x.name for x in rk.FONTS.glob('*.ttf')))}")
        shutil.copy(f, self.a / f.name); return f

    def letra_css(self):
        if self.f_fonte:   # letra que já é itálica não pode ser inclinada de novo pelo navegador
            return "".join(f"@font-face{{font-family:\"Letra\";src:url('assets/{self.f_fonte.name}');font-weight:100 900;font-style:{e};font-display:block}}" for e in (("normal", "italic") if "Italic" in self.f_fonte.name else ("normal",)))
        m = self.da_marca; css = "".join(f"@font-face{{font-family:\"Letra\";src:url('assets/{f.name}');font-weight:200 900;font-style:{b};font-display:block}}" for f, b in ((m["normal"], "normal"), (m["italico"], "italic")) if f)
        return css + (f"html,body{{font-variation-settings:'opsz' {m['tamanho_optico']}}}" if m["tamanho_optico"] else "")

    # ---- medidas
    def larg(self, txt, peso=700, italico=False):
        """Largura do texto em px para letra de 1 px."""
        k = (peso, italico)
        if k not in self._fontes:
            m = self.da_marca; otico = m and m["tamanho_optico"]; f = ImageFont.truetype(str(self.f_fonte or (italico and m["italico"]) or m["normal"]), 200)
            try: f.set_variation_by_axes([min(max(peso, x["minimum"]), x["maximum"]) if x["maximum"] > 500 else otico if otico and b"ptical" in x["name"] else x["default"] for x in f.get_variation_axes()])
            except OSError: pass   # letra de peso único
            self._fontes[k] = f
        return self._fontes[k].getlength(txt) / 200

    def cabe(self, txt, largura, maior, menor, peso=700, linhas=2):
        """(html, px): o maior tamanho que cabe, quebrando em até duas linhas se ficar pequeno."""
        px = int(min(maior, largura / self.larg(txt, peso)))
        if px >= menor or " " not in txt or linhas < 2:
            return esc(txt), max(px, 26)
        ps = txt.split(); i = min(range(1, len(ps)), key=lambda k: max(self.larg(" ".join(ps[:k]), peso), self.larg(" ".join(ps[k:]), peso)))
        a, b = " ".join(ps[:i]), " ".join(ps[i:])
        return f"{esc(a)}<br>{esc(b)}", max(26, int(min(maior, largura / max(self.larg(a, peso), self.larg(b, peso)))))

    def topo(self, t0, t1, pct=25):
        """Altura do topo do cabelo no trecho (percentil: menor = mais alto na tela)."""
        T, p = self.rosto["topo"], self.rosto["passo"]
        x = T[int(t0 / p): max(int(t0 / p) + 1, int(np.ceil(t1 / p)))] or T[-1:]
        return float(np.percentile(x, pct))

    def rosto_x(self, t0, t1):
        f = [a["x"] for a in self.rosto["faces"] if t0 <= a["t"] < t1] or [a["x"] for a in self.rosto["faces"]]
        return float(np.median(f)) * 100

    def logo_final(self, trilha):
        """O logo no encerramento claro: a animação da marca ou, sem ela, o logo parado que entra suave. Ocupa até y=1080."""
        if self.animado: return f'<video id="logo-anim" class="clip" style="left:0;top:-90px;width:1080px;height:1920px" data-start="{self.ve:.4f}" data-duration="{FIM:.4f}" data-track-index="{trilha}" src="assets/logo-animado.mp4" muted playsinline></video>'
        self.entra("#logo-fim", self.ve + .15, "scale:.92", .5); return f'<img id="logo-fim" src="assets/logo-central.svg" alt="{self.alt}" style="position:absolute;z-index:52;opacity:0;left:190px;top:720px;width:700px">'

    # ---- linha do tempo
    def id(self):
        self.n += 1
        return f"e{self.n}"

    def som(self, cat, t, g, length=None, **k):
        self.sons.append({"category": cat, "time": round(min(max(0, t), self.dur - .1), 3), "gain_db": g, **({"length": length} if length else {}), **k})

    def entra(self, sel, t, de="scale:1.14", d=.2, ease="power3.out"):
        para = ",".join(f"{p.split(':')[0]}:{1 if p.startswith('scale') else 0}" for p in de.split(","))
        self.js.append(f'tl.fromTo("{sel}",{{opacity:0,{de}}},{{opacity:1,{para},duration:{d},ease:"{ease}",immediateRender:false}},{max(0, t):.3f});')

    def ft(self, sel, de, para, t, d, ease="power3.out"):
        self.js.append(f'tl.fromTo("{sel}",{{{de}}},{{{para},duration:{d:.3f},ease:"{ease}",immediateRender:false}},{max(0, t):.3f});')

    def mostra(self, sel, t):
        self.js.append(f'gsap.set("{sel}",{{opacity:1}});' if t <= 0 else f'tl.set("{sel}",{{opacity:1}},{t:.3f});')

    def sai(self, sel, t, d=.12):
        self.js.append(f'tl.to("{sel}",{{opacity:0,duration:{d},ease:"power2.in"}},{max(0, t - d):.3f});tl.set("{sel}",{{opacity:0}},{t:.3f});')

    def fotos(self, pasta):
        for s in self.R["cenas"]:
            if im := s["imagem"]:
                f = pasta / im["arquivo"]; i = self.id(); nome = f"foto-{i}{f.suffix.lower()}"; shutil.copy(f, self.a / nome)
                lf, af = ImageOps.exif_transpose(Image.open(f)).size; inteira = lf / af > .68   # foto larga aparece inteira, sobre ela mesma desfocada
                self.html_fim.append(f'<div class="foto{" inteira" if inteira else ""}" id="{i}"' + (f' style="--f:url(assets/{nome})"' if inteira else "") + f'><img src="assets/{nome}" alt=""></div>')
                self.entra(f"#{i}", im["t"] - .05, "scale:1.04", .2); self.sai(f"#{i}", im["ate"] - .04)
                self.ft(f"#{i} img", "scale:1", "scale:1.06", im["t"], max(.3, im["ate"] - im["t"]), "none")

    # ---- legendas
    def legendas(self, maxp=3, maxc=17):
        """Grupos de legenda; a palavra do convite (ex.: direct) fecha o próprio grupo."""
        caps = rk.captions([dict(w) for w in self.palavras], self.ve, maxp, maxc)
        for s in self.R["cenas"]:
            m = s["mensagem"]
            if not m: continue
            fim = limpa(m["texto"].split()[-1])
            i = next((i for i, c in enumerate(caps) if any(limpa(w["word"]) == fim and w["start"] >= m["t"] - .05 for w in c["words"])), None)
            if i is None: continue
            ws = caps[i]["words"]; j = next(k for k, w in enumerate(ws) if limpa(w["word"]) == fim) + 1
            if j < len(ws):
                novo = [ws[:j], ws[j:]] if i + 1 == len(caps) or ws[-1]["word"][-1:] in ".?!," else [ws[:j], ws[j:] + caps[i + 1]["words"]]
                fimc = caps[i]["end"] if len(novo[1]) == len(ws) - j else caps[i + 1]["end"]
                caps[i:i + 1 + (len(novo[1]) > len(ws) - j)] = [dict(start=round(x[0]["start"] - .04, 4), end=fimc, text=" ".join(w["shown"] for w in x), words=x) for x in novo]
                caps[i]["end"] = caps[i + 1]["start"]
        for i, c in enumerate(caps):
            c["id"] = f"cap-{i}"
        for a, b in zip(caps, caps[1:]):   # sem piscar entre uma legenda e a seguinte
            if b["start"] - a["end"] < .3: a["end"] = b["start"]
        caps[0]["start"] = max(0, caps[0]["start"]); caps[-1]["end"] = max(caps[-1]["start"] + .05, min(caps[-1]["end"], self.ve - .2))
        return caps

    # ---- saída

    def pagina(self, **k):
        K = {"voice_end": self.ve, "duration": self.dur, "seed": 1, "rigStates": {"hero": {"x": 0, "y": 0, "scale": 1}}, "rig": [[0.0, "hero"]]}
        self.K = K; k["css"] = self.letra_css() + k["css"]
        return rk.page(title=self.R["titulo"], duration=self.dur, card_w=1080, card_h=1920, face_origin="45% 50%", js="".join(self.js), keys=K, brand_work=self.w, **k)

    def grava(self, markup, caps):
        (self.w / "composition/index.html").write_text(markup)
        limpo = [{**{k: c[k] for k in ("id", "start", "end", "text")}, "words": [{x: w[x] for x in ("word", "shown", "start", "end")} for w in c["words"]]} for c in caps]
        T = self.tema; tr = self.w / "trilha.wav"; mus = []
        if tr.exists():
            i = ler(self.w / "trilha.json"); ini = i["subida"] - self.R["virada"]
            mus = [{"start": 0.0, "end": self.dur, "mode": "full", "gain_db": 0, "track": str(tr), "src": round(max(0, ini), 3), "fade_in": .15, "fade_out": 1.2}]
        plan = {"style": T.ID, "duration": self.dur, "voice_end": self.ve, "max_duration": 180, "keys": self.K, "captions": limpo, "sound_events": self.sons, "music": mus, "cta_boost_db": 3,
                "mix": {"profile": "voice", "music_median_db": getattr(T, "MUSICA_DB", -20.0), "presence_floor_db": -46.0, "presence_gap_s": 3.0}}
        gravar(self.w / "plan.json", plan); gravar(self.w / "captions.json", limpo)
        return plan

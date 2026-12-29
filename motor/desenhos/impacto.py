"""Impacto (estilo do heditor), desenhado a partir do roteiro: quadro em cima, legenda na emenda, a pessoa embaixo.
Serve para qualquer vídeo e de exemplo para desenhar os outros estilos do heditor. Medidas e cores: references/styles/impacto.md."""
import html, json
from pathlib import Path
from PIL import ImageFont
import reelkit as rk

WORK = Path(__file__).resolve().parent
OBRA, R = (json.loads((WORK / f).read_text()) for f in ("obra.json", "roteiro-resolvido.json"))
BRAND = rk.load_brand(WORK)
FIM, FPS = 4.0, 30
# papéis de cor da receita: ouro = resultado, ciano = ferramenta. Com a marca completa, saem das cores dela.
C = {"fundo": "#03090e", "cartao": "#0e283a", "luz": "#163e56", "linha": "#2a576f", "texto": "#f3f9fc", "apoio": "#b9cbd6", "ouro": "#edc580", "tinta": "#302515", "ciano": "#7dd3fc"}
if OBRA["marca"] == "completa":
    def mx(a, b, p): return "#" + "".join(f"{round(int(a[i:i + 2], 16) * (1 - p) + int(b[i:i + 2], 16) * p):02x}" for i in (1, 3, 5))
    K = OBRA["cores"]; C = {"fundo": mx(K["escura"], "#000000", .32), "cartao": K["escura2"], "luz": K["forte"], "linha": mx(K["forte"], K["suave"], .2), "texto": K["claro"], "apoio": mx(K["suave"], K["claro"], .5), "ouro": K["destaque_claro"], "tinta": K["escura"], "ciano": K["suave"]}
e = html.escape
_f = {}


def larg(txt, px, peso=700):
    if peso not in _f:
        _f[peso] = ImageFont.truetype(str(rk.FONTS / "Geist-VF.ttf"), 200); _f[peso].set_variation_by_axes([peso])
    return _f[peso].getlength(txt) / 200 * px * .97


def cabe(txt, largura, px, peso=700):
    return int(min(px, px * largura / larg(txt, px, peso)))


CSS = f"""
#bg{{background:{C['fundo']}}}
.glow,.floor,#horizon,.speed,.conf,#border,#rig-aura,#vignette,#cam-tint,#grain{{display:none}}
#frame{{border-radius:0;box-shadow:none;background:{C['fundo']}}}
#cam-jump{{transform-origin:50% 38%}}#cam-zoom video{{object-position:50% var(--rosto)}}
#quadro{{position:absolute;left:0;top:290px;width:1080px;height:640px;overflow:hidden;z-index:12;background:linear-gradient({C['linha']}22 1px,transparent 1px) 0 0/100% 80px,linear-gradient(90deg,{C['linha']}22 1px,transparent 1px) 12px 0/96px 100%,{C['fundo']}}}
.cena{{position:absolute;inset:0;opacity:0}}
.t{{position:absolute;left:84px;top:18px;width:912px;font-weight:300;letter-spacing:-.03em;line-height:1.1;color:{C['texto']};white-space:nowrap;opacity:0}}
.lista{{position:absolute;left:84px;top:118px;width:912px}}
.li{{position:absolute;left:0;width:912px;height:var(--h);display:flex;align-items:center;gap:30px;padding:0 38px;background:{C['cartao']};border:2px solid {C['linha']};border-radius:24px;font-size:58px;font-weight:700;letter-spacing:-.03em;color:{C['texto']};opacity:0;white-space:nowrap}}
.li .ic{{width:68px;height:68px;stroke-width:1.6;color:{C['ciano']}}}.li.fantasma{{background:none;color:{C['linha']}}}.li.fantasma .ic{{color:{C['linha']}}}
.li.nao .ic{{color:#ff8f7d}}.li.ok .ic{{color:{C['ouro']}}}
.foco{{position:absolute;left:84px;top:180px;width:912px;height:300px;display:flex;align-items:center;justify-content:center;opacity:0}}
.foco b{{font-weight:700;letter-spacing:-.04em;line-height:1;color:{C['ouro']};white-space:nowrap}}
.anel{{position:absolute;inset:0;border:4px solid {C['ouro']};border-radius:28px;opacity:0;box-shadow:0 0 38px {C['ouro']}44}}
.risco{{position:absolute;left:60px;right:60px;bottom:34px;height:7px;background:{C['ciano']};opacity:0}}
.logo{{position:absolute;left:190px;top:190px;width:700px;opacity:0}}
.msg{{position:absolute;left:84px;top:210px;width:912px;height:210px;display:flex;align-items:center;justify-content:center;gap:30px;background:{C['ouro']};color:{C['tinta']};border-radius:32px;font-weight:700;letter-spacing:-.03em;opacity:0;white-space:nowrap}}
.msg .ic{{width:92px;height:92px;stroke-width:2}}
.foto{{position:absolute;inset:0;opacity:0;text-align:center;background:{C['fundo']}}}.foto img{{max-width:912px;height:640px;object-fit:contain}}
#veu{{position:absolute;left:0;top:0;width:1080px;height:640px;background:{C['cartao']};border-left:8px solid {C['ciano']};border-right:8px solid {C['ouro']};transform:translateX(-1180px);z-index:5}}
#costura{{position:absolute;left:84px;top:1106px;width:912px;height:3px;background:{C['ouro']}88;z-index:12}}
.caption{{left:84px;top:940px;width:912px;height:156px}}
.cap{{width:912px;font-family:Geist;font-weight:700;font-size:70px;line-height:1.1;letter-spacing:-.03em;text-transform:none;-webkit-text-stroke:0;text-shadow:0 3px 4px rgba(0,0,0,.6)}}.cap.long{{font-size:64px}}.cap .w{{opacity:1;margin:0 .1em}}
#fim{{position:absolute;inset:0;z-index:35;opacity:0;background:radial-gradient(ellipse at 50% 40%,{C['cartao']} 0%,{C['fundo']} 68%);text-align:center}}
#fim>*{{position:absolute;left:0;width:1080px;opacity:0}}
#f-logo img{{width:700px}}#f-frase{{font-weight:700;letter-spacing:-.04em;line-height:1.05;color:{C['texto']}}}
#f-regua i{{display:inline-block;width:620px;height:5px;background:{C['ouro']}}}
#f-perfil span{{display:inline-block;padding:24px 60px 28px;border-radius:22px;background:{C['ouro']};color:{C['tinta']};font-size:54px;font-weight:700;letter-spacing:-.02em}}
"""


def build(track, drop):
    rk.setup_assets(WORK); rk.prepare_voice(WORK)
    ve = R["ve"]; dur = round(ve + FIM, 3); H, js, som = [], [], []; n = [0]
    icones = {x["icone"] for s in R["cenas"] for x in s["itens"]} | {s["mensagem"]["icone"] for s in R["cenas"] if s["mensagem"]} | {"check", "x"}
    rk.ensure_icons(sorted(icones))

    def nid(): n[0] += 1; return f"i{n[0]}"
    def S(cat, t, g, d=None, **k): som.append({"category": cat, "time": round(min(max(0, t), dur - .1), 3), "gain_db": g, **({"length": d} if d else {}), **k})
    def FT(sel, a, b, t, d, ease="power3.out"): js.append(f'FT("{sel}",{{{a}}},{{{b},duration:{d},ease:"{ease}"}},{max(0, t):.3f});')
    def TO(sel, v, t, d, ease="power2.in"): js.append(f'TO("{sel}",{{{v},duration:{d},ease:"{ease}"}},{max(0, t):.3f});')
    def some(sel, t): TO(sel, "opacity:0", t - .12, .1); js.append(f'S("{sel}",{{opacity:0}},{t:.3f});')

    # dois golpes por vídeo, no máximo: a virada e a última palavra de clima forte; o resto entra calmo
    P = [x for s in R["cenas"] for x in s["palavras"]]; forte = [x["t"] for s in R["cenas"] for x in s["palavras"] if (x["clima"] or s["clima"]) == "destaque"]
    golpes = {min(P, key=lambda x: abs(x["t"] - R["virada"]))["t"]} if P else set()
    if forte and all(abs(forte[-1] - g) > 6 for g in golpes): golpes.add(next((t for t in forte if t > min(golpes) + 6), forte[-1]))

    for k, s in enumerate(R["cenas"]):
        c, t0, t1 = nid(), s["t0"], s["t1"]; pecas = []; ultima = k + 1 == len(R["cenas"])
        lim = s["mensagem"]["t"] - .06 if s["mensagem"] else t1
        js.append(f'S("#{c}",{{opacity:1}},{t0:.3f});' if k else f'gsap.set("#{c}",{{opacity:1}});'); js.append(f'S("#{c}",{{opacity:0}},{t1:.3f});')
        for j, (txt, t) in enumerate(s["chapeus"]):
            if not txt: continue
            i = nid(); ate = min(s["chapeus"][j + 1][1] - .05 if j + 1 < len(s["chapeus"]) else lim, lim)
            pecas.append(f'<div class="t" id="{i}" style="font-size:{cabe(txt, 900, 78, 300)}px">{e(txt)}</div>')
            js.append(f'gsap.set("#{i}",{{opacity:1}});') if t <= 0 else FT(f"#{i}", "opacity:0,y:18", "opacity:1,y:0", t - .04, .22)
            if ate < t1 - .02: some(f"#{i}", ate)
        por = 4; pags = [s["itens"][a:a + por] for a in range(0, len(s["itens"]), por)]
        blocos = sorted([(p[0]["t"], 0, p) for p in pags] + [(x["t"], 1, x) for x in s["palavras"]] + ([(s["marca"], 2, None)] if s["marca"] else []), key=lambda b: b[0])
        for j, (t, tipo, x) in enumerate(blocos):
            ate = min(blocos[j + 1][0] - .07 if j + 1 < len(blocos) else lim, lim)
            if tipo == 0:
                h = 158 if len(x) < 4 else 122
                for m, it in enumerate(x):
                    ic = {"certo": "check", "errado": "x"}.get(it["estado"], it["icone"]); cl = {"certo": "ok", "errado": "nao"}.get(it["estado"], ""); px = cabe(it["texto"], 730, 58)
                    dentro = f'style="--h:{h - 16}px;top:{m * h}px;font-size:{px}px">{rk.icon(ic)}<span>{e(it["texto"])}</span></div>'; topo = '<div class="lista">'
                    if s["ja_visiveis"] and x is pags[0]:
                        g = nid(); pecas.append(f'{topo}<div class="li fantasma" id="{g}" {dentro}</div>'); js.append(f'gsap.set("#{g}",{{opacity:1}});S("#{g}",{{opacity:0}},{it["t"]:.3f});')
                    i = nid(); pecas.append(f'{topo}<div class="li {cl}" id="{i}" {dentro}</div>')
                    FT(f"#{i}", "opacity:0,y:28", "opacity:1,y:0", it["t"] - .08, .28); S("error_ding" if cl == "nao" else "mouse_click", it["t"] - .05, -16, .2)
                    if ate < t1 - .02: some(f"#{i}", ate)
            elif tipo == 1:
                i = nid(); golpe = x["t"] in golpes; px = cabe(x["texto"], 912 / 1.19 - 40, 168)
                pecas.append(f'<div class="foco" id="{i}"><div class="anel" id="{i}a"></div><b id="{i}b" style="font-size:{px}px">{e(x["texto"])}</b><div class="risco" id="{i}r"></div></div>')
                js.append(f'S("#{i}",{{opacity:1}},{t - .05:.3f});')
                FT(f"#{i}b", f"opacity:.94,scale:{1.19 if golpe else 1.07},y:16", "opacity:1,scale:1,y:0", t - .045, .22, "power4.out")
                FT(f"#{i}a", "opacity:.82,scale:.99", "opacity:0,scale:1.012", t, .6); FT(f"#{i}r", "opacity:.95,scaleX:.2", f"opacity:{0 if golpe else .9},scaleX:1", t, .48)
                if golpe:   # riser que termina no golpe grave, com a câmera junto
                    S("riser", t - .4, -16, .4); S("bass_impact", t, -4, .6)
                    TO("#cam-zoom", "scale:1.07", t - .25, .18, "power3.out"); TO("#cam-zoom", "scale:1.1", t - .045, .09, "power4.out"); TO("#cam-zoom", "scale:1.04", t + .22, .45, "power3.out"); TO("#cam-zoom", "scale:1", t + .75, .6, "power3.out")
                else: S("pop", t - .05, -15, .2)
                if ate < t1 - .02: some(f"#{i}", ate)
            else:
                i = nid(); pecas.append(f'<img class="logo" id="{i}" src="assets/logo-horizontal-escuro.svg" alt="">'); FT(f"#{i}", "opacity:0,y:30", "opacity:1,y:0", t, .4); S("swipe", t - .05, -15, .3)
                if ate < t1 - .02: some(f"#{i}", ate)
        if m := s["mensagem"]:
            i = nid(); pecas.append(f'<div class="msg" id="{i}" style="font-size:{cabe(m["texto"], 690, 78)}px">{rk.icon(m["icone"])}<span>{e(m["texto"])}</span></div>'); FT(f"#{i}", "opacity:.95,scale:.86", "opacity:1,scale:1", m["t"] - .05, .3, "back.out(1.4)"); S("message_sent", m["t"] + .1, -13, .4)
        if im := s["imagem"]:
            import shutil
            i = nid(); shutil.copy(Path(OBRA["projeto"]) / "fotos" / im["arquivo"], WORK / "composition/assets" / f"{i}{Path(im['arquivo']).suffix.lower()}")
            pecas.append(f'<div class="foto" id="{i}"><img src="assets/{i}{Path(im["arquivo"]).suffix.lower()}" alt=""></div>'); FT(f"#{i}", "opacity:0,scale:1.04", "opacity:1,scale:1", im["t"] - .05, .25); some(f"#{i}", im["ate"])
        H.append(f'<div class="cena" id="{c}">{"".join(pecas)}</div>')
        if k:   # o véu cobre o quadro exatamente na troca de cena
            lado = -1180 if k % 2 else 1180; FT("#veu", f"x:{lado}", "x:0", t0 - .18, .17, "power3.in"); FT("#veu", "x:0", f"x:{-lado}", t0 + .01, .2, "power3.out"); S("whoosh", t0 - .1, -14, .35)

    # câmera: zoom mínimo alternado nas emendas, para o corte parecer uma tomada nova
    for i, a in enumerate(R["emendas"]): js.append((f'S("#cam-jump",{{scale:{1.045 if i % 2 else 1}}},{a:.4f});'))
    faces = rk.track_faces(WORK, "camera-hd.mp4"); y = sorted(f["y"] for f in faces)[len(faces) // 2] * 1920
    rosto = min(100, max(0, (y - 425) / (1920 - 796) * 100))   # olhos a uns 40% da janela

    f = R["final"]; tem = OBRA["marca"] != "sem"; px = cabe(f["frase"], 940, 110)
    partes = ([('f-logo', 470, '<img src="assets/logo-central-escuro.svg" alt="">')] if tem else []) + [("f-frase", 1000 if tem else 850, e(f["frase"])), ("f-regua", 1160 if tem else 1010, "<i></i>")]
    partes += [("f-perfil", 1220, f"<span>{e(BRAND['handle'])}</span>")] if tem else [("f-perfil", 1070, f"<span>{e(f['extra'])}</span>")] if f["extra"] else []
    fim = "".join(f'<div id="{i}" style="top:{y}px{f";font-size:{px}px" if i == "f-frase" else ""}">{x}</div>' for i, y, x in partes)
    FT("#fim", 'opacity:1,clipPath:"circle(0% at 50% 48%)"', 'opacity:1,clipPath:"circle(125% at 50% 48%)"', ve - .1, .36, "power2.out"); S("reverse_impact", ve - .3, -11, .4)
    for (i, _, _), t in zip(partes, (.15, .45, .8, 1.1)): FT(f"#{i}", "opacity:0,y:26", "opacity:1,y:0", ve + t, .4)
    S("magic_sparkle", ve + .3, -14, .9)

    caps = rk.captions(rk.load_words(WORK / "words-reviewed.json"), ve, 4, 22); caps[-1]["end"] = min(caps[-1]["end"], ve - .12)
    k = {"voice_end": ve, "duration": dur, "seed": 1, "rigStates": {"hero": {"x": 0, "y": 1124, "scale": 1}}, "rig": [[0.0, "hero"]]}
    pagina = rk.page(title=R["titulo"], duration=dur, card_w=1080, card_h=796, face_origin="50% 38%", videos=[{"id": "cam", "start": 0, "duration": ve, "track": 0, "src": "camera-hd.mp4"}],
                     scenes_html=f'<div id="quadro">{"".join(H)}<div id="veu"></div></div><div id="costura"></div><div id="fim">{fim}</div>', css=f":root{{--rosto:{rosto:.1f}%}}" + CSS, js="".join(js), keys=k, caps=caps, brand_work=WORK)
    pagina = pagina.replace('color:"#f5c66b"', f'color:"{C["ouro"]}"')
    (WORK / "composition/index.html").write_text(pagina)
    musica = [{"start": 0.0, "end": dur, "mode": "full", "gain_db": 0, "track": str(track), "src": round(max(0, drop - R["virada"]), 3), "fade_in": .3, "fade_out": 1.0}] if track and track != "none" else []
    plan = {"style": "impacto", "duration": dur, "voice_end": ve, "max_duration": 180, "keys": k, "captions": caps, "sound_events": sorted(som, key=lambda x: x["time"]), "music": musica, "cta_boost_db": 3, "mix": "voice", "camera_desce": round(1124 - rosto / 100 * (1920 - 796))}
    for a, d in (("plan.json", plan), ("captions.json", caps)): (WORK / a).write_text(json.dumps(d, ensure_ascii=False, indent=1))
    return plan

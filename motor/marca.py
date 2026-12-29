"""A marca de quem usa a esteira: tudo o que é próprio dela vem de marca/marca.json (como preencher: marca/LEIA-ME.md).
O motor nunca cita nome, cor, letra ou arquivo de uma marca. Sem marca.json, os vídeos saem sem marca nenhuma."""
import base64, os, re, shutil, tempfile
from pathlib import Path
import comum

# caixa que cada estilo reserva para o logo (largura / altura); um logo mais quadrado é centrado dentro dela
CAIXA = {"horizontal": 4.6, "descricao": 4.6, "central": 2.32}
# de onde tirar cada versão quando ela não foi entregue
RESERVA = {"horizontal": ("horizontal", "central", "nome"), "descricao": ("horizontal_descricao", "horizontal", "central", "nome"), "central": ("central", "horizontal", "nome"), "nome": ("nome",)}
LOGOS = ("horizontal", "horizontal_descricao", "central", "nome", "simbolo", "marcador", "avatar")
NEUTRAS = {"claro": "#ffffff", "escura": "#12161d", "principal": "#1d2430", "destaque": "#ffb020", "forte": "#1d2430", "suave": "#c3cad6"}


# ---- cores
def _rgb(h): return [int(h[i:i + 2], 16) for i in (1, 3, 5)]


def rgba(h, a): return f"rgba({','.join(map(str, _rgb(h)))},{a})"


def mistura(a, b, p):
    """Cor a com uma parte p (0 a 1) da cor b."""
    return "#" + "".join(f"{round(x + (y - x) * p):02x}" for x, y in zip(_rgb(a), _rgb(b)))


def contraste(a, b):
    def lum(h): return sum(k * (c / 12.92 if (c := v / 255) <= .04045 else ((c + .055) / 1.055) ** 2.4) for k, v in zip((.2126, .7152, .0722), _rgb(h)))
    x, y = sorted((lum(a), lum(b))); return (y + .05) / (x + .05)


def _ate(cor, alvo, sobre, minimo):
    """Leva a cor em direção a 'alvo' só até ela ser legível sobre 'sobre'."""
    return next((c for i in range(21) if contraste(c := mistura(cor, alvo, i / 20), sobre) >= minimo), alvo)


def cores(sem=False):
    """Paleta completa. Bastam 'principal' e 'destaque'; o que faltar é calculado para dar leitura."""
    d = {} if sem or not existe() else {k: v.lower() for k, v in dados().get("cores", {}).items()}
    if not d: d = dict(NEUTRAS)
    p = d.setdefault("principal", d.get("destaque")); s = d.setdefault("destaque", p); d.setdefault("claro", "#ffffff")
    d.setdefault("escura", _ate(p, "#000000", d["claro"], 13)); d.setdefault("forte", _ate(p, "#000000", d["claro"], 5.5)); d.setdefault("suave", _ate(p, "#ffffff", d["escura"], 6.5))
    melhor = lambda f: max((d["claro"], d["escura"]), key=lambda c: contraste(c, f))
    d.setdefault("sobre_principal", melhor(p)); d.setdefault("sobre_destaque", melhor(s)); d.setdefault("escura2", mistura(d["escura"], d["forte"], .3)); d.setdefault("destaque_claro", mistura(s, d["claro"], .3))
    d.setdefault("icone", s if contraste(s, d["claro"]) >= 2.4 else d["forte"])   # desenho sobre a cor clara
    d.setdefault("realce", _ate(s, "#ffffff", d["escura"], 4.5))   # o destaque, legível sobre a cor escura
    return d


# ---- leitura
def existe(): return (comum.MARCA / "marca.json").exists()


def dados():
    """marca.json conferido; problemas saem todos juntos, em português."""
    d = comum.ler(comum.MARCA / "marca.json"); erros = []
    if not str(d.get("nome", "")).strip(): erros.append("falta o nome")
    for k in set(d) - {"nome", "descricao", "perfil", "idioma", "cores", "letra", "logos", "animacao"}: erros.append(f"não existe o campo '{k}'")
    for k, v in d.get("cores", {}).items():
        if not re.fullmatch(r"#[0-9a-fA-F]{6}", str(v)): erros.append(f"a cor '{k}' precisa ser como #1a2b3c")
    L = d.get("logos", {}); certos = set(LOGOS) | {f"{x}_fundo_escuro" for x in LOGOS}
    for k in L:
        if k.endswith("_fundo_escuro") and k[:-13] not in L: erros.append(f"o logo '{k}' precisa também da versão para fundo claro, '{k[:-13]}'")
    for k in set(L) - certos: erros.append(f"não existe o logo '{k}'; use {', '.join(LOGOS)}")
    l = d.get("letra") or {}
    for f in [*L.values(), l.get("normal"), l.get("italico"), d.get("animacao")]:
        if f and not (comum.MARCA / f).is_file(): erros.append(f"não achei o arquivo marca/{f}")
    if l and not l.get("normal"): erros.append("a letra precisa do arquivo 'normal'")
    if erros: raise comum.Erro("A marca (marca/marca.json) tem problemas:\n- " + "\n- ".join(erros))
    return d


def nome(): return dados()["nome"] if existe() else ""
def descricao(): return dados().get("descricao", "") if existe() else ""
def perfil(): return dados().get("perfil", "") if existe() else ""
def legenda(): return ", ".join(x for x in (nome(), descricao()) if x)


def letra():
    """{'normal': caminho, 'italico': caminho ou None, 'tamanho_optico': número ou None}, ou None para usar a letra do estilo."""
    l = (dados().get("letra") or {}) if existe() else {}
    return {"normal": comum.MARCA / l["normal"], "italico": comum.MARCA / l["italico"] if l.get("italico") else None, "tamanho_optico": l.get("tamanho_optico")} if l else None


# ---- logos
def medida(f):
    if f.suffix.lower() == ".svg":
        t = f.read_text(errors="ignore"); s = (re.search(r"<svg\b[^>]*>", t, re.S) or [""])[0]
        if m := re.search(r"viewBox\s*=\s*[\"']\s*([-\d.eE]+)[\s,]+([-\d.eE]+)[\s,]+([\d.eE]+)[\s,]+([\d.eE]+)", s): return float(m[3]), float(m[4])
        w, h = (re.search(rf"\b{k}\s*=\s*[\"']([\d.]+)", s) for k in ("width", "height"))
        if w and h: return float(w[1]), float(h[1])
        raise comum.Erro(f"O logo {f.name} não diz o próprio tamanho. Exporte de novo, em SVG com viewBox ou em PNG.")
    from PIL import Image
    return Image.open(f).size


def transparente(f):
    """Um logo sem fundo pode ser clareado e vai sobre qualquer cenário."""
    if f.suffix.lower() == ".svg": return True
    from PIL import Image
    im = Image.open(f); return im.mode in ("RGBA", "LA", "P") and im.convert("RGBA").getchannel("A").getextrema()[0] < 40


def _moldura(f, destino, proporcao=None, cor=None):
    """SVG com o logo embutido: centrado na caixa do estilo e, se pedido, todo de uma cor só."""
    w, h = medida(f); W, H = w, h
    if proporcao: W, H = (h * proporcao, h) if w / h < proporcao else (w, w / proporcao)
    tipo = {".svg": "svg+xml", ".jpg": "jpeg", ".jpeg": "jpeg"}.get(f.suffix.lower(), f.suffix[1:].lower())
    r = [v / 255 for v in _rgb(cor)] if cor else None
    filtro = f'<filter id="c" color-interpolation-filters="sRGB"><feColorMatrix values="0 0 0 0 {r[0]:.4f} 0 0 0 0 {r[1]:.4f} 0 0 0 0 {r[2]:.4f} 0 0 0 1 0"/></filter>' if r else ""
    destino.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W:.2f} {H:.2f}" width="{W:.2f}" height="{H:.2f}">{filtro}<image x="{(W - w) / 2:.2f}" y="{(H - h) / 2:.2f}" width="{w:.2f}" height="{h:.2f}"{" filter=" + chr(34) + "url(#c)" + chr(34) if r else ""} href="data:image/{tipo};base64,{base64.b64encode(f.read_bytes()).decode()}"/></svg>')


def _escrito(destino):
    """Quem não tem logo assina com o nome, na letra da marca."""
    from PIL import Image, ImageDraw, ImageFont
    import reelkit as rk
    l = letra(); f = ImageFont.truetype(str(l["normal"] if l else rk.FONTS / "Geist-VF.ttf"), 160)
    try: f.set_variation_by_axes([min(max(700, x["minimum"]), x["maximum"]) if x["maximum"] > 500 else x["default"] for x in f.get_variation_axes()])
    except OSError: pass   # letra de peso único
    x0, y0, x1, y1 = f.getbbox(nome()); im = Image.new("RGBA", (x1 - x0 + 40, y1 - y0 + 40)); ImageDraw.Draw(im).text((20 - x0, 20 - y0), nome(), font=f, fill=cores()["forte"]); im.save(destino)


def logos(pasta):
    """Grava em 'pasta' os logos com os nomes que os estilos usam: logo-<versão>.svg (fundo claro) e logo-<versão>-escuro.svg (fundo escuro)."""
    if not existe(): return
    D = dados(); L = {k: comum.MARCA / v for k, v in D.get("logos", {}).items()}; claro = cores()["claro"]; pasta = Path(pasta)
    with tempfile.TemporaryDirectory() as tmp:
        if "simbolo" in L and not any(k in L for k in ("horizontal", "central")): L["central"] = L["simbolo"]
        if "nome" not in L: _escrito(Path(tmp) / "nome.png"); L["nome"] = Path(tmp) / "nome.png"
        for versao, ordem in RESERVA.items():
            base = next(k for k in ordem if k in L); cx = CAIXA.get(versao)
            if base == "central" and cx and cx > 3 and medida(L[base])[0] / medida(L[base])[1] < 2: base = "nome"   # logo quadrado numa faixa estreita ficaria minúsculo
            f = L[base]; dest = pasta / f"logo-{versao}.svg"
            pronto = lambda g: g.suffix.lower() == ".svg" and (not cx or .99 <= medida(g)[0] / medida(g)[1] / cx <= 1.6)   # já cabe na caixa: vai como veio
            shutil.copy(f, dest) if pronto(f) else _moldura(f, dest, cx)
            g = L.get(base + "_fundo_escuro"); esc = pasta / f"logo-{versao}-escuro.svg"
            if g: shutil.copy(g, esc) if pronto(g) else _moldura(g, esc, cx)
            else: _moldura(f, esc, cx, claro if transparente(f) else None)
        for k in ("simbolo", "marcador"):
            if k in L: shutil.copy(L[k], pasta / f"logo-{k}.svg") if L[k].suffix.lower() == ".svg" else _moldura(L[k], pasta / f"logo-{k}.svg")
    if a := D.get("animacao"): shutil.copy(comum.MARCA / a, pasta / "logo-animado.mp4")


def tem(peca):
    """Peças opcionais: 'simbolo', 'marcador' (sinal das listas) ou 'animacao' (abertura do encerramento)."""
    if not existe(): return False
    D = dados(); return bool(D.get("animacao") if peca == "animacao" else D.get("logos", {}).get(peca))


def para_heditor(pasta, sem=False):
    """brand.json no formato do heditor."""
    from PIL import Image
    pasta = Path(pasta); vazio = pasta / "sem-logo.png"; Image.new("RGBA", (64, 64)).save(vazio)
    if sem or not existe(): return {"name": "", "handle": "", "logo": str(vazio), "lang": "pt"}
    D, c = dados(), cores(); av = D.get("logos", {}).get("avatar"); q = {"bg": "escura", "bg2": "escura2", "accent": "destaque", "accent2": "suave", "alert": "destaque_claro", "ok": "suave"}
    return {"name": D["nome"], "handle": perfil(), "lang": D.get("idioma", "pt"), "colors": {a: c[b] for a, b in q.items()}, "logo": str(comum.MARCA / av) if av and av.lower().endswith(".png") else str(vazio)}


# ---- páginas da esteira (revisão e catálogo)
def pagina_css(raiz):
    """Cores e letra das páginas que a pessoa abre no navegador; 'raiz' é o caminho até a pasta da esteira."""
    c, l = cores(), letra(); s = c["claro"]
    f = f"@font-face{{font-family:S;src:url('{raiz}/{os.path.relpath(l['normal'], comum.RAIZ)}');font-weight:200 900}}" if l else ""
    return f + (f":root{{--papel:{s};--tinta:{c['escura']};--titulo:{c['forte']};--destaque:{c['destaque']};--linha:{mistura(s, c['destaque'], .22)};--marca-texto:{mistura(s, c['destaque'], .3)};--apagado:{mistura(c['escura'], s, .45)}}}"
                f"body{{margin:0;background:var(--papel);color:var(--tinta);font:18px/1.55 {'S,Georgia,serif' if l else 'system-ui,sans-serif'}}}")

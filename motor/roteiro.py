"""Roteiro visual: o que aparece e em qual palavra. Não depende do estilo; qualquer estilo desenha o mesmo roteiro."""
from comum import *
import midia

CLIMAS = ("normal", "alerta", "destaque")
CAMPOS = {"de", "clima", "chapeu", "chapeu_em", "itens", "ja_visiveis", "palavras", "marca", "marca_em", "mensagem", "imagem", "nota"}


def achar(W, frase, t0, t1):
    """Tempo em que a frase começa, procurada entre t0 e t1."""
    alvo = [limpa(x) for x in str(frase).split() if limpa(x)]
    for i in range(len(W) - len(alvo) + 1):
        if alvo and W[i]["start"] >= t0 - .08 and W[i]["start"] < t1 and all(limpa(W[i + k]["word"]) == a for k, a in enumerate(alvo)):
            return W[i]["start"], i, i + len(alvo) - 1
    return None


def resolver(p):
    """Lê o roteiro e troca palavras por tempos. Junta todos os problemas em uma mensagem só."""
    import reelkit as rk
    R, W, C = ler(p.f_roteiro), midia.carregar_palavras(p), ler(p.comum / "corte-medido.json")
    ve, em, erros, avisos = round(C["duracao"], 3), C["emendas"], [], []
    cenas, t, D = [], 0.0, R.get("cenas") or []
    if not D:
        raise Erro("roteiro.json: a lista 'cenas' está vazia.")
    for n, c in enumerate(D):
        a = achar(W, c.get("de", ""), t, ve)
        if not a:
            erros.append(f"cena {n + 1}: não achei a frase \"{c.get('de')}\" na fala depois de {relogio(t)}."); a = (t, 0, 0)
        if n == 0 and a[0] > 1.5:
            erros.append("cena 1: precisa começar na primeira frase do vídeo.")
        ini = 0.0 if n == 0 else next((e for e in em if -.05 <= a[0] - e < .4), max(0, a[0] - .06))
        cenas.append({"t0": round(ini, 4), "falado": a[0], "cru": c}); t = a[0] + .05
    for n, s in enumerate(cenas):
        s["t1"] = cenas[n + 1]["t0"] if n + 1 < len(cenas) else ve
    for n, s in enumerate(cenas):
        c, t0, t1, nome = s["cru"], s["t0"], s["t1"], f"cena {n + 1}"
        for k in set(c) - CAMPOS - {"_"}:
            erros.append(f"{nome}: não existe o campo '{k}'.")

        def tempo(frase, depois, oque):
            a = achar(W, frase, max(t0 - .05, depois), t1)
            if not a:
                fala = " ".join(w["word"] for w in W if t0 - .05 <= w["start"] < t1)
                erros.append(f"{nome}: \"{frase}\" ({oque}) não é dito nesta cena depois de {relogio(depois)}. Fala da cena: {fala}")
                return depois
            return a[0]
        s["clima"] = c.get("clima", "normal")
        if s["clima"] not in CLIMAS:
            erros.append(f"{nome}: clima '{s['clima']}' não existe; use {', '.join(CLIMAS)}.")
        s["chapeus"] = [(c["chapeu"], tempo(c["chapeu_em"], 0, "chapeu_em") if c.get("chapeu_em") else t0)] if c.get("chapeu") else []
        ult, s["itens"], s["palavras"] = t0, [], []
        for x in c.get("itens", []):
            ult = tempo(x.get("em") or x["texto"], ult, "item")
            s["itens"].append({"texto": x["texto"], "icone": x.get("icone", "leaf"), "estado": x.get("estado"), "t": ult}); ult += .02
        ult = t0; cl = None
        for x in c.get("palavras", []):
            ult = tempo(x.get("em") or x["texto"], ult, "palavra grande")
            if x.get("clima", "normal") not in CLIMAS:
                erros.append(f"{nome}: clima '{x['clima']}' não existe; use {', '.join(CLIMAS)}.")
            cl = x.get("clima") or cl   # o clima de uma palavra vale até o fim da cena
            s["palavras"].append({"texto": x["texto"], "t": ult, "clima": cl, "em": x.get("em") or x["texto"]})
            if x.get("chapeu") is not None:
                s["chapeus"].append((x["chapeu"], tempo(x["chapeu_em"], 0, "chapeu_em") if x.get("chapeu_em") else ult))
            ult += .02
        s["chapeus"].sort(key=lambda a: a[1])
        s["ja_visiveis"] = bool(c.get("ja_visiveis"))
        s["marca"] = tempo(c["marca_em"], 0, "marca_em") if c.get("marca_em") else (t0 + .12 if c.get("marca") else None)
        if s["marca"] is not None and p.marca == "sem":
            s["marca"] = None; avisos.append(f"{nome}: o logo não aparece, porque este vídeo é sem a marca.")
            if s["chapeus"] and not s["itens"] and not s["palavras"]: s["chapeus"][0] = (s["chapeus"][0][0], t0)   # a frase ocupa o lugar do logo
        m = c.get("mensagem"); s["mensagem"] = None
        if m:
            s["mensagem"] = {"texto": m["texto"], "icone": m.get("icone", "send"), "t": tempo(m.get("em") or m["texto"], 0, "mensagem")}
        im = c.get("imagem"); s["imagem"] = None
        if im:
            f = p.dir / "fotos" / im["arquivo"]
            if not f.exists():
                erros.append(f"{nome}: não achei a foto fotos/{im['arquivo']}.")
            elif f.suffix.lower() not in (".jpg", ".jpeg", ".png", ".webp"):
                erros.append(f"{nome}: a foto {im['arquivo']} precisa ser JPG, PNG ou WEBP (no iPhone, exporte como 'mais compatível').")
            ti = tempo(im["em"], 0, "imagem") if im.get("em") else t0
            s["imagem"] = {"arquivo": im["arquivo"], "t": ti, "ate": tempo(im["ate"], ti, "imagem ate") if im.get("ate") else t1}
        blocos = sorted([x["t"] for x in s["itens"]] + [x["t"] for x in s["palavras"]] + ([s["marca"]] if s["marca"] else []))
        for x in s["palavras"]:
            prox = next((b for b in blocos if b > x["t"] + .01), t1)
            if prox - x["t"] < .35:
                avisos.append(f"{nome}: \"{x['texto']}\" fica só {prox - x['t']:.2f} s na tela; difícil de ler.")
        for txt, _ in s["chapeus"]:
            if len(txt) > 32: erros.append(f"{nome}: a frase de cima \"{txt}\" tem {len(txt)} letras; o máximo é 32.")
        for x in s["itens"]:
            if len(x["texto"]) > 24: erros.append(f"{nome}: o item \"{x['texto']}\" tem {len(x['texto'])} letras; o máximo é 24.")
        for x in s["palavras"]:
            if len(x["texto"]) > 16: erros.append(f"{nome}: a palavra grande \"{x['texto']}\" tem {len(x['texto'])} letras; o máximo é 16.")
        ditos = set(re.findall(r"\d+", " ".join(w["word"] for w in W)))
        vis = " ".join([a for a, _ in s["chapeus"]] + [x["texto"] for x in s["itens"] + s["palavras"]])
        if fora := [x for x in re.findall(r"\d+", vis) if x not in ditos]:
            erros.append(f"{nome}: o número {', '.join(fora)} aparece na tela e não foi dito assim na fala.")
        for ic in {x["icone"] for x in s["itens"]} | ({s["mensagem"]["icone"]} if m else set()):
            try: rk.ensure_icons([ic])
            except subprocess.CalledProcessError as er:
                erros.append(f"{nome}: o ícone '{ic}' não existe; veja os nomes em lucide.dev/icons." if er.returncode == 22 else f"{nome}: não consegui baixar o ícone '{ic}' (sem internet?).")
        del s["cru"]
    g = R.get("gancho") or {}
    if not g.get("grande"):
        erros.append("falta o 'gancho' (pequena e grande): é o texto da capa e da abertura.")
    virada = R.get("virada_em")
    if virada:
        v = achar(W, virada, 0, ve)
        if not v: erros.append(f"virada_em: \"{virada}\" não é dito no vídeo.")
        virada = v[0] if v else None
    if virada is None:
        virada = next((x["t"] for s in cenas for x in s["palavras"]), min(4.0, ve / 3))
    selo = R.get("selo")
    if selo:
        v = achar(W, selo["vira_em"], 0, ve)
        if not v: erros.append(f"selo: \"{selo['vira_em']}\" não é dito no vídeo.")
        selo = {**selo, "t": v[0] if v else 0, "inicio": cenas[1]["t0"] if len(cenas) > 1 else 0}
    if erros:
        raise Erro("O roteiro tem pontos para corrigir:\n- " + "\n- ".join(erros))
    fortes = {limpa(x) for f in R.get("fortes", []) for x in f.split()}
    return {"titulo": R.get("titulo", p.nome), "ve": ve, "emendas": em, "palavras": W, "cenas": cenas, "gancho": g, "virada": round(virada, 3), "fortes": fortes, "selo": selo,
            "final": {"frase": (R.get("final") or {}).get("frase", "Me chama no direct"), "extra": (R.get("final") or {}).get("extra")}, "capa": R.get("capa") or {}, "avisos": avisos}


def esqueleto(p):
    """Rascunho com uma cena por trecho do corte, para o Claude preencher."""
    if p.f_roteiro.exists():
        return
    W, C = ler(p.f_palavras), ler(p.comum / "corte-medido.json"); cenas = []
    for t in C["trechos"]:
        ws = [w["word"] for w in W if t["saida"][0] - .05 <= w["start"] < t["saida"][1] - .05]
        if ws:
            cenas.append({"de": " ".join(ws[:4]), "nota": " ".join(ws), "chapeu": ""})
    gravar(p.f_roteiro, {"_": "rascunho: preencher seguindo .claude/skills/editar-video/roteiro.md", "titulo": p.nome, "gancho": {"pequena": "", "grande": ""}, "fortes": [], "cenas": cenas,
                         "final": {"frase": "Me chama no direct"}, "capa": {}})

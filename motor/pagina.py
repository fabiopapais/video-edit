"""Dados da página comece-aqui.html, a interface da esteira no navegador.

A página lê dois arquivos: guia/pagina/dados.js, que vem com a esteira (estilos e músicas), e videos/painel.js, refeito a cada comando com o que
só existe neste computador: projetos, vídeos na entrada, marca e estilos próprios.
Depois de mudar estilos ou músicas na esteira original: ~/.heditor/venv/bin/python motor/pagina.py"""
from datetime import datetime
from comum import *
import trilha

PAGINA, MODELO, PAINEL = RAIZ / "comece-aqui.html", RAIZ / "guia/pagina/dados.js", VIDEOS / "painel.js"
VIDEO, SOM = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi"), (".mp3", ".wav", ".m4a", ".aac", ".ogg")


def foto(e, marca=True):
    """Prévia do estilo: a da marca de quem usa (marca/amostras/) ou a neutra. Caminho a partir da raiz."""
    fs = ([MARCA / "amostras" / f"{e.replace(':', '-')}.jpg"] if marca else []) + [foto_do_estilo(e)]
    return next((os.path.relpath(f, RAIZ) for f in fs if f.exists()), None)


def catalogo(marca=True):
    """Todos os estilos que a pessoa pode pedir. Os prontos vêm com prévia."""
    out = []
    for e in [*estilos(), *(f"heditor:{i}" for i, d in estilos_heditor().items() if d["situacao"] != "indisponivel")]:
        d = dados_estilo(e); h = estilos_heditor()[e[8:]] if e.startswith("heditor:") else {}
        out.append({"id": e[8:] if h else e, "nome": h.get("nome", d["nome"]), "resumo": d["resumo"], "bom_para": d["bom_para"], "musica": str(d["musica"]), "marca": d.get("marca", "assinatura"), "situacao": d.get("situacao", "pronto"),
                    **({"precisa": h["precisa"]} if h.get("precisa") else {}), **({"foto": f} if (f := foto(e, marca)) else {})})
    return out


def musicas(): return [{"id": str(m["id"]), "nome": m["nome"], "clima": m["clima"], "celular": m["no_celular_pct"], "arquivo": f"musicas/arquivos/mixkit-{m['id']}.mp3"} for m in trilha.catalogo()]


def modelo(): return {"estilos": catalogo(False), "musicas": musicas()}


def estado(p):
    """(código, o que a pessoa lê, próximo passo)."""
    if p.pronto.exists() and list(p.pronto.glob("*.mp4")): return "pronto", "pronto", "Assista, ouça os pontos do relatório e poste."
    try: ok = p.aprovado()
    except Erro: ok = False
    if ok: return "aprovado", "aprovado, falta finalizar", "Diga ao Claude: finaliza este vídeo."
    if (p.aprovar / "revisao.html").exists(): return "aprovar", "esperando o seu ok", "Veja a revisão e responda no Claude: aprovado, ou o que mudar."
    return ("fazendo", "falta o plano da tela" if p.f_palavras.exists() else "falta cortar" if p.f_corte.exists() else "falta transcrever", "O Claude ainda está trabalhando neste vídeo. Se parou, diga: continua.")


def _projeto(p):
    r = lambda f: os.path.relpath(f, RAIZ); cod, txt, passo = estado(p)
    try: nome = dados_estilo(p.estilo)["nome"]
    except Erro: nome = f"{p.estilo} (estilo retirado)"
    vs = sorted([*p.pronto.glob("*.mp4"), *(p.pronto / "anteriores").glob("*.mp4")], key=lambda f: -f.stat().st_mtime) if p.pronto.exists() else []
    prontos = [{"video": r(v), "nome": v.stem.removeprefix(p.nome).strip("-") or v.stem, "anterior": v.parent.name == "anteriores", "quando": f"{datetime.fromtimestamp(v.stat().st_mtime):%d/%m/%Y %H:%M}",
                **{k: r(f) for k, s in (("capa", "-capa.jpg"), ("relatorio", "-relatorio.md")) if (f := v.with_name(v.stem + s)).exists()}} for v in vs]
    rev = p.aprovar / "revisao.html"
    return {"id": p.nome, "estado": cod, "estado_txt": txt, "passo": passo, "estilo": nome, "pasta": r(p.dir), "prontos": prontos, **({"revisao": r(rev)} if rev.exists() else {}), **({"capa": r(c)} if (c := p.aprovar / "capa.jpg").exists() else {})}


def gerar(abrir=None):
    """Refaz videos/painel.js. 'abrir': projeto que a página deve mostrar logo que abrir."""
    import marca
    M = None
    if marca.existe():
        try: D, c = marca.dados(), marca.cores(); L = D.get("logos", {}); M = {"nome": D["nome"], "perfil": D.get("perfil", ""), "cores": {k: c[k] for k in ("principal", "destaque", "escura", "claro", "forte")}, **({"logo": "marca/" + l} if (l := L.get("horizontal") or L.get("central")) else {})}
        except Erro as x: M = {"nome": "", "erro": str(x)}
    P = [_projeto(Projeto(f.parent)) for f in sorted(VIDEOS.glob("*/pedido.json"), key=lambda f: -f.parent.stat().st_mtime)]
    arq = lambda ext: sorted(f.name for f in ENTRADA.iterdir() if f.suffix.lower() in ext) if ENTRADA.exists() else []
    d = {"quando": datetime.now().timestamp(), **modelo(), "estilos": catalogo(), "marca": M, "projetos": P, "videos": arq(VIDEO), "sons": arq(SOM), "pasta": str(RAIZ), **({"abrir": abrir} if abrir else {})}
    PAINEL.parent.mkdir(exist_ok=True); t = PAINEL.with_suffix(".tmp"); t.write_text("window.PAINEL=" + json.dumps(d, ensure_ascii=False) + ";\n"); t.replace(PAINEL)
    return PAGINA


if __name__ == "__main__":
    MODELO.write_text("window.MODELO=" + json.dumps(modelo(), ensure_ascii=False, indent=0) + ";\n"); print(MODELO)

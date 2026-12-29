"""Liga projeto + estilo a uma obra do heditor (trabalho/<estilo>/) e monta a página."""
import importlib.util, shutil
from comum import *
import marca as da_marca, midia, roteiro

STUB = '''import sys
from pathlib import Path
WORK = Path(__file__).resolve().parent
sys.path.insert(0, {motor!r})
import construir


def build(track, drop):
    return construir.montar(WORK)
'''
STUB_HEDITOR = '''"""Gerado pela esteira: roda o desenho deste vídeo (desenho.py) com a voz já tratada no corte."""
import importlib.util, os, sys
from pathlib import Path
WORK = Path(__file__).resolve().parent
sys.path[:0] = [os.environ["HEDITOR_KIT"], {motor!r} + "/desenhos", str(WORK)]
import reelkit as rk
rk.VOICE_CHAIN = "anull"
s = importlib.util.spec_from_file_location("desenho", WORK / "desenho.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
if hasattr(m, "sfx_lib"): sfx_lib = m.sfx_lib


def build(track, drop):
    return m.build(track, drop)
'''
PACOTE = {"name": "composition", "private": True, "type": "module", "scripts": {"render": "npx --yes hyperframes@0.9.13 render"}}


def modelo(estilo):
    """Ponto de partida: o desenho da esteira (motor/desenhos/), a montagem de referência do heditor ou a genérica."""
    nosso = RAIZ / "motor/desenhos" / f"{estilo.split(':')[-1]}.py"
    if nosso.exists(): return nosso
    m = KIT.parents[1] / "templates"; f = m / "styles" / estilo.split(":")[-1] / "build.py"
    return f if f.exists() else m / "build.py"


def desenho(p):
    """Pasta do desenho deste vídeo; na primeira vez, criada a partir do modelo."""
    d = p.desenho; d.mkdir(parents=True, exist_ok=True)
    if not (d / "desenho.py").exists() and dados_estilo(p.estilo)["situacao"] != "pronto":   # os prontos usam sempre o modelo atual
        if modelo(p.estilo).parent.parent.name == "styles":   # a montagem de referência pode trazer exemplos junto
            for f in modelo(p.estilo).parent.glob("*"):
                if f.is_file() and f.name != "build.py": shutil.copy(f, d / f.name)
        shutil.copy(modelo(p.estilo), d / "desenho.py")
    if not (d / "capa.json").exists(): gravar(d / "capa.json", {"fundo": "#101418", "letra": "Geist-VF.ttf", "peso": 900, "caixa": False, "cor": "#ffffff", "destaque": "#ffd84d", "contorno": "#101418", "logo": "escuro", **dados_estilo(p.estilo).get("capa", {})})
    return d


def por_desenhar(p):
    """Verdadeiro enquanto o desenho ainda é o modelo do heditor, que não fala deste vídeo."""
    if not p.estilo.startswith("heditor:") or dados_estilo(p.estilo)["situacao"] == "pronto": return False
    d = desenho(p); ex = d / "beats.example.json"
    if (b := d / "beats.json").exists(): return ex.exists() and soma(ex) == soma(b)
    return soma(d / "desenho.py") == soma(modelo(p.estilo))


def tema(estilo, pasta=None):
    if estilo.startswith("heditor:"):   # só para a capa: cores e letra de sob-medida/<id>/capa.json
        from types import SimpleNamespace as N
        c = ler(Path(pasta) / "capa.json"); cor, dst, k = c.get("cor", "#ffffff"), c.get("destaque", "#ffd84d"), c.get("contorno", "#101418")
        return N(ID=estilo.replace(":", "-"), PESO=c.get("peso", 900), ITALICO=False, CAIXA=c.get("caixa", False), CONTORNO=k, PILULA=(k, dst), FUNDOS={x: [c["fundo"]] for x in roteiro.CLIMAS}, LETRA=c.get("letra"), LOGO=c.get("logo", "escuro"),
                 CSS=f".chapeu{{color:{cor}}}.titulo{{color:{dst};font-weight:{c.get('peso', 900)}}}#pe{{background:linear-gradient(180deg,transparent,{k} 85%)}}")
    s = importlib.util.spec_from_file_location("tema_" + estilo.replace("-", "_"), ESTILOS / estilo / "tema.py")
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


def preparar(p, estilo=None):
    """Cria a pasta da obra com links para a câmera e a voz (não ocupa espaço de novo)."""
    estilo = estilo or p.estilo; w = p.obra(estilo); a = w / "composition/assets"
    a.mkdir(parents=True, exist_ok=True); (w / "qa").mkdir(exist_ok=True); (w / "render").mkdir(exist_ok=True)
    midia.pessoa(p); E = dados_estilo(estilo); sob = E["motor"] == "heditor"; marca = p.marca if estilo == p.estilo else marca_de(estilo)
    for f in ("camera-src.mp4", "camera-hd.mp4", "camera-alpha.webm", "voice-raw.wav", *(["matte-person.mp4"] if sob else [])):
        d = a / f
        if d.exists() and d.stat().st_ino == (p.comum / f).stat().st_ino: continue
        d.unlink(missing_ok=True); os.link(p.comum / f, d)
    C = ler(p.comum / "corte-medido.json")
    lim = [*C["emendas"], C["duracao"]] if sob else [0.0, C["duracao"]]   # os estilos do heditor trocam o zoom em cada emenda
    gravar(w / "edl.json", {"source": "corte", "format": "9:16", "fps": FPS, "voice_duration": C["duracao"], "pauses": [], "silence_trims": [], "removed_seconds": 0,
                            "chunks": [{"block": "corte", "source_in": x, "source_out": y, "out_start": x, "out_end": y, "speed": 1.0} for x, y in zip(lim, lim[1:])]})
    W = midia.carregar_palavras(p); gravar(w / "words-reviewed.json", W); gravar(w / "words.json", W)
    gravar(w / "brand.json", da_marca.para_heditor(w, marca == "sem"))
    gravar(w / "composition/package.json", PACOTE); o = {"projeto": str(p.dir), "estilo": estilo, "marca": marca, "cores": da_marca.cores(marca == "sem")}
    if sob:
        d = desenho(p); o["fonte"] = ler(d / "capa.json").get("letra")
        shutil.copy(modelo(estilo), w / "desenho.py")
        for f in d.iterdir():
            if f.is_file(): shutil.copy(f, w / f.name)
            elif f.name == "arte": shutil.copytree(f, a, dirs_exist_ok=True)
        try: gravar(w / "roteiro-resolvido.json", {**(R := roteiro.resolver(p)), "fortes": sorted(R["fortes"])})
        except Erro: pass   # quem chamou mostra o que falta no roteiro
        if marca != "sem": da_marca.logos(a)
    else:
        if marca == "sem" or not da_marca.letra(): o["fonte"] = E.get("letra_sem_marca")   # marca sem letra própria: fica a do estilo
        o["final_generico"] = marca == "sem" and not E.get("final_proprio")
    gravar(w / "obra.json", o)
    (w / "build.py").write_text((STUB_HEDITOR if sob else STUB).format(motor=str(RAIZ / "motor")))
    return w


def montar(w):
    o = ler(Path(w) / "obra.json"); p = Projeto(o["projeto"]); motor = dados_estilo(o["estilo"])["motor"]
    R, T, rosto = roteiro.resolver(p), tema(o["estilo"]), midia.pessoa(p)
    if motor == "palco": from palco import Palco as M
    elif motor == "karaoke": from karaoke import Karaoke as M
    else: from classico import Classico as M
    return M(w, R, rosto, T).montar(p.dir / "fotos")

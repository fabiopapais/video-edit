"""Testes rápidos (sem vídeo): regras do corte e do roteiro, e integridade dos estilos. Rodar: ./testes/rodar.sh"""
import json, sys
from pathlib import Path
import numpy as np
import pytest

RAIZ = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(RAIZ / "motor"))
import cli, comum, construir, marca, midia, pagina, roteiro

FALA = "Você comprou um café maravilhoso. Mas esqueceu da moagem. São 3 passos: água, filtro e tempo. Me chama no direct."


def poe_marca(pasta, monkeypatch, **dados):
    """Troca a marca só durante o teste; sem 'dados', nenhuma marca."""
    pasta.mkdir(exist_ok=True); [monkeypatch.setattr(m, "MARCA", pasta) for m in (comum, cli, pagina)]; (pasta / "marca.json").unlink(missing_ok=True)
    if dados: comum.gravar(pasta / "marca.json", dados)
    return pasta


@pytest.fixture
def projeto(tmp_path, monkeypatch):
    poe_marca(tmp_path / "marca", monkeypatch, nome="Teste", perfil="@teste", cores={"principal": "#1f4e79", "destaque": "#e4572e"})
    d = tmp_path / "p"; (d / "trabalho/comum").mkdir(parents=True); (d / "fotos").mkdir()
    ws = FALA.split(); W = [{"word": w, "start": round(i * .5, 3), "end": round(i * .5 + .4, 3), "p": .9} for i, w in enumerate(ws)]
    dur = len(ws) * .5
    comum.gravar(d / "pedido.json", {"estilo": "karaoke", "sha256": ""})
    comum.gravar(d / "palavras.json", W); comum.gravar(d / "trabalho/palavras-asr.json", W)
    comum.gravar(d / "trabalho/comum/corte-medido.json", {"duracao": dur, "quadros": int(dur * 30), "emendas": [0.0, 2.5, 4.5], "trechos": []})
    comum.gravar(d / "roteiro.json", {"gancho": {"pequena": "Você esqueceu da", "grande": "moagem"}, "virada_em": "moagem", "cenas": [
        {"de": "Você comprou", "chapeu": "Tudo pronto?"}, {"de": "Mas esqueceu", "clima": "alerta", "palavras": [{"texto": "Moagem"}]},
        {"de": "São 3 passos", "itens": [{"texto": "Água", "icone": "droplets"}, {"texto": "Filtro", "icone": "funnel"}]}, {"de": "Me chama", "mensagem": {"texto": "Me chama no direct"}}]})
    return comum.Projeto(str(d))


def muda(p, f):
    r = comum.ler(p.f_roteiro); f(r); comum.gravar(p.f_roteiro, r)


def test_roteiro_vira_tempos(projeto):
    R = roteiro.resolver(projeto); c = R["cenas"]
    assert [x["t0"] for x in c] == [0.0, 2.5, 4.5, pytest.approx(7.94)]
    assert c[1]["palavras"][0]["t"] == 4.0 == R["virada"]
    assert [x["t"] for x in c[2]["itens"]] == [6.0, 6.5]


@pytest.mark.parametrize("f,trecho", [
    (lambda r: r["cenas"][1].update(de="frase que não existe"), "não achei a frase"),
    (lambda r: r["cenas"][2]["itens"].append({"texto": "Leite", "icone": "milk"}), "não é dito nesta cena"),
    (lambda r: r["cenas"][0].update(chapeu="São 7 passos"), "não foi dito"),
    (lambda r: r["cenas"][0].update(chapeu="uma frase comprida demais para caber na tela"), "o máximo é 32"),
    (lambda r: r["cenas"][0].update(clima="feliz"), "clima 'feliz' não existe"),
    (lambda r: r["cenas"][0].update(titulo="x"), "não existe o campo 'titulo'"),
    (lambda r: r["cenas"][0].update(imagem={"arquivo": "falta.png"}), "não achei a foto"),
    (lambda r: r.update(gancho={}), "falta o 'gancho'"),
])
def test_roteiro_recusa_erros(projeto, f, trecho):
    muda(projeto, f)
    with pytest.raises(comum.Erro, match=trecho.replace("(", r"\(")): roteiro.resolver(projeto)


def test_tempos_das_palavras_sao_protegidos(projeto):
    W = comum.ler(projeto.f_palavras); W[3]["word"] = "cafés"; comum.gravar(projeto.f_palavras, W); midia.carregar_palavras(projeto)
    W[3]["start"] += .1; comum.gravar(projeto.f_palavras, W)
    with pytest.raises(comum.Erro, match="só o texto"): midia.carregar_palavras(projeto)


def test_aprovacao_cai_quando_algo_muda(projeto):
    assert not projeto.aprovado()
    comum.gravar(projeto.dir / "aprovacao.json", {"assinatura": projeto.assinatura()}); assert projeto.aprovado()
    muda(projeto, lambda r: r["final"].update(frase="Outra") if "final" in r else r.update(final={"frase": "Outra"})); assert not projeto.aprovado()


def test_limiar_fica_entre_ruido_e_fala():
    g = np.random.default_rng(1); x = np.concatenate([g.normal(0, 10 ** (-60 / 20), 16000 * 3), g.normal(0, 10 ** (-20 / 20), 16000 * 5)]).astype("f4")
    thr, ruido, fala = midia.limiar(x); assert ruido + 4 < thr < fala - 7


@pytest.mark.parametrize("e", list(comum.estilos()))
def test_estilo_completo(e):
    d = comum.estilos()[e]; T = construir.tema(e); assert {"nome", "resumo", "bom_para", "motor", "musica"} <= set(d)
    assert d["marca"] in comum.MARCAS and "Source Serif" not in (RAIZ / "estilos" / e / "tema.py").read_text()
    assert d["marca"] == "completa" or d["letra_sem_marca"]
    assert T.ID == e and d["motor"] in ("palco", "karaoke", "classico")
    assert d["musica"] == "sem" or d["musica"] in {str(m["id"]) for m in json.loads((RAIZ / "musicas/catalogo.json").read_text())}
    if d["motor"] == "palco":
        for clima in roteiro.CLIMAS:
            for f in T.FUNDOS[clima]:
                if f.endswith((".jpg", ".png")): assert (RAIZ / "estilos" / e / "arte" / f).exists(), f


def test_sem_marca_nenhuma(projeto, tmp_path, monkeypatch):
    poe_marca(tmp_path / "marca", monkeypatch); p = projeto; assert p.marca == "sem" and p.selo() == "karaoke" and marca.cores()["claro"]
    comum.confere_marca(None, "karaoke"); marca.logos(tmp_path); assert not list(tmp_path.glob("logo-*"))
    with pytest.raises(comum.Erro, match="configurada"): comum.confere_marca("assinatura", "karaoke")
    with pytest.raises(comum.Erro, match="cores da marca"): comum.confere_marca(None, "marca-viva")


@pytest.mark.parametrize("cor", ["#1f4e79", "#ffd400", "#e4572e", "#000000", "#f4f4f4", "#7bd389"])
def test_uma_cor_basta_e_da_leitura(tmp_path, monkeypatch, cor):
    poe_marca(tmp_path / "marca", monkeypatch, nome="Teste", cores={"principal": cor}); c = marca.cores(); k = marca.contraste
    assert k(c["escura"], c["claro"]) > 7 and k(c["forte"], c["claro"]) > 4.5 and k(c["realce"], c["escura"]) > 4 and k(c["suave"], c["escura"]) > 4
    assert k(c["sobre_principal"], c["principal"]) > 3 and k(c["sobre_destaque"], c["destaque"]) > 3 and k(c["icone"], c["claro"]) > 2.3


def test_logos_saem_de_qualquer_arquivo(tmp_path, monkeypatch):
    from PIL import Image
    m = poe_marca(tmp_path / "marca", monkeypatch, nome="Teste"); todos = {f"logo-{v}{e}.svg" for v in ("horizontal", "descricao", "central", "nome") for e in ("", "-escuro")}
    def gera(**logos):
        d = tmp_path / f"s{len(list(tmp_path.iterdir()))}"; d.mkdir(); comum.gravar(m / "marca.json", {"nome": "Teste", "logos": logos}); marca.logos(d); assert todos <= {f.name for f in d.iterdir()}; return d
    d = gera(); assert all(marca.medida(d / f"logo-{v}.svg")[0] / marca.medida(d / f"logo-{v}.svg")[1] >= p * .99 for v, p in marca.CAIXA.items())   # só o nome escrito
    im = Image.new("RGBA", (400, 400)); im.paste("#123456", (100, 100, 300, 300)); im.save(m / "q.png"); d = gera(central="q.png"); assert "feColorMatrix" in (d / "logo-central-escuro.svg").read_text()   # clareado
    (m / "h.svg").write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 100"><rect width="600" height="100"/></svg>'); d = gera(horizontal="h.svg"); assert (d / "logo-horizontal.svg").read_text() == (m / "h.svg").read_text()   # serve como veio


def test_marca_com_erro_explica(tmp_path, monkeypatch):
    poe_marca(tmp_path / "marca", monkeypatch, cores={"principal": "azul"}, logos={"horizontal": "falta.svg"}, site="x")
    with pytest.raises(comum.Erro) as x: marca.dados()
    assert all(t in str(x.value) for t in ("falta o nome", "'principal'", "falta.svg", "'site'"))


def test_motor_nao_conhece_marca_nenhuma():
    """O código serve a qualquer marca: o nome e o @ de quem usa só podem existir em marca/."""
    d = comum.ler(RAIZ / "marca/marca.json", {}); proibido = [x for x in (d.get("nome"), d.get("perfil")) if x]
    for f in [*(RAIZ / "motor").rglob("*.py"), *(RAIZ / "testes").glob("*.py"), *(RAIZ / "guia").glob("*.md"), *RAIZ.glob("*.md"), *RAIZ.glob("*.html")]:
        assert not [x for x in proibido if x in f.read_text()], f


def test_marca_combina_com_o_estilo(projeto):
    p = projeto; assert p.marca == "assinatura" and p.selo() == "karaoke"
    p.pedido["marca"] = "sem"; assert p.marca == "sem" and p.selo() == "karaoke-sem-marca"
    muda(p, lambda r: r["cenas"][1].update(marca=True)); R = roteiro.resolver(p)
    assert R["cenas"][1]["marca"] is None and "sem a marca" in R["avisos"][0]
    for m, e, ok in [("sem", "karaoke", 1), ("sem", "classico", 1), ("sem", "marca-viva", 0), ("completa", "karaoke", 0), ("assinatura", "minimalista", 0), ("completa", "heditor:impacto", 1), ("completa", "heditor:circuito", 1)]:
        if ok: comum.confere_marca(m, e)
        else:
            with pytest.raises(comum.Erro): comum.confere_marca(m, e)


def test_estilos_do_heditor():
    H = comum.estilos_heditor(); assert len(H) > 40
    for i, d in H.items():
        assert d["situacao"] in ("pronto", "sob-medida", "material", "indisponivel") and (d["situacao"] in ("pronto", "sob-medida") or d["precisa"]), i
        if d["situacao"] != "indisponivel": assert comum.confere_estilo(i) == f"heditor:{i}" and construir.modelo(f"heditor:{i}").exists()
    with pytest.raises(comum.Erro, match="serviços pagos"): comum.confere_estilo("heditor:teletransporte")
    with pytest.raises(comum.Erro, match="Não existe"): comum.confere_estilo("nao-existe")


def test_desenho_do_heditor_entra_na_aprovacao(projeto):
    p = projeto; p.pedido["estilo"] = "heditor:cinema"; d = construir.desenho(p)
    assert construir.por_desenhar(p)                        # ainda é o modelo: a revisão é recusada
    with (d / "desenho.py").open("a") as f: f.write("# meu\n")
    assert not construir.por_desenhar(p)
    comum.gravar(p.dir / "aprovacao.json", {"assinatura": p.assinatura()}); assert p.aprovado()
    (d / "capa.json").write_text("{}"); assert not p.aprovado()
    p.pedido["estilo"] = "heditor:gravidade"; d = construir.desenho(p); assert construir.por_desenhar(p)
    (d / "beats.json").write_text("[]"); assert not construir.por_desenhar(p)
    p.pedido["estilo"] = "heditor:impacto"; construir.desenho(p); assert not construir.por_desenhar(p)


def test_criar_estilo(tmp_path, monkeypatch):
    import argparse, shutil
    poe_marca(tmp_path / "marca", monkeypatch, nome="Teste")
    shutil.copytree(RAIZ / "estilos", tmp_path / "estilos"); [monkeypatch.setattr(m, "ESTILOS", tmp_path / "estilos") for m in (comum, cli, construir, pagina)]
    a = lambda **k: argparse.Namespace(**{**dict(id="junino", base="karaoke", marca="sem", nome=None, resumo=None, bom_para=None, letra=None, musica=None), **k})
    cli.c_criar_estilo(a()); assert construir.tema("junino").ID == "junino" and comum.dados_estilo("junino")["marca"] == "sem"
    assert "junino" in [x["id"] for x in pagina.catalogo()]
    for k in (dict(), dict(id="Festa Junina"), dict(id="x1", marca="completa"), dict(id="cinema"), dict(id="x2", base="nada"), dict(id="x3", letra="nada.ttf"), dict(id="x4", base="junino", marca="assinatura")):
        with pytest.raises(comum.Erro): cli.c_criar_estilo(a(**k))
    assert not (tmp_path / "estilos/x3").exists()


def test_pagina_esta_em_dia():
    """guia/pagina/dados.js é o que a página mostra antes da instalação. Refazer: ~/.heditor/venv/bin/python motor/pagina.py"""
    D = json.loads(pagina.MODELO.read_text().removeprefix("window.MODELO=").rstrip().rstrip(";")); agora = {e["id"]: e for e in pagina.modelo()["estilos"]}
    assert D["musicas"] == pagina.musicas() and all(agora[e["id"]] == e for e in D["estilos"])
    assert all((RAIZ / e["foto"]).exists() for e in D["estilos"] if e["situacao"] == "pronto")   # todo estilo pronto tem prévia


def test_painel_mostra_os_projetos(projeto, tmp_path, monkeypatch):
    v = tmp_path / "videos"; (v / "2026-01-02-cafe/2-pronto").mkdir(parents=True); (v / "2026-01-01-antigo").mkdir(); e = tmp_path / "entrada"; e.mkdir(); (e / "novo.MP4").touch(); (e / "LEIA-ME.md").touch()
    for m in (comum, pagina): monkeypatch.setattr(m, "VIDEOS", v)
    monkeypatch.setattr(pagina, "ENTRADA", e); monkeypatch.setattr(pagina, "PAINEL", v / "painel.js")
    comum.gravar(v / "2026-01-02-cafe/pedido.json", {"estilo": "karaoke"}); (v / "2026-01-02-cafe/2-pronto/2026-01-02-cafe-karaoke.mp4").touch(); comum.gravar(v / "2026-01-01-antigo/pedido.json", {"estilo": "vitral"})   # estilo retirado
    pagina.gerar("2026-01-02-cafe"); D = json.loads((v / "painel.js").read_text().removeprefix("window.PAINEL=").rstrip().rstrip(";")); P = {p["id"]: p for p in D["projetos"]}
    assert D["videos"] == ["novo.MP4"] and D["abrir"] == "2026-01-02-cafe" and D["marca"]["nome"] == "Teste"
    assert P["2026-01-02-cafe"]["estado"] == "pronto" and P["2026-01-02-cafe"]["prontos"][0]["nome"] == "karaoke" and "retirado" in P["2026-01-01-antigo"]["estilo"]
    with pytest.raises(comum.Erro, match="foi retirado"): comum.confere_estilo("vitral")


def test_desenhos_cabem_na_area_segura():
    """Nos desenhos com base em tela.py: título, conteúdo e legenda entre y=270 e y=1570, sem um cobrir o outro."""
    import importlib.util; sys.path.insert(0, str(RAIZ / "motor/desenhos")); import tela
    for i, d in comum.estilos_heditor().items():
        f = RAIZ / "motor/desenhos" / f"{i}.py"
        if d["situacao"] != "pronto" or not f.exists() or "from tela" not in f.read_text(): continue
        s = importlib.util.spec_from_file_location("d_" + i.replace("-", "_"), f); m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
        T = next(x for x in vars(m).values() if isinstance(x, type) and issubclass(x, tela.Tela) and x is not tela.Tela); assert T.ID == i and {"fundo", "letra", "destaque"} <= set(d["capa"])
        lx, ly, lw, lh = T.LEGENDA["caixa"]; assert ly + lh <= 1570 and lx >= 0 and lx + lw <= 1080, i
        for n, a in T.ONDE.items():
            for k in ("titulo", "quadro"): x, y, w, h = a[k]; assert y >= 270 and y + h <= ly and x >= 0 and x + w <= 1080, (i, n, k)
            t, q = a["titulo"], a["quadro"]; assert n == "so" or t[1] + t[3] <= q[1] or t[0] + t[2] <= q[0] or q[0] + q[2] <= t[0], (i, n)


@pytest.fixture
def copia(tmp_path, monkeypatch):
    """Uma esteira original e uma cópia de marca, em miniatura, com o comando apontado para a cópia."""
    import subprocess
    for k in ("AUTHOR", "COMMITTER"): monkeypatch.setenv(f"GIT_{k}_NAME", "Teste"); monkeypatch.setenv(f"GIT_{k}_EMAIL", "teste@localhost")
    def g(d, *x): return subprocess.run(["git", "-C", str(d), *x], check=True, capture_output=True, text=True).stdout.strip()
    def salva(d, f, s): (d / f).parent.mkdir(exist_ok=True); (d / f).write_text(s); g(d, "add", "-A"); g(d, "commit", "-qm", f"muda {f}")
    o, c = tmp_path / "original", tmp_path / "copia"; o.mkdir(); g(o, "init", "-q", "-b", "main")
    (o / "testes").mkdir(); (o / "testes/rodar.sh").write_text('#!/bin/sh\n! grep -q ruim "$(dirname "$0")/../motor.txt"\n'); (o / "testes/rodar.sh").chmod(0o755); (o / ".gitignore").write_text("/videos/\n"); salva(o, "motor.txt", "um")
    g(tmp_path, "clone", "-q", "-o", "esteira", str(o), str(c)); salva(c, "marca.txt", "minha")
    monkeypatch.setattr(cli, "RAIZ", c); monkeypatch.setattr(cli, "VIDEOS", c / "videos"); (c / "videos").mkdir()
    return type("C", (), {"o": o, "c": c, "g": staticmethod(g), "salva": staticmethod(salva)})


class Ver: ver = pronto = sem_atualizar = False


def test_atualizar_traz_volta_e_respeita(copia, capsys):
    C = copia; ler = lambda: (C.c / "motor.txt").read_text(); C.salva(C.o, "motor.txt", "dois"); C.salva(C.o, "CLAUDE.md", "novo")
    cli.c_atualizar(Ver); s = capsys.readouterr().out; assert ler() == "dois" and (C.c / "marca.txt").exists() and "leia CLAUDE.md" in s
    cli.c_atualizar(Ver); assert "Já está atualizada" in capsys.readouterr().out
    C.salva(C.o, "motor.txt", "ruim"); antes = C.g(C.c, "rev-parse", "HEAD")   # não passa nos testes: volta
    with pytest.raises(comum.Erro, match="voltei"): cli.c_atualizar(Ver)
    assert ler() == "dois" and C.g(C.c, "rev-parse", "HEAD") == antes
    (C.c / "motor.txt").write_text("mexi")   # mudança não salva: não toca
    with pytest.raises(comum.Erro, match="não salvas"): cli.c_atualizar(Ver)
    assert ler() == "mexi"


def test_atualizar_de_dois_lugares_e_conflito(copia, tmp_path):
    C = copia; r = tmp_path / "particular.git"; C.g(tmp_path, "clone", "-q", "--bare", str(C.c), str(r)); C.g(C.c, "remote", "add", "origin", str(r))
    outro = tmp_path / "outro"; C.g(tmp_path, "clone", "-q", str(r), str(outro)); C.salva(outro, "marca.txt", "nova"); C.g(outro, "push", "-q"); C.salva(C.o, "motor.txt", "dois")
    cli.c_atualizar(Ver); assert (C.c / "marca.txt").read_text() == "nova" and (C.c / "motor.txt").read_text() == "dois"
    C.salva(C.c, "motor.txt", "aqui"); C.salva(C.o, "motor.txt", "la"); C.salva(outro, "marca.txt", "outra"); C.g(outro, "push", "-q"); antes = C.g(C.c, "rev-parse", "HEAD")
    with pytest.raises(comum.Erro, match="motor.txt"): cli.c_atualizar(Ver)
    assert C.g(C.c, "rev-parse", "HEAD") == antes and not C.g(C.c, "status", "--porcelain")


def test_comecar(copia, monkeypatch, capsys):
    """Nunca impede o uso, espera vídeo em andamento e só faz o passo a passo uma vez."""
    import shutil
    C = copia; monkeypatch.setattr(cli.subprocess, "run", (lambda f: lambda x, **k: type("R", (), {"returncode": 0}) if "comecar" in x else f(x, **k))(cli.subprocess.run))
    def fala(**k): cli.c_comecar(type("A", (Ver,), k)); return capsys.readouterr().out
    C.salva(C.o, "motor.txt", "dois"); d = C.c / "videos/v"; d.mkdir(); comum.gravar(d / "pedido.json", {"estilo": "karaoke", "sha256": ""})
    monkeypatch.setattr(cli, "Projeto", lambda x: comum.Projeto(str(x)))
    assert "vídeo em andamento (v)" in fala() and (C.c / "motor.txt").read_text() == "um"
    shutil.rmtree(d); assert "Atualizada" in fala()
    C.g(C.c, "remote", "set-url", "esteira", str(C.c / "nada")); assert "usar assim mesmo" in fala()
    assert "PRIMEIRA VEZ" in fala(sem_atualizar=True); fala(pronto=True); assert "PRIMEIRA VEZ" not in fala(sem_atualizar=True)


def test_trabalha_em_1080_e_escolhe_o_modelo(monkeypatch):
    f = comum.tamanho_de_trabalho
    assert f(2160, 3840) == (1080, 1920) and f(1080, 1920) == (1080, 1920) and f(464, 832) == (464, 832)
    assert f(3840, 2160) == (3414, 1920) and f(3840, 2160, leve=True) == (1920, 1080) and f(1920, 1080) == (1920, 1080)
    monkeypatch.delenv("ESTEIRA_MODELO", raising=False); m = comum.modelo_de_transcricao
    assert [m(16, 8), m(16, 4), m(8, 8), m(4, 8)] == ["large-v3", "large-v3-turbo", "large-v3-turbo", "small"]
    monkeypatch.setenv("ESTEIRA_MODELO", "medium"); assert m(16, 8) == "medium"


def test_motivos_em_portugues():
    assert midia.motivo({"label": "retake", "note": "superseded by #8"}) == "tomada repetida; recomeça no bloco 8"
    assert midia.motivo({"label": "false_start", "note": ""}) == "começo falso"


@pytest.mark.parametrize("f", sorted((RAIZ / "motor").rglob("*.py")) + sorted((RAIZ / "estilos").glob("*/*.py")), ids=lambda f: f"{f.parent.name}/{f.name}")
def test_codigo_sem_erro_de_escrita(f):
    compile(f.read_text(), str(f), "exec")


def test_reducao_de_ruido_tem_reserva_e_nao_muda_o_tempo(tmp_path, monkeypatch):
    import ruido
    monkeypatch.setattr(ruido, "redutor", lambda: None)   # sem internet: cai na limpeza simples
    f = tmp_path / "v.wav"; midia.grava_wav(f, np.random.default_rng(1).normal(0, .01, comum.SR * 2).astype("f4"))
    for n in ruido.NIVEIS: x, usou = ruido.limpar(f, n); assert len(x) == comum.SR * 2 and not usou


def test_redutor_de_ruido_baixa_o_fundo_no_tempo_certo(tmp_path):
    import ruido
    if not ruido.redutor(): pytest.skip("sem o redutor de ruído")
    f = tmp_path / "v.wav"; midia.grava_wav(f, np.random.default_rng(1).normal(0, .01, comum.SR * 3).astype("f4"))
    x, usou = ruido.limpar(f, "forte"); assert usou and len(x) == comum.SR * 3 and ruido.fundo(x) < ruido.fundo(midia.pcm(f)) - 10


def test_programa_diferente_do_testado_nao_roda(tmp_path, monkeypatch):
    import io, ruido
    monkeypatch.setenv("HEDITOR_HOME", str(tmp_path)); monkeypatch.setattr(ruido.urllib.request, "urlopen", lambda *a, **k: io.BytesIO(b"outro"))
    assert ruido.redutor() is None and not list((tmp_path / "redutor").iterdir())

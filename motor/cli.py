"""Comandos da esteira. Quem usa normalmente é o Claude; veja CLAUDE.md."""
import argparse, fcntl, shutil, tempfile, time
from datetime import datetime
from comum import *

HEDITOR = KIT.parent / "heditor"


def memoria_livre():
    """GB que o computador ainda pode usar sem travar."""
    try: return int(re.search(r"MemAvailable:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) / 1e6
    except (OSError, TypeError): return 8.0


class vez:
    """Uma tarefa pesada por vez neste computador: duas juntas acabam com a memória e o sistema fecha programas."""
    def __enter__(self):
        VIDEOS.mkdir(exist_ok=True); self.f = open(VIDEOS / ".ocupado", "w")
        try: fcntl.flock(self.f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError: print("Outra tarefa da esteira está rodando; esperando a vez...", flush=True); fcntl.flock(self.f, fcntl.LOCK_EX)
        for d in VIDEOS.glob("*/trabalho"):   # sobras de um render interrompido
            for x in d.glob("esteira.*"): shutil.rmtree(x, ignore_errors=True)

    def __exit__(self, *a): self.f.close()


def heditor(*a, **k):
    return subprocess.run([str(HEDITOR), *map(str, a)], capture_output=True, text=True, **k)


def exige(r, oque):
    if r.returncode: raise Erro(f"{oque} falhou:\n{(r.stdout + r.stderr)[-1800:]}")
    return r


def c_estilos(a):
    if a.heditor:
        rot = {"pronto": "sai pronto", "sob-medida": "o Claude desenha para o vídeo", "material": "precisa de material seu", "indisponivel": "não disponível"}
        for s in rot:
            print(f"\n== {rot[s].upper()}")
            for i, e in estilos_heditor().items():
                if e["situacao"] == s: print(f"heditor:{i:22} {e['nome']}: {e['resumo']}. Bom para: {e['bom_para']}." + (f" ({e['precisa']})" if e.get("precisa") else ""))
        return
    for i, e in estilos().items(): print(f"{i:12} {e['nome']}: {e['resumo']}\n{'':12} Bom para: {e['bom_para']}. Marca: {MARCAS[e.get('marca', 'assinatura')]}.")
    print(f"\nMais {sum(e['situacao'] != 'indisponivel' for e in estilos_heditor().values())} estilos do heditor: ./esteira estilos --heditor")
    print("\nMúsicas (número, nome, clima, quanto se ouve no celular):"); import trilha
    for m in trilha.catalogo(): print(f"{m['id']:>5}  {m['nome']}: {m['clima']} ({m['no_celular_pct']}%)")


def c_novo(a):
    v = next((x for x in (Path(a.video).expanduser(), ENTRADA / a.video) if x.is_file()), None)
    if not v: raise Erro(f"Não achei o vídeo '{a.video}'. Coloque o arquivo na pasta entrada/.")
    a.estilo = confere_estilo(a.estilo); confere_marca(a.marca, a.estilo); i = info(v); nome = f"{datetime.now():%Y-%m-%d}-{apelido(a.nome or v.stem)}"; d = VIDEOS / nome
    if d.exists(): raise Erro(f"Já existe o projeto {nome}. Use outro --nome.")
    if i["duracao"] > 900: raise Erro("O vídeo tem mais de 15 minutos. Esta esteira é para Reels; corte antes o trecho que interessa.")
    livre = shutil.disk_usage(RAIZ).free / 1e9
    if livre < 5: raise Erro(f"Só há {livre:.1f} GB livres no disco; a edição precisa de uns 5 GB.")
    (d / "trabalho").mkdir(parents=True); (d / "fotos").mkdir(); dst = d / "trabalho" / f"original{v.suffix.lower()}"
    try: os.link(v, dst)
    except OSError: shutil.copy2(v, dst)
    gravar(d / "pedido.json", {"video": str(v.resolve()), "sha256": soma(v), "estilo": a.estilo, **({"marca": a.marca} if a.marca else {}), "musica": a.musica, "instrucoes": a.instrucoes or "", "criado": f"{datetime.now():%Y-%m-%d %H:%M}"})
    print(f"Projeto criado: {nome}\n{i['largura']}x{i['altura']}, {relogio(i['duracao'])}" + (", HDR (a cor será convertida)" if i["hdr"] else ""))
    _desenho(Projeto(nome))
    if min(i["largura"], i["altura"]) < 700: print("AVISO: imagem de baixa resolução (costuma ser vídeo que passou pelo WhatsApp). Se houver o arquivo original da câmera, a qualidade melhora muito.")


def c_transcrever(a):
    import midia; print(midia.transcrever(Projeto(a.projeto)))


def c_cortar(a):
    import midia, roteiro
    p = Projeto(a.projeto); m = midia.cortar(p); roteiro.esqueleto(p); W = ler(p.f_palavras)
    print(f"Corte pronto: {relogio(m['original_s'])} virou {relogio(m['duracao'])}, {len(m['trechos'])} trechos.")
    for t in m["trechos"]: print(f"  {t['saida'][0]:6.2f} a {t['saida'][1]:6.2f}  {t['fala']}")
    print("\nPalavras no corte (tempo):\n" + " ".join(f"[{w['start']:.2f}]{w['word']}" + (f"({w['p']:.0%}?)" if w["p"] < .6 else "") for w in W))
    for d in ler(p.trab / "diferencas.json", []): print(f"DIFERENÇA em {d['tempo']:.2f}: antes do corte '{d['antes']}', depois '{d['no_corte']}'")
    _ruido(p)
    for t, d in m["pausas_longas"]: print(f"PAUSA de {d:.2f} s em {t:.2f}")
    print(f"\nPrévia: {p.aprovar / 'previa-do-corte.mp4'}\nAgora: corrigir palavras.json (só o texto) e escrever roteiro.json.")


def _ruido(p):
    r = ler(p.trab / "ruido.json", {})
    if r: print(f"Ruído de fundo: {r['antes_db']} dB virou {r['depois_db']} dB (limpeza '{r['nivel']}')." + ("" if r["redutor"] or r["nivel"] == "sem" else " AVISO: o redutor de ruído não está disponível (sem internet?); foi usada a limpeza simples."))


def c_ruido(a):
    """Refaz só a voz de um vídeo já cortado: imagem, palavras, tempos e aprovação continuam."""
    import midia
    p = Projeto(a.projeto); T = ler(p.comum / "corte-medido.json")["trechos"]
    if not (p.trab / "base.mov").exists() or not (p.comum / "camera-src.mp4").exists(): raise Erro("Os arquivos de trabalho deste vídeo foram apagados. Rode ./esteira cortar antes.")
    p.pedido["limpeza"] = a.nivel; p.salvar(); midia.voz(p, T); midia.previa(p); _ruido(p)
    print(f"Prévia com o som novo: {p.aprovar / 'previa-do-corte.mp4'}\nPara valer no vídeo pronto: ./esteira finalizar {p.nome}")


def c_conferir(a):
    import roteiro; p = Projeto(a.projeto); R = roteiro.resolver(p)
    for n, s in enumerate(R["cenas"]):
        print(f"cena {n + 1} {s['t0']:6.2f} a {s['t1']:6.2f} [{s['clima']}] " + " | ".join([f"{t} @{x:.2f}" for t, x in s["chapeus"]] + [f"{x['texto']} @{x['t']:.2f}" for x in s["itens"] + s["palavras"]]))
    for x in R["avisos"]: print("AVISO", x)
    print("Roteiro válido.")


def _produzir(p, w, musica=True):
    import roteiro, trilha
    import construir
    R = roteiro.resolver(p); sob = p.estilo.startswith("heditor:"); faixa = ["none", 0]
    if construir.por_desenhar(p): raise Erro(f"O desenho deste vídeo ainda é o modelo do heditor. Escreva {p.desenho / 'desenho.py'} seguindo .claude/skills/editar-video/heditor.md.")
    if musica: trilha.preparar(p, w, R["ve"] + 4, R["virada"])
    if sob and (w / "trilha.wav").exists(): faixa = [w / "trilha.wav", ler(w / "trilha.json")["subida"]]
    exige(heditor("produce", w, *faixa), "A montagem"); r = heditor("lint", w)
    if r.returncode: raise Erro("A página montada tem erro:\n" + "\n".join(l for l in (r.stdout + r.stderr).splitlines() if "✗" in l or "rror" in l)[:1500])
    return R


def _quadros(p, w, ts, destino):
    from PIL import Image
    destino.mkdir(parents=True, exist_ok=True); r = exige(heditor("preview", w, ",".join(f"{t:.2f}" for t in ts), "folha.jpg"), "A prévia")
    for f in destino.glob("*.jpg"): f.unlink()
    for t in ts:
        q = w / f"qa/pv-{t:06.2f}.png"; Image.open(q).convert("RGB").resize((540, 960), Image.LANCZOS).save(destino / f"{t:06.2f}.jpg", quality=85); q.unlink()
    er = json.loads(r.stdout.strip().splitlines()[-1])["errors"]
    if er: raise Erro("A prévia acusou erro na página: " + "; ".join(er)[:800])
    return w / "qa/folha.jpg"


def c_revisao(a):
    import capa, construir, revisao
    p = Projeto(a.projeto); w = construir.preparar(p); R = _produzir(p, w); ts = sorted({0.0} | {t for c in revisao.tempos(R) for t in c} | {round(min(R["ve"] + 3, ler(w / "plan.json")["duration"] - .1), 2)})
    f = _quadros(p, w, ts, p.aprovar / "quadros"); c = p.aprovar / "capas-possiveis.jpg"; tc = capa.folha_candidatas(p, c); capa.fazer(p, p.aprovar / "capa.jpg"); h = revisao.gerar(p)
    for x in R["avisos"]: print("AVISO", x)
    print(f"Quadros em {ts}\nFolha para o Claude olhar: {f}\nCapa: {p.aprovar / 'capa.jpg'} (rostos possíveis em {tc}: {c})\nPágina para o usuário aprovar: {h}")


def c_quadros(a):
    import construir
    p = Projeto(a.projeto); w = construir.preparar(p); _produzir(p, w); print(_quadros(p, w, [float(x) for x in a.tempos.split(",")], p.trab / "quadros-avulsos"))


def c_aprovar(a):
    p = Projeto(a.projeto); import roteiro; roteiro.resolver(p)
    if not (p.aprovar / "revisao.html").exists(): raise Erro("Ainda não há página de revisão. Rode ./esteira revisao antes.")
    gravar(p.dir / "aprovacao.json", {"quando": f"{datetime.now():%Y-%m-%d %H:%M}", "o_que_o_usuario_disse": a.disse, "assinatura": p.assinatura()}); print("Etapa 1 aprovada e travada.")


def c_finalizar(a):
    import capa, construir, trilha, verificar
    p = Projeto(a.projeto); t0 = time.time()
    if not p.aprovado(): raise Erro("A etapa 1 não está aprovada, ou algo mudou depois da aprovação. Rode ./esteira revisao, mostre ao usuário e registre com ./esteira aprovar.")
    w = construir.preparar(p); R = _produzir(p, w); print("1/4 montagem pronta", flush=True)
    for volta in range(4):
        r = heditor("asr-check", w); A = ler(w / "qa/asr-check.json", {})
        if not A: raise Erro("A conferência da fala falhou:\n" + r.stderr[-800:])
        if A["pass"] or not (w / "trilha.json").exists() or not A["masked_spans"] or volta == 3 or p.estilo.startswith("heditor:"): break
        trilha.baixar_em(w, R["virada"], [(s["start"], s["end"]) for s in A["masked_spans"]]); _produzir(p, w, False)
    print(f"2/4 fala conferida com a música: {A['master.wav']['similarity']:.0%}" + ("" if A["pass"] else " (ABAIXO do ideal)"), flush=True)
    # temporários do render (~2 GB por vídeo de 45 s) ficam no disco e somem no fim; em memória (/dev/shm) já travaram o computador
    precisa = 2.6e9 * max(1, R["ve"] / 45); livre = memoria_livre(); base = p.trab
    proc = os.environ.get("ESTEIRA_PROCESSOS") or (3 if livre > 9 else 2 if livre > 5 else 1)
    if shutil.disk_usage(base).free < precisa * 1.3: raise Erro(f"Falta espaço para o render: preciso de {precisa * 1.3 / 1e9:.0f} GB livres.")
    tmp = tempfile.mkdtemp(prefix="esteira.", dir=base)
    try:
        r = heditor("render", w, proc, env={**os.environ, "TMPDIR": tmp})
        (w / "render.log").write_text(r.stdout + r.stderr); exige(r, "O render")
    finally: shutil.rmtree(tmp, ignore_errors=True)
    print("3/4 vídeo renderizado", flush=True)
    p.pronto.mkdir(exist_ok=True); f = p.pronto / f"{p.nome}-{p.selo()}.mp4"
    if f.exists():   # nunca apagar uma versão entregue
        d = p.pronto / "anteriores"; d.mkdir(exist_ok=True); s = datetime.fromtimestamp(f.stat().st_mtime).strftime("%d-%m-%Hh%Mm%S")
        for x in p.pronto.glob(f"{f.stem}*"):
            if x.is_file(): x.rename(d / f"{x.stem}-{s}{x.suffix}")
    exige(subprocess.run([sys.executable, str(RAIZ / "motor/acabamento.py"), str(w), "final.mp4"], capture_output=True, text=True, env={**os.environ, "HEDITOR_KIT": str(KIT)}), "A finalização"); shutil.copy(w / "render/final.mp4", f)
    tc = capa.fazer(p, p.pronto / f"{f.stem}-capa.jpg"); itens = verificar.video(p, w, f); ok, det = verificar.testes(w); itens.append(("Testes de integridade (legendas, números, equilíbrio)", ok, det))
    print("4/4 capa e conferência\n\n" + verificar.relatorio(p, w, f, itens, tc))
    for x in ("render.mp4", "final.mp4"): (w / "render" / x).unlink(missing_ok=True)
    shutil.rmtree(w / "qa/final", ignore_errors=True)
    print(f"\nFolha de quadros para o Claude olhar: {w / 'qa/final-contact-sheet.jpg'}\nVídeo: {f}\nTempo: {(time.time() - t0) / 60:.1f} min")


def c_estilo(a):
    p = Projeto(a.projeto); e = p.pedido["estilo"] = confere_estilo(a.estilo)
    if a.marca: p.pedido["marca"] = confere_marca(a.marca, e)
    elif p.pedido.get("marca"):
        try: confere_marca(p.pedido["marca"], e)
        except Erro as x: del p.pedido["marca"]; print(f"A opção de marca voltou ao padrão do estilo. {x}")
    if a.musica: p.pedido["musica"] = a.musica
    p.salvar(); (p.dir / "aprovacao.json").unlink(missing_ok=True); print(f"Estilo agora: {e}, marca: {p.marca_txt}. O corte e o roteiro continuam; gere a revisão de novo.")
    _desenho(p)


def _desenho(p):
    """Nos estilos do heditor, prepara a pasta do desenho e diz onde está a receita."""
    if not p.estilo.startswith("heditor:"): return
    import construir
    e = dados_estilo(p.estilo); d = construir.desenho(p)
    if e["situacao"] == "pronto": print("Este estilo sai pronto, sem desenho."); return
    print(f"Este estilo é desenhado para cada vídeo.\n  Receita: {KIT.parents[1] / 'references/styles' / (p.estilo[8:] + '.md')}\n  Desenho: {d / 'desenho.py'}\n  Como fazer: .claude/skills/editar-video/heditor.md")


def c_marca(a):
    p = Projeto(a.projeto); confere_marca(a.marca, p.estilo); p.pedido["marca"] = a.marca; p.salvar(); (p.dir / "aprovacao.json").unlink(missing_ok=True); print(f"Marca agora: {p.marca_txt}. Gere a revisão de novo.")


def c_criar_estilo(a):
    """Copia um estilo da casa como ponto de partida de outro."""
    if a.id != apelido(a.id): raise Erro(f"O nome curto do estilo usa só letras minúsculas sem acento, números e hífen. Sugestão: {apelido(a.id)}")
    if a.base not in estilos(): raise Erro(f"O ponto de partida é um destes: {', '.join(estilos())}")
    d, b = ESTILOS / a.id, estilos()[a.base]
    if d.exists() or a.id in estilos_heditor(): raise Erro(f"Já existe um estilo chamado {a.id}.")
    marca = a.marca or b.get("marca", "assinatura")
    if marca not in MARCAS: raise Erro(f"A opção de marca é uma destas: {', '.join(MARCAS)}.")
    if marca == "completa" and b.get("marca") != "completa": raise Erro("Para usar todas as cores da marca, comece de classico ou marca-viva.")
    if marca != "sem" and b.get("marca") == "sem": raise Erro(f"O estilo {a.base} não tem lugar para o logo. Comece de outro.")
    if a.musica:
        import trilha
        if a.musica != "sem" and a.musica not in {str(m["id"]) for m in trilha.catalogo()}: raise Erro("A música do estilo é um número do catálogo ou 'sem'.")
    shutil.copytree(ESTILOS / a.base, d, ignore=shutil.ignore_patterns("__pycache__", "amostra.jpg"))
    f = d / "tema.py"; f.write_text(re.sub(r'^(ID\b.*?= )"' + a.base + '"', rf'\1"{a.id}"', f.read_text(), count=1, flags=re.M))
    letra = a.letra or b.get("letra_sem_marca") or "Geist-VF.ttf"
    import reelkit as rk
    if not any((x / letra).exists() for x in (d / "arte", rk.FONTS)): shutil.rmtree(d); raise Erro(f"Não achei a letra {letra}. Disponíveis: {', '.join(sorted(x.name for x in rk.FONTS.glob('*.ttf')))}")
    gravar(d / "estilo.json", {"nome": a.nome or a.id.replace("-", " ").capitalize(), "resumo": a.resumo or f"Variação de {b['nome']}.", "bom_para": a.bom_para or b["bom_para"], "motor": b["motor"], "musica": a.musica or b["musica"], "marca": marca, "letra_sem_marca": letra})
    print(f"Estilo criado: {d}\nPonto de partida: {b['nome']}. Marca: {MARCAS[marca]}.\nAgora mude cores, fundos e formas em {f} (guia/novo-estilo.md) e olhe com ./esteira quadros.")


def c_abrir(a):
    """Abre a página da esteira no navegador (inclusive no Windows), já no projeto pedido."""
    import pagina; f = pagina.gerar(Projeto(a.projeto).nome if a.projeto else None)
    if shutil.which("wslpath"):
        w = rodar(["wslpath", "-w", f]).stdout.strip(); subprocess.run(["explorer.exe", w], capture_output=True); print(f"Se não abriu sozinho, cole este endereço no Explorador de Arquivos do Windows:\n{w}"); return
    x = next((c for c in ("xdg-open", "open") if shutil.which(c)), None)
    if x: subprocess.Popen([x, str(f)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    print(f)


def c_minha_marca(a):
    """Grava a marca de quem usa em marca/marca.json, copiando os arquivos para dentro. Pode ser rodado de novo para completar."""
    import marca
    f = MARCA / "marca.json"; d = ler(f, {}); antes = dict(d); L = dict(d.get("logos", {})); novos = []
    def traz(origem, pasta):
        o = next((x for x in (Path(origem).expanduser(), ENTRADA / origem) if x.is_file()), None)
        if not o: raise Erro(f"Não achei o arquivo '{origem}'. Coloque em entrada/ e diga o nome.")
        x = MARCA / pasta / f"{apelido(o.stem)}{o.suffix.lower()}"; x.parent.mkdir(parents=True, exist_ok=True)
        if x.resolve() != o.resolve(): shutil.copy(o, x)
        novos.append(x); return x
    for k in ("nome", "descricao", "perfil"):
        if (v := getattr(a, k)) is not None: d[k] = v
    if d.get("perfil") and d["perfil"][0] != "@" and "." not in d["perfil"]: d["perfil"] = "@" + d["perfil"]
    for k, v in (("principal", a.cor), ("destaque", a.destaque)):
        if v: d["cores"] = {**d.get("cores", {}), k: v if v[0] == "#" else "#" + v}
    if a.logo:
        x = traz(a.logo, "logos")
        if x.suffix not in (".svg", ".png", ".jpg", ".jpeg", ".webp"): raise Erro("O logo precisa ser SVG ou PNG.")
        w, h = marca.medida(x); k = "horizontal" if w / h >= 3.4 else "central"; L[k] = str(x.relative_to(MARCA))
        L.pop(k + "_fundo_escuro", None)
        if a.logo_escuro: L[k + "_fundo_escuro"] = str(traz(a.logo_escuro, "logos").relative_to(MARCA))
        elif not marca.transparente(x): print("AVISO: este logo tem fundo. Sobre cenário escuro ele aparece como uma caixa; o ideal é um PNG sem fundo ou um SVG.")
        elif max(w, h) < 600 and x.suffix != ".svg": print("AVISO: logo pequeno; ampliado no vídeo, pode ficar borrado.")
    elif a.logo_escuro: raise Erro("Mande também o logo para fundo claro, com --logo.")
    if a.letra:
        x = traz(a.letra, "fonts")
        if x.suffix not in (".ttf", ".otf"): raise Erro("A letra precisa ser um arquivo .ttf ou .otf.")
        d["letra"] = {"normal": str(x.relative_to(MARCA))}
    if L: d["logos"] = L
    gravar(f, d)
    try: c = marca.cores(); D = marca.dados()
    except Erro:
        gravar(f, antes) if antes else f.unlink(); raise
    print(f"Marca de {D['nome']} gravada em marca/marca.json.\nLogo: {', '.join(L) or 'nenhum; o nome entra escrito'}. Letra: {(D.get('letra') or {}).get('normal', 'a de cada estilo')}. Perfil: {D.get('perfil') or 'nenhum'}.")
    print("Cores: " + ", ".join(f"{k} {v}" for k, v in c.items()) + "\nVeja como ficou, sem precisar de vídeo: ./esteira demonstracao marca-viva")


def c_demonstracao(a):
    """Um estilo com a marca atual, sobre uma pessoa desenhada: não precisa de vídeo nenhum."""
    import demonstracao
    es = [confere_estilo(a.estilo)] if a.estilo else prontos()
    for e in es:
        if e not in prontos(): raise Erro(f"A demonstração vale para os estilos que saem prontos: {', '.join(prontos())}.")
        try: f = demonstracao.gerar(e, a.marca, a.amostra)
        except Erro as x:
            if a.estilo: raise
            print(f"{e}: {x}"); continue
        print(f"{e}: {f}", flush=True)


def c_atualizar(a):
    """Traz as novidades do GitHub: do repositório desta pasta e, numa cópia de marca, também da esteira original. O que é só desta cópia não muda. Devolve o que mudou."""
    def git(*x, ok=False):
        try: r = subprocess.run(["git", "-C", str(RAIZ), *x], capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60, env={**os.environ, "GIT_TERMINAL_PROMPT": "0"})
        except (OSError, subprocess.TimeoutExpired): raise Erro("O GitHub não respondeu." if x[0] == "fetch" else "O git não respondeu.")
        if r.returncode and not ok: raise Erro(f"O git recusou ({x[0]}):\n{(r.stderr or r.stdout).strip()[-900:]}")
        return r
    remotos = git("remote").stdout.split(); fontes = [x for x in ("origin", "esteira") if x in remotos]
    if not fontes: raise Erro("Esta cópia não sabe de onde se atualizar. Ligue-a à original:\n  git remote add esteira https://github.com/fabiopapais/video-edit.git")
    if (ramo := git("rev-parse", "--abbrev-ref", "HEAD").stdout.strip()) != "main": raise Erro(f"Esta pasta está no ramo {ramo}, e não no main.")
    if git("status", "--porcelain", "--untracked-files=no").stdout.strip(): raise Erro("Há mudanças ainda não salvas no git. Salve (commit) antes de atualizar.")
    antes = git("rev-parse", "HEAD").stdout.strip(); vindo = []
    for r in fontes:
        # a última fonte é a esteira original; a cópia particular pode ainda não ter nada no GitHub
        if git("fetch", "-q", r, "main", ok=r != fontes[-1]).returncode: print(f"Aviso: não consegui ler {r} no GitHub."); continue
        if git("rev-list", "--count", f"HEAD..{r}/main").stdout.strip() != "0": vindo.append(f"{r}/main")
    if not vindo: print("Já está atualizada."); return
    print("Novidades:\n" + (git("log", "--no-merges", "--format=- %s", *vindo, "^HEAD").stdout.strip() or "- só junções de versões"))
    if getattr(a, "ver", False): return
    for alvo in vindo:
        m = git("merge", "--no-edit", "-q", alvo, ok=True)
        if m.returncode:
            x = git("diff", "--name-only", "--diff-filter=U", ok=True).stdout.split(); git("merge", "--abort", ok=True); git("reset", "-q", "--keep", antes)
            raise Erro("Nada foi mudado. " + (f"Estes arquivos foram alterados aqui e no GitHub ao mesmo tempo: {', '.join(x)}" if x else f"O git recusou:\n{(m.stderr or m.stdout).strip()[-900:]}"))
    t = subprocess.run([str(RAIZ / "testes/rodar.sh")], capture_output=True, text=True)
    if t.returncode:
        git("reset", "-q", "--keep", antes); raise Erro("A versão nova não passou nos testes desta cópia, então voltei para a anterior:\n" + "\n".join(l for l in t.stdout.splitlines() if l.startswith(("FAILED", "ERROR", "E  ")))[-900:])
    print("Atualizada e testada. Vídeos em andamento: gere a revisão de novo antes de finalizar.")
    mudou = git("diff", "--name-only", antes, "HEAD").stdout.split()
    if any(x == "CLAUDE.md" or x.startswith(".claude/") for x in mudou): print("As instruções mudaram: leia CLAUDE.md de novo.")
    if "instalar.sh" in mudou: print("A instalação mudou: rode ./instalar.sh de novo.")


def em_andamento():
    """Vídeos começados e não entregues, mexidos nos últimos 7 dias: mudar o motor no meio deles mudaria o que a pessoa aprovou."""
    import pagina
    return [f.parent.name for f in sorted(VIDEOS.glob("*/pedido.json")) if pagina.estado(Projeto(f.parent))[0] != "pronto" and time.time() - max(x.stat().st_mtime for x in f.parent.iterdir()) < 7 * 86400]


def c_comecar(a):
    """Início de cada conversa: tenta atualizar, sem nunca impedir o uso, e diz se é a primeira vez neste computador."""
    feito = VIDEOS / ".configurado"; VIDEOS.mkdir(exist_ok=True)
    if a.pronto: feito.touch(); print("Primeira configuração concluída."); return
    if not a.sem_atualizar:
        with open(VIDEOS / ".ocupado", "w") as trava:
            try:
                fcntl.flock(trava, fcntl.LOCK_EX | fcntl.LOCK_NB)
                if x := em_andamento(): print(f"Atualização adiada: há vídeo em andamento ({', '.join(x)}).")
                else: c_atualizar(a)
            except BlockingIOError: print("Atualização adiada: há uma tarefa da esteira rodando.")
            except Erro as e: print(f"Não atualizei agora; dá para usar assim mesmo. Motivo: {e}")
        sys.stdout.flush()   # o resto roda com o código que acabou de chegar
        return subprocess.run([sys.executable, str(RAIZ / "motor/cli.py"), "comecar", "--sem-atualizar"]).returncode
    print(flush=True)
    if feito.exists() or list(VIDEOS.glob("*/pedido.json")): return c_status(a)
    print(f"PRIMEIRA VEZ neste computador. Siga o passo a passo 'Primeira vez' de CLAUDE.md.\nMarca: {'já configurada' if (MARCA / 'marca.json').exists() else 'nenhuma ainda'}.")


def c_musica(a):
    p = Projeto(a.projeto); p.pedido["musica"] = a.musica; p.salvar(); print("Música trocada.")


def c_capa(a):
    import capa; p = Projeto(a.projeto); d = p.pronto if p.pronto.exists() else p.aprovar; f = d / (f"{p.nome}-{p.selo()}-capa.jpg" if d == p.pronto else "capa.jpg"); print(f"Quadro de {capa.fazer(p, f):.1f} s\n{f}")


def c_amostra(a):
    """Troca a prévia do estilo por quadros da revisão deste projeto."""
    from PIL import Image
    p = Projeto(a.projeto); q = sorted((p.aprovar / "quadros").glob("*.jpg"))
    if len(q) < 4: raise Erro("Rode ./esteira revisao antes.")
    if a.tempos: q = [min(q, key=lambda f: abs(float(f.stem) - float(t))) for t in a.tempos.split(",")]
    else: q = [q[1], q[len(q) // 3], q[2 * len(q) // 3]]
    fs = [p.aprovar / "capa.jpg", *q]; o = Image.new("RGB", (364 * len(fs) - 4, 640), "#fff8f2")
    for i, f in enumerate(fs): o.paste(Image.open(f).convert("RGB").resize((360, 640), Image.LANCZOS), (364 * i, 0))
    if p.estilo not in prontos() or p.pedido.get("marca"): raise Erro("A prévia é só para estilos que saem prontos, com a marca no padrão do estilo.")
    d = MARCA / "amostras" / f"{p.selo()}.jpg" if (MARCA / "marca.json").exists() else foto_do_estilo(p.estilo); d.parent.mkdir(exist_ok=True); o.save(d, quality=86); print(f"Prévia de {p.estilo} atualizada: {d}")


def c_status(a):
    import pagina; n = 0
    for f in sorted(VIDEOS.glob("*/pedido.json")):
        p = Projeto(f.parent); n += 1; v = sorted(x.name for x in p.pronto.glob("*.mp4")) if p.pronto.exists() else []
        e = pagina.estado(p)[1]
        tam = sum(x.stat().st_size for x in p.trab.rglob("*") if x.is_file() and x.stat().st_nlink == 1) / 1e6
        print(f"{p.nome}: {e} (estilo {p.estilo}; {tam:.0f} MB de trabalho)" + "".join(f"\n    {x}" for x in v))
    if not n: print("Nenhum projeto ainda. Coloque um vídeo em entrada/ e peça ao Claude para editar.")
    print(f"Disco livre: {shutil.disk_usage(RAIZ).free / 1e9:.0f} GB")


def c_limpar(a):
    p = Projeto(a.projeto)
    if not list(p.pronto.glob("*.mp4")): raise Erro("Este projeto ainda não tem vídeo pronto; não vou limpar.")
    alvo = [d for d in p.trab.iterdir() if d.is_dir()] + [p.trab / x for x in ("base.mov", "analise.wav", "voz.wav", "voz-bruta.wav")]
    alvo = [x for x in alvo if x.exists() and x != p.comum] + [x for x in p.comum.glob("*") if x.suffix in (".mp4", ".webm")]
    mb = {(s := y.stat()).st_ino: s.st_size for x in alvo for y in (x.rglob("*") if x.is_dir() else [x]) if y.is_file()}
    print(f"Arquivos intermediários: {sum(mb.values()) / 1e6:.0f} MB. Ficam: vídeo pronto, capa, relatório, original, corte, palavras e roteiro.")
    if not a.sim: print("Nada foi apagado. Para apagar, rode de novo com --sim."); return
    for x in alvo: shutil.rmtree(x) if x.is_dir() else x.unlink()
    print("Limpo. Para mudar algo depois, rode ./esteira cortar; o resto é refeito sozinho.")


def c_checar(a):
    ok = True
    def t(nome, cond, dica):
        nonlocal ok; ok &= bool(cond); print(("ok      " if cond else "FALTA   ") + nome + ("" if cond else f": {dica}"))
    v = subprocess.run(["node", "--version"], capture_output=True, text=True).stdout.strip() if shutil.which("node") else ""
    t(f"Node 22 ({v or 'ausente'})", v.startswith("v22") or v.startswith("v24"), "rode ./instalar.sh"); t("ffmpeg", shutil.which("ffmpeg"), "instale o ffmpeg"); t("heditor", HEDITOR.exists(), "rode ./instalar.sh")
    for m in ("faster_whisper", "mediapipe", "cv2", "PIL", "playwright", "pytest"):
        r = subprocess.run([sys.executable, "-c", f"import {m}"], capture_output=True, text=True); t(f"Python {m}", not r.returncode, (r.stderr.strip().splitlines() or ["rode ./instalar.sh"])[-1])
    r = subprocess.run([sys.executable, "-c", "from mediapipe.tasks.python.core import mediapipe_c_bindings as m; m.load_raw_library()"], capture_output=True, text=True)
    t("recorte da pessoa", not r.returncode, (r.stderr.strip().splitlines() or ["não abriu"])[-1] + ". No Ubuntu: sudo apt-get install -y libegl1 libgles2")
    # abre o navegador de verdade, como a prévia e o render fazem
    teste = "import sys; from playwright.sync_api import sync_playwright as s\nwith s() as p: b = p.chromium.launch(executable_path=sys.argv[1], args=['--no-sandbox']); g = b.new_page(); g.set_content('ok'); g.screenshot(); b.close()"
    try: import capa; r = subprocess.run([sys.executable, "-c", teste, capa._chrome()], capture_output=True, text=True); ruim = next((l for l in r.stderr.splitlines() if "shared librar" in l), (r.stderr.strip().splitlines() or ["não abriu"])[-1]) if r.returncode else ""
    except Erro as e: ruim = str(e)
    t("navegador do render", not ruim, ruim + ". No Ubuntu: sudo apt-get install -y libnss3 libatomic1")
    import ruido; print("ok      redução de ruído" if ruido.redutor() else "AVISO   redução de ruído: não baixou (sem internet?) ou não há versão para este computador; a esteira usa uma limpeza mais simples")
    gb, mt = memoria_total(), modelo_de_transcricao(); print(f"--      memória: {gb:.0f} GB; transcrição com o modelo {mt}" + ("" if mt == "large-v3" else ", menor, para caber neste computador"))
    if gb < 6: print("AVISO   memória curta: pode falhar no meio. No Windows, veja 'Memória no Windows' em comece-aqui.html")
    import marca
    if not marca.existe(): print("--      marca: nenhuma configurada (opcional); os vídeos saem sem logo")
    else:
        try: ruim = ""; n = marca.nome()
        except Erro as e: ruim, n = str(e), ""
        t(f"marca {n}".strip(), not ruim, ruim)
    t(f"{len(estilos())} estilos", estilos(), "a pasta estilos/ está vazia")
    g = shutil.disk_usage(RAIZ).free / 1e9; t(f"disco ({g:.0f} GB livres)", g > 5, "libere espaço")
    print("\nTudo certo." if ok else "\nHá itens faltando."); return 0 if ok else 1


def main():
    q = argparse.ArgumentParser(prog="./esteira", description="Do vídeo cru ao Reel pronto."); s = q.add_subparsers(dest="cmd", required=True, metavar="comando")
    def c(nome, fn, ajuda, *args):
        x = s.add_parser(nome, help=ajuda); x.set_defaults(fn=fn)
        for a in args: x.add_argument(*a[0], **a[1])
    P = (["projeto"], {}); M = (["--marca"], {"choices": list(MARCAS), "help": "quanto da marca aparece; sem isso, o padrão do estilo"})
    c("checar", c_checar, "confere a instalação"); c("status", c_status, "mostra os projetos e em que pé estão"); c("estilos", c_estilos, "catálogo de estilos e músicas", (["--heditor"], {"action": "store_true", "help": "lista os estilos do heditor"}))
    c("novo", c_novo, "etapa 0: cria o projeto", (["video"], {}), (["--estilo"], {"required": True}), (["--nome"], {}), M, (["--musica"], {"help": "número do catálogo, arquivo ou 'sem'"}), (["--instrucoes"], {}))
    c("transcrever", c_transcrever, "etapa 1: transcreve e propõe o corte", P); c("cortar", c_cortar, "etapa 1: corta conforme corte.json", P); c("ruido", c_ruido, "muda a redução de ruído sem refazer o corte", P, (["nivel"], {"choices": ["sem", "leve", "forte"]})); c("conferir", c_conferir, "etapa 1: valida roteiro.json", P)
    c("revisao", c_revisao, "etapa 1: gera a página para aprovar", P); c("quadros", c_quadros, "mostra quadros em tempos escolhidos", P, (["tempos"], {"help": "ex.: 1.2,5,9.8"}))
    c("aprovar", c_aprovar, "registra o ok do usuário", P, (["--disse"], {"required": True, "help": "o que o usuário respondeu"})); c("finalizar", c_finalizar, "etapa 2: vídeo, capa e relatório", P)
    c("estilo", c_estilo, "troca o estilo mantendo corte e roteiro", P, (["estilo"], {}), (["--musica"], {}), M); c("marca", c_marca, "muda quanto da marca aparece", P, (["marca"], {"choices": list(MARCAS)})); c("musica", c_musica, "troca a música", P, (["musica"], {})); c("capa", c_capa, "refaz só a capa", P); c("limpar", c_limpar, "apaga arquivos intermediários", P, (["--sim"], {"action": "store_true"}))
    c("amostra", c_amostra, "troca a prévia do estilo por quadros deste projeto", P, (["--tempos"], {"help": "ex.: 2.6,9,21"}))
    c("criar-estilo", c_criar_estilo, "copia um estilo da casa para virar outro", (["id"], {}), (["--base"], {"required": True}), M, *[([f"--{x}"], {}) for x in ("nome", "resumo", "bom-para", "letra", "musica")])
    c("minha-marca", c_minha_marca, "configura a sua marca: nome, @, cores, logo e letra", *[([f"--{x}"], {"help": h}) for x, h in (("nome", None), ("descricao", "ex.: Cafés especiais"), ("perfil", "ex.: @cafedaserra"), ("cor", "cor principal, ex.: #1f4e79"), ("destaque", "segunda cor"), ("logo", "SVG ou PNG sem fundo"), ("logo-escuro", "versão para fundo escuro"), ("letra", "arquivo .ttf ou .otf"))])
    c("demonstracao", c_demonstracao, "mostra um estilo com a sua marca, sem precisar de vídeo", (["estilo"], {"nargs": "?"}), M, (["--amostra"], {"action": "store_true", "help": "usa como prévia do estilo na página"}))
    c("comecar", c_comecar, "início de conversa: tenta atualizar e diz se é a primeira vez", (["--pronto"], {"action": "store_true", "help": "marca a primeira configuração como concluída"}), (["--sem-atualizar"], {"action": "store_true"}))
    c("atualizar", c_atualizar, "traz as novidades do GitHub", (["--ver"], {"action": "store_true", "help": "só lista as novidades"}))
    c("abrir", c_abrir, "abre a página da esteira no navegador, no projeto se houver um", (["projeto"], {"nargs": "?"}))
    a = q.parse_args()
    try:
        if a.cmd in ("transcrever", "cortar", "ruido", "revisao", "quadros", "finalizar", "capa", "demonstracao"):
            with vez(): return a.fn(a) or 0
        return a.fn(a) or 0
    except Erro as e: print(f"\nPARE: {e}", file=sys.stderr); return 1
    finally:
        if a.cmd not in ("abrir", "checar", "estilos", "conferir"):
            try: import pagina; pagina.gerar()   # a página aberta no navegador se atualiza sozinha
            except Exception: pass   # a página nunca atrapalha um comando


if __name__ == "__main__":
    sys.exit(main())

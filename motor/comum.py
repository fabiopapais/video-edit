"""Peças comuns da esteira: caminhos, projeto, execução de comandos e mensagens."""
import hashlib, json, os, re, subprocess, sys, unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
MARCA, ESTILOS, MUSICAS, VIDEOS, ENTRADA = (RAIZ / p for p in ("marca", "estilos", "musicas", "videos", "entrada"))
SOBMEDIDA = "sob-medida"
MARCAS = {"completa": "logo, @, letra e cores da marca", "assinatura": "logo, @ e letra da marca; cores do estilo", "sem": "nada da marca: letra e cores do estilo"}
KIT = Path(os.environ.get("HEDITOR_KIT") or Path.home() / ".heditor/kit").resolve()
sys.path.insert(0, str(KIT))
FPS = 30
SR = 48000


class Erro(Exception):
    """Problema explicado em português para quem está usando (sem rastro de código)."""


def rodar(cmd, **k):
    p = subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **k)
    if p.returncode:
        raise Erro(f"O comando '{Path(str(cmd[0])).name}' falhou:\n" + (p.stderr or p.stdout)[-1500:])
    return p


def ler(p, padrao=None):
    p = Path(p)
    if not p.exists():
        if padrao is not None:
            return padrao
        raise Erro(f"Falta o arquivo {p}")
    try:
        return json.loads(p.read_text())
    except json.JSONDecodeError as e:
        raise Erro(f"O arquivo {p} tem um erro de escrita na linha {e.lineno}: {e.msg}")


def gravar(p, dados):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(dados, ensure_ascii=False, indent=1))


def soma(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while b := f.read(1 << 20):
            h.update(b)
    return h.hexdigest()


def apelido(txt):
    s = unicodedata.normalize("NFKD", txt).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-") or "video"


def limpa(palavra):
    """Palavra sem pontuação e em minúsculas (os acentos ficam)."""
    return palavra.strip(" .,?!:;…\"'“”()*").lower()


def nua(palavra):
    """Palavra sem pontuação, com as maiúsculas originais."""
    return palavra.strip(" .,?!:;…\"'“”()*")


def relogio(s):
    return f"{int(s // 60)}:{s % 60:04.1f}".replace(".", ",")


def memoria_total():
    """GB que o sistema enxerga (no Windows, o WSL costuma receber metade do computador)."""
    try: return int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text())[1]) / 1e6
    except (OSError, TypeError): return 16.0


def modelo_de_transcricao(gb=None, nucleos=None):
    """O maior modelo que cabe com folga neste computador. ESTEIRA_MODELO manda em tudo."""
    if m := os.environ.get("ESTEIRA_MODELO"): return m
    gb, nucleos = gb or memoria_total(), nucleos or os.cpu_count() or 4
    if gb < 6: return "small"
    return "large-v3" if gb >= 12 and nucleos > 4 else "large-v3-turbo"


def tamanho_de_trabalho(w, h, leve=False):
    """O vídeo final tem 1080x1920: o que passa do necessário para preencher isso só gasta tempo e memória.
    Deitado, a altura é que manda (1920); com pouca memória, vale 1080 no lado menor. Nunca aumenta."""
    e = min(1, 1080 / min(w, h) if leve else max(1080 / w, 1920 / h))
    return tuple(max(2, round(x * e / 2) * 2) for x in (w, h)) if e < 1 else (w, h)


def info(video):
    d = json.loads(rodar(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", video]).stdout)
    v = next((s for s in d["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in d["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        raise Erro(f"{video} não tem imagem.")
    if not a:
        raise Erro(f"{video} não tem som; a esteira precisa da fala.")
    giro = next((abs(int(s["rotation"])) for s in v.get("side_data_list", []) if "rotation" in s), abs(int(v.get("tags", {}).get("rotate", 0))))
    w, h = int(v["width"]), int(v["height"])
    if giro in (90, 270):
        w, h = h, w
    return {"largura": w, "altura": h, "duracao": float(d["format"]["duration"]), "hdr": v.get("color_transfer") in ("arib-std-b67", "smpte2084")}


class Projeto:
    """Uma pasta em videos/. Etapas: 0 pedido, 1 corte e plano (para aprovar), 2 vídeo pronto."""

    def __init__(self, nome):
        p = Path(nome)
        self.dir = p.resolve() if (p / "pedido.json").exists() else VIDEOS / Path(nome).name
        if not (self.dir / "pedido.json").exists():
            existentes = sorted(x.parent.name for x in VIDEOS.glob("*/pedido.json"))
            raise Erro(f"Não achei o projeto '{nome}'. Projetos: {', '.join(existentes) or 'nenhum ainda'}")
        self.nome = self.dir.name
        self.pedido = ler(self.dir / "pedido.json")
        self.trab = self.dir / "trabalho"
        self.comum = self.trab / "comum"
        self.aprovar, self.pronto = self.dir / "1-para-aprovar", self.dir / "2-pronto"
        self.f_corte, self.f_palavras, self.f_roteiro = (self.dir / f for f in ("corte.json", "palavras.json", "roteiro.json"))

    @property
    def estilo(self):
        return self.pedido["estilo"]

    @property
    def marca(self):
        """Quanto da marca aparece: completa, assinatura ou sem."""
        return self.pedido.get("marca") or marca_de(self.estilo)

    @property
    def marca_txt(self):
        """O que a pessoa lê sobre a marca neste vídeo."""
        if self.marca == "sem" or not self.estilo.startswith("heditor:"): return MARCAS[self.marca]
        if self.estilo == "heditor:nativo": return "logo só na capa; letra e cores do estilo"
        return "logo, @ e cores da marca; letra do estilo" if self.marca == "completa" else "logo e @ da marca; letra e cores do estilo"

    def selo(self, estilo=None):
        """Nome de pasta e de arquivo do estilo (ex.: heditor-impacto, karaoke-sem-marca)."""
        e = estilo or self.estilo
        return e.replace(":", "-") + ("-sem-marca" if self.pedido.get("marca") == "sem" and marca_de(e) != "sem" else "")

    def obra(self, estilo=None):
        return self.trab / self.selo(estilo)

    @property
    def desenho(self):
        """Pasta do desenho feito à mão para este vídeo (estilos do heditor)."""
        return self.dir / SOBMEDIDA / self.estilo.split(":")[-1]

    def salvar(self):
        gravar(self.dir / "pedido.json", self.pedido)

    def original(self):
        o = next(self.trab.glob("original.*"), None)
        if not o:
            raise Erro("O vídeo original não está mais na pasta do projeto.")
        if soma(o) != self.pedido["sha256"]:
            raise Erro("O vídeo original mudou desde o começo do projeto. Crie um projeto novo.")
        return o

    def assinatura(self):
        """O que o usuário aprova: o corte medido, as palavras e o roteiro."""
        fs = [self.comum / "corte-medido.json", self.f_palavras, self.f_roteiro]
        if self.estilo.startswith("heditor:"): fs += sorted(f for f in self.desenho.rglob("*") if f.is_file() and "__pycache__" not in f.parts)
        return {str(f.relative_to(self.dir)): soma(f) for f in fs}

    def aprovado(self):
        a = ler(self.dir / "aprovacao.json", {})
        return bool(a) and a.get("assinatura") == self.assinatura()


class quieto:
    """Cala as mensagens técnicas das bibliotecas de visão, que assustam e não ajudam."""
    def __enter__(self):
        sys.stderr.flush(); self.v = os.dup(2); n = os.open(os.devnull, os.O_WRONLY); os.dup2(n, 2); os.close(n)

    def __exit__(self, *a):
        sys.stderr.flush(); os.dup2(self.v, 2); os.close(self.v)


def estilos():
    return {p.parent.name: ler(p) for p in sorted(ESTILOS.glob("*/estilo.json"))}


def estilos_heditor():
    """Estilos do heditor que esta instalação tem, com resumo em português (estilos/heditor.json)."""
    pasta = KIT.parents[1] / "references/styles"
    return {i: d for i, d in ler(ESTILOS / "heditor.json").items() if (pasta / f"{i}.md").exists()}


def prontos():
    """Todos os estilos que saem sem desenho sob medida: os da casa e os do heditor já desenhados."""
    return [*estilos(), *(f"heditor:{i}" for i, d in estilos_heditor().items() if d["situacao"] == "pronto")]


RETIRADOS = ("vitral", "litoral", "suspense")   # eram só testes; projetos antigos ainda podem citar


def dados_estilo(e):
    if e.startswith("heditor:"):
        d = estilos_heditor().get(e[8:])
        if not d: raise Erro(f"O heditor instalado não tem o estilo '{e[8:]}'.")
        return {"nome": f"{d['nome']} (heditor)", "resumo": d["resumo"], "bom_para": d["bom_para"], "motor": "heditor", "musica": d.get("musica", "sem"), "marca": d.get("marca", "assinatura"), "situacao": d["situacao"], "capa": d.get("capa", {})}
    if e in RETIRADOS and e not in estilos(): raise Erro(f"O estilo {e} foi retirado da esteira. Os vídeos já prontos continuam guardados; para refazer, escolha outro com ./esteira estilo <projeto> <estilo>.")
    if e not in estilos(): raise Erro(f"Não existe o estilo '{e}'. Da casa: {', '.join(estilos())}. Do heditor: rode ./esteira estilos --heditor.")
    return estilos()[e]


def foto_do_estilo(e):
    """Imagem neutra do estilo, que vem com a esteira."""
    return ESTILOS / "heditor" / f"{e[8:]}.jpg" if e.startswith("heditor:") else ESTILOS / e / "amostra.jpg"


def confere_estilo(e):
    """Aceita o nome curto de um estilo do heditor quando não há um da casa com o mesmo nome."""
    if e not in estilos() and not e.startswith("heditor:") and e in estilos_heditor(): e = "heditor:" + e
    d = dados_estilo(e)
    if d.get("situacao") == "indisponivel":
        raise Erro(f"O estilo {d['nome']} depende de imagens geradas por serviços pagos de fora, e a esteira não envia nada para fora. Escolha outro.")
    return e


def marca_de(estilo):
    """Quanto da marca aparece por padrão: o que o estilo pede ou, sem marca configurada, nada."""
    return dados_estilo(estilo).get("marca", "assinatura") if (MARCA / "marca.json").exists() else "sem"


def confere_marca(m, estilo):
    if m and m not in MARCAS: raise Erro(f"A opção de marca é uma destas: {', '.join(MARCAS)}.")
    d = dados_estilo(estilo)
    if not (MARCA / "marca.json").exists():
        if m in ("assinatura", "completa"): raise Erro("Ainda não há uma marca configurada. Peça ao Claude: 'configura a minha marca' (ou veja marca/LEIA-ME.md).")
        m = "sem"
    if m == "sem" and d.get("marca") == "completa" and estilo != "classico": raise Erro(f"O estilo {d['nome']} é feito das cores da marca. Sem marca, escolha outro.")
    if m == "completa" and d["motor"] != "heditor" and d.get("marca", "assinatura") != "completa": raise Erro(f"O estilo {d['nome']} tem cores próprias. Com as cores da marca, use classico, marca-viva ou crie um estilo novo.")
    if m in ("assinatura", "completa") and d.get("marca") == "sem": raise Erro(f"O estilo {d['nome']} foi criado sem a marca. Para usá-la, crie uma variação com ./esteira criar-estilo.")
    return m

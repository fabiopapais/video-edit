"""Redução de ruído da voz com o DeepFilterNet (licença MIT ou Apache 2.0), rodando só neste computador.
O programa é um arquivo único, com o modelo dentro: baixado uma vez, conferido pela soma e guardado em ~/.heditor/redutor/."""
import platform, tempfile, urllib.request
from comum import *
import numpy as np

VERSAO = "0.5.6"
FONTE = f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{VERSAO}/deep-filter-{VERSAO}-"
ARQUIVOS = {("Linux", "x86_64"): ("x86_64-unknown-linux-musl", "70775e251eee44c0f2451a1e833326cf8bcbbe304d3e7cd12851e6fce72ef7da"),
            ("Linux", "aarch64"): ("aarch64-unknown-linux-gnu", "14e02a1c0028f3ca0bdf83b62b3336e56ba0556894ef295a95e8573f06557166"),
            ("Darwin", "x86_64"): ("x86_64-apple-darwin", "d3be84003acb7c23e738ad7f70a158ec779a8d233a82e7fa3e717d112eb5b50f"),
            ("Darwin", "arm64"): ("aarch64-apple-darwin", "4601e7f4e4c03e59a4c5b5000216ef3add3e808799cfccd95e14e83ea4611081")}
# quanto o ruído pode baixar, em dB. Sem limite, o fundo vira silêncio total entre as palavras e a voz soa recortada.
NIVEIS = {"sem": 0, "leve": 12, "forte": 24}
GRAVES = "highpass=f=80"
RESERVA = {"sem": GRAVES, "leve": GRAVES, "forte": "highpass=f=160,highpass=f=160,afftdn=nr=8:nf=-42"}   # quando o redutor não está disponível


def redutor():
    """Caminho do programa; baixa na primeira vez. None se este computador não é atendido ou está sem internet."""
    nome, certa = ARQUIVOS.get((platform.system(), platform.machine()), (None, None))
    if not nome: return None
    f = Path(os.environ.get("HEDITOR_HOME") or Path.home() / ".heditor") / "redutor" / f"deep-filter-{VERSAO}"
    if f.exists(): return f
    novo = f.with_name(f"{f.name}.{os.getpid()}.parcial")
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(FONTE + nome, timeout=60) as r: novo.write_bytes(r.read())
        if soma(novo) != certa: return None   # arquivo diferente do testado: não roda
        novo.chmod(0o755); novo.rename(f); return f
    except OSError: return None
    finally: novo.unlink(missing_ok=True)


def limpar(src, nivel):
    """(voz limpa, usou o redutor?), com o mesmo tamanho e no mesmo tempo do original."""
    import midia
    x = midia.pcm(src); inteira = lambda y: np.pad(y, (0, max(0, len(x) - len(y))))[:len(x)]   # os filtros comem os últimos milésimos
    if nivel == "sem": return inteira(midia.pcm(src, GRAVES)), False
    prog = redutor()
    if prog:
        with tempfile.TemporaryDirectory() as t:
            e, s = Path(t) / "voz.wav", Path(t) / "limpa"; midia.grava_wav(e, x)
            try:
                rodar([prog, "-D", "--atten-lim-db", NIVEIS[nivel], "-o", s, e]); y = midia.pcm(s / "voz.wav", GRAVES)
                if len(x) - len(y) < SR // 10: return inteira(y), True
            except (Erro, OSError, subprocess.CalledProcessError): pass
    return inteira(midia.pcm(src, RESERVA[nivel])), False


def fundo(x):
    """Nível do fundo entre as falas, em dB."""
    import midia
    d = midia.db10(x, SR); return round(float(np.percentile(d, 10)), 1)


if __name__ == "__main__":
    print("ok" if redutor() else "não consegui baixar o redutor de ruído agora; a esteira tenta de novo no primeiro vídeo e, até lá, usa uma limpeza mais simples")

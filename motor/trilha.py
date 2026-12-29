"""Música: escolhe, baixa, mede, abre espaço para a voz e abaixa sozinha onde a fala ficou difícil de entender."""
import urllib.request, wave
from comum import *
import numpy as np

PADRAO = "highpass=f=110,equalizer=f=750:t=q:w=0.9:g=-4,treble=g=2:f=2400"


def _som(f, filtro=None, ch=2):
    c = ["ffmpeg", "-v", "error", "-i", str(f)] + (["-af", filtro] if filtro else []) + ["-ac", str(ch), "-ar", str(SR), "-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, "f4").reshape(-1, ch)


def analisar(f, filtro=None):
    """% da energia que o alto-falante do celular reproduz e o segundo em que a música cresce mais."""
    x, y = _som(f, filtro, 1)[:, 0], _som(f, (filtro + "," if filtro else "") + "highpass=f=250,highpass=f=250", 1)[:, 0]
    n = SR // 2; e = np.sqrt(np.mean(y[: len(y) // n * n].reshape(-1, n) ** 2, 1)) + 1e-6; d = 20 * np.log10(e)
    k = [(d[i:i + 8].mean() - d[max(0, i - 6):i].mean(), i) for i in range(12, max(13, len(d) - 60))]  # ignora a introdução
    return {"no_celular_pct": round(100 * float((y ** 2).sum() / max(1e-9, (x ** 2).sum()))), "subida": max(k)[1] / 2, "duracao": round(len(x) / SR, 1)}


def catalogo():
    return ler(MUSICAS / "catalogo.json")


def arquivo(m):
    f = MUSICAS / "arquivos" / f"mixkit-{m['id']}.mp3"
    if not f.exists():
        f.parent.mkdir(exist_ok=True)
        try:
            with urllib.request.urlopen(urllib.request.Request(f"https://assets.mixkit.co/music/{m['id']}/{m['id']}.mp3", headers={"User-Agent": "Mozilla/5.0"}), timeout=120) as r:
                f.write_bytes(r.read())
        except OSError as e:
            raise Erro(f"Não consegui baixar a música '{m['nome']}' do Mixkit ({e}). Verifique a internet ou use um arquivo seu.")
    return f


def preparar(p, w, duracao, virada):
    """Gera trilha.wav na obra. A música do pedido vence a do estilo; 'sem' tira a música."""
    esc = str(p.pedido.get("musica") or dados_estilo(ler(w / "obra.json")["estilo"])["musica"])
    for f in ("trilha.wav", "trilha.json", "trilha-inteira.wav"): (w / f).unlink(missing_ok=True)
    if esc == "sem":
        return "sem música"
    m = next((x for x in catalogo() if str(x["id"]) == esc), None)
    if m:
        f, filtro, nome = arquivo(m), m.get("filtro", PADRAO), f"{m['nome']}, {m['autor']} (Mixkit {m['id']})"; med = {"subida": m["subida"], "duracao": m["duracao"]}
    else:
        f = next((c for c in (p.dir / esc, ENTRADA / esc, MUSICAS / esc, RAIZ / esc, Path(esc).expanduser()) if c.is_file()), None)
        if not f:
            raise Erro(f"Não achei a música '{esc}'. Use um número do catálogo, um arquivo em entrada/ ou 'sem'.")
        filtro, nome, med = PADRAO, f"{f.name} (arquivo do usuário)", analisar(f, PADRAO)
        if med["no_celular_pct"] < 40: nome += f"; ATENÇÃO: só {med['no_celular_pct']}% da música é audível no celular"
    x = _som(f, filtro); ini = max(0, med["subida"] - virada); falta = duracao + 1 - (len(x) / SR - ini) - max(0, virada - med["subida"])
    if falta > 0:   # vídeo maior que a música: emenda a faixa nela mesma com transição suave
        c = SR * 2; r = np.linspace(0, 1, c)[:, None]
        ult = np.nonzero(np.abs(x).max(1) > .05)[0][-1]; x = x[:ult]
        a = min(int(med["subida"] * SR), len(x) // 3)
        while len(x) / SR - ini < duracao + 1:
            v = _som(f, filtro)[a:ult]; x = np.concatenate([x[:-c], x[-c:] * (1 - r) + v[:c] * r, v[c:]])
    _grava(w / "trilha-inteira.wav", x); _grava(w / "trilha.wav", x)
    gravar(w / "trilha.json", {"nome": nome, "subida": med["subida"], "baixas": []})
    return nome


def _grava(p, x):
    with wave.open(str(p), "wb") as o:
        o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR); o.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def baixar_em(w, virada, spans, quanto=-26):
    """Abaixa a música, com rampas suaves, só sob as palavras indicadas (tempos do vídeo)."""
    i = ler(w / "trilha.json"); i["baixas"] += [[round(a, 2), round(b, 2), quanto] for a, b in spans]; gravar(w / "trilha.json", i)
    x = _som(w / "trilha-inteira.wav").copy(); t = np.arange(len(x)) / SR - (i["subida"] - virada); g = np.zeros(len(x))
    for a, b, d in i["baixas"]:
        g = np.minimum(g, d * np.clip(np.minimum((t - a + .3) / .3, (b + .35 - t) / .35), 0, 1))
    _grava(w / "trilha.wav", x * 10 ** (g / 20)[:, None])

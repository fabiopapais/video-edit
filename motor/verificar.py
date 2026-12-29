"""Conferências do vídeo pronto e relatório em português simples."""
from comum import *
import numpy as np


def video(p, w, f):
    """Devolve [(o que, passou?, detalhe)]."""
    V, C = ler(w / "qa/final-verification.json"), ler(p.comum / "corte-medido.json"); out = []
    d = json.loads(rodar(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=width,height,r_frame_rate,nb_read_packets", "-of", "json", f]).stdout)["streams"][0]
    esperado = round(ler(w / "plan.json")["duration"] * FPS) if p.estilo.startswith("heditor:") else C["quadros"] + 4 * FPS; q = int(d["nb_read_packets"])
    out.append(("Formato 1080x1920 a 30 quadros por segundo", (d["width"], d["height"], d["r_frame_rate"]) == (1080, 1920, "30/1"), f"{d['width']}x{d['height']}, {d['r_frame_rate']}"))
    out.append(("Duração certa", abs(q - esperado) <= 1, f"{q} quadros de {esperado}"))
    out.append(("Arquivo abre inteiro sem erro", not V["decode_errors"], V["decode_errors"] or "ok"))
    out.append(("Volume perto de -14 LUFS", abs(V["lufs_i"] + 14) <= .6, f"{V['lufs_i']} LUFS"))
    out.append(("Som sem estourar", V["true_peak_dbfs"] <= -1.0, f"pico {V['true_peak_dbfs']} dB"))
    # sincronia: a voz do arquivo final contra a voz do corte
    le = lambda a, n=None: np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(a), "-t", str(C["duracao"]), "-af", "highpass=f=300", "-ac", "1", "-ar", "8000", "-f", "f32le", "-"], capture_output=True).stdout, "f4")
    x, y = le(p.comum / "voice-raw.wav"), le(f); n = min(len(x), len(y)); N = 2 * n
    c = np.fft.irfft(np.fft.rfft(y[:n], N) * np.conj(np.fft.rfft(x[:n], N))); k = int(np.argmax(np.concatenate([c[-800:], c[:800]]))) - 800
    out.append(("Voz no tempo certo", abs(k / 8) <= 20, f"desvio de {k / 8:.0f} ms"))
    # imagem: o movimento do rosto no final contra o corte
    fx = ler(p.comum / "rosto.json")["faces"]; cx = int(np.median([a["x"] for a in fx]) * 270); cy = int(np.median([a["y"] for a in fx]) * 480)
    desce = round(ler(w / "plan.json").get("camera_desce", 0) / 4)   # desenhos que mudam a câmera de lugar dizem quanto
    def mov(a, dy=0):
        v = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", str(a), "-t", str(C["duracao"]), "-vf", "scale=270:480,format=gray", "-f", "rawvideo", "-"], capture_output=True).stdout, "u1").reshape(-1, 480, 270).astype("f4")
        r = v[:, max(0, cy + dy - 40):cy + dy + 60, max(0, cx - 32):cx + 32]; m = np.abs(np.diff(r, axis=0)).mean((1, 2)); return np.minimum(m, np.percentile(m, 92))
    a, b = mov(p.comum / "camera-src.mp4"), mov(f, desce); n = min(len(a), len(b)); r = {s: float(np.corrcoef(a[8:n - 8], b[8 + s:n - 8 + s])[0, 1]) for s in range(-6, 7)}; s = max(r, key=r.get)
    out.append(("Imagem no tempo certo", True if s == 0 else None if r[s] < .5 else False, f"desvio de {s} quadros (semelhança {r[s]:.2f})"))
    A = ler(w / "qa/asr-check.json", {})
    if A: out.append(("Fala entendida mesmo com a música", bool(A["pass"]), f"{A['master.wav']['similarity']:.0%} das palavras reconhecidas; só com a voz, {A['voice-master.wav']['similarity']:.0%}"))
    return out


def testes(w):
    env = {**os.environ, "CUT_WORK": str(w), "HEDITOR_MAX_DURATION": "180"}
    r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-x", "--no-header", "-p", "no:cacheprovider", str(KIT / "test_cut.py"), "--deselect", str(KIT / "test_cut.py") + "::test_duration_and_cta", "-k", "not duration_and_cta"], capture_output=True, text=True, env=env, cwd=KIT)
    ult = [l for l in r.stdout.splitlines() if l.startswith(("E  ", "FAILED")) or " passed" in l or " failed" in l]
    return r.returncode == 0, " ".join(ult[-3:])[:300]


def relatorio(p, w, f, itens, t_capa):
    C, tr = ler(p.comum / "corte-medido.json"), ler(w / "trilha.json", {}); s = lambda x: "ok" if x else "CONFERIR" if x is None else "FALHOU"
    L = [f"# {p.nome}, estilo {dados_estilo(p.estilo)['nome']}", "", f"- Vídeo: `{f.name}` ({relogio(ler(w / 'plan.json')['duration'])})", f"- Capa: `{f.stem}-capa.jpg` (quadro real em {relogio(t_capa)})",
         f"- Marca: {p.marca_txt}", f"- Música: {tr.get('nome', 'sem música')}", f"- Original de {relogio(C['original_s'])}, cortado para {relogio(C['duracao'])}, com {len(C['trechos']) - 1} emendas", "", "## Conferido", ""]
    L += [f"- {s(ok)}: {n} ({d})" for n, ok, d in itens]
    L += ["", "## Ouça antes de postar", "", "O Claude mede o som, mas não ouve. Confira:", ""] + [f"- {relogio(t['saida'][0])}: emenda antes de \"{' '.join(t['fala'].split()[:4])}\"" for t in C["trechos"][1:]]
    if tr.get("baixas"): L += [f"- {relogio(a)}: a música abaixa aqui para a fala ficar clara" for a, b, _ in tr["baixas"]]
    (p.pronto / f"{f.stem}-relatorio.md").write_text("\n".join(L) + "\n")
    return "\n".join(L)

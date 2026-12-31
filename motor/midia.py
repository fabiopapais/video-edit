"""Etapa 1, parte técnica: cópias de trabalho, transcrição local, corte exato por quadro e recorte da pessoa."""
import inspect, os, wave
from comum import *
import numpy as np



def pcm(src, filtro=None, sr=SR):
    c = ["ffmpeg", "-v", "error", "-i", str(src), "-vn", "-ac", "1", "-ar", str(sr)] + (["-af", filtro] if filtro else []) + ["-f", "f32le", "-"]
    return np.frombuffer(subprocess.run(c, capture_output=True, check=True).stdout, np.float32).copy()


def db10(x, sr):
    n = sr // 100
    return 20 * np.log10(np.sqrt(np.mean(x[: len(x) // n * n].reshape(-1, n) ** 2, axis=1)) + 1e-9)


def grava_wav(p, x):
    with wave.open(str(p), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(x, -1, 1) * 32767).astype("<i2").tobytes())


def modelo_asr():
    from faster_whisper import WhisperModel
    return WhisperModel(modelo_de_transcricao(), device="cpu", compute_type="int8", cpu_threads=int(os.environ.get("HEDITOR_ASR_THREADS", min(8, os.cpu_count() or 4))))


def base_30fps(p):
    """Cópia no tamanho do vídeo final (4K só pesa), a 30 quadros constantes (celular grava em taxa variável) e em cor normal (o iPhone pode gravar em HDR)."""
    out = p.trab / "base.mov"
    if out.exists():
        return out
    o = p.original(); i = info(o)
    w, h = tamanho_de_trabalho(i["largura"], i["altura"], leve=memoria_total() < 12); vf = "fps=30"   # reduzir antes de mexer na cor gasta bem menos memória
    if (w, h) != (i["largura"], i["altura"]): vf += f",scale={w}:{h}:flags=lanczos"; print(f"Vídeo de {i['largura']}x{i['altura']}: trabalhando com uma cópia de {w}x{h}. O original não muda.", flush=True)
    if i["hdr"]:
        vf += ",zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
    rodar(["ffmpeg", "-v", "error", "-y", "-i", o, "-map", "0:v:0", "-map", "0:a:0", "-vf", vf, "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "14",
           "-preset", "fast", "-c:a", "pcm_s16le", "-ar", SR, "-ac", "1", p.trab / "base.parcial.mov"])
    (p.trab / "base.parcial.mov").rename(out)
    return out


def limiar(x):
    """Limiar de silêncio entre o ruído de fundo e a fala, medido neste áudio."""
    d = db10(x, 16000); d = d[d > -85]
    ruido, fala = np.percentile(d, 10), np.percentile(d, 90)
    return round(float(max(ruido + 5, min(ruido + .42 * (fala - ruido), fala - 8))), 1), round(float(ruido), 1), round(float(fala), 1)


def motivo(c):
    """Motivo do descarte sugerido, em português."""
    n = re.search(r"#(\d+)", c["note"] or ""); n = f"; recomeça no bloco {n[1]}" if n else ""
    return {"retake": "tomada repetida", "false_start": "começo falso", "editor": "recado para a edição", "noise": "ruído"}.get(c["label"], "não escolhido") + n


def transcrever(p):
    """Separa a fala em blocos entre silêncios e transcreve cada um, tudo nesta máquina."""
    import triage as T
    base = base_30fps(p)
    analise = p.trab / "analise.wav"
    rodar(["ffmpeg", "-v", "error", "-y", "-i", base, "-vn", "-ac", "1", "-ar", "16000", "-af", "highpass=f=200", analise])
    thr, ruido, fala = limiar(pcm(analise, sr=16000))
    rep = T.triage(analise, modelo_asr(), "pt", thr, 0.30, (), False)
    rep["ruido_db"], rep["fala_db"] = ruido, fala
    gravar(p.trab / "blocos.json", rep)
    p.pedido["limpeza"] = p.pedido.get("limpeza") or ("forte" if ruido > -52 else "leve")
    p.salvar()
    ch = rep["chunks"]
    if not p.f_corte.exists():
        tr = []
        for i, c in enumerate(ch):
            if c["label"] != "keep":
                continue
            if tr and tr[-1]["blocos"][-1] == i - 1 and c["a"] - ch[i - 1]["b"] <= .5:
                tr[-1]["blocos"].append(i)
            else:
                tr.append({"blocos": [i]})
        gravar(p.f_corte, {"_": "proposta automática: revise antes de cortar", "trechos": tr,
                           "descartes": {str(i): motivo(c) for i, c in enumerate(ch) if c["label"] != "keep"}})
    linhas = ["| bloco | tempo | sugestão | fala | palavras duvidosas |", "|---|---|---|---|---|"]
    nomes = {"keep": "manter", "retake": "repetição", "false_start": "começo falso", "editor": "recado", "noise": "ruído"}
    for i, c in enumerate(ch):
        duv = ", ".join(f"{w['word']} ({w['p']:.0%})" for w in c["words"] if w["p"] < .6)
        linhas.append(f"| {i} | {c['a']:.2f} a {c['b']:.2f} | {nomes.get(c['label'], c['label'])} | {c['text']} | {duv} |")
    txt = "\n".join(linhas)
    (p.trab / "blocos.md").write_text(txt)
    aviso = "" if len(ch) > 1 else "\nATENÇÃO: saiu um bloco só. Ou a fala não tem pausas, ou o ruído está alto demais."
    m = modelo_de_transcricao(); menor = "" if m == "large-v3" else f"\nTranscrito com o modelo {m}, menor, por causa da memória deste computador: confira as palavras com mais atenção."
    return f"{txt}\n\nRuído de fundo {ruido} dB, fala {fala} dB, limiar {thr} dB, limpeza de som '{p.pedido['limpeza']}'.{aviso}{menor}"


def trechos(p):
    """Converte blocos escolhidos em quadros: começa logo antes da primeira palavra e termina após a energia da fala."""
    ch = ler(p.trab / "blocos.json")["chunks"]
    dur = info(p.trab / "base.mov")["duracao"]
    out = []
    for n, t in enumerate(ler(p.f_corte)["trechos"]):
        bl = t["blocos"]
        if any(b >= len(ch) or b < 0 for b in bl) or bl != list(range(bl[0], bl[-1] + 1)):
            raise Erro(f"corte.json, trecho {n + 1}: os blocos {bl} precisam existir e ser seguidos (ex.: [2, 3]).")
        for x, y in zip(bl, bl[1:]):
            if ch[y]["a"] - ch[x]["b"] > .6 and not t.get("pausa_intencional"):
                raise Erro(f"corte.json, trecho {n + 1}: há {ch[y]['a'] - ch[x]['b']:.1f} s de silêncio entre os blocos {x} e {y}. Separe em dois trechos ou marque \"pausa_intencional\": true.")
        a, b = ch[bl[0]]["a"], ch[bl[-1]]["b"]
        w0 = ch[bl[0]]["words"][0]["start"] if ch[bl[0]]["words"] else a - .15
        ini = t.get("inicio", min(max(w0 - .03, a - .25), a - .05)); fim = t.get("fim", b + .12)
        q0, q1 = max(0, int(np.floor(ini * FPS + 1e-6))), min(int(dur * FPS), int(np.ceil(fim * FPS - 1e-6)))
        if q1 - q0 < 6:
            raise Erro(f"corte.json, trecho {n + 1}: ficou curto demais ({(q1 - q0) / FPS:.2f} s).")
        dentro = [w["word"] for i in bl for w in ch[i]["words"] if "inicio" not in t and "fim" not in t or q0 / FPS <= (w["start"] + w["end"]) / 2 <= q1 / FPS]
        meio = [w["word"] for c in ch for w in c["words"] for q in ([q0] if "inicio" in t else []) + ([q1] if "fim" in t else []) if w["start"] + .06 < q / FPS < w["end"] - .06]
        if meio:
            raise Erro(f"corte.json, trecho {n + 1}: o corte cai no meio de {meio}. Mude 'inicio' ou 'fim'.")
        out.append({"blocos": bl, "q0": q0, "q1": q1, "fala": " ".join(dentro)})
    return out


def enquadramento(p, video):
    """Preenche 9:16. Em vídeo deitado, centra a janela no rosto."""
    i = info(video); w, h = i["largura"], i["altura"]
    if abs(w / h - 9 / 16) < .02:
        return "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920", None
    import reelkit as rk
    tmp = p.trab / "rosto"; (tmp / "composition/assets").mkdir(parents=True, exist_ok=True); (tmp / "qa").mkdir(exist_ok=True)
    m = tmp / "composition/assets/v.mp4"
    rodar(["ffmpeg", "-v", "error", "-y", "-i", video, "-an", "-vf", "fps=2,scale=640:-2", m])
    with quieto(): f = rk.track_faces(tmp, "v.mp4", .5)
    if not f:
        raise Erro("Não achei um rosto no vídeo para enquadrar.")
    x = float(np.median([a["x"] for a in f])); y = float(np.median([a["y"] for a in f]))
    esc = max(1080 / w, 1920 / h); lw, lh = w * esc, h * esc
    cx, cy = int(np.clip(x * lw - 540, 0, lw - 1080)), int(np.clip(y * lh - 860, 0, max(0, lh - 1920)))
    return f"scale={int(lw + .5) // 2 * 2}:{int(lh + .5) // 2 * 2}:flags=lanczos,crop=1080:1920:{cx}:{cy}", round(x, 2)


def voz(p, T):
    """Limpa o ruído, junta os trechos com emenda suave e deixa a voz em -14 LUFS. Não mexe na imagem nem nos tempos."""
    import reelkit as rk, ruido
    c = p.comum; base = p.trab / "base.mov"; nivel = p.pedido.get("limpeza", "leve"); x, bom = ruido.limpar(base, nivel); passo = SR // FPS; r = round(.03 * SR)
    partes = []
    for t in T:
        s = x[t["q0"] * passo: t["q1"] * passo]; n = (t["q1"] - t["q0"]) * passo
        s = np.pad(s, (0, n - len(s))).copy(); s[:r] *= np.linspace(0, 1, r); s[-r:] *= np.linspace(1, 0, r); partes.append(s)
    v = np.concatenate(partes)
    grava_wav(p.trab / "voz-bruta.wav", v)
    rk.loudnorm_two_pass(p.trab / "voz-bruta.wav", p.trab / "voz.wav", -14.0, -1.5, 11.0)
    y = pcm(p.trab / "voz.wav"); grava_wav(c / "voice-raw.wav", np.pad(y, (0, max(0, len(v) - len(y))))[: len(v)])
    gravar(p.trab / "ruido.json", {"nivel": nivel, "redutor": bom, "antes_db": ruido.fundo(pcm(base)), "depois_db": ruido.fundo(x)})
    return partes


def previa(p):
    c = p.comum
    rodar(["ffmpeg", "-v", "error", "-y", "-i", c / "camera-src.mp4", "-i", c / "voice-raw.wav", "-c:v", "libx264", "-crf", "20", "-preset", "fast", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", p.aprovar / "previa-do-corte.mp4"])


def cortar(p):
    base, T = base_30fps(p), trechos(p)
    c = p.comum; c.mkdir(parents=True, exist_ok=True); p.aprovar.mkdir(exist_ok=True)
    vf, _ = enquadramento(p, base)
    g = f"[0:v]{vf},setsar=1,split={len(T)}" + "".join(f"[s{i}]" for i in range(len(T))) + ";"
    g += "".join(f"[s{i}]trim=start_frame={t['q0']}:end_frame={t['q1']},setpts=PTS-STARTPTS[v{i}];" for i, t in enumerate(T))
    g += "".join(f"[v{i}]" for i in range(len(T))) + f"concat=n={len(T)}:v=1:a=0,format=yuv420p[v]"
    rodar(["ffmpeg", "-v", "error", "-y", "-i", base, "-filter_complex", g, "-map", "[v]", "-r", "30", "-c:v", "libx264", "-crf", "14", "-preset", "fast", c / "camera-src.mp4"])
    partes = voz(p, T); emendas, q = [], 0
    for t, s in zip(T, partes):
        d = db10(s, SR); t["borda_db"] = [round(float(d[3:7].mean()), 1), round(float(d[-7:-3].mean()), 1)]
        t["saida"] = [round(q / FPS, 4), round((q + t["q1"] - t["q0"]) / FPS, 4)]
        emendas.append(round(q / FPS, 4)); q += t["q1"] - t["q0"]
    v = np.concatenate(partes)
    nq = int(rodar(["ffprobe", "-v", "error", "-count_packets", "-select_streams", "v", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", c / "camera-src.mp4"]).stdout.strip().strip(","))
    if nq != q:
        raise Erro(f"O corte saiu com {nq} quadros e deveria ter {q}.")
    previa(p)
    dur = q / FPS
    # espera: silêncio que sobrou dentro da fala
    d = db10(v, SR); alto = d > np.percentile(d, 90) - 24; sobra, ini = [], None
    for i, a in enumerate(list(alto) + [True]):
        if not a and ini is None: ini = i
        elif a and ini is not None:
            if i - ini > 50 and ini > 0: sobra.append([round(ini / 100, 2), round((i - ini) / 100, 2)])
            ini = None
    m = {"duracao": dur, "quadros": q, "original_s": round(info(base)["duracao"], 2), "emendas": emendas, "trechos": T, "pausas_longas": sobra}
    antigo = ler(c / "corte-medido.json", {})
    gravar(c / "corte-medido.json", m)
    so_corte = lambda T: [(t["q0"], t["q1"]) for t in T]   # a limpeza do som muda as medidas, não o corte
    if so_corte(antigo.get("trechos", [])) != so_corte(T):   # corte novo: tudo o que depende dele precisa ser refeito
        for f in ("camera-hd.mp4", "camera-alpha.webm", "matte-person.mp4", "rosto.json", "capa-candidatas.json"):
            (c / f).unlink(missing_ok=True)
        if p.f_palavras.exists():
            p.f_palavras.rename(p.trab / "palavras-do-corte-anterior.json")
    palavras(p)
    return m


def palavras(p):
    """Transcreve de novo o áudio já cortado: dá o tempo de cada palavra e mostra se o corte comeu alguma."""
    import difflib, reelkit as rk
    if p.f_palavras.exists():
        return
    segs, _ = modelo_asr().transcribe(rk.load_audio_16k(p.comum / "voice-raw.wav"), language="pt", beam_size=5, word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    W = [{"word": w.word.strip(), "start": round(w.start, 3), "end": round(w.end, 3), "p": round(w.probability, 3)} for s in segs for w in s.words if w.word.strip()]
    if not W:
        raise Erro("Não reconheci nenhuma fala no corte.")
    C = ler(p.comum / "corte-medido.json"); dur = C["duracao"]
    for e in C["emendas"][1:]:   # nenhuma palavra atravessa uma emenda: a que começa "um pouco antes" começa nela
        for w in W:
            if e - .22 <= w["start"] < e and w["end"] > e + .06: w["start"] = round(e, 3)
    for a, b in zip(W, W[1:] + [{"start": dur}]):
        a["end"] = max(a["start"] + .05, min(a["end"], b["start"]))
    gravar(p.f_palavras, W); gravar(p.trab / "palavras-asr.json", W)
    esperado = [limpa(x) for t in ler(p.comum / "corte-medido.json")["trechos"] for x in t["fala"].split()]
    ouvido = [limpa(w["word"]) for w in W]; dif = []
    for op, a, b, c, d in difflib.SequenceMatcher(None, esperado, ouvido, autojunk=False).get_opcodes():
        if op != "equal":
            dif.append({"antes": " ".join(esperado[a:b]), "no_corte": " ".join(ouvido[c:d]), "tempo": W[min(c, len(W) - 1)]["start"]})
    gravar(p.trab / "diferencas.json", dif)


def carregar_palavras(p):
    W, O = ler(p.f_palavras), ler(p.trab / "palavras-asr.json")
    if [(w["start"], w["end"]) for w in W] != [(w["start"], w["end"]) for w in O]:
        raise Erro("palavras.json: corrija só o texto de cada palavra; os tempos e a quantidade de palavras precisam continuar iguais.")
    return W


def reforco(dk):
    """Segunda leitura do recorte com a imagem sem deformar (faixas cinza dos lados). A leitura normal espreme o vídeo em pé
    num quadrado e perde roupa escura; daqui só entra o que tem certeza, para não engordar a borda do cabelo."""
    import cv2, mediapipe as mp
    from mediapipe.tasks.python import BaseOptions, vision
    seg = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=str(dk._model(*dk.SEGMENTER_MODELS["multiclass"]))),
                                                    running_mode=vision.RunningMode.IMAGE, output_confidence_masks=True, output_category_mask=False))

    def f(quadro, m):
        h, w = quadro.shape[:2]; a = 512; b = round(w * a / h / 2) * 2; o = (a - b) // 2; q = np.full((a, a, 3), 128, "u1")
        q[:, o:o + b] = cv2.resize(quadro, (b, a), interpolation=cv2.INTER_AREA)
        c = 1 - seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=q)).confidence_masks[0].numpy_view().squeeze()
        c = cv2.resize(cv2.resize(c.astype("f4"), (a, a))[:, o:o + b], (w, h)); return np.maximum(m, np.clip((c - .5) / .4, 0, 1))
    return f


def pessoa(p):
    """Câmera tratada, recorte da pessoa e posição do rosto/cabelo. Feito uma vez por corte e usado por todos os estilos."""
    import depthkit as dk, reelkit as rk
    c = p.comum; m = ler(c / "corte-medido.json")
    falso = p.trab / "pessoa"; (falso / "composition").mkdir(parents=True, exist_ok=True); (falso / "qa").mkdir(exist_ok=True)
    al = falso / "composition/assets"
    if al.resolve() != c.resolve():   # também refaz o atalho quando a pasta da esteira muda de lugar
        al.unlink(missing_ok=True); al.symlink_to(c)
    if not (c / "camera-hd.mp4").exists():
        rk.prepare_camera(falso, 1080)
    if not (c / "camera-alpha.webm").exists():
        # o recorte suaviza no tempo; reiniciar em cada emenda evita o fantasma da pose anterior
        src = inspect.getsource(dk.person_matte)
        novo = src.replace("prev = p if prev is None else", "prev = p if (prev is None or i in CORTES) else").replace("        prev = p if", "        p = REFORCO(frame, p)\n        prev = p if", 1).replace('f"{name}.webm"', 'f"{name}.parcial.webm"')
        if any(x not in novo for x in ("CORTES", "parcial", "REFORCO")):
            raise Erro("A versão do heditor mudou o recorte da pessoa; a esteira precisa ser atualizada (motor/midia.py).")
        dk.__dict__["CORTES"] = {round(t * FPS) for t in m["emendas"][1:]}
        with quieto(): dk.__dict__["REFORCO"] = reforco(dk)
        exec(compile(novo, "recorte", "exec"), dk.__dict__)
        with quieto(): dk.person_matte(falso)
        (c / "camera-alpha.parcial.webm").rename(c / "camera-alpha.webm")
    if not (c / "rosto.json").exists():
        with quieto(): faces = rk.track_faces(falso, "camera-hd.mp4")
        if not faces:
            raise Erro("Não achei o rosto no vídeo cortado.")
        raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(c / "matte-person.mp4"), "-vf", "fps=5,scale=270:480", "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
        M = np.frombuffer(raw, "u1").reshape(-1, 480, 270); topo = []
        for i, q in enumerate(M):   # topo do cabelo só na coluna da cabeça, para uma mão levantada não enganar
            f = min(faces, key=lambda a: abs(a["t"] - i / 5)); x = int(f["x"] * 270)
            col = (q[:, max(0, x - 30): x + 30] > 128).sum(1) > 12
            topo.append(int(np.argmax(col)) * 4 if col.any() else int(f["y"] * 1920 - 300))
        gravar(c / "rosto.json", {"faces": faces, "topo": topo, "passo": .2})
    return ler(c / "rosto.json")

"""Junta som e imagem com o finalize do heditor. O ffmpeg do Ubuntu 22.04 (4.4) não conhece a opção 'latency' do limitador;
nele, a opção sai e o atraso de 1 ms do limitador é cortado à mão. Uso interno: acabamento.py <obra> <nome.mp4>"""
import os, subprocess, sys
from pathlib import Path

KIT = Path(os.environ["HEDITOR_KIT"]).resolve(); arq = KIT / "finalize.py"
sys.path.insert(0, str(KIT)); sys.argv = [str(arq), sys.argv[1], sys.argv[2], "auto"]
fonte = arq.read_text()
if "latency" not in subprocess.run(["ffmpeg", "-hide_banner", "-h", "filter=alimiter"], capture_output=True, text=True).stdout:
    fonte = fonte.replace("level=false:latency=1,aresample=48000", "level=false,atrim=start_sample=192,asetpts=PTS-STARTPTS,aresample=48000,apad=pad_len=48")
exec(compile(fonte, str(arq), "exec"), {"__name__": "__main__", "__file__": str(arq)})

#!/usr/bin/env bash
# Instala o que a esteira usa, só para este usuário. Não usa sudo e não muda o Node padrão. Pode rodar de novo sem problema.
set -euo pipefail
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
COMMIT="a602001fada3b402d2c2f7185f49bb04ff73e4f8"   # versão do heditor com que a esteira foi testada
CASA="${HEDITOR_HOME:-$HOME/.heditor}"
diz() { printf '\n== %s\n' "$*"; }
para() { printf '\nPARE: %s\n' "$*" >&2; exit 1; }

diz "Conferindo programas do sistema"
case "$(uname)" in MINGW*|MSYS*|CYGWIN*) para "este terminal é do Windows, e a esteira roda dentro do Ubuntu (WSL). Abra comece-aqui.html e siga a parte do Windows." ;; esac
if grep -qi microsoft /proc/version 2>/dev/null && [[ "$AQUI" == /mnt/* ]]; then
  para "a pasta está no disco do Windows ($AQUI), onde tudo fica muito lento. Copie-a para dentro do Ubuntu e rode de lá:
  cp -r \"$AQUI\" ~/video-edit && cd ~/video-edit && ./instalar.sh"
fi
falta=()
for x in curl git ffmpeg ffprobe; do command -v "$x" >/dev/null || falta+=("$x"); done
PYOK=""
for c in python3.13 python3.12 python3.11 python3.10 python3; do
  command -v "$c" >/dev/null && "$c" -c 'import sys, venv, ensurepip; sys.exit(0 if (3,10) <= sys.version_info[:2] <= (3,13) else 1)' 2>/dev/null && { PYOK="$c"; break; }
done
[[ -n "$PYOK" ]] || falta+=("python3 (3.10 a 3.13) com venv")
# bibliotecas que não vêm no Ubuntu mínimo (caso do WSL): libnss3 é do navegador que renderiza; libatomic1, da prévia; as outras, do recorte da pessoa
if [[ "$(uname)" == Linux ]]; then
  LIBS="$(ldconfig -p 2>/dev/null || /sbin/ldconfig -p)"
  for x in libnss3.so:libnss3 libEGL.so.1:libegl1 libGLESv2.so.2:libgles2 libatomic.so.1:libatomic1; do grep -qF "${x%%:*}" <<<"$LIBS" || falta+=("${x##*:}"); done
fi
if [[ ${#falta[@]} -gt 0 ]]; then
  para "falta instalar: ${falta[*]}.
No Ubuntu, rode você mesmo este comando e depois ./instalar.sh de novo:
  sudo apt-get update && sudo apt-get install -y curl git ffmpeg python3-venv libnss3 libegl1 libgles2 libatomic1"
fi
[[ -x "$CASA/venv/bin/python" ]] || [[ $(df -Pk "$HOME" | awk 'NR==2{print $4}') -gt 12000000 ]] || para "são necessários uns 12 GB livres para instalar."

diz "Node 22 (só para a esteira)"
export NVM_DIR="${NVM_DIR:-$HOME/.nvm}"
acha_node() { ls -d "$NVM_DIR"/versions/node/v22.*/bin 2>/dev/null | sort -V | tail -1 || true; }
if ! node --version 2>/dev/null | grep -qE '^v2[2-9]'; then
  if [[ -z "$(acha_node)" ]]; then
    # PROFILE=/dev/null: o nvm não altera os arquivos de início do terminal
    [[ -s "$NVM_DIR/nvm.sh" ]] || { mkdir -p "$NVM_DIR"; curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | PROFILE=/dev/null bash; }
    padrao=""; [[ -f "$NVM_DIR/alias/default" ]] && padrao="$(cat "$NVM_DIR/alias/default")"
    set +eu; . "$NVM_DIR/nvm.sh" --no-use; nvm install 22 --no-progress; set -eu
    [[ -n "$padrao" ]] && echo "$padrao" > "$NVM_DIR/alias/default"
  fi
  N="$(acha_node)"; [[ -n "$N" ]] || para "não consegui instalar o Node 22."
  export PATH="$N:$PATH"
fi
node --version

diz "heditor (motor de renderização)"
if [[ -x "$CASA/venv/bin/python" && -e "$CASA/kit" && -x "$(dirname "$(readlink -f "$CASA/kit")")/heditor" ]]; then
  echo "já instalado em $CASA; nada a mudar"
else
  FONTE="$CASA/src"; mkdir -p "$CASA"
  [[ -d "$FONTE/.git" ]] || git clone -q https://github.com/pycodebr/heditor.git "$FONTE"
  git -C "$FONTE" checkout -q "$COMMIT"
  bash "$FONTE/skills/heditor/scripts/setup.sh" --yes
fi

diz "Modelo de transcrição (de 0,5 a 3 GB, conforme a memória; fica neste computador)"
PYTHONPATH="$AQUI/motor" "$CASA/venv/bin/python" -c 'from comum import modelo_de_transcricao as m; from faster_whisper.utils import download_model; download_model(m()); print("ok:", m())'

diz "Redutor de ruído (36 MB; roda neste computador)"
PYTHONPATH="$AQUI/motor" "$CASA/venv/bin/python" "$AQUI/motor/ruido.py"

diz "Conferência"
chmod +x "$AQUI/esteira"
"$AQUI/esteira" checar
echo; echo "Pronto. Abra o Claude nesta pasta e diga: vamos começar."

#!/usr/bin/env bash
# Testes rápidos da esteira (segundos). O teste completo é editar um vídeo de verdade.
cd "$(dirname "${BASH_SOURCE[0]}")/.."
exec "${HEDITOR_HOME:-$HOME/.heditor}/venv/bin/python" -m pytest -q -p no:cacheprovider testes "$@"

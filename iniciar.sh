#!/usr/bin/env bash
# Inicia o Tradutor de PDF. Na primeira vez, instala o que for preciso.
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo
  echo "  O Python não foi encontrado neste computador."
  echo "  Baixe em https://www.python.org/downloads/ e tente de novo."
  echo
  read -r -p "Pressione Enter para sair..."
  exit 1
fi

if [ ! -d .venv ]; then
  echo "Preparando o aplicativo pela primeira vez... isso leva 1-2 minutos."
  python3 -m venv .venv 2>/dev/null
fi

if [ -f .venv/bin/activate ]; then
  # shellcheck disable=SC1091
  . .venv/bin/activate
  PY=python
else
  # sem suporte a venv: instala para o usuário atual
  python3 -m pip install --user -q -r requirements.txt
  PY=python3
fi
$PY -m pip install -q -r requirements.txt 2>/dev/null

echo
echo "  Abrindo o Tradutor de PDF no navegador..."
echo "  Para encerrar, feche esta janela (ou pressione Ctrl+C)."
echo

( sleep 2
  if command -v open >/dev/null 2>&1; then open http://localhost:5000
  elif command -v xdg-open >/dev/null 2>&1; then xdg-open http://localhost:5000
  fi ) &

$PY app.py

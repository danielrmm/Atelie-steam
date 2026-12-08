#!/usr/bin/env bash
# Prepara um ambiente Python isolado para o motor do Ateliê & STEAM.
# Uso: bash setup_env.sh [pasta-do-venv]   (padrão: ~/.atelie-venv)
# Funciona no checkout (tools/) e no pacote instalado (skills/parametric-cad/engine/tools/).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "$HERE/.." && pwd)"
VENV="${1:-$HOME/.atelie-venv}"
PY="${PYTHON:-python3}"
for req in requirements-observed.txt requirements-visual.txt; do
  [ -f "$ROOT/$req" ] || { echo "arquivo ausente: $ROOT/$req" >&2; exit 2; }
done
if [ ! -x "$VENV/bin/python" ]; then "$PY" -m venv "$VENV"; fi
"$VENV/bin/python" -m pip install --quiet --upgrade pip
"$VENV/bin/python" -m pip install --quiet -r "$ROOT/requirements-observed.txt" -r "$ROOT/requirements-visual.txt"
"$VENV/bin/python" - <<'PY'
import importlib
for m in ('cadquery','vtk','reportlab','pypdf','matplotlib'):
    importlib.import_module(m)
print('dependências importadas: cadquery, vtk, reportlab, pypdf, matplotlib')
PY
echo "Use este Python para o motor: $VENV/bin/python"

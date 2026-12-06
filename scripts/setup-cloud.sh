#!/usr/bin/env bash
set -euo pipefail

repo_root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
cd -- "$repo_root"

case "${1:-}" in
  "") install_research=true ;;
  --offline) install_research=false ;;
  *) echo "Usage: bash scripts/setup-cloud.sh [--offline]" >&2; exit 2 ;;
esac

python_bin="${PYTHON:-python3}"
"$python_bin" -c 'import sys; sys.exit("Python 3.12 or newer is required") if sys.version_info < (3, 12) else None'
"$python_bin" -X utf8 -B -m unittest discover -s tests -v

if "$install_research"; then
  "$python_bin" -m venv .venv
  venv_python=".venv/bin/python"
  if [[ -x .venv/Scripts/python.exe ]]; then
    venv_python=".venv/Scripts/python.exe"
  fi
  "$venv_python" -m pip install --disable-pip-version-check -r requirements-research.txt
  "$venv_python" -m yt_dlp --ignore-config --version
  if ! command -v node >/dev/null; then
    echo "Live YouTube research needs a supported JavaScript runtime. See README.md." >&2
  fi
fi

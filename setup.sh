#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "===== RTK PYTHON APK BUILDER SETUP ====="

if [[ ! -f installer/android-env.sh ]]; then
  echo "Missing installer/android-env.sh" >&2
  exit 1
fi
# shellcheck source=/dev/null
source "$ROOT/installer/android-env.sh"

if [[ ! -d "$ROOT/.venv" ]]; then
  echo "Creating project virtual environment..."
  python3 -m venv "$ROOT/.venv"
fi

PY="$ROOT/.venv/bin/python"
PIP="$ROOT/.venv/bin/pip"

if ! "$PY" -c 'import buildozer, pythonforandroid' >/dev/null 2>&1; then
  echo "Installing pinned host requirements..."
  "$PIP" install -r "$ROOT/requirements/host.txt"
else
  echo "Buildozer and python-for-android already installed."
fi

if [[ ! -d "$ROOT/android-sdk-overlay" ]]; then
  echo "Generating Android SDK compatibility overlay..."
  "$PY" "$ROOT/scripts/setup_portable_overlay.py"
else
  echo "Existing Android overlay preserved; skipping generation."
fi

"$PY" "$ROOT/scripts/permanent_hostpython_fix.py"
"$PY" "$ROOT/scripts/materialize_buildozer_spec.py"

echo
echo "SETUP COMPLETE"
echo "Next: bash doctor.sh"

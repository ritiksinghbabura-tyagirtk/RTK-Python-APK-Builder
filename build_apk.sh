#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

source "$ROOT/installer/android-env.sh"

if [[ ! -f "$ROOT/.venv/bin/activate" ]]; then
  echo "Virtual environment missing. Run: bash setup.sh" >&2
  exit 1
fi

# Activate the complete project virtual environment.
source "$ROOT/.venv/bin/activate"
export PATH="$VIRTUAL_ENV/bin:$PATH"

PY="$VIRTUAL_ENV/bin/python"
BUILD="$VIRTUAL_ENV/bin/buildozer"

if ! command -v cython >/dev/null 2>&1; then
  echo "Cython missing from project virtual environment." >&2
  exit 1
fi

echo "Python: $(command -v python)"
echo "Cython: $(command -v cython)"
echo "Buildozer: $(command -v buildozer)"

if [[ ! -x "$BUILD" ]]; then
  echo "Buildozer missing. Run: bash setup.sh" >&2
  exit 1
fi

"$PY" "$ROOT/scripts/materialize_buildozer_spec.py"

mkdir -p "$ROOT/logs"
LOG="$ROOT/logs/build-$(date +%Y%m%d_%H%M%S).log"

echo "===== RTK APK BUILD ====="
echo "Project: $ROOT"
echo "App: $ROOT/templates/hello_kivy"
echo "Log: $LOG"
echo "Existing Buildozer cache will be preserved."

cd "$ROOT/templates/hello_kivy"
"$BUILD" -v android debug 2>&1 | tee "$LOG"

APK="$(find "$ROOT/templates/hello_kivy/bin" -maxdepth 1 -type f -name '*.apk' -printf '%T@ %p\n' | sort -nr | head -1 | cut -d' ' -f2-)"
if [[ -z "$APK" ]]; then
  echo "Build command finished but no APK was found." >&2
  exit 1
fi

unzip -tq "$APK" >/dev/null
unzip -Z1 "$APK" | grep -q '^lib/arm64-v8a/'
echo "BUILD SUCCESS: $APK"
ls -lh "$APK"

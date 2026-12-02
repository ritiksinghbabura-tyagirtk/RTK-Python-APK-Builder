#!/usr/bin/env bash
set -Eeuo pipefail
ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "===== RTK PROJECT VERIFICATION ====="

bash -n setup.sh doctor.sh verify.sh build_apk.sh installer/android-env.sh
echo "PASS: shell syntax"

PY="$ROOT/.venv/bin/python"
"$PY" -m py_compile scripts/*.py tests/*.py
echo "PASS: Python syntax"

INSTALLED="$("$PY" -c 'import pathlib, pythonforandroid; print(pathlib.Path(pythonforandroid.__file__).resolve().parent / "recipes/hostpython3/__init__.py")')"
ACTIVE="$ROOT/templates/hello_kivy/.buildozer/android/platform/python-for-android/pythonforandroid/recipes/hostpython3/__init__.py"

for file in "$INSTALLED" "$ACTIVE"; do
  test -f "$file"
  grep -q 'RTK_HOSTPYTHON_PORTABLE_NATIVE_TOOLCHAIN' "$file"
  echo "PASS: HostPython patch: $file"
done

"$PY" -m unittest discover -s tests -v

APK="$(find templates/hello_kivy/bin -maxdepth 1 -type f -name '*.apk' -print -quit)"
if [[ -n "$APK" ]]; then
  unzip -tq "$APK" >/dev/null
  unzip -Z1 "$APK" | grep -q '^lib/arm64-v8a/'
  echo "PASS: APK integrity and ARM64 libraries"
fi

echo "PROJECT VERIFICATION PASSED"

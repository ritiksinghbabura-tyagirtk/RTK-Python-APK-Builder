#!/usr/bin/env bash
set -uo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

echo "===== RTK PYTHON APK BUILDER DOCTOR ====="

if ! source "$ROOT/installer/android-env.sh"; then
    echo "FAIL  Android environment could not be loaded."
    exit 1
fi

PASS=0
FAIL=0

check() {
    local label="$1"
    shift

    if "$@" >/dev/null 2>&1; then
        printf 'PASS  %s\n' "$label"
        PASS=$((PASS + 1))
    else
        printf 'FAIL  %s\n' "$label"
        FAIL=$((FAIL + 1))
    fi
}

echo
echo "----- Host tools -----"

for tool in qemu-x86_64 make gcc g++ clang-21 clang++-21 ld.lld llvm-ar-21 llvm-ranlib-21; do
    check "$tool" command -v "$tool"
done

echo
echo "----- Android environment -----"

check "Android SDK" test -d "$ANDROID_HOME"
check "Android NDK" test -d "$ANDROID_NDK_HOME"
check "Java 21 executable" test -x "$JAVA_HOME/bin/java"
check "Android platform-tools" test -d "$ANDROID_HOME/platform-tools"
check "Android Build Tools 35.0.0" test -d "$ANDROID_HOME/build-tools/35.0.0"

echo
echo "----- Python environment -----"

check "Project virtual environment" test -x "$ROOT/.venv/bin/python"

if [[ -x "$ROOT/.venv/bin/python" ]]; then
    check "Buildozer and python-for-android" \
        "$ROOT/.venv/bin/python" -c 'import buildozer, pythonforandroid'
fi

echo
echo "----- Project files -----"

check "Kivy starter application" test -f "$ROOT/templates/hello_kivy/main.py"
check "Buildozer configuration template" test -f "$ROOT/templates/hello_kivy/buildozer.spec.in"
check "HostPython compatibility patch" test -f "$ROOT/scripts/permanent_hostpython_fix.py"
check "Automated tests" test -f "$ROOT/tests/test_project.py"
check "Project README" test -f "$ROOT/README.md"
check "Apache 2.0 license" test -f "$ROOT/LICENSE"

echo
echo "----- Existing APK -----"

APK="$ROOT/templates/hello_kivy/bin/rtkhelloworld-1.0-arm64-v8a-debug.apk"

if [[ -f "$APK" ]]; then
    ls -lh "$APK"
    echo "INFO  Existing APK found."
else
    echo "INFO  No APK found yet. Run bash build_apk.sh to build one."
fi

echo
echo "========== SUMMARY =========="
echo "PASS=$PASS"
echo "FAIL=$FAIL"

if [[ "$FAIL" -eq 0 ]]; then
    echo "RESULT: ENVIRONMENT CHECK PASSED"
    exit 0
else
    echo "RESULT: SOME CHECKS FAILED"
    exit 1
fi

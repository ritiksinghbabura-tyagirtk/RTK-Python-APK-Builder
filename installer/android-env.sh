#!/usr/bin/env bash
# RTK Python APK Builder - portable Android environment
# Source this file: source installer/android-env.sh

RTK_PROJECT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
export RTK_PROJECT

export ANDROID_NDK_VERSION="${ANDROID_NDK_VERSION:-26.3.11579264}"
export ANDROID_BUILD_TOOLS_VERSION="${ANDROID_BUILD_TOOLS_VERSION:-35.0.0}"

# Find the original SDK that contains the required NDK.
_rtk_sdk_candidates=(
  "${ANDROID_SDK_SOURCE:-}"
  "${ANDROID_SDK_ROOT:-}"
  "${ANDROID_HOME:-}"
  "${HOME}/Android/Sdk"
  "/root/RTK_ANDROID_TOOLCHAIN/android-sdk"
  "/root/android-sdk"
)

_rtk_sdk_source=""
for _candidate in "${_rtk_sdk_candidates[@]}"; do
  if [[ -n "$_candidate" &&
        -f "$_candidate/ndk/$ANDROID_NDK_VERSION/source.properties" ]]; then
    _rtk_sdk_source="$(cd -- "$_candidate" && pwd -P)"
    break
  fi
done

if [[ -z "$_rtk_sdk_source" ]]; then
  echo "RTK ERROR: Android SDK with NDK $ANDROID_NDK_VERSION not found." >&2
  echo "Set ANDROID_SDK_SOURCE to your original Android SDK directory." >&2
  return 1 2>/dev/null || exit 1
fi

export ANDROID_SDK_SOURCE="$_rtk_sdk_source"

# Buildozer uses the ARM/QEMU-compatible overlay, not the source SDK.
export ANDROID_HOME="$RTK_PROJECT/android-sdk-overlay"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export ANDROID_NDK_HOME="$ANDROID_HOME/ndk/$ANDROID_NDK_VERSION"
export NDK_HOME="$ANDROID_NDK_HOME"

# Respect an explicitly configured JDK; otherwise detect Java.
if [[ -z "${JAVA_HOME:-}" || ! -x "$JAVA_HOME/bin/java" ]]; then
  _java_cmd="$(command -v java 2>/dev/null || true)"
  if [[ -n "$_java_cmd" ]]; then
    _java_real="$(readlink -f "$_java_cmd" 2>/dev/null || echo "$_java_cmd")"
    JAVA_HOME="$(dirname "$(dirname "$_java_real")")"
  fi
fi

if [[ -z "${JAVA_HOME:-}" || ! -x "$JAVA_HOME/bin/java" ]]; then
  echo "RTK ERROR: Java JDK not found. Set JAVA_HOME to JDK 21." >&2
  return 1 2>/dev/null || exit 1
fi
export JAVA_HOME

export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/build-tools/$ANDROID_BUILD_TOOLS_VERSION:$ANDROID_NDK_HOME/toolchains/llvm/prebuilt/linux-x86_64/bin:$PATH"

unset _candidate _rtk_sdk_candidates _rtk_sdk_source _java_cmd _java_real
echo "RTK Android environment loaded."
echo "Project: $RTK_PROJECT"
echo "Source SDK: $ANDROID_SDK_SOURCE"
echo "Overlay SDK: $ANDROID_HOME"
echo "NDK: $ANDROID_NDK_VERSION"
echo "Java: $JAVA_HOME"

# Troubleshooting Guide

This guide covers common setup and build problems.

## 1. Setup says Python venv is missing

Check Python:

    python3 --version
    python3 -m venv --help

Install the Python venv package using your Linux distribution's package manager if needed.

Then run:

    bash setup.sh

## 2. Java is not detected

Check:

    java -version
    echo "$JAVA_HOME"

The project expects Java 21.

Set JAVA_HOME to the actual JDK 21 directory, then reload:

    source installer/android-env.sh

## 3. Android SDK is not detected

Check:

    echo "$ANDROID_SDK_SOURCE"
    echo "$ANDROID_HOME"
    ls "$ANDROID_HOME"

Set ANDROID_SDK_SOURCE to the actual SDK directory if automatic detection fails.

## 4. NDK is missing

This project currently expects:

    26.3.11579264

Check:

    ls "$ANDROID_HOME/ndk/"

Install the required NDK using Android SDK tools if it is not present.

## 5. SDK overlay already exists

This is intentional protection.

The generator refuses to overwrite an existing overlay automatically.

Inspect the current overlay first:

    du -sh android-sdk-overlay
    ls -la android-sdk-overlay

Keep a separate backup before any replacement.

Only use the generator's --force option after reviewing the existing overlay and confirming that replacement is necessary.

## 6. HostPython patch check fails

Run:

    .venv/bin/python scripts/permanent_hostpython_fix.py

Then:

    bash verify.sh

The patch script checks the installed recipe and Buildozer's cached recipe.

## 7. Build fails during dependency download

Check your internet connection and available storage:

    df -h .

Run the build again when connectivity is stable.

## 8. Build fails during compilation

Find the latest build log:

    ls -lt logs/

Inspect the first actual compiler or configuration error.

The final Buildozer error is often only a summary.

Do not immediately delete the build cache.

## 9. Disk space is low

Check:

    df -h .
    du -sh templates/hello_kivy/.buildozer

The build cache can be several gigabytes.

Do not delete it unless you have decided that a full rebuild is acceptable.

## 10. APK is not found

Check:

    find templates/hello_kivy/bin -maxdepth 1 -type f -name '*.apk'

If no APK exists, inspect the newest build log.

## 11. Run diagnostics

Use:

    bash doctor.sh
    bash verify.sh

Share the complete error output when asking for help.

## 12. Before asking for help

Include:

- Linux distribution and architecture
- Python version
- Java version
- Android SDK and NDK paths
- The exact command that failed
- The first meaningful error from the log

Never share passwords, API keys, private signing keys or personal data.

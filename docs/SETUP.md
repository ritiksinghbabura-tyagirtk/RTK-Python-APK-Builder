# RTK Python APK Builder — Beginner Setup Guide

Welcome! This guide explains how to build your first Android APK using Python and Kivy.

No previous Buildozer experience is required.

## 1. What does this project do?

This project helps you convert a Python/Kivy application into an Android APK.

The main tools are:

- Python: application programming language
- Kivy: Android-compatible Python UI framework
- Buildozer: Android packaging and build automation
- python-for-android: builds Python applications for Android
- Android SDK: Android development tools
- Android NDK: native Android compilation tools
- Java: required by Android build tools
- QEMU: helps run compatible host tools on supported ARM64 Linux systems

## 2. Before you start

You need a supported Linux environment.

Required tools:

- Python 3 and Python venv
- Java 21
- Android SDK
- Android NDK 26.3.11579264
- QEMU x86_64, when required
- GCC and G++
- Clang 21 and Clang++
- LLD and LLVM archive tools
- make
- unzip

The setup scripts check for these tools. They do not automatically install every system-level dependency.

## 3. Open the project directory

Open your Linux terminal and enter:

    cd /path/to/RTK_PYTHON_APK_BUILDER

Replace the example path with your actual project location.

## 4. Configure Android SDK and Java

The environment installer checks common SDK and JDK locations and environment variables.

Important variables:

    ANDROID_SDK_SOURCE
    ANDROID_SDK_ROOT
    ANDROID_HOME
    ANDROID_NDK_HOME
    JAVA_HOME

If automatic detection does not find your installation, set the correct paths before continuing.

Example only:

    export ANDROID_SDK_SOURCE="$HOME/Android/Sdk"
    export JAVA_HOME="/path/to/your/jdk-21"

Do not copy example paths unless they match your system.

Load the project environment:

    source installer/android-env.sh

Check the displayed SDK, NDK and Java paths.

## 5. Run setup

    bash setup.sh

Setup performs these tasks:

1. Loads Android environment settings.
2. Creates the project Python virtual environment if needed.
3. Checks or installs pinned Python build dependencies.
4. Preserves an existing SDK compatibility overlay.
5. Applies the HostPython compatibility patch.
6. Generates the local Buildozer configuration.

Do not interrupt setup while dependencies are installing.

## 6. Check your environment

    bash doctor.sh

This checks the host tools, Android SDK, NDK, Java, Python environment and project files.

Fix failed checks before building.

## 7. Verify the project

    bash verify.sh

This checks shell syntax, Python syntax, compatibility patches, automated tests and an existing APK when available.

## 8. Build your APK

    bash build_apk.sh

The first build can take a long time because Android dependencies may need to be downloaded and compiled.

Keep the terminal open until the build finishes.

## 9. Find your APK

The APK is normally saved in:

    templates/hello_kivy/bin/

List APK files:

    ls -lh templates/hello_kivy/bin/*.apk

## 10. Build your own application

The starter application is in:

    templates/hello_kivy/main.py

The Buildozer template is:

    templates/hello_kivy/buildozer.spec.in

Edit the Python application and update the app metadata in the spec template as needed.

Run the build script again after making changes.

## 11. Run automated tests

    .venv/bin/python -m unittest discover -s tests -v

## 12. Important safety notes

- Do not delete the .buildozer directory as a first troubleshooting step.
- Do not overwrite an existing SDK overlay without reviewing and backing it up.
- Keep passwords, API keys, signing keys and private files out of Git.
- A debug APK is for testing, not a production release.
- Test your APK on a real Android device before sharing it.

## 13. Getting help

Read:

    docs/TROUBLESHOOTING.md

Run:

    bash doctor.sh
    bash verify.sh

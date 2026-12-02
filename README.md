# RTK Python APK Builder

Build Android APKs from Python and Kivy projects using Buildozer and
python-for-android.

This project includes a starter application, Android build scripts,
environment diagnostics, compatibility helpers and beginner documentation.

**Primary target:** Termux + Ubuntu ARM64.

## Documentation

- [Hindi Beginner Guide](START_HERE_HI.md)
- [English Setup Guide](docs/SETUP.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## Features

- Python and Kivy Android starter application
- Buildozer-based APK generation
- ARM64 Android target
- Android SDK and NDK path configuration
- QEMU-compatible ARM64 host toolchain support
- HostPython compatibility patch
- Environment doctor and project verification
- Automated project tests
- Existing Buildozer cache preservation
- Safe SDK overlay handling

## Requirements

The primary supported environment is Linux ARM64 under Termux + Ubuntu.

Expected build components include:

- Python 3 with venv support
- Buildozer 1.6.0
- python-for-android 2026.5.9
- Java 21
- Android SDK
- Android NDK 26.3.11579264
- QEMU x86_64
- GCC, G++, Clang 21 and LLVM tools
- Internet access for initial dependency downloads

The setup scripts do not automatically install every system-level
dependency. See the setup guide before starting.

## Quick Start

Open the project directory:

    cd /path/to/RTK_PYTHON_APK_BUILDER

Run setup:

    bash setup.sh

Check the environment:

    bash doctor.sh

Verify project files and tests:

    bash verify.sh

Build the Android APK:

    bash build_apk.sh

The build script activates the project virtual environment automatically.

## APK Output

Generated APK files are saved in:

    templates/hello_kivy/bin/

List generated APKs:

    ls -lh templates/hello_kivy/bin/*.apk

## Customize the Starter App

Main application:

    templates/hello_kivy/main.py

Buildozer configuration template:

    templates/hello_kivy/buildozer.spec.in

Edit these files to customize your application and its Android metadata.

## Tests

Run automated tests:

    .venv/bin/python -m unittest discover -s tests -v

Run the complete project verification:

    bash verify.sh

## Important Notes

- The first Android build may take considerable time.
- Internet access is normally required for initial dependency downloads.
- Existing Buildozer cache is preserved by the build script.
- Existing SDK overlays are not overwritten automatically.
- The local buildozer.spec is generated from buildozer.spec.in.
- SDK overlays, virtual environments, build caches and generated APKs
  are local build artifacts.
- Debug APKs are intended for testing, not production distribution.
- Test APKs on a compatible Android device before sharing them.

## Release Downloads

Prebuilt APKs and source archives will be published separately in the
GitHub Releases section when available.

Always verify release checksums before using downloaded artifacts.

## License

Apache License 2.0. See [LICENSE](LICENSE).

# Contributing

Thank you for considering contributing to RTK Python APK Builder.

## Before making changes

- Read README.md and docs/SETUP.md.
- Understand the existing ARM64 and QEMU toolchain configuration.
- Do not replace working SDK or NDK components without reviewing the impact.
- Never include passwords, API keys or signing keys.

## Development checks

Before submitting changes, run:

    bash doctor.sh
    bash verify.sh

For Python unit tests:

    .venv/bin/python -m unittest discover -s tests -v

If you modify build scripts, check shell syntax:

    bash -n setup.sh build_apk.sh doctor.sh verify.sh

## Pull requests

- Explain the problem and the changes.
- Include relevant test results.
- Update documentation when behavior changes.
- Keep changes focused and avoid unrelated generated files.

## Do not include

- .venv directories
- .buildozer build caches
- Local Android SDK/NDK installations
- Private keys, passwords or API tokens
- Local logs and temporary backup files
- Machine-specific generated buildozer.spec files

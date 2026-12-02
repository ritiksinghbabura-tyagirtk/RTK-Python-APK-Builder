#!/usr/bin/env python3
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "templates" / "hello_kivy"
TEMPLATE = APP / "buildozer.spec.in"
OUTPUT = APP / "buildozer.spec"

overlay = Path(os.environ.get("ANDROID_HOME", ROOT / "android-sdk-overlay")).expanduser()
ndk_version = "26.3.11579264"
ndk = overlay / "ndk" / ndk_version
ant = Path.home() / ".buildozer/android/platform/apache-ant-1.9.4"

if not TEMPLATE.is_file():
    sys.exit(f"Template missing: {TEMPLATE}")
if not overlay.is_dir():
    sys.exit(f"Android overlay missing: {overlay}")
if not ndk.is_dir():
    sys.exit(f"NDK missing: {ndk}")

data = TEMPLATE.read_text()
replacements = {
    "@RTK_OVERLAY@": str(overlay.resolve()),
    "@RTK_NDK@": str(ndk.resolve()),
    "@RTK_ANT@": str(ant),
}
for token, value in replacements.items():
    if data.count(token) != 1:
        sys.exit(f"Expected exactly one {token} token")
    data = data.replace(token, value)

if "@RTK_" in data:
    sys.exit("Unresolved RTK template token found")

temp = OUTPUT.with_suffix(".spec.tmp")
temp.write_text(data)
temp.replace(OUTPUT)

print("Generated:", OUTPUT)
print("SDK overlay:", overlay.resolve())
print("NDK:", ndk.resolve())
print("Ant path:", ant)

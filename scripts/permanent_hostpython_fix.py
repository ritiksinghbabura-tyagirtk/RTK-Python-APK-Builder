#!/usr/bin/env python3

import os
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

try:
    import pythonforandroid
except ImportError:
    sys.exit("ERROR: python-for-android is not installed in this Python environment.")

INSTALLED = (
    Path(pythonforandroid.__file__).resolve().parent
    / "recipes/hostpython3/__init__.py"
)

ACTIVE = (
    ROOT / "templates/hello_kivy/.buildozer/android/platform/"
    "python-for-android/pythonforandroid/recipes/hostpython3/__init__.py"
)

MARKER = "RTK_HOSTPYTHON_PORTABLE_NATIVE_TOOLCHAIN"

PATCHED_METHOD = '''    def get_recipe_env(self, arch=None):
        # RTK_HOSTPYTHON_PORTABLE_NATIVE_TOOLCHAIN
        # HostPython is built for the Linux host, not Android.
        import os
        import shutil

        env = os.environ.copy()

        gcc = shutil.which("gcc")
        gxx = shutil.which("g++")

        if not gcc or not gxx:
            raise RuntimeError(
                "RTK HostPython requires native host gcc and g++."
            )

        native_bin = os.path.dirname(os.path.realpath(gcc))

        # Remove Android NDK x86_64 compiler directories from host PATH.
        filtered_path = []

        for item in env.get("PATH", "").split(os.pathsep):
            if not item:
                continue

            real_item = os.path.realpath(item)

            if (
                "toolchains/llvm/prebuilt/linux-x86_64/bin"
                in real_item
            ):
                continue

            filtered_path.append(item)

        # Prefer native host tools.
        env["PATH"] = os.pathsep.join(
            [native_bin] + [
                item for item in filtered_path
                if os.path.realpath(item) != native_bin
            ]
        )

        env["CC"] = gcc + " -B" + native_bin + "/"
        env["CXX"] = gxx + " -B" + native_bin + "/"
        env["LDFLAGS"] = "-B" + native_bin + "/"

        for key, tool in (
            ("AR", "ar"),
            ("AS", "as"),
            ("RANLIB", "ranlib"),
            ("LD", "ld"),
        ):
            path = shutil.which(tool)
            if path:
                env[key] = path

        openssl_prereq = OpenSSLPrerequisite()

        if env.get("PKG_CONFIG_PATH", ""):
            env["PKG_CONFIG_PATH"] = os.pathsep.join(
                [
                    openssl_prereq.pkg_config_location,
                    env["PKG_CONFIG_PATH"],
                ]
            )
        else:
            env["PKG_CONFIG_PATH"] = openssl_prereq.pkg_config_location

        print("RTK HostPython portable native toolchain ACTIVE")
        print("Host CC:", env["CC"])
        print("Host CXX:", env["CXX"])
        print("Host LD:", env.get("LD"))
        print(
            "NDK compiler removed:",
            not any(
                "toolchains/llvm/prebuilt/linux-x86_64/bin"
                in os.path.realpath(item)
                for item in env["PATH"].split(os.pathsep)
            ),
        )

        return env
'''

def patch_recipe(recipe):
    if not recipe.is_file():
        print("SKIP missing recipe:", recipe)
        return False

    source = recipe.read_text()

    start = source.find("    def get_recipe_env(self, arch=None):")
    end = source.find("\n    def should_build(", start)

    if start < 0 or end < 0:
        raise SystemExit(
            "ERROR: Unexpected HostPython recipe structure: "
            + str(recipe)
        )

    updated = source[:start] + PATCHED_METHOD + source[end:]

    # Remove the old build_arch() hardcoded /usr/bin patch.
    old_block = (
        r"\n        # RTK_PERMANENT_HOSTPYTHON_LINKER_FIX"
        r".*?"
        r"(?=\n        recipe_build_dir = self\.get_build_dir\(arch\.arch\))"
    )

    updated, removed = re.subn(
        old_block, "", updated, count=1, flags=re.DOTALL
    )

    if updated == source:
        print("Already current:", recipe)
        return False

    backup = recipe.with_name(
        recipe.name + ".before_portable_fix_" +
        time.strftime("%Y%m%d_%H%M%S")
    )

    shutil.copy2(recipe, backup)

    temp = recipe.with_suffix(recipe.suffix + ".rtk-tmp")
    temp.write_text(updated)
    temp.replace(recipe)

    print("PATCHED:", recipe)
    print("BACKUP:", backup)
    print("Old build_arch patch removed:", bool(removed))

    verified = recipe.read_text()

    if MARKER not in verified:
        raise SystemExit("ERROR: Patch verification failed: " + str(recipe))

    if "RTK_PERMANENT_HOSTPYTHON_LINKER_FIX" in verified:
        raise SystemExit(
            "ERROR: Old hardcoded build_arch patch remains: " + str(recipe)
        )

    return True


targets = []

for candidate in (INSTALLED, ACTIVE):
    candidate = candidate.resolve()

    if candidate not in targets:
        targets.append(candidate)

print("Project:", ROOT)
print("Installed p4a recipe:", INSTALLED)
print("Buildozer checkout recipe:", ACTIVE)

for target in targets:
    patch_recipe(target)

print("\n========== VERIFY INSTALLED RECIPE ==========")

sys.path.insert(0, str(INSTALLED.parents[3]))

from pythonforandroid.recipes.hostpython3 import recipe

env = recipe.get_recipe_env()

for key in ("CC", "CXX", "LDFLAGS", "AR", "AS", "RANLIB", "LD"):
    print(f"{key}={env.get(key)}")

ndk_entries = [
    item for item in env["PATH"].split(os.pathsep)
    if "toolchains/llvm/prebuilt/linux-x86_64/bin"
    in os.path.realpath(item)
]

if ndk_entries:
    raise SystemExit("FAILED: NDK compiler directory remains in HostPython PATH.")

if not env.get("CC", "").startswith(shutil.which("gcc")):
    raise SystemExit("FAILED: HostPython CC is not native GCC.")

print("\nSUCCESS: Installed and active recipe patches verified.")
print("No configure or APK build was started.")

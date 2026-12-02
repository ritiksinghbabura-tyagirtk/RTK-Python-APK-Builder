#!/usr/bin/env python3
"""Generate a machine-local Android SDK overlay for RTK APK builds."""

import argparse
import os
import platform
import shutil
import struct
import time
from pathlib import Path

PROJECT = Path(__file__).resolve().parents[1]
NDK_VERSION = "26.3.11579264"
BUILD_TOOLS_VERSION = "35.0.0"


def find_sdk():
    candidates = []

    for key in ("ANDROID_SDK_SOURCE", "ANDROID_SDK_ROOT", "ANDROID_HOME"):
        value = os.environ.get(key)
        if value:
            p = Path(value).expanduser()
            if p.name != "android-sdk-overlay":
                candidates.append(p)

    candidates += [
        Path.home() / "Android/Sdk",
        Path("/root/android-sdk"),
        Path("/opt/android-sdk"),
    ]

    seen = set()
    for sdk in candidates:
        sdk = sdk.resolve()
        if sdk in seen:
            continue
        seen.add(sdk)
        ndk = sdk / "ndk" / NDK_VERSION
        bt = sdk / "build-tools" / BUILD_TOOLS_VERSION
        if ndk.is_dir() and bt.is_dir():
            return sdk

    raise SystemExit(
        "Android SDK not found. Set ANDROID_SDK_SOURCE to your SDK directory."
    )


def require_tool(name):
    path = shutil.which(name)
    if not path:
        raise SystemExit(f"Required host tool missing: {name}")
    return Path(path).resolve()


def clear(path):
    if path.is_symlink() or path.is_file():
        path.unlink()
    elif path.exists():
        shutil.rmtree(path)


def mirror_tree(src, dst):
    """Create directories and local-machine symlinks to SDK files."""
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)

    for root, dirs, files in os.walk(src, followlinks=False):
        root = Path(root)
        rel = root.relative_to(src)
        out = dst / rel
        out.mkdir(parents=True, exist_ok=True)

        for name in list(dirs):
            original = root / name
            target = out / name
            if original.is_symlink():
                target.symlink_to(original.resolve(), target_is_directory=True)
                dirs.remove(name)
            else:
                target.mkdir(exist_ok=True)

        for name in files:
            original = root / name
            target = out / name
            if target.exists() or target.is_symlink():
                target.unlink()
            target.symlink_to(original.resolve())


def elf_machine(path):
    try:
        with open(path, "rb") as f:
            header = f.read(20)
        if len(header) < 20 or header[:4] != b"\x7fELF":
            return None
        if header[5] != 1:
            return None
        return struct.unpack_from("<H", header, 18)[0]
    except (OSError, ValueError):
        return None


def add_wrappers(src, dst, qemu, native_make):
    count = 0
    src, dst = Path(src), Path(dst)
    host_is_arm = platform.machine().lower() in ("aarch64", "arm64")

    for root, dirs, files in os.walk(src, followlinks=False):
        root = Path(root)
        rel_root = root.relative_to(src)

        for name in files:
            original = root / name
            if not os.access(original, os.X_OK):
                continue
            if elf_machine(original) != 62:
                continue

            rel = rel_root / name
            target = dst / rel
            target.parent.mkdir(parents=True, exist_ok=True)

            if target.exists() or target.is_symlink():
                target.unlink()

            if str(rel) == "prebuilt/linux-x86_64/bin/make":
                command = str(native_make)
            elif host_is_arm:
                command = f'"{qemu}" -cpu max "{original.resolve()}"'
            else:
                # On x86_64, the original binary runs natively.
                continue

            target.write_text(
                "#!/bin/sh\n"
                f"exec {command} \"$@\"\n"
            )
            target.chmod(0o755)
            count += 1

    return count


def write_wrapper(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("#!/bin/sh\n" + content)
    path.chmod(0o755)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        default=str(PROJECT / "android-sdk-overlay"),
        help="Overlay output directory (use a temporary path for testing).",
    )
    parser.add_argument(
        "--force", action="store_true",
        help="Replace an existing overlay only after preserving it as a backup.",
    )
    args = parser.parse_args()

    sdk = find_sdk()
    ndk = sdk / "ndk" / NDK_VERSION
    ndk_prebuilt = ndk / "toolchains/llvm/prebuilt/linux-x86_64"
    output = Path(args.output).expanduser().resolve()
    ndk_out = output / "ndk" / NDK_VERSION

    if output == sdk or sdk in output.parents:
        raise SystemExit("Refusing to create overlay inside the source SDK.")

    qemu = require_tool("qemu-x86_64")
    native_make = require_tool("make")
    clang = require_tool("clang-21")
    clangxx = require_tool("clang++-21")
    linker = shutil.which("ld.lld") or shutil.which("ld.lld-21")
    llvm_ar = require_tool("llvm-ar-21")
    llvm_ranlib = require_tool("llvm-ranlib-21")

    linker = Path(linker).absolute() if linker else None
    if not linker:
        raise SystemExit("Required host linker missing: ld.lld")

    require = [
        ndk / "source.properties",
        ndk_prebuilt / "sysroot",
        ndk_prebuilt / "lib/clang/17/lib/linux/"
        "libclang_rt.builtins-aarch64-android.a",
        sdk / "build-tools" / BUILD_TOOLS_VERSION,
    ]
    for path in require:
        if not path.exists():
            raise SystemExit(f"Required SDK/NDK file missing: {path}")

    # Never follow or replace a symlink supplied as the output.
    raw_output = Path(args.output).expanduser()
    if raw_output.is_symlink():
        raise SystemExit("Refusing symlink output path: " + str(raw_output))

    output = raw_output.resolve()

    if output == PROJECT.resolve():
        raise SystemExit("Refusing to use the project root as the overlay.")

    if output.exists():
        if not args.force:
            raise SystemExit(
                "Overlay already exists. Nothing changed. "
                "Review it, then use --force to preserve it as a backup "
                "before replacement: " + str(output)
            )

        backup = output.with_name(
            output.name + ".backup-" + time.strftime("%Y%m%d_%H%M%S")
        )
        if backup.exists():
            raise SystemExit("Backup destination already exists: " + str(backup))

        output.rename(backup)
        print("EXISTING OVERLAY PRESERVED:", backup)

    output.parent.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=False)

    # Expose SDK components without copying their large contents.
    for name in ("platforms", "platform-tools", "cmdline-tools",
                 "licenses", "tools"):
        source = sdk / name
        if source.exists():
            (output / name).symlink_to(
                source.resolve(), target_is_directory=True
            )

    # Build Tools mirror and ARM-host wrappers.
    bt_src = sdk / "build-tools" / BUILD_TOOLS_VERSION
    bt_dst = output / "build-tools" / BUILD_TOOLS_VERSION
    mirror_tree(bt_src, bt_dst)
    bt_count = add_wrappers(
        bt_src, bt_dst, qemu, native_make
    )

    # NDK mirror and ARM-host wrappers.
    mirror_tree(ndk, ndk_out)
    ndk_count = add_wrappers(
        ndk, ndk_out, qemu, native_make
    )

    # LLVM 21 resource headers plus NDK compiler runtime libraries.
    resource = output / "clang-resource-21"
    resource.mkdir(parents=True)
    clang_resource = Path(clang).parent.parent / "lib/clang/21"
    if not (clang_resource / "include").is_dir():
        raise SystemExit(
            f"Clang 21 resource headers not found: {clang_resource}"
        )
    (resource / "include").symlink_to(
        (clang_resource / "include").resolve(),
        target_is_directory=True,
    )

    bin_dir = ndk_out / "toolchains/llvm/prebuilt/linux-x86_64/bin"
    sysroot = ndk_out / "toolchains/llvm/prebuilt/linux-x86_64/sysroot"
    runtime = (
        ndk_out / "toolchains/llvm/prebuilt/linux-x86_64/"
        "lib/clang/17/lib/linux"
    )

    # Clang 21 expects the Android builtins archive inside its resource dir.
    android_runtime_dir = (
        resource / "lib" / "aarch64-unknown-linux-android31"
    )
    android_runtime_dir.mkdir(parents=True, exist_ok=True)

    builtins_source = runtime / "libclang_rt.builtins-aarch64-android.a"
    if not builtins_source.is_file():
        raise SystemExit(f"NDK builtins archive missing: {builtins_source}")

    builtins_target = android_runtime_dir / "libclang_rt.builtins.a"
    if builtins_target.exists() or builtins_target.is_symlink():
        builtins_target.unlink()
    builtins_target.symlink_to(builtins_source.resolve())

    common = (
        f'--sysroot="{sysroot}" '
        f'-resource-dir="{resource}" '
        f'-L"{runtime}" '
        f'-L"{runtime}/aarch64" '
        f'-fuse-ld="{linker}" '
        '-rtlib=compiler-rt -unwindlib=libunwind '
    )

    write_wrapper(
        bin_dir / "clang",
        f'exec "{clang}" {common}"$@"\n',
    )
    write_wrapper(
        bin_dir / "clang++",
        f'exec "{clangxx}" --driver-mode=g++ {common}-stdlib=libc++ "$@"\n',
    )
    write_wrapper(
        bin_dir / "llvm-ar",
        f'exec "{llvm_ar}" "$@"\n',
    )
    write_wrapper(
        bin_dir / "llvm-ranlib",
        f'exec "{llvm_ranlib}" "$@"\n',
    )
    write_wrapper(
        bin_dir / "ld.lld",
        f'exec "{linker}" "$@"\n',
    )

    print("RTK portable SDK overlay generated.")
    print(f"Host architecture : {platform.machine()}")
    print(f"SDK source        : {sdk}")
    print(f"Overlay output    : {output}")
    print(f"NDK version       : {NDK_VERSION}")
    print(f"Build Tools       : {BUILD_TOOLS_VERSION}")
    print(f"Build Tools wraps : {bt_count}")
    print(f"NDK wraps         : {ndk_count}")
    print("Clang 21 wrappers : installed")
    print("LLVM 21 wrappers  : installed")
    print("Source SDK/NDK    : unchanged")


if __name__ == "__main__":
    main()

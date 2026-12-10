#!/usr/bin/env python3
"""Build and package the Crosy desktop app.

  python3 tools/crosy/package_desktop.py windows --arch amd64 --version 1.0.0
      Cross-compiles on any OS (CGO off). Produces dist/crosy/Crosy-<v>-windows-<arch>-setup.exe
      (needs makensis) and Crosy-<v>-windows-<arch>-portable.zip.

  python3 tools/crosy/package_desktop.py macos --arch arm64 --version 1.0.0
      Must run on macOS (the UI uses Cocoa through cgo). Produces Crosy.app,
      ad-hoc signed, inside dist/crosy/Crosy-<v>-macos-<arch>.dmg.

Builds have no update feed: Crosy never downloads upstream UniClipboard updates.
"""

from __future__ import annotations

import argparse
import json
import os
import plistlib
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ICONS = ROOT / "app/desktop/internal/appicons"
OUT = ROOT / "dist/crosy"
APP_NAME = "Crosy"
APP_ID = "app.crosy.desktop"


def run(cmd, **kw):
    print("+", " ".join(str(c) for c in cmd), flush=True)
    subprocess.run([str(c) for c in cmd], check=True, cwd=ROOT, **kw)


def source_sha() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except subprocess.CalledProcessError:
        return "unknown"


def ldflags(version: str, desktop: bool, goos: str) -> str:
    flags = [
        "-s", "-w",
        f"-X github.com/uniclipboard/unic/internal/releaseinfo.Version={version}",
        "-X github.com/uniclipboard/unic/internal/releaseinfo.BuildNumber=1",
        f"-X github.com/uniclipboard/unic/internal/releaseinfo.Source={source_sha()}",
        f"-X github.com/uniclipboard/unic/internal/observability.ProductVersion={version}",
    ]
    if desktop:
        flags += [
            f"-X main.desktopAppName={APP_NAME}",
            "-X github.com/egoist/mygo.production=1",
        ]
        if goos != "darwin":
            flags.append(f"-X github.com/egoist/mygo.packageIdentifier={APP_NAME}")
        if goos == "windows":
            flags.append("-H windowsgui")
    return " ".join(flags)


def go_build(goos: str, arch: str, version: str, out: Path, cgo: bool) -> None:
    env = dict(os.environ, GOOS=goos, GOARCH=arch, CGO_ENABLED="1" if cgo else "0")
    suffix = ".exe" if goos == "windows" else ""
    for name, pkg, desktop in (
        ("unic", "./app/service/cmd/unic", False),
        ("unicd", "./app/service/cmd/unicd", False),
        ("unic-desktop", "./app/desktop/cmd/unic-desktop", True),
    ):
        run(
            ["go", "build", "-trimpath", "-buildvcs=false",
             "-ldflags", ldflags(version, desktop, goos),
             "-o", out / (name + suffix), pkg],
            env=env,
        )


def windows(args) -> None:
    base = f"{APP_NAME}-{args.version}-windows-{args.arch}"
    payload = OUT / "stage" / base
    shutil.rmtree(payload, ignore_errors=True)
    payload.mkdir(parents=True)
    go_build("windows", args.arch, args.version, payload, cgo=False)
    shutil.copyfile(ICONS / "icon.ico", payload / "icon.ico")
    shutil.copyfile(ROOT / "LICENSE", payload / "LICENSE")
    (payload / "uniclip.cmd").write_bytes(b'@echo off\r\n"%~dp0unic.exe" %*\r\nexit /b %errorlevel%\r\n')
    (payload / "installation.json").write_text(
        json.dumps({"schema": 1, "application_id": APP_ID, "target": f"windows-{args.arch}"}) + "\n"
    )
    (payload / ".mygo-files").write_text("".join(p.name + "\n" for p in sorted(payload.iterdir())))

    portable = OUT / f"{base}-portable.zip"
    with zipfile.ZipFile(portable, "w", zipfile.ZIP_DEFLATED) as z:
        for path in sorted(payload.iterdir()):
            z.write(path, f"Crosy/{path.name}")
        z.writestr("Crosy/portable.dat", "")
        z.writestr(
            "Crosy/README.txt",
            "Crosy portable: run unic-desktop.exe. Data is stored in data\\ next to the programs.\r\n",
        )
    print("wrote", portable.relative_to(ROOT))

    makensis = shutil.which("makensis")
    if not makensis:
        print("makensis not found: skipped setup.exe", file=sys.stderr)
        return
    setup = OUT / f"{base}-setup.exe"
    script = (
        (ROOT / "packaging/crosy/installer.nsi").read_text(encoding="utf-8")
        .replace("@PAYLOAD@/", payload.as_posix() + "/")
        .replace("@OUTPUT@", str(setup))
        .replace("@VERSION@", args.version)
    )
    nsi = OUT / "stage" / f"{base}.nsi"
    nsi.write_text(script, encoding="utf-8")
    run([makensis, "-V2", "-INPUTCHARSET", "UTF8", nsi])
    print("wrote", setup.relative_to(ROOT))


def macos(args) -> None:
    if sys.platform != "darwin":
        sys.exit("macOS packages must be built on macOS")
    base = f"{APP_NAME}-{args.version}-macos-{args.arch}"
    stage = OUT / "stage" / base
    shutil.rmtree(stage, ignore_errors=True)
    app = stage / f"{APP_NAME}.app"
    macos_dir = app / "Contents/MacOS"
    resources = app / "Contents/Resources"
    macos_dir.mkdir(parents=True)
    resources.mkdir(parents=True)
    go_build("darwin", args.arch, args.version, macos_dir, cgo=True)
    shutil.copyfile(ICONS / "icon.icns", resources / "icon.icns")
    shutil.copyfile(ROOT / "LICENSE", resources / "LICENSE")
    info = {
        "CFBundleIconFile": "icon.icns",
        "CFBundleIdentifier": APP_ID,
        "CFBundleName": APP_NAME,
        "CFBundleDisplayName": APP_NAME,
        "CFBundleExecutable": "unic-desktop",
        "CFBundlePackageType": "APPL",
        "CFBundleShortVersionString": args.version,
        "CFBundleVersion": "1",
        "LSMinimumSystemVersion": "13.0",
        "LSUIElement": True,
        "NSHighResolutionCapable": True,
        "NSBonjourServices": ["_unic._udp"],
        "NSLocalNetworkUsageDescription": "Crosy discovers your devices and syncs clipboard content over your local network.",
        "NSPrincipalClass": "NSApplication",
    }
    (app / "Contents/Info.plist").write_bytes(plistlib.dumps(info))
    # Ad-hoc signature: required for Apple Silicon. Not notarized, so Gatekeeper
    # asks the user to allow it once (see CROSY.md).
    run(["codesign", "--force", "--deep", "--sign", "-", app])
    run(["codesign", "--verify", "--deep", "--strict", app])

    dmg_root = stage / "dmg"
    dmg_root.mkdir()
    shutil.copytree(app, dmg_root / app.name, symlinks=True)
    (dmg_root / "Applications").symlink_to("/Applications")
    dmg = OUT / f"{base}.dmg"
    dmg.unlink(missing_ok=True)
    run(["hdiutil", "create", "-volname", APP_NAME, "-srcfolder", dmg_root, "-ov", "-format", "UDZO", dmg])
    print("wrote", dmg.relative_to(ROOT))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="platform", required=True)
    for name in ("windows", "macos"):
        p = sub.add_parser(name)
        p.add_argument("--arch", default="amd64" if name == "windows" else "arm64", choices=["amd64", "arm64"])
        p.add_argument("--version", default="1.0.0")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    {"windows": windows, "macos": macos}[args.platform](args)


if __name__ == "__main__":
    main()

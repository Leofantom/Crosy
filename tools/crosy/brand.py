#!/usr/bin/env python3
"""Generate every Crosy app icon from the artwork in branding/.

Inputs (branding/):
  crosy-icon.png       round app icon (gradient disc with white symbol)
  crosy-symbol.png     gradient symbol on a transparent background
  crosy-logo-full.png  wordmark, used by docs only

Run from the repository root:  python3 tools/crosy/brand.py
Requires Pillow. Re-run after replacing any file in branding/, then commit
the regenerated assets. Windows .syso resources need llvm-rc and llvm-cvtres.
"""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BRAND = ROOT / "branding"
DESKTOP_ICONS = ROOT / "app/desktop/internal/appicons"
DESKTOP_CMD = ROOT / "app/desktop/cmd/unic-desktop"
EXPO_ASSETS = ROOT / "app/expo/assets"

# Gradient sampled from crosy-icon.png: green at the top right, blue at the bottom left.
GREEN = (84, 216, 162)
BLUE = (87, 166, 219)


def load(name: str) -> Image.Image:
    return Image.open(BRAND / name).convert("RGBA")


def fit(image: Image.Image, box: int) -> Image.Image:
    """Scale image so its longest side equals box, keeping aspect ratio."""
    image = image.crop(image.getbbox())
    scale = box / max(image.size)
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    return image.resize(size, Image.LANCZOS)


def centered(image: Image.Image, canvas: int, box: int, background=None) -> Image.Image:
    out = Image.new("RGBA", (canvas, canvas), (0, 0, 0, 0))
    if background is not None:
        out = background.copy()
    art = fit(image, box)
    out.alpha_composite(art, ((canvas - art.width) // 2, (canvas - art.height) // 2))
    return out


def gradient(size: int) -> Image.Image:
    """Square diagonal gradient matching the icon: top right green, bottom left blue."""
    small = 256
    img = Image.new("RGBA", (small, small))
    px = img.load()
    for y in range(small):
        for x in range(small):
            # Project onto the axis from the top-right corner to the bottom-left corner.
            t = ((small - 1 - x) + y) / (2 * (small - 1))
            px[x, y] = tuple(round(g + (b - g) * t) for g, b in zip(GREEN, BLUE)) + (255,)
    return img.resize((size, size), Image.BICUBIC)


def white(image: Image.Image) -> Image.Image:
    """Same silhouette, filled white."""
    alpha = image.getchannel("A")
    out = Image.new("RGBA", image.size, (255, 255, 255, 0))
    out.putalpha(alpha)
    return out


def save(image: Image.Image, path: Path, mode: str = "RGBA") -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    image.convert(mode).save(path, optimize=True)
    print("wrote", path.relative_to(ROOT))


def desktop(icon: Image.Image, symbol: Image.Image) -> None:
    master = centered(icon, 1024, 1024)
    save(master.resize((512, 512), Image.LANCZOS), DESKTOP_ICONS / "icon.png")
    save(master.resize((256, 256), Image.LANCZOS), DESKTOP_ICONS / "icon-windows.png")
    save(master.resize((48, 48), Image.LANCZOS), DESKTOP_ICONS / "icon-linux-48.png")

    # macOS: Apple's grid keeps artwork inside an 824 px area of the 1024 px canvas.
    mac = centered(icon, 1024, 824)
    save(mac.resize((512, 512), Image.LANCZOS), DESKTOP_ICONS / "icon-macos.png")
    icns = DESKTOP_ICONS / "icon.icns"
    mac.save(icns, sizes=[(16, 16), (32, 32), (64, 64), (128, 128), (256, 256), (512, 512), (1024, 1024)])
    print("wrote", icns.relative_to(ROOT))

    ico = DESKTOP_ICONS / "icon.ico"
    master.save(
        ico,
        sizes=[(s, s) for s in (16, 20, 24, 30, 32, 36, 40, 48, 60, 64, 72, 80, 96, 128, 256)],
    )
    print("wrote", ico.relative_to(ROOT))

    # Tray: the default style ("cat") now shows the Crosy symbol.
    tray = centered(symbol, 64, 60)
    save(tray, DESKTOP_ICONS / "tray-cat@2x.png")

    linux_svg = DESKTOP_ICONS / "icon-linux.svg"
    import base64
    import io

    buf = io.BytesIO()
    master.resize((512, 512), Image.LANCZOS).save(buf, format="PNG", optimize=True)
    data = base64.b64encode(buf.getvalue()).decode()
    linux_svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
        'width="128" height="128" viewBox="0 0 128 128">\n'
        f'  <image width="128" height="128" xlink:href="data:image/png;base64,{data}"/>\n'
        "</svg>\n"
    )
    print("wrote", linux_svg.relative_to(ROOT))


def windows_resources() -> None:
    """Embed the ICO and version strings into both Windows executables.

    Uses LLVM's resource compiler (llvm-rc) and converter (llvm-cvtres), which
    produce a COFF object that the Go linker picks up as a .syso file.
    """
    rc = """1 ICON "{icon}"

1 VERSIONINFO
FILEVERSION 1,0,0,0
PRODUCTVERSION 1,0,0,0
FILEOS 0x40004
FILETYPE 0x1
BEGIN
  BLOCK "StringFileInfo"
  BEGIN
    BLOCK "040904B0"
    BEGIN
      VALUE "CompanyName", "Crosy\\0"
      VALUE "FileDescription", "Crosy\\0"
      VALUE "FileVersion", "1.0.0.0\\0"
      VALUE "InternalName", "unic-desktop\\0"
      VALUE "LegalCopyright", "Crosy and UniClipboard contributors, AGPL-3.0\\0"
      VALUE "OriginalFilename", "unic-desktop.exe\\0"
      VALUE "ProductName", "Crosy\\0"
      VALUE "ProductVersion", "1.0.0.0\\0"
    END
  END
  BLOCK "VarFileInfo"
  BEGIN
    VALUE "Translation", 0x409, 1200
  END
END
""".format(icon=(DESKTOP_ICONS / "icon.ico").as_posix())
    with tempfile.TemporaryDirectory() as work:
        script = Path(work) / "icon.rc"
        script.write_text(rc)
        res = Path(work) / "icon.res"
        subprocess.run(["llvm-rc", "/fo", str(res), str(script)], check=True)
        for arch, machine in (("amd64", "x64"), ("arm64", "arm64")):
            target = DESKTOP_CMD / f"icon_windows_{arch}.syso"
            subprocess.run(
                ["llvm-cvtres", f"/machine:{machine}", f"/out:{target}", str(res)],
                check=True,
            )
            print("wrote", target.relative_to(ROOT))


def mobile(icon: Image.Image, symbol: Image.Image) -> None:
    mark = white(symbol)

    # iOS and the legacy Android launcher need an opaque square; iOS rounds the corners itself.
    ios = gradient(1024)
    ios = centered(mark, 1024, 600, background=ios)
    save(ios, EXPO_ASSETS / "icon.png", mode="RGB")

    # Android adaptive icon: 432 px canvas (108 dp at 4x); keep the mark inside the 66% safe zone.
    save(gradient(432), EXPO_ASSETS / "adaptive-icon-bg.png", mode="RGB")
    save(centered(mark, 432, 230), EXPO_ASSETS / "adaptive-icon.png")
    save(centered(mark, 432, 230), EXPO_ASSETS / "adaptive-icon-mono.png")

    # Android 12+ splash: 288 dp canvas, artwork inside the 160 dp circle; xxxhdpi = 4x.
    splash = centered(symbol, 1152, 440)
    save(splash, EXPO_ASSETS / "android-splash/splashscreen_logo.png")
    save(splash, EXPO_ASSETS / "android-splash/splashscreen_logo_dark.png")


def main() -> None:
    icon = load("crosy-icon.png")
    symbol = load("crosy-symbol.png")
    desktop(icon, symbol)
    mobile(icon, symbol)
    windows_resources()


if __name__ == "__main__":
    main()

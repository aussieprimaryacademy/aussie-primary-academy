#!/usr/bin/env python3
"""Compress the favicon and homepage subject images in place.

Favicon: resized to 192x192 (was 1254x1254, ~900 KB).
Homepage images: resized to 800px wide and palette-quantised
(were 1376x768, ~1.2 MB each). Filenames and formats do not change,
so no links break. Files already small enough are left untouched,
which keeps the workflow from looping on its own commit.
"""
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent


def save_if_smaller(image: Image.Image, path: Path) -> None:
    tmp = path.with_suffix(".tmp.png")
    image.save(tmp, optimize=True)
    if tmp.stat().st_size < path.stat().st_size:
        print(f"{path.relative_to(ROOT)}: {path.stat().st_size // 1024} KB -> {tmp.stat().st_size // 1024} KB")
        tmp.replace(path)
    else:
        tmp.unlink()
        print(f"{path.relative_to(ROOT)}: already optimised ({path.stat().st_size // 1024} KB)")


def main() -> None:
    favicon = ROOT / "favicon.png"
    if favicon.is_file():
        with Image.open(favicon) as image:
            if max(image.size) > 192:
                resized = image.convert("RGBA").resize((192, 192), Image.LANCZOS)
                save_if_smaller(resized, favicon)
            else:
                print(f"favicon.png: already small {image.size}")
    for path in sorted((ROOT / "assets" / "images" / "home").glob("*.png")):
        with Image.open(path) as image:
            if image.width <= 800:
                print(f"{path.relative_to(ROOT)}: already {image.width}px wide")
                continue
            resized = image.convert("RGB")
            resized.thumbnail((800, 800), Image.LANCZOS)
            quantised = resized.quantize(colors=256, method=Image.MEDIANCUT)
            save_if_smaller(quantised, path)


if __name__ == "__main__":
    main()

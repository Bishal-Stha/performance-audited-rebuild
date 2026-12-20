#!/usr/bin/env python3
"""Generate clean, self-authored sample PNG assets for the baseline site.

Creates deliberately oversized, uncompressed high-detail PNGs with realistic
lighting gradients, stylized coffee-shop compositions, and subtle photographic
grain so PNG vs. resized WebP savings reflect real-world photo optimization.
No external copyrighted imagery is used.
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "baseline" / "public" / "images"


def make_gradient(size: tuple[int, int], top_rgb: tuple[int, int, int], bottom_rgb: tuple[int, int, int]) -> Image.Image:
    w, h = size
    img = Image.new("RGB", (w, h))
    draw = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(h - 1, 1)
        r = int(top_rgb[0] * (1 - t) + bottom_rgb[0] * t)
        g = int(top_rgb[1] * (1 - t) + bottom_rgb[1] * t)
        b = int(top_rgb[2] * (1 - t) + bottom_rgb[2] * t)
        draw.line([(0, y), (w, y)], fill=(r, g, b))
    return img


def add_bokeh(img: Image.Image, seed: int, count: int, palette: list[tuple[int, int, int, int]]) -> Image.Image:
    rng = random.Random(seed)
    overlay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)
    w, h = img.size
    for _ in range(count):
        cx = rng.randint(0, w)
        cy = rng.randint(0, h)
        radius = rng.randint(int(min(w, h) * 0.04), int(min(w, h) * 0.16))
        color = rng.choice(palette)
        draw.ellipse([cx - radius, cy - radius, cx + radius, cy + radius], fill=color)
    overlay = overlay.filter(ImageFilter.GaussianBlur(radius=18))
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def add_photo_grain(img: Image.Image, seed: int, strength: int = 4) -> Image.Image:
    """Add subtle luminance grain approximating camera sensor texture."""
    rng = random.Random(seed)
    w, h = img.size
    tile_w, tile_h = 128, 128
    vals = [max(0, min(255, 128 + rng.randint(-strength, strength))) for _ in range(tile_w * tile_h)]
    rgb_bytes = bytes(v for v in vals for _ in range(3))
    grain_tile = Image.frombytes("RGB", (tile_w, tile_h), rgb_bytes)
    canvas = Image.new("RGB", (w, h))
    for ty in range(0, h, tile_h):
        for tx in range(0, w, tile_w):
            canvas.paste(grain_tile, (tx, ty))
    return Image.blend(img, canvas, 0.06)


def draw_steam_ribbons(draw: ImageDraw.ImageDraw, cx: int, base_y: int, height: int, count: int, color: tuple[int, int, int, int]) -> None:
    for i in range(count):
        offset = (i - (count - 1) / 2) * 34
        pts = []
        for step in range(24):
            t = step / 23
            x = cx + offset + math.sin(t * math.pi * 2.5 + i * 1.1) * (14 + t * 16)
            y = base_y - t * height
            pts.append((x, y))
        draw.line(pts, fill=color, width=max(4, int(14 * (1 - 0.3))))


def save_unoptimized_png(img: Image.Image, path: Path) -> None:
    # Default PNG export (no resizing, no modern WebP conversion, no lossy palette).
    path.parent.mkdir(parents=True, exist_ok=True)
    img.save(path, format="PNG", optimize=False, compress_level=6)


def generate_hero() -> Path:
    w, h = 1600, 1000
    img = make_gradient((w, h), (38, 25, 19), (122, 74, 42))
    img = add_bokeh(img, 101, 26, [(240, 190, 120, 48), (195, 120, 62, 56), (255, 224, 178, 34), (92, 52, 30, 64)])
    rgba = img.convert("RGBA")
    draw = ImageDraw.Draw(rgba)

    # Wooden counter surface
    draw.polygon([(0, 690), (w, 640), (w, h), (0, h)], fill=(62, 38, 24, 240))
    for i in range(18):
        y = 670 + i * 20
        draw.line([(0, y), (w, y - 16)], fill=(45, 27, 17, 70), width=3)

    # Saucer and ceramic cup
    cx, cy = 1040, 680
    draw.ellipse([cx - 210, cy + 40, cx + 210, cy + 128], fill=(226, 214, 198, 255))
    draw.ellipse([cx - 170, cy + 52, cx + 170, cy + 114], fill=(198, 184, 166, 255))
    # Cup handle
    draw.arc([cx + 95, cy - 110, cx + 225, cy + 35], start=250, end=105, fill=(238, 228, 214, 255), width=26)
    # Cup body
    draw.rounded_rectangle([cx - 140, cy - 140, cx + 140, cy + 88], radius=58, fill=(244, 236, 224, 255))
    draw.ellipse([cx - 140, cy - 176, cx + 140, cy - 98], fill=(226, 216, 200, 255))
    # Espresso surface + latte art heart
    draw.ellipse([cx - 120, cy - 164, cx + 120, cy - 108], fill=(82, 46, 26, 255))
    draw.ellipse([cx - 46, cy - 154, cx - 2, cy - 126], fill=(240, 226, 204, 220))
    draw.ellipse([cx + 2, cy - 154, cx + 46, cy - 126], fill=(240, 226, 204, 220))
    draw.polygon([(cx - 44, cy - 134), (cx + 44, cy - 134), (cx, cy - 114)], fill=(240, 226, 204, 220))

    steam_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(steam_layer)
    draw_steam_ribbons(sdraw, cx, cy - 180, 280, 4, (255, 245, 232, 72))
    steam_layer = steam_layer.filter(ImageFilter.GaussianBlur(radius=9))
    rgba = Image.alpha_composite(rgba, steam_layer)

    out = add_photo_grain(rgba.convert("RGB"), 102, strength=8)
    path = OUT_DIR / "hero-roastery.png"
    save_unoptimized_png(out, path)
    return path


def generate_pourover() -> Path:
    w, h = 1200, 800
    img = make_gradient((w, h), (235, 224, 206), (168, 134, 102))
    img = add_bokeh(img, 201, 20, [(255, 248, 235, 58), (190, 146, 106, 46), (120, 82, 54, 42)])
    rgba = img.convert("RGBA")
    draw = ImageDraw.Draw(rgba)

    # Table plane
    draw.rectangle([0, 560, w, h], fill=(104, 72, 48, 235))
    # Carafe
    draw.polygon([(460, 390), (740, 390), (800, 620), (400, 620)], fill=(245, 248, 250, 155))
    draw.polygon([(428, 495), (772, 495), (796, 616), (404, 616)], fill=(96, 48, 24, 230))
    # Dripper cone
    draw.polygon([(440, 200), (760, 200), (650, 390), (550, 390)], fill=(242, 236, 228, 255))
    draw.ellipse([440, 178, 760, 222], fill=(214, 204, 190, 255))
    draw.ellipse([462, 186, 738, 214], fill=(116, 68, 38, 255))
    # Gooseneck kettle stream
    draw.line([(290, 120), (430, 165), (565, 200)], fill=(54, 58, 62, 255), width=22)
    draw.line([(570, 206), (590, 315)], fill=(198, 210, 218, 200), width=7)

    out = add_photo_grain(rgba.convert("RGB"), 202, strength=8)
    path = OUT_DIR / "gallery-pourover.png"
    save_unoptimized_png(out, path)
    return path


def generate_beans() -> Path:
    w, h = 1200, 800
    img = make_gradient((w, h), (76, 48, 32), (34, 20, 13))
    img = add_bokeh(img, 301, 16, [(168, 108, 62, 44), (112, 68, 38, 52)])
    rgba = img.convert("RGBA")
    draw = ImageDraw.Draw(rgba)

    rng = random.Random(303)
    for _ in range(135):
        bx = rng.randint(40, w - 40)
        by = rng.randint(40, h - 40)
        rx = rng.randint(24, 38)
        ry = rng.randint(17, 26)
        tone = rng.randint(-18, 22)
        base = (max(30, 96 + tone), max(18, 58 + tone // 2), max(12, 34 + tone // 3), 245)
        shadow = (22, 12, 8, 140)
        draw.ellipse([bx - rx + 4, by - ry + 6, bx + rx + 4, by + ry + 6], fill=shadow)
        draw.ellipse([bx - rx, by - ry, bx + rx, by + ry], fill=base)
        draw.arc([bx - rx + 6, by - ry + 5, bx + rx - 6, by + ry - 5], start=20, end=165, fill=(40, 22, 13, 220), width=3)

    out = add_photo_grain(rgba.convert("RGB"), 302, strength=8)
    path = OUT_DIR / "gallery-beans.png"
    save_unoptimized_png(out, path)
    return path


def generate_interior() -> Path:
    w, h = 1200, 800
    img = make_gradient((w, h), (222, 204, 180), (146, 114, 86))
    img = add_bokeh(img, 401, 22, [(255, 232, 184, 52), (186, 144, 102, 42)])
    rgba = img.convert("RGBA")
    draw = ImageDraw.Draw(rgba)

    # Tall windows casting warm daylight
    for wx in (110, 440, 770):
        draw.rounded_rectangle([wx, 90, wx + 250, 460], radius=16, fill=(248, 240, 224, 210), outline=(88, 62, 42, 240), width=14)
        draw.line([(wx + 125, 90), (wx + 125, 460)], fill=(88, 62, 42, 220), width=8)
        draw.line([(wx, 275), (wx + 250, 275)], fill=(88, 62, 42, 220), width=8)

    # Pendant lamps
    for lx in (280, 600, 920):
        draw.line([(lx, 0), (lx, 180)], fill=(42, 34, 28, 240), width=5)
        draw.polygon([(lx - 42, 226), (lx + 42, 226), (lx + 18, 176), (lx - 18, 176)], fill=(64, 52, 42, 255))
        draw.ellipse([lx - 22, 216, lx + 22, 238], fill=(255, 228, 168, 240))

    # Espresso bar & seating
    draw.rectangle([0, 520, w, 680], fill=(92, 62, 38, 255))
    draw.rectangle([0, 680, w, h], fill=(138, 104, 72, 255))
    for sx in (180, 390, 600, 810, 1020):
        draw.rounded_rectangle([sx - 42, 620, sx + 42, 646], radius=10, fill=(58, 42, 30, 255))
        draw.rectangle([sx - 10, 646, sx + 10, 745], fill=(42, 32, 26, 255))

    out = add_photo_grain(rgba.convert("RGB"), 402, strength=8)
    path = OUT_DIR / "gallery-interior.png"
    save_unoptimized_png(out, path)
    return path


def main() -> None:
    generators = [generate_hero, generate_pourover, generate_beans, generate_interior]
    total = 0
    for fn in generators:
        path = fn()
        size = path.stat().st_size
        total += size
        with Image.open(path) as im:
            print(f"Generated {path.relative_to(ROOT)}  {im.size[0]}x{im.size[1]}  {size / 1024:.1f} KB")
    print(f"Total baseline PNG size: {total / 1024:.1f} KB ({total / (1024 * 1024):.2f} MB)")


if __name__ == "__main__":
    main()

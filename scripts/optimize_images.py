#!/usr/bin/env python3
"""Resize baseline PNGs to display-matched responsive WebP variants via Pillow.

Outputs responsive images into optimized/public/images/:
  - hero-roastery:    640w, 1200w (WebP, quality=82, method=6)
  - gallery-*:        480w,  800w (WebP, quality=80, method=6)
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_DIR = ROOT / "baseline" / "public" / "images"
OUT_DIR = ROOT / "optimized" / "public" / "images"

RESPONSIVE_TARGETS: dict[str, tuple[list[int], int]] = {
    "hero-roastery.png": ([640, 1200], 82),
    "gallery-pourover.png": ([480, 800], 80),
    "gallery-beans.png": ([480, 800], 80),
    "gallery-interior.png": ([480, 800], 80),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Remove any stale files in OUT_DIR before writing fresh outputs
    for stale in OUT_DIR.glob("*.webp"):
        stale.unlink()

    baseline_total = 0
    optimized_total = 0

    for filename, (widths, quality) in RESPONSIVE_TARGETS.items():
        src_path = SRC_DIR / filename
        if not src_path.exists():
            raise FileNotFoundError(f"Missing baseline asset: {src_path}")
        src_size = src_path.stat().st_size
        baseline_total += src_size
        stem = src_path.stem

        with Image.open(src_path) as im:
            im = im.convert("RGB")
            orig_w, orig_h = im.size
            print(f"{filename} ({orig_w}x{orig_h}, {src_size / 1024:.1f} KB)")
            for target_w in widths:
                target_h = round(orig_h * (target_w / orig_w))
                resized = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
                out_path = OUT_DIR / f"{stem}-{target_w}w.webp"
                resized.save(out_path, format="WEBP", quality=quality, method=6)
                out_size = out_path.stat().st_size
                optimized_total += out_size
                print(
                    f"  -> {out_path.name} ({target_w}x{target_h}, {out_size / 1024:.1f} KB, "
                    f"{(out_size - src_size) / src_size * 100:+.1f}% vs source)"
                )

    reduction = (optimized_total - baseline_total) / baseline_total * 100
    print("")
    print(f"Baseline PNG total:            {baseline_total / 1024:.1f} KB")
    print(f"Optimized WebP total (all 8):  {optimized_total / 1024:.1f} KB ({reduction:+.1f}%)")


if __name__ == "__main__":
    main()

# Performance-Audited Rebuild

A before/after performance and accessibility case study built on a self-authored sample local-business landing page (**Cedar & Steam Roasters** — fictional sample brand, all images generated locally via Pillow).

## Current progress

- `scripts/generate_assets.py` generates four sample PNGs (`baseline/public/images/`, **1,542.5 KB** total).
- `baseline/` contains the unoptimized React + Vite site and `scripts/audit.py` captured baseline metrics into `results/`.
- `scripts/optimize_images.py` resizes every baseline PNG to display-matched responsive WebP variants into `optimized/public/images/`:
  - `hero-roastery`: `640w` (5.1 KB), `1200w` (11.4 KB)
  - `gallery-pourover`: `480w` (2.5 KB), `800w` (4.8 KB)
  - `gallery-beans`: `480w` (9.9 KB), `800w` (20.2 KB)
  - `gallery-interior`: `480w` (3.6 KB), `800w` (5.7 KB)
  - Combined WebP total (all 8 files): **63.0 KB** (**-95.9%** vs 1,542.5 KB baseline PNGs).

Next: rebuilt `optimized/` Vite app (CLS fix, code-split, dead JS removed, a11y & contrast fixes), full before/after audit, and CI workflow.

# Performance-Audited Rebuild

A before/after performance and accessibility case study built on a self-authored sample local-business landing page (**Cedar & Steam Roasters** — fictional sample brand, all images generated locally via Pillow).

## Current progress

- `scripts/generate_assets.py` generates four high-resolution sample PNGs (`baseline/public/images/`, ~1.51 MB total).
- `baseline/` contains the intentionally unoptimized React + Vite site:
  - Oversized uncompressed PNG hero and gallery images (no WebP, no responsive sizes)
  - Missing `width` and `height` attributes on images (CLS risk)
  - Render-blocking external Google Fonts stylesheet
  - Eager loading on all below-the-fold images
  - Unused/deprecated `legacyAnalytics.js` lookup module bundled into the main chunk
  - Eagerly bundled below-the-fold `TastingPlanner` widget
  - Accessibility defects: non-semantic `<div>` layout wrappers, missing gallery `alt` text, placeholder-only form inputs without `<label>`, weak color contrast, small tap targets, and suppressed focus outlines.

Audit script, optimized WebP assets, rebuilt `optimized/` app, and measured comparison numbers coming next.

# Performance-Audited Rebuild

A before/after performance and accessibility case study built on a self-authored sample local-business landing page (**Cedar & Steam Roasters** — fictional sample brand, all images generated locally via Pillow).

## Current progress

- `scripts/generate_assets.py` generates four high-res sample PNGs (`baseline/public/images/`, **1,542.5 KB** total).
- `baseline/` contains the deliberately unoptimized React + Vite site.
- `scripts/optimize_images.py` outputs eight responsive WebP variants into `optimized/public/images/` (**63.0 KB** total, **-95.9%**).
- `optimized/` rebuilds the same landing page with responsive `srcSet`/`sizes`, explicit image dimensions, `fetchPriority="high"` on the hero, `loading="lazy"` below the fold, system font stack (zero render-blocking external fonts), removed `legacyAnalytics.js`, `React.lazy` + `Suspense` splitting of `TastingPlanner`, semantic landmarks, `<label htmlFor>` associations, ≥44px tap targets, `:focus-visible` outlines, and WCAG AA+ color contrast.

Next: update audit report to include hero `fetchPriority` check, add GitHub Actions CI workflow, run full comparison, and publish final numbers in this README.

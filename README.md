# Performance-Audited Rebuild

A before/after performance and accessibility case study built on a self-authored sample local-business landing page (**Cedar & Steam Roasters** — fictional sample brand, all images generated locally via Pillow).

## Baseline audit captured

`scripts/audit.py` builds `baseline/` and records exact `dist/` weights plus static CLS, accessibility, and WCAG 2.1 contrast checks into `results/audit_comparison.json` and `results/audit_comparison.txt`.

Key baseline findings:
- Total `dist/` weight: **1,695.57 KB** (images: **1,542.53 KB** PNG)
- Initial entry JS: **148.09 KB** raw (**47.95 KB** gzip), 0 async chunks
- Render-blocking external stylesheets: **1** (Google Fonts)
- `<img>` tags with explicit `width`/`height`: **0/2**, `loading="lazy"`: **0/2**, meaningful `alt`: **0/2**, `srcSet`: **0/2**
- Semantic landmarks (`header`, `nav`, `main`, `footer`): **0/4**
- Form inputs with `<label htmlFor>`: **0/3**
- Contrast pairs passing WCAG AA (≥4.5:1): **1/6**
- Minimum button tap target: **28 px**; `:focus-visible` rule: missing

Next: Pillow WebP image optimization (`scripts/optimize_images.py`), rebuilt `optimized/` site, full before/after comparison, and CI workflow.

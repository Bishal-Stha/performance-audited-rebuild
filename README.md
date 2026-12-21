# Performance-Audited Rebuild

Live demo: https://optimized-liard.vercel.app

A before/after performance and accessibility case study built on a self-authored sample local-business landing page (**Cedar & Steam Roasters** — fictional sample brand; all images are generated locally with Pillow so rights are clean).

Both apps keep the same content, sections, and visual layout:
- `baseline/` — deliberately unoptimized React + Vite build
- `optimized/` — rebuilt React + Vite app with real measured fixes
- `scripts/generate_assets.py` — generates the four baseline PNGs
- `scripts/optimize_images.py` — resizes and converts PNGs to responsive WebP
- `scripts/audit.py` — builds both apps and writes `results/audit_comparison.json` and `results/audit_comparison.txt`

## Before / After Results

All byte sizes are measured on production `dist/` outputs (`1 KB = 1,024 bytes`). Full raw output is in `results/audit_comparison.txt` and `results/audit_comparison.json`.

| Metric | Baseline | Optimized | Change |
|---|---:|---:|---:|
| Total `dist/` weight (KB) | 1,695.57 | 219.46 | **-87.1%** |
| Image `dist/` total (KB) | 1,542.53 | 63.04 | **-95.9%** |
| Image desktop transfer est. (KB) | 1,542.53 | 42.02 | **-97.3%** |
| Initial entry JS raw (KB) | 148.09 | 147.41 | -0.5% |
| Initial entry JS gzip (KB) | 47.95 | 47.53 | -0.9% |
| Total JS raw (KB) | 148.09 | 150.47 | +1.6% |
| Total JS gzip (KB) | 47.95 | 48.82 | +1.8% |
| CSS raw (KB) | 4.35 | 5.33 | +22.5% |
| CSS gzip (KB) | 1.33 | 1.58 | +18.8% |
| Async JS chunks | 0 | 1 | split |
| External blocking stylesheets | 1 | 0 | **-100.0%** |
| `dist/` file count | 7 | 12 | +71.4% |

### Static CLS, Accessibility & Contrast Checks

| Check | Baseline | Optimized |
|---|---:|---:|
| `<img>` tags with meaningful `alt` | 0/2 | **2/2** |
| `<img>` tags with explicit `width` + `height` | 0/2 | **2/2** |
| `<img>` tags with `loading="lazy"` (below fold) | 0/2 | **1/2** |
| `<img>` tags with `fetchPriority="high"` (hero) | 0/2 | **1/2** |
| `<img>` tags with responsive `srcSet` | 0/2 | **2/2** |
| Semantic landmarks (`header`, `nav`, `main`, `footer`) | 0/4 | **4/4** |
| Form inputs with matching `<label htmlFor>` | 0/3 | **3/3** |
| Contrast pairs passing WCAG AA (≥4.5:1) | 1/6 | **6/6** |
| Minimum button tap target | 28 px | **44 px** |
| Visible `:focus-visible` outline | No | **Yes** |
| Dead `legacyAnalytics.js` module present | Yes | **No** |
| Uses `React.lazy` + `Suspense` | No | **Yes** |

### WCAG 2.1 Contrast Ratios (`:root` CSS tokens)

| Pair | Baseline | Optimized |
|---|---:|---:|
| Body text on background | 14.26:1 (PASS) | **15.20:1** (PASS) |
| Muted copy on surface | 2.80:1 (FAIL) | **8.08:1** (PASS) |
| Muted copy on background | 2.62:1 (FAIL) | **7.56:1** (PASS) |
| Nav link on surface | 2.96:1 (FAIL) | **10.10:1** (PASS) |
| Primary button text on accent | 2.54:1 (FAIL) | **7.13:1** (PASS) |
| Footer text on background | 2.77:1 (FAIL) | **7.56:1** (PASS) |

## What Each Change Fixed

1. **Responsive WebP images (`scripts/optimize_images.py`)** — Resized the 4 camera-sized PNGs (`1600×1000` hero, `1200×800` gallery) to display-matched WebP variants (`640w`/`1200w` hero, `480w`/`800w` gallery), wired with `srcSet` and `sizes`. Cuts total deployed image weight by 95.9% and single-viewport desktop image transfer by an estimated 97.3%.
2. **CLS and LCP image hints** — Added explicit `width` and `height` attributes on every `<img>` so the browser reserves layout space before decode, marked the hero `loading="eager" fetchPriority="high"`, and marked below-the-fold gallery cards `loading="lazy" decoding="async"`.
3. **Removed render-blocking external fonts** — Dropped the external Google Fonts `<link rel="stylesheet">` in favor of crisp system UI and serif font stacks (zero network font latency, zero FOUT).
4. **Dead JS removal and code splitting** — Deleted `legacyAnalytics.js` (which allocated 600 unused static device/event records at startup) and lazy-loaded the below-the-fold `TastingPlanner` widget with `React.lazy` + `Suspense` into its own async chunk (`3.13 kB` / `1.32 kB` gzip per Vite output).
5. **Accessibility and contrast pass** — Replaced `<div>` wrappers with `<header>`, `<nav>`, `<main>`, `<section>`, `<article>`, and `<footer>`; added a keyboard skip link, descriptive `alt` text, explicit `<label htmlFor>` bindings, `aria-live="polite"` feedback, visible `:focus-visible` outlines, ≥44 px tap targets, and darkened muted/accent tokens so all six key pairs clear WCAG AA (and AAA at ≥7:1).

## How to Run

### Prerequisites
- Node.js 22+ and `pnpm` 12
- Python 3.12+ (with Pillow only if regenerating or re-optimizing images; `scripts/audit.py` uses Python stdlib only)

### Run Baseline or Optimized Locally

```bash
cd baseline   # or: cd optimized
pnpm install
pnpm dev
```

### Reproduce the Audit

```bash
python scripts/audit.py
```

Optional: pass `--skip-build` if `baseline/dist/` and `optimized/dist/` are already built, or `--store-dir <path>` to reuse a shared pnpm content-addressable store.

To regenerate the sample images from scratch:

```bash
python scripts/generate_assets.py
python scripts/optimize_images.py
```

## Honest Notes & Limitations

- **No fabricated Lighthouse scores.** `google-chrome` is available locally, but the `lighthouse` CLI is not installed in this environment, so this repo reports reproducible `dist/` bundle weights and static HTML/JSX/CSS checks only (no synthetic LCP/FCP/Lighthouse score estimates).
- **Why total JS grew by +1.6%:** Removing `legacyAnalytics.js` reduced runtime allocations, and splitting `TastingPlanner` trimmed initial entry JS slightly (`-0.9%` gzip), but Vite injects a small `__vitePreload` helper for dynamic `import()`. For a tiny 3 KB component, code-splitting trades a tiny preload cost for demonstrating the async chunk pattern; real-world JS wins come from splitting heavy widgets or third-party dependencies.
- **Why `dist/` file count and CSS grew slightly:** Responsive `srcSet` adds two WebP files per image slot (8 files vs. 4 PNGs, while shrinking bytes by 95.9%), and adding `:focus-visible`, skip-link styles, form labels, and ≥44 px tap targets added ~0.25 KB gzip to CSS.
- **Demo form only:** The cupping reservation form validates inputs and displays a local confirmation message without transmitting data.
- **CI:** `.github/workflows/ci.yml` installs with frozen lockfiles, builds both versions, runs `scripts/audit.py --skip-build`, and enforces that `README.md` is the sole Markdown file in the repository.

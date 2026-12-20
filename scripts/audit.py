#!/usr/bin/env python3
"""Reproducible build-weight and static CLS/a11y/contrast audit.

Builds `baseline/` and (if present) `optimized/` using pnpm, measures exact
dist/ artifact weights (raw and gzipped), checks HTML/JSX/CSS patterns for
CLS, image optimization, render-blocking resources, landmarks, form labels,
focus visibility, tap targets, and WCAG 2.1 contrast ratios.

Outputs:
  - results/audit_comparison.json
  - results/audit_comparison.txt
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = ROOT / "results"


def run_build(app_dir: Path, store_dir: str | None) -> None:
    pnpm = shutil.which("pnpm")
    if not pnpm:
        raise RuntimeError("pnpm is not available on PATH.")
    cmd = [pnpm, "build"]
    if not (app_dir / "node_modules").exists():
        install_cmd = [pnpm, "install"]
        if store_dir:
            install_cmd.extend(["--store-dir", store_dir])
        subprocess.run(install_cmd, cwd=app_dir, check=True)
    subprocess.run(cmd, cwd=app_dir, check=True)


def gzip_size(data: bytes) -> int:
    return len(gzip.compress(data, compresslevel=9))


def kb(num_bytes: int) -> float:
    return round(num_bytes / 1024, 2)


def hex_to_rgb(value: str) -> tuple[int, int, int] | None:
    raw = value.strip().lstrip("#")
    if len(raw) == 3:
        raw = "".join(ch * 2 for ch in raw)
    if len(raw) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", raw):
        return None
    return (int(raw[0:2], 16), int(raw[2:4], 16), int(raw[4:6], 16))


def relative_luminance(rgb: tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def contrast_ratio(fg_hex: str, bg_hex: str) -> float | None:
    fg = hex_to_rgb(fg_hex)
    bg = hex_to_rgb(bg_hex)
    if not fg or not bg:
        return None
    l1 = relative_luminance(fg)
    l2 = relative_luminance(bg)
    lighter, darker = max(l1, l2), min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def parse_css_vars(css_text: str) -> dict[str, str]:
    vars_found: dict[str, str] = {}
    root_match = re.search(r":root\s*\{([^}]*)\}", css_text, re.DOTALL)
    if not root_match:
        return vars_found
    for name, val in re.findall(r"(--[a-zA-Z0-9_-]+)\s*:\s*([^;]+);", root_match.group(1)):
        vars_found[name.strip()] = val.strip()
    return vars_found


def measure_dist(dist_dir: Path) -> dict[str, Any]:
    files = [p for p in dist_dir.rglob("*") if p.is_file()]
    total_bytes = sum(p.stat().st_size for p in files)

    js_files = sorted(p for p in files if p.suffix == ".js")
    css_files = sorted(p for p in files if p.suffix == ".css")
    img_files = sorted(p for p in files if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".avif"})

    js_raw = sum(p.stat().st_size for p in js_files)
    js_gz = sum(gzip_size(p.read_bytes()) for p in js_files)
    css_raw = sum(p.stat().st_size for p in css_files)
    css_gz = sum(gzip_size(p.read_bytes()) for p in css_files)
    img_bytes = sum(p.stat().st_size for p in img_files)

    html_path = dist_dir / "index.html"
    html_text = html_path.read_text(encoding="utf-8") if html_path.exists() else ""
    html_bytes = len(html_text.encode("utf-8"))

    # Identify initial entry JS referenced directly from index.html
    entry_srcs = re.findall(r'<script[^>]+type="module"[^>]+src="([^"]+)"', html_text)
    entry_paths = [dist_dir / src.lstrip("/") for src in entry_srcs]
    entry_paths = [p for p in entry_paths if p.exists()]
    initial_js_raw = sum(p.stat().st_size for p in entry_paths)
    initial_js_gz = sum(gzip_size(p.read_bytes()) for p in entry_paths)

    entry_set = {p.resolve() for p in entry_paths}
    async_js = [p for p in js_files if p.resolve() not in entry_set]
    async_js_raw = sum(p.stat().st_size for p in async_js)
    async_js_gz = sum(gzip_size(p.read_bytes()) for p in async_js)

    # Render-blocking external stylesheet links in built index.html
    blocking_stylesheets = re.findall(
        r'<link[^>]+rel="stylesheet"[^>]+href="(https?://[^"]+)"', html_text, re.IGNORECASE
    )

    # Format breakdown and single-viewport image estimate (largest candidate per base slot)
    formats: dict[str, int] = {}
    slot_largest: dict[str, int] = {}
    for img in img_files:
        ext = img.suffix.lower().lstrip(".")
        formats[ext] = formats.get(ext, 0) + 1
        stem = re.sub(r"-\d+w$", "", img.stem)
        # Estimate standard desktop transfer: prefer 800w if present for gallery, 1200w for hero
        if img.stem.endswith("800w"):
            slot_largest[stem] = img.stat().st_size
        elif img.stem.endswith("1200w") and stem not in slot_largest:
            slot_largest[stem] = img.stat().st_size
        elif stem not in slot_largest:
            slot_largest[stem] = max(slot_largest.get(stem, 0), img.stat().st_size)

    return {
        "dist_file_count": len(files),
        "total_dist_kb": kb(total_bytes),
        "html_kb": kb(html_bytes),
        "js_file_count": len(js_files),
        "js_total_raw_kb": kb(js_raw),
        "js_total_gzip_kb": kb(js_gz),
        "js_initial_raw_kb": kb(initial_js_raw),
        "js_initial_gzip_kb": kb(initial_js_gz),
        "js_async_chunks": len(async_js),
        "js_async_raw_kb": kb(async_js_raw),
        "js_async_gzip_kb": kb(async_js_gz),
        "css_file_count": len(css_files),
        "css_raw_kb": kb(css_raw),
        "css_gzip_kb": kb(css_gz),
        "image_file_count": len(img_files),
        "image_total_kb": kb(img_bytes),
        "image_desktop_estimate_kb": kb(sum(slot_largest.values())),
        "image_formats": formats,
        "external_blocking_stylesheets": len(blocking_stylesheets),
        "external_blocking_urls": blocking_stylesheets,
    }


def audit_source(app_dir: Path) -> dict[str, Any]:
    src_dir = app_dir / "src"
    jsx_files = sorted(src_dir.rglob("*.jsx"))
    css_files = sorted(src_dir.rglob("*.css"))
    all_jsx = "\n".join(p.read_text(encoding="utf-8") for p in jsx_files)
    all_css = "\n".join(p.read_text(encoding="utf-8") for p in css_files)

    # Check <img> tags across JSX components
    img_tags = re.findall(r"<img\b[^>]*/>", all_jsx, re.DOTALL)
    imgs_with_alt = 0
    imgs_with_dims = 0
    imgs_with_lazy = 0
    imgs_with_fetchpriority = 0
    imgs_with_srcset = 0
    for tag in img_tags:
        alt_match = re.search(r"\balt=(?:\{[^}]+\}|\"([^\"]*)\")", tag)
        if alt_match:
            literal = alt_match.group(1)
            if literal is None or len(literal.strip()) >= 8:
                imgs_with_alt += 1
        if re.search(r"\bwidth=", tag) and re.search(r"\bheight=", tag):
            imgs_with_dims += 1
        if re.search(r'loading="lazy"', tag):
            imgs_with_lazy += 1
        if re.search(r'fetchPriority="high"|fetchpriority="high"', tag):
            imgs_with_fetchpriority += 1
        if re.search(r"\bsrcSet=|\bsrcset=", tag):
            imgs_with_srcset += 1

    # Also count total rendered images (gallery array length x 1 + hero 1)
    gallery_items_count = len(re.findall(r"title:\s*'[^']+'", all_jsx))
    img_count_in_jsx = len(img_tags)

    # Semantic landmarks
    landmarks = {
        tag: bool(re.search(rf"<{tag}\b", all_jsx))
        for tag in ("header", "nav", "main", "footer")
    }

    # Form labels paired with inputs
    input_ids = re.findall(r"<input\b[^>]*\bid=\"([^\"]+)\"", all_jsx)
    total_inputs = len(re.findall(r"<input\b", all_jsx))
    label_fors = set(re.findall(r"<label\b[^>]*\bhtmlFor=\"([^\"]+)\"", all_jsx))
    labeled_inputs = sum(1 for input_id in input_ids if input_id in label_fors)

    # Code-splitting check
    uses_react_lazy = bool(re.search(r"\blazy\s*\(\s*\(\)\s*=>\s*import\(", all_jsx))
    uses_suspense = bool(re.search(r"<Suspense\b", all_jsx))
    has_legacy_module = (src_dir / "legacyAnalytics.js").exists()

    # Focus-visible and suppressed outlines
    has_focus_visible = ":focus-visible" in all_css
    suppresses_focus_outline = bool(re.search(r"\*:focus\s*\{\s*outline:\s*none", all_css))

    # Minimum tap target height declared on interactive button selectors
    btn_heights = [
        int(m.group(1))
        for m in re.finditer(
            r"\.(?:primary-btn|secondary-btn|chip-btn|small-action-btn)\b[^}]*?min-height:\s*(\d+)px",
            all_css,
            re.DOTALL,
        )
    ]
    min_tap_target_px = min(btn_heights) if btn_heights else None

    # WCAG 2.1 contrast ratios from :root tokens
    css_vars = parse_css_vars(all_css)
    pairs = {
        "body_text_on_bg": ("--text", "--bg"),
        "muted_on_surface": ("--muted", "--surface"),
        "muted_on_bg": ("--muted", "--bg"),
        "nav_link_on_surface": ("--nav-link", "--surface"),
        "primary_btn_text_on_accent": ("--accent-text", "--accent"),
        "footer_text_on_bg": ("--footer-text", "--bg"),
    }
    contrasts: dict[str, dict[str, Any]] = {}
    passing_aa = 0
    for label, (fg_var, bg_var) in pairs.items():
        fg_val = css_vars.get(fg_var, "")
        bg_val = css_vars.get(bg_var, "")
        ratio = contrast_ratio(fg_val, bg_val)
        passes = ratio is not None and ratio >= 4.5
        if passes:
            passing_aa += 1
        contrasts[label] = {
            "fg": fg_val,
            "bg": bg_val,
            "ratio": ratio,
            "passes_wcag_aa_4_5": passes,
        }

    return {
        "img_tag_templates": img_count_in_jsx,
        "gallery_card_items": gallery_items_count,
        "img_tags_with_meaningful_alt": imgs_with_alt,
        "img_tags_with_explicit_dims": imgs_with_dims,
        "img_tags_with_lazy_loading": imgs_with_lazy,
        "img_tags_with_hero_fetchpriority": imgs_with_fetchpriority,
        "img_tags_with_srcset": imgs_with_srcset,
        "semantic_landmarks": landmarks,
        "semantic_landmarks_present": sum(landmarks.values()),
        "form_inputs_total": total_inputs,
        "form_inputs_with_matching_label": labeled_inputs,
        "uses_react_lazy": uses_react_lazy,
        "uses_suspense": uses_suspense,
        "legacy_bloat_module_present": has_legacy_module,
        "has_focus_visible_css": has_focus_visible,
        "suppresses_focus_outline_globally": suppresses_focus_outline,
        "min_button_tap_target_px": min_tap_target_px,
        "contrast_pairs_passing_aa": passing_aa,
        "contrast_pairs_total": len(pairs),
        "contrast_details": contrasts,
    }


def pct_change(before: float, after: float) -> float | None:
    if before == 0:
        return None
    return round(((after - before) / before) * 100, 1)


def format_report(data: dict[str, Any]) -> str:
    lines: list[str] = []
    lines.append("Cedar & Steam Roasters — Performance & Accessibility Audit Report")
    lines.append("=" * 68)
    lines.append("Method: reproducible dist/ bundle measurements + static HTML/JSX/CSS checks.")
    lines.append("Note: Lighthouse CLI is not installed locally; no Lighthouse scores are claimed.")
    lines.append("")

    base = data["baseline"]
    opt = data.get("optimized")

    def row(label: str, b_val: Any, o_val: Any = None, delta: str = "") -> str:
        if opt is None:
            return f"{label:<36} {str(b_val):>14}"
        return f"{label:<36} {str(b_val):>12} {str(o_val):>12} {delta:>10}"

    if opt is None:
        lines.append(row("Metric", "Baseline"))
        lines.append("-" * 52)
    else:
        lines.append(row("Metric", "Baseline", "Optimized", "Change"))
        lines.append("-" * 72)

    numeric_metrics = [
        ("Total dist/ weight (KB)", "total_dist_kb"),
        ("Initial entry JS raw (KB)", "js_initial_raw_kb"),
        ("Initial entry JS gzip (KB)", "js_initial_gzip_kb"),
        ("Total JS raw (KB)", "js_total_raw_kb"),
        ("Total JS gzip (KB)", "js_total_gzip_kb"),
        ("CSS raw (KB)", "css_raw_kb"),
        ("CSS gzip (KB)", "css_gzip_kb"),
        ("Image dist/ total (KB)", "image_total_kb"),
        ("Image desktop transfer est. (KB)", "image_desktop_estimate_kb"),
        ("Async JS chunks", "js_async_chunks"),
        ("External blocking stylesheets", "external_blocking_stylesheets"),
        ("dist/ file count", "dist_file_count"),
    ]
    for label, key in numeric_metrics:
        bv = base["dist"][key]
        if opt is None:
            lines.append(row(label, bv))
        else:
            ov = opt["dist"][key]
            pct = pct_change(float(bv), float(ov)) if isinstance(bv, (int, float)) and bv > 0 else None
            delta = f"{pct:+.1f}%" if pct is not None else "n/a"
            lines.append(row(label, bv, ov, delta))

    lines.append("")
    lines.append("Static CLS / Accessibility / Contrast Checks")
    lines.append("-" * 72)
    a11y_metrics = [
        ("<img> tags w/ meaningful alt", f"{base['source']['img_tags_with_meaningful_alt']}/{base['source']['img_tag_templates']}",
         f"{opt['source']['img_tags_with_meaningful_alt']}/{opt['source']['img_tag_templates']}" if opt else None),
        ("<img> tags w/ width + height", f"{base['source']['img_tags_with_explicit_dims']}/{base['source']['img_tag_templates']}",
         f"{opt['source']['img_tags_with_explicit_dims']}/{opt['source']['img_tag_templates']}" if opt else None),
        ("<img> tags w/ loading=lazy", f"{base['source']['img_tags_with_lazy_loading']}/{base['source']['img_tag_templates']}",
         f"{opt['source']['img_tags_with_lazy_loading']}/{opt['source']['img_tag_templates']}" if opt else None),
        ("<img> tags w/ fetchPriority=high", f"{base['source']['img_tags_with_hero_fetchpriority']}/{base['source']['img_tag_templates']}",
         f"{opt['source']['img_tags_with_hero_fetchpriority']}/{opt['source']['img_tag_templates']}" if opt else None),
        ("<img> tags w/ srcSet", f"{base['source']['img_tags_with_srcset']}/{base['source']['img_tag_templates']}",
         f"{opt['source']['img_tags_with_srcset']}/{opt['source']['img_tag_templates']}" if opt else None),
        ("Semantic landmarks (4 max)", f"{base['source']['semantic_landmarks_present']}/4",
         f"{opt['source']['semantic_landmarks_present']}/4" if opt else None),
        ("Form inputs w/ <label htmlFor>", f"{base['source']['form_inputs_with_matching_label']}/{base['source']['form_inputs_total']}",
         f"{opt['source']['form_inputs_with_matching_label']}/{opt['source']['form_inputs_total']}" if opt else None),
        ("Contrast pairs >= 4.5:1 (AA)", f"{base['source']['contrast_pairs_passing_aa']}/{base['source']['contrast_pairs_total']}",
         f"{opt['source']['contrast_pairs_passing_aa']}/{opt['source']['contrast_pairs_total']}" if opt else None),
        ("Min button tap target (px)", base["source"]["min_button_tap_target_px"],
         opt["source"]["min_button_tap_target_px"] if opt else None),
        ("Has :focus-visible outline", base["source"]["has_focus_visible_css"],
         opt["source"]["has_focus_visible_css"] if opt else None),
        ("Legacy bloat module present", base["source"]["legacy_bloat_module_present"],
         opt["source"]["legacy_bloat_module_present"] if opt else None),
        ("Uses React.lazy + Suspense", base["source"]["uses_react_lazy"] and base["source"]["uses_suspense"],
         (opt["source"]["uses_react_lazy"] and opt["source"]["uses_suspense"]) if opt else None),
    ]
    for label, bv, ov in a11y_metrics:
        if opt is None:
            lines.append(row(label, bv))
        else:
            lines.append(row(label, bv, ov, ""))

    lines.append("")
    lines.append("WCAG 2.1 Contrast Ratios (from :root CSS tokens)")
    lines.append("-" * 72)
    for pair_name, b_detail in base["source"]["contrast_details"].items():
        if opt is None:
            status = "PASS" if b_detail["passes_wcag_aa_4_5"] else "FAIL"
            lines.append(f"  {pair_name:<30} {b_detail['ratio']:>5}:1 ({status})  [{b_detail['fg']} on {b_detail['bg']}]")
        else:
            o_detail = opt["source"]["contrast_details"][pair_name]
            b_status = "PASS" if b_detail["passes_wcag_aa_4_5"] else "FAIL"
            o_status = "PASS" if o_detail["passes_wcag_aa_4_5"] else "FAIL"
            lines.append(
                f"  {pair_name:<30} {b_detail['ratio']:>5}:1 ({b_status}) -> {o_detail['ratio']:>5}:1 ({o_status})"
            )

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit baseline and optimized builds.")
    parser.add_argument("--skip-build", action="store_true", help="Reuse existing dist/ outputs.")
    parser.add_argument("--store-dir", default=None, help="Optional pnpm store directory.")
    args = parser.parse_args()

    results: dict[str, Any] = {}
    for name in ("baseline", "optimized"):
        app_dir = ROOT / name
        if not app_dir.exists():
            continue
        if not args.skip_build:
            print(f"Building {name}/ ...")
            run_build(app_dir, args.store_dir)
        dist_dir = app_dir / "dist"
        if not dist_dir.exists():
            print(f"Error: {dist_dir} not found. Run without --skip-build.", file=sys.stderr)
            return 1
        results[name] = {
            "dist": measure_dist(dist_dir),
            "source": audit_source(app_dir),
        }

    if "baseline" in results and "optimized" in results:
        b = results["baseline"]["dist"]
        o = results["optimized"]["dist"]
        results["deltas_percent"] = {
            key: pct_change(float(b[key]), float(o[key]))
            for key in (
                "total_dist_kb",
                "js_initial_raw_kb",
                "js_initial_gzip_kb",
                "js_total_raw_kb",
                "js_total_gzip_kb",
                "css_raw_kb",
                "css_gzip_kb",
                "image_total_kb",
                "image_desktop_estimate_kb",
            )
        }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    json_path = RESULTS_DIR / "audit_comparison.json"
    txt_path = RESULTS_DIR / "audit_comparison.txt"

    json_path.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    report_text = format_report(results)
    txt_path.write_text(report_text, encoding="utf-8")

    print(report_text)
    print(f"Saved {json_path.relative_to(ROOT)} and {txt_path.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

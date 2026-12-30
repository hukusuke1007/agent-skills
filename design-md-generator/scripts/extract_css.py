#!/usr/bin/env python3
"""extract_css.py — Extract design parameters from a website's CSS.

Usage:
    python extract_css.py <URL>

Output:
    JSON to stdout containing:
      - css_variables: CSS custom properties (--name: value), token-like names
        first; "other_values" lists overrides such as a dark theme
      - colors_top: top hex colors with frequencies
      - background_colors_top: top background colors
      - text_colors_top: top text colors
      - color_functions_top: rgb()/hsl()/oklch()/... values with frequencies
      - fonts: unique font-family declarations
      - font_sizes: unique font-size declarations (sorted)
      - font_weights / line_heights / letter_spacings: values with frequencies
      - border_radius_top: border-radius values with frequencies
      - box_shadows_top: box-shadow values with frequencies
      - transitions_top: transition values with frequencies
      - breakpoints: unique @media conditions

The downstream agent takes this JSON and fills out the DESIGN.md template.
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from urllib.parse import urljoin, urlparse

try:
    import requests
except ImportError:
    sys.stderr.write("ERROR: requests is required. Install with `pip install requests`.\n")
    sys.exit(1)


USER_AGENT = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
)
MAX_STYLESHEETS = 30
MAX_IMPORT_DEPTH = 2

# Function arguments may nest one level, e.g. color-mix(in oklab, var(--a) 50%, transparent).
FUNC_ARGS = r"\((?:[^;{}()]|\([^;{}()]*\))*\)"
COLOR_VALUE = r"(?:#[0-9a-fA-F]{3,8}\b|(?:rgba?|hsla?|hwb|oklch|oklab|lch|lab|color-mix)" + FUNC_ARGS + ")"
CSS_WIDE_KEYWORDS = {"inherit", "initial", "unset", "revert", "revert-layer"}
# Internal variables of utility frameworks carry no design decision.
IGNORED_VARIABLE_PREFIXES = ("--tw-",)
# Variable names that usually hold a design token; these are listed first.
TOKEN_NAME_RE = re.compile(
    r"color|colour|primary|secondary|tertiary|accent|brand|surface|background|foreground|"
    r"muted|border|outline|font|text|leading|tracking|radius|rounded|shadow|elevation|"
    r"spacing|space|gap|container|breakpoint|ease|duration",
    re.IGNORECASE,
)
# Tailwind's @supports feature-detection hack, not a real color.
IGNORED_COLOR_VALUES = {"color-mix(in lab, red, red)", "color-mix(in lab,red,red)"}


def fetch(url: str) -> str:
    resp = requests.get(url, headers={"User-Agent": USER_AGENT}, timeout=30)
    resp.raise_for_status()
    if not resp.encoding or resp.encoding.lower() == "iso-8859-1":
        resp.encoding = resp.apparent_encoding
    return resp.text


def find_css_urls(html: str, base_url: str) -> list[str]:
    link_pattern = re.compile(r"<link\b[^>]*>", re.IGNORECASE)
    rel_pattern = re.compile(r'rel=["\']?([^"\'>]+)["\']?', re.IGNORECASE)
    href_pattern = re.compile(r'href=["\']([^"\']+)["\']', re.IGNORECASE)
    urls: list[str] = []
    for tag in link_pattern.findall(html):
        rel = rel_pattern.search(tag)
        if not rel or "stylesheet" not in rel.group(1).lower():
            continue
        href = href_pattern.search(tag)
        if href:
            urls.append(urljoin(base_url, href.group(1)))
    return urls


def find_imports(css: str, base_url: str) -> list[str]:
    import_pattern = re.compile(
        r'@import\s+(?:url\(\s*["\']?([^"\')]+)["\']?\s*\)|["\']([^"\']+)["\'])',
        re.IGNORECASE,
    )
    return [urljoin(base_url, a or b) for a, b in import_pattern.findall(css)]


def collect_css(html: str, base_url: str) -> tuple[str, int]:
    parts: list[str] = []
    seen: set[str] = set()
    queue: list[tuple[str, int]] = []

    inline_pattern = re.compile(r"<style[^>]*>([\s\S]*?)</style>", re.IGNORECASE)
    for inline_css in inline_pattern.findall(html):
        parts.append(inline_css)
        queue.extend((u, 1) for u in find_imports(inline_css, base_url))

    style_attr_pattern = re.compile(r'\sstyle=["\']([^"\']+)["\']', re.IGNORECASE)
    inline_styles = style_attr_pattern.findall(html)
    if inline_styles:
        parts.append("\n".join("x{" + s + "}" for s in inline_styles))

    queue = [(u, 0) for u in find_css_urls(html, base_url)] + queue
    fetched = 0
    while queue and fetched < MAX_STYLESHEETS:
        css_url, depth = queue.pop(0)
        if css_url in seen:
            continue
        seen.add(css_url)
        try:
            css = fetch(css_url)
        except Exception as exc:
            sys.stderr.write(f"WARN: failed to fetch {css_url}: {exc}\n")
            continue
        fetched += 1
        parts.append(css)
        if depth < MAX_IMPORT_DEPTH:
            queue.extend((u, depth + 1) for u in find_imports(css, css_url))
    if queue:
        sys.stderr.write(f"WARN: stopped after {MAX_STYLESHEETS} stylesheets; {len(queue)} skipped.\n")
    return "\n".join(parts), fetched


def normalize_hex(value: str) -> str:
    value = value.lower()
    if len(value) in (4, 5):  # expand #abc -> #aabbcc, #abcd -> #aabbccdd
        return "#" + "".join(c * 2 for c in value[1:])
    return value


def normalize_color(value: str) -> str:
    value = value.strip()
    if value.startswith("#"):
        return normalize_hex(value)
    return re.sub(r"\s+", " ", value.lower())


def top_counter(values: list[str], limit: int = 12) -> list[dict]:
    counter = Counter(values)
    return [{"value": v, "count": c} for v, c in counter.most_common(limit)]


def declarations(css: str, prop: str) -> list[str]:
    pattern = re.compile(r"(?<![-\w])" + re.escape(prop) + r"\s*:\s*([^;{}]+)", re.IGNORECASE)
    values = [re.sub(r"\s+", " ", v.strip()) for v in pattern.findall(css)]
    # Drop CSS-wide keywords and @property syntax descriptors such as "<length>".
    return [v for v in values if v.lower() not in CSS_WIDE_KEYWORDS and not v.startswith("<")]


def collect_variables(css: str, limit: int = 200) -> list[dict]:
    """Custom properties with their distinct values.

    Token-like names (color, font, radius, ...) come first, each group in order
    of first appearance.
    """
    var_re = re.compile(r"(?<![\w-])(--[A-Za-z0-9_-]+)\s*:\s*([^;{}]+)")
    values_by_name: dict[str, list[str]] = {}
    for name, raw_value in var_re.findall(css):
        if name.startswith(IGNORED_VARIABLE_PREFIXES):
            continue
        value = re.sub(r"\s+", " ", raw_value.strip())
        if not value or value.lower() in CSS_WIDE_KEYWORDS:
            continue
        values = values_by_name.setdefault(name, [])
        if value not in values:
            values.append(value)
    names = sorted(values_by_name, key=lambda n: 0 if TOKEN_NAME_RE.search(n) else 1)
    result = []
    for name in names[:limit]:
        values = values_by_name[name]
        entry = {"name": name, "value": values[0]}
        if len(values) > 1:
            # e.g. a dark-theme override of the same variable
            entry["other_values"] = values[1:4]
        result.append(entry)
    return result


def colors_in(css: str, pattern: re.Pattern) -> list[str]:
    colors = [normalize_color(c) for c in pattern.findall(css)]
    return [c for c in colors if c not in IGNORED_COLOR_VALUES]


def extract(css: str) -> dict:
    css = re.sub(r"/\*[\s\S]*?\*/", "", css)

    hex_re = re.compile(r"#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3,4})\b")
    func_re = re.compile(r"(?:rgba?|hsla?|hwb|oklch|oklab|lch|lab)" + FUNC_ARGS, re.IGNORECASE)
    bg_re = re.compile(r"background(?:-color)?\s*:\s*(" + COLOR_VALUE + ")", re.IGNORECASE)
    color_re = re.compile(r"(?<![-\w])color\s*:\s*(" + COLOR_VALUE + ")", re.IGNORECASE)
    media_re = re.compile(r"@media\s+([^{]+)\{")

    # "color: #fff" style matches would also catch "#id" selectors, so only
    # count hex values that appear inside a declaration value.
    value_re = re.compile(r":\s*([^;{}]+)(?=[;}])")
    all_hex: list[str] = []
    all_funcs: list[str] = []
    for value in value_re.findall(css):
        all_hex.extend(normalize_hex(h) for h in hex_re.findall(value))
        all_funcs.extend(normalize_color(f) for f in func_re.findall(value))

    return {
        "css_variables": collect_variables(css),
        "colors_top": top_counter(all_hex, 20),
        "background_colors_top": top_counter(colors_in(css, bg_re), 12),
        "text_colors_top": top_counter(colors_in(css, color_re), 12),
        "color_functions_top": top_counter(all_funcs, 15),
        "fonts": sorted(set(declarations(css, "font-family"))),
        "font_sizes": sorted(set(declarations(css, "font-size"))),
        "font_weights": top_counter(declarations(css, "font-weight"), 8),
        "line_heights": top_counter(declarations(css, "line-height"), 8),
        "letter_spacings": top_counter(declarations(css, "letter-spacing"), 8),
        "border_radius_top": top_counter(declarations(css, "border-radius"), 10),
        "box_shadows_top": top_counter(declarations(css, "box-shadow"), 8),
        "transitions_top": top_counter(declarations(css, "transition"), 8),
        "breakpoints": sorted({m.strip() for m in media_re.findall(css)}),
    }


def main() -> int:
    if len(sys.argv) != 2:
        sys.stderr.write("Usage: extract_css.py <URL>\n")
        return 1
    url = sys.argv[1]
    parsed = urlparse(url)
    if not parsed.scheme:
        url = "https://" + url
        parsed = urlparse(url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        sys.stderr.write(f"ERROR: invalid URL: {url}\n")
        return 1

    try:
        html = fetch(url)
    except Exception as exc:
        sys.stderr.write(f"ERROR: failed to fetch {url}: {exc}\n")
        return 1

    css, stylesheet_count = collect_css(html, url)
    if not css.strip():
        sys.stderr.write("WARN: no CSS found (inline or linked).\n")
    elif len(css) < 5000:
        sys.stderr.write(
            "WARN: very little CSS found. The site may load its styles with JavaScript; "
            "consider using a screenshot (image mode) as well.\n"
        )

    result = {
        "source_url": url,
        "css_length": len(css),
        "stylesheet_count": stylesheet_count,
        **extract(css),
    }
    json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())

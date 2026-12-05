#!/usr/bin/env python3
"""Aggregate repository languages via GraphQL/REST + GitHub Linguist and render modular Bento SVG cards."""

from __future__ import annotations

import concurrent.futures
import hashlib
import html
import json
import os
import re
import ssl
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any

GITHUB_API = "https://api.github.com"
GITHUB_GRAPHQL = "https://api.github.com/graphql"
LINGUIST_YML_URL = "https://raw.githubusercontent.com/github-linguist/linguist/main/lib/linguist/languages.yml"
SIMPLE_ICONS_JSON_URL = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/data/simple-icons.json"
SIMPLE_ICON_SVG_URL = "https://raw.githubusercontent.com/simple-icons/simple-icons/develop/icons/{slug}.svg"

START_MARKER = "<!-- LANGUAGES-START -->"
END_MARKER = "<!-- LANGUAGES-END -->"
PRIMARY_GRID_LIMIT = 12

CATEGORY_SPECS = [
    ("programming", "Programming Languages", "#00c4b4"),
    ("markup", "Markup & Styling", "#f59e0b"),
    ("data", "Data & Config", "#38bdf8"),
    ("prose", "Documentation & Prose", "#a78bfa"),
    ("other", "Other", "#94a3b8"),
]

THEMES = {
    "dark": {
        "bg": "#0d1117",
        "card_bg": "#161b22",
        "border": "#30363d",
        "accent": "#00d2c6",
        "accent2": "#38bdf8",
        "text": "#e6edf3",
        "muted": "#8b949e",
        "track": "#21262d",
        "pill_bg": "#132a2e",
        "pill_border": "#1b4d52",
        "pill_text": "#5eead4",
    },
    "light": {
        "bg": "#ffffff",
        "card_bg": "#f6f8fa",
        "border": "#d0d7de",
        "accent": "#0d9488",
        "accent2": "#0284c7",
        "text": "#1f2328",
        "muted": "#656d76",
        "track": "#eaeef2",
        "pill_bg": "#e6fffa",
        "pill_border": "#99f6e4",
        "pill_text": "#0f766e",
    },
}

FONT_SANS = "'Segoe UI', -apple-system, BlinkMacSystemFont, Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "'Cascadia Code', 'Fira Code', ui-monospace, SFMono-Regular, Consolas, monospace"


def _ssl_context() -> ssl.SSLContext:
    ca_file = os.environ.get("SSL_CERT_FILE")
    if ca_file and Path(ca_file).is_file():
        return ssl.create_default_context(cafile=ca_file)
    return ssl.create_default_context()


def http_request(url: str, data: bytes | None = None, headers: dict[str, str] | None = None) -> str:
    req_headers = {"User-Agent": "IPOleksenko-Language-Updater"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=data, headers=req_headers)
    try:
        with urllib.request.urlopen(req, context=_ssl_context(), timeout=30) as resp:
            return resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        if exc.code == 403 and exc.headers.get("X-RateLimit-Remaining") == "0":
            reset_ts = exc.headers.get("X-RateLimit-Reset", "unknown")
            raise RuntimeError(
                f"GitHub API rate limit exceeded for {url} (X-RateLimit-Reset={reset_ts})."
            ) from exc
        raise


def http_get_text(url: str, headers: dict[str, str] | None = None) -> str:
    return http_request(url, headers=headers)


def http_get_json(url: str, headers: dict[str, str] | None = None) -> Any:
    return json.loads(http_get_text(url, headers=headers))


def gh_headers(token: str | None) -> dict[str, str]:
    headers = {"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


def fetch_via_graphql(owner: str, pat_token: str, include_forks: bool) -> tuple[int, int, int, dict[str, int]] | None:
    """Fetch all owned public & private repos + languages in 1 GraphQL call per 100 repos."""
    headers = {**gh_headers(pat_token), "Content-Type": "application/json"}
    query = """
    query($cursor: String, $isFork: Boolean) {
      viewer {
        login
        repositories(ownerAffiliations: OWNER, isFork: $isFork, first: 100, after: $cursor) {
          pageInfo { hasNextPage endCursor }
          nodes {
            isPrivate
            languages(first: 100, orderBy: {field: SIZE, direction: DESC}) {
              edges {
                size
                node { name }
              }
            }
          }
        }
      }
    }
    """
    is_fork_arg = None if include_forks else False
    cursor = None
    public_count = 0
    private_count = 0
    lang_bytes: dict[str, int] = {}

    try:
        while True:
            payload = json.dumps({"query": query, "variables": {"cursor": cursor, "isFork": is_fork_arg}}).encode("utf-8")
            resp = json.loads(http_request(GITHUB_GRAPHQL, data=payload, headers=headers))
            if resp.get("errors"):
                print(f"::warning::GraphQL error, falling back to REST: {resp['errors'][0].get('message')}")
                return None

            viewer = (resp.get("data") or {}).get("viewer") or {}
            if viewer.get("login", "").lower() != owner.lower():
                print(f"::warning::GH_PAT belongs to '{viewer.get('login')}', expected '{owner}'.")
                return None

            repos_conn = viewer["repositories"]
            for node in repos_conn.get("nodes") or []:
                if node.get("isPrivate"):
                    private_count += 1
                else:
                    public_count += 1
                for edge in (node.get("languages") or {}).get("edges") or []:
                    name = (edge.get("node") or {}).get("name")
                    size = int(edge.get("size") or 0)
                    if name and size > 0:
                        lang_bytes[name] = lang_bytes.get(name, 0) + size

            page_info = repos_conn.get("pageInfo") or {}
            if not page_info.get("hasNextPage"):
                break
            cursor = page_info.get("endCursor")
    except urllib.error.HTTPError as exc:
        print(f"::warning::GraphQL failed (HTTP {exc.code}), falling back to REST.")
        return None

    return public_count + private_count, public_count, private_count, lang_bytes


def _paginate_rest_repos(base_url: str, token: str | None, include_forks: bool) -> list[dict[str, Any]]:
    repos: list[dict[str, Any]] = []
    page = 1
    while True:
        batch = http_get_json(f"{base_url}&page={page}", headers=gh_headers(token))
        if not batch:
            break
        for repo in batch:
            if include_forks or not repo.get("fork"):
                repos.append(repo)
        if len(batch) < 100:
            break
        page += 1
    return repos


def fetch_language_totals(
    owner: str,
    pat_token: str | None,
    fallback_token: str | None,
    include_forks: bool,
) -> tuple[int, int, int, dict[str, int]]:
    """Collect total repo counts and language bytes via GraphQL (fast) or REST fallback."""
    if pat_token:
        gql = fetch_via_graphql(owner, pat_token, include_forks)
        if gql is not None:
            return gql

    active_token = fallback_token
    use_auth_user = False
    if pat_token:
        try:
            me = http_get_json(f"{GITHUB_API}/user", headers=gh_headers(pat_token))
            if me.get("login", "").lower() == owner.lower():
                use_auth_user = True
                active_token = pat_token
        except urllib.error.HTTPError as exc:
            print(f"::warning::GH_PAT REST auth failed (HTTP {exc.code}); scanning public repos.")
    else:
        print("::notice::GH_PAT secret is not set; scanning public repositories only.")

    if use_auth_user:
        repos = _paginate_rest_repos(f"{GITHUB_API}/user/repos?affiliation=owner&visibility=all&per_page=100", active_token, include_forks)
    else:
        repos = _paginate_rest_repos(f"{GITHUB_API}/users/{urllib.parse.quote(owner)}/repos?type=owner&per_page=100", active_token, include_forks)

    public_count = sum(1 for r in repos if not r.get("private"))
    private_count = sum(1 for r in repos if r.get("private"))
    lang_bytes: dict[str, int] = {}
    for repo in repos:
        langs_url = repo.get("languages_url")
        if not langs_url:
            continue
        data = http_get_json(langs_url, headers=gh_headers(active_token))
        for lang, num_bytes in data.items():
            lang_bytes[lang] = lang_bytes.get(lang, 0) + int(num_bytes)

    return len(repos), public_count, private_count, lang_bytes


def parse_linguist_meta(yml_text: str) -> dict[str, dict[str, str]]:
    """Parse Linguist languages.yml into lowercase language/alias -> {type, color} without PyYAML."""
    meta_map: dict[str, dict[str, str]] = {}
    alias_groups: dict[str, list[str]] = {}
    cur_lang: str | None = None
    in_aliases = False

    for raw_line in yml_text.splitlines():
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        if not raw_line[0].isspace() and raw_line.rstrip().endswith(":"):
            cur_lang = raw_line.rstrip()[:-1].strip().strip("\"'")
            in_aliases = False
            alias_groups[cur_lang] = []
            meta_map.setdefault(cur_lang.lower(), {})
            continue
        if not cur_lang:
            continue

        if raw_line.startswith("  ") and not raw_line.startswith("   "):
            stripped = raw_line.strip()
            in_aliases = stripped == "aliases:"
            if ":" in stripped and not in_aliases:
                key, val = stripped.split(":", 1)
                k = key.strip()
                v = val.strip().strip("\"'")
                if k == "type":
                    meta_map[cur_lang.lower()]["type"] = v.lower()
                elif k == "color" and re.fullmatch(r"#[0-9a-fA-F]{6}", v):
                    meta_map[cur_lang.lower()]["color"] = v
        elif in_aliases and raw_line.strip().startswith("- "):
            alias = raw_line.strip()[2:].strip().strip("\"'")
            if alias:
                alias_groups[cur_lang].append(alias.lower())

    for lang, aliases in alias_groups.items():
        base = meta_map.get(lang.lower())
        if base:
            for alias in aliases:
                meta_map.setdefault(alias, base)

    return meta_map


def compute_simple_icon_slug(item: dict[str, Any]) -> str:
    if item.get("slug"):
        return str(item["slug"])
    s = str(item.get("title", "")).lower()
    s = s.replace("+", "plus").replace("#", "sharp").replace(".", "dot").replace("&", "and")
    return re.sub(r"[^a-z0-9]", "", s)


def build_simple_icons_index(icons_json: list[dict[str, Any]]) -> tuple[dict[str, str], list[tuple[str, str]]]:
    exact_map: dict[str, str] = {}
    all_titles: list[tuple[str, str]] = []
    for item in icons_json:
        title = str(item.get("title", ""))
        if not title:
            continue
        slug = compute_simple_icon_slug(item)
        exact_map.setdefault(title.lower(), slug)
        all_titles.append((title.lower(), slug))
        aliases = item.get("aliases")
        if isinstance(aliases, dict):
            for aka in aliases.get("aka", []) or []:
                exact_map.setdefault(str(aka).lower(), slug)
    return exact_map, all_titles


def resolve_icon_slug(lang: str, exact_map: dict[str, str], all_titles: list[tuple[str, str]]) -> str | None:
    key = lang.lower()
    if key in exact_map:
        return exact_map[key]
    pattern = re.compile(rf"^{re.escape(key)}[0-9]+$")
    for title_lower, slug in all_titles:
        if pattern.match(title_lower):
            return slug
    return None


def fetch_icon_paths(slugs: list[str]) -> dict[str, str]:
    """Fetch inline SVG <path d='...'> strings for matched Simple Icons slugs concurrently."""
    paths: dict[str, str] = {}
    unique = sorted({s for s in slugs if s})

    def _get(slug: str) -> tuple[str, str | None]:
        try:
            svg = http_get_text(SIMPLE_ICON_SVG_URL.format(slug=slug))
            m = re.search(r'<path[^>]+d="([^"]+)"', svg)
            return slug, (m.group(1) if m else None)
        except Exception:
            return slug, None

    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        for slug, d in pool.map(_get, unique):
            if d:
                paths[slug] = d
    return paths


def adapt_color_for_theme(hex_color: str, theme_name: str) -> str:
    """Keep dark Linguist colors legible on dark cards and pale colors legible on light cards."""
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", hex_color):
        return hex_color
    r = int(hex_color[1:3], 16)
    g = int(hex_color[3:5], 16)
    b = int(hex_color[5:7], 16)
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0

    if theme_name == "dark" and lum < 0.36:
        r = min(255, int(r + (210 - r) * 0.42))
        g = min(255, int(g + (220 - g) * 0.42))
        b = min(255, int(b + (232 - b) * 0.42))
    elif theme_name == "light" and lum > 0.72:
        r = int(r * 0.72)
        g = int(g * 0.72)
        b = int(b * 0.72)
    return f"#{r:02x}{g:02x}{b:02x}"


def fmt_percent(part: int, total: int) -> str:
    if total <= 0:
        return "0.0%"
    pct = (part / total) * 100.0
    return "<0.1%" if pct < 0.05 else f"{pct:.1f}%"


def _render_stacked_bar(
    items: list[tuple[str, int, str]],
    total_bytes: int,
    x: int,
    y: int,
    width: int,
    height: int,
    clip_id: str,
    track_color: str,
) -> list[str]:
    out = [
        f'<defs><clipPath id="{clip_id}"><rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{height // 2}"/></clipPath></defs>',
        f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="{height // 2}" fill="{track_color}"/>',
        f'<g clip-path="url(#{clip_id})">',
    ]
    cur_x = float(x)
    for i, (_, num_bytes, color) in enumerate(items):
        if i == len(items) - 1:
            seg_w = max(0.0, (x + width) - cur_x)
        else:
            seg_w = (num_bytes / total_bytes) * width if total_bytes > 0 else 0.0
        if seg_w > 0:
            out.append(f'<rect x="{cur_x:.2f}" y="{y}" width="{seg_w + 0.5:.2f}" height="{height}" fill="{color}"/>')
        cur_x += seg_w
    out.append("</g>")
    return out


def _render_grid_cells(
    svg: list[str],
    items: list[tuple[str, int, str, str | None]],
    cat_total: int,
    fallback_hex: str,
    icon_paths: dict[str, str],
    theme_name: str,
    pad_x: int,
    start_y: int,
    inner_w: int,
) -> int:
    t = THEMES[theme_name]
    cols = 3
    col_gap = 12
    cell_w = (inner_w - col_gap * (cols - 1)) // cols
    cell_h = 44
    row_gap = 10

    for idx, (lang, num_bytes, color_hex, slug) in enumerate(items):
        row = idx // cols
        col = idx % cols
        cx = pad_x + col * (cell_w + col_gap)
        cy = start_y + row * (cell_h + row_gap)
        lang_col = adapt_color_for_theme(color_hex or fallback_hex, theme_name)
        pct_str = fmt_percent(num_bytes, cat_total)
        share_w = max(4.0, (num_bytes / cat_total) * (cell_w - 20)) if cat_total > 0 else 4.0

        svg.append(f'<rect x="{cx}" y="{cy}" width="{cell_w}" height="{cell_h}" rx="8" fill="{t["card_bg"]}" stroke="{t["border"]}" stroke-width="1"/>')

        icon_d = icon_paths.get(slug) if slug else None
        text_x = cx + 28
        if icon_d:
            svg.append(f'<g transform="translate({cx + 12}, {cy + 12}) scale(0.5833)"><path d="{icon_d}" fill="{lang_col}"/></g>')
            text_x = cx + 33
        else:
            svg.append(f'<circle cx="{cx + 17}" cy="{cy + 19}" r="4.5" fill="{lang_col}"/>')

        display_name = lang if len(lang) <= 15 else lang[:14] + "…"
        svg.append(
            f'<text x="{text_x}" y="{cy + 23}" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="13" font-weight="600">{html.escape(display_name)}</text>'
        )
        svg.append(
            f'<text x="{cx + cell_w - 10}" y="{cy + 23}" text-anchor="end" fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="11.5">{html.escape(pct_str)}</text>'
        )
        svg.append(f'<rect x="{cx + 10}" y="{cy + cell_h - 6}" width="{cell_w - 20}" height="2" rx="1" fill="{t["track"]}"/>')
        svg.append(f'<rect x="{cx + 10}" y="{cy + cell_h - 6}" width="{share_w:.1f}" height="2" rx="1" fill="{lang_col}"/>')

    rows = (len(items) + cols - 1) // cols
    return start_y + rows * cell_h + max(0, rows - 1) * row_gap


def generate_card_svg(
    theme_name: str,
    sections: list[tuple[str, str, str, list[tuple[str, int, str, str | None]], int, list[tuple[str, int, str, str | None]], str]],
    icon_paths: dict[str, str],
    id_prefix: str,
    header_title: str | None = None,
    right_badge: str | None = None,
    top_accent_bar: bool = True,
) -> str:
    """Render a reusable Bento card SVG containing one or more language sections."""
    t = THEMES[theme_name]
    w = 820
    pad_x = 26
    inner_w = w - pad_x * 2
    cols = 3
    cell_h = 44
    row_gap = 10

    y = 74 if header_title else 24
    for _, _, _, shown_items, _, _, has_bar in sections:
        rows = (len(shown_items) + cols - 1) // cols
        y += 22 + (18 if has_bar == "yes" else 4) + rows * cell_h + max(0, rows - 1) * row_gap + 22
    total_h = max(110, y + 6)

    svg: list[str] = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{total_h}" viewBox="0 0 {w} {total_h}" fill="none">',
        "<defs>",
        f'  <linearGradient id="{id_prefix}-accent-{theme_name}" x1="0" y1="0" x2="{w}" y2="0" gradientUnits="userSpaceOnUse">',
        f'    <stop offset="0%" stop-color="{t["accent"]}"/>',
        f'    <stop offset="100%" stop-color="{t["accent2"]}"/>',
        "  </linearGradient>",
        f'  <clipPath id="{id_prefix}-clip-{theme_name}"><rect x="1" y="1" width="{w - 2}" height="{total_h - 2}" rx="14"/></clipPath>',
        "</defs>",
        f'<g clip-path="url(#{id_prefix}-clip-{theme_name})">',
        f'  <rect x="1" y="1" width="{w - 2}" height="{total_h - 2}" rx="14" fill="{t["bg"]}"/>',
    ]
    if top_accent_bar:
        svg.append(f'  <rect x="0" y="0" width="{w}" height="3" fill="url(#{id_prefix}-accent-{theme_name})"/>')
    svg.extend([
        "</g>",
        f'<rect x="1" y="1" width="{w - 2}" height="{total_h - 2}" rx="14" stroke="{t["border"]}" stroke-width="1.2"/>',
    ])

    if header_title:
        svg.append(
            f'<text x="{pad_x}" y="38" fill="{t["text"]}" font-family="{FONT_SANS}" font-size="17" font-weight="700">{html.escape(header_title)}</text>'
        )
        if right_badge:
            svg.append(
                f'<rect x="{w - pad_x - 210}" y="19" width="210" height="26" rx="13" fill="{t["pill_bg"]}" stroke="{t["pill_border"]}" stroke-width="1"/>'
            )
            svg.append(
                f'<text x="{w - pad_x - 105}" y="36" text-anchor="middle" fill="{t["pill_text"]}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">{html.escape(right_badge)}</text>'
            )
        svg.append(f'<line x1="{pad_x}" y1="56" x2="{w - pad_x}" y2="56" stroke="{t["border"]}" stroke-width="1"/>')

    cur_y = 76 if header_title else 24
    for sec_idx, (_, sec_label, fallback_hex, shown_items, cat_total, all_items, has_bar) in enumerate(sections):
        right_label = f"Top {len(shown_items)} of {len(all_items)}" if len(shown_items) < len(all_items) and id_prefix == "prog" else (
            f"+{len(shown_items)} languages" if id_prefix == "more" else f"{len(all_items)} total"
        )
        svg.append(
            f'<text x="{pad_x}" y="{cur_y + 12}" fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="0.8">{html.escape(sec_label.upper())}</text>'
        )
        svg.append(
            f'<text x="{w - pad_x}" y="{cur_y + 12}" text-anchor="end" fill="{t["muted"]}" font-family="{FONT_MONO}" font-size="11">{html.escape(right_label)}</text>'
        )
        cur_y += 22

        if has_bar == "yes":
            bar_items = [(name, b, adapt_color_for_theme(col or fallback_hex, theme_name)) for name, b, col, _ in all_items]
            svg.extend(_render_stacked_bar(bar_items, cat_total, pad_x, cur_y, inner_w, 8, f"{id_prefix}-bar-{theme_name}-{sec_idx}", t["track"]))
            cur_y += 18
        else:
            cur_y += 4

        cur_y = _render_grid_cells(svg, shown_items, cat_total, fallback_hex, icon_paths, theme_name, pad_x, cur_y, inner_w)
        cur_y += 22

    svg.append("</svg>")
    return "\n".join(svg)


def generate_toggle_dots_svg(theme_name: str) -> str:
    """Render a full-width neutral ellipsis (...) divider bar for <summary>."""
    t = THEMES[theme_name]
    w, h = 800, 26
    cx = w // 2
    cy = h // 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  <defs>
    <linearGradient id="wing-left-{theme_name}" x1="22" y1="0" x2="{cx - 34}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['border']}" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0.85"/>
    </linearGradient>
    <linearGradient id="wing-right-{theme_name}" x1="{cx + 34}" y1="0" x2="{w - 22}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['accent2']}" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0.18"/>
    </linearGradient>
  </defs>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="9" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1.1"/>
  <line x1="22" y1="{cy}" x2="{cx - 32}" y2="{cy}" stroke="url(#wing-left-{theme_name})" stroke-width="1.5" stroke-linecap="round"/>
  <line x1="{cx + 32}" y1="{cy}" x2="{w - 22}" y2="{cy}" stroke="url(#wing-right-{theme_name})" stroke-width="1.5" stroke-linecap="round"/>
  <circle cx="{cx - 12}" cy="{cy}" r="2.6" fill="{t['accent']}"/>
  <circle cx="{cx}" cy="{cy}" r="2.6" fill="{t['accent2']}"/>
  <circle cx="{cx + 12}" cy="{cy}" r="2.6" fill="{t['accent']}"/>
</svg>
"""


def build_sections_data(
    lang_bytes: dict[str, int],
    linguist_meta: dict[str, dict[str, str]],
    icon_exact: dict[str, str],
    icon_titles: list[tuple[str, str]],
) -> list[tuple[str, str, str, list[tuple[str, int, str, str | None]]]]:
    grouped: dict[str, list[tuple[str, int, str, str | None]]] = {key: [] for key, _, _ in CATEGORY_SPECS}

    for lang, total_bytes in lang_bytes.items():
        if total_bytes <= 0:
            continue
        meta = linguist_meta.get(lang.lower(), {})
        ltype = meta.get("type", "other")
        if ltype not in grouped:
            ltype = "other"
        color = meta.get("color", "")
        slug = resolve_icon_slug(lang, icon_exact, icon_titles)
        grouped[ltype].append((lang, total_bytes, color, slug))

    result = []
    for cat_key, cat_title, fallback_hex in CATEGORY_SPECS:
        items = sorted(grouped[cat_key], key=lambda item: (-item[1], item[0].lower()))
        if items:
            result.append((cat_key, cat_title, fallback_hex, items))
    return result


def render_readme_section(
    repo_owner: str,
    repo_name: str,
    svg_version: str,
    has_more_prog: bool,
    has_secondary: bool,
) -> str:
    """Assemble Top Programming -> collapsible More Programming -> Markup & Other sections."""
    base_raw = f"https://raw.githubusercontent.com/{repo_owner}/{repo_name}/main/assets"

    lines = [
        '<p align="center">',
        "  <picture>",
        f'    <source media="(prefers-color-scheme: dark)" srcset="{base_raw}/languages-prog-dark.svg?v={svg_version}" />',
        f'    <source media="(prefers-color-scheme: light)" srcset="{base_raw}/languages-prog-light.svg?v={svg_version}" />',
        f'    <img src="{base_raw}/languages-prog-dark.svg?v={svg_version}" alt="Programming Languages" />',
        "  </picture>",
        "</p>",
    ]

    if has_more_prog:
        lines.extend([
            '<div align="center">',
            "<details>",
            "  <summary>",
            "    <picture>",
            f'      <source media="(prefers-color-scheme: dark)" srcset="{base_raw}/toggle-dots-dark.svg?v={svg_version}" />',
            f'      <source media="(prefers-color-scheme: light)" srcset="{base_raw}/toggle-dots-light.svg?v={svg_version}" />',
            f'      <img src="{base_raw}/toggle-dots-dark.svg?v={svg_version}" alt="Expand remaining programming languages" width="800" />',
            "    </picture>",
            "  </summary>",
            "",
            '  <p align="center">',
            "    <picture>",
            f'      <source media="(prefers-color-scheme: dark)" srcset="{base_raw}/languages-more-dark.svg?v={svg_version}" />',
            f'      <source media="(prefers-color-scheme: light)" srcset="{base_raw}/languages-more-light.svg?v={svg_version}" />',
            f'      <img src="{base_raw}/languages-more-dark.svg?v={svg_version}" alt="Additional Programming Languages" />',
            "    </picture>",
            "  </p>",
            "</details>",
            "</div>",
        ])

    if has_secondary:
        lines.extend([
            '<p align="center">',
            "  <picture>",
            f'    <source media="(prefers-color-scheme: dark)" srcset="{base_raw}/languages-secondary-dark.svg?v={svg_version}" />',
            f'    <source media="(prefers-color-scheme: light)" srcset="{base_raw}/languages-secondary-light.svg?v={svg_version}" />',
            f'    <img src="{base_raw}/languages-secondary-dark.svg?v={svg_version}" alt="Markup, Styling and Data Languages" />',
            "  </picture>",
            "</p>",
        ])

    return "\n".join(lines)


def update_readme(readme_path: Path, section_markdown: str) -> None:
    content = readme_path.read_text(encoding="utf-8")
    replacement = f"{START_MARKER}\n{section_markdown}\n{END_MARKER}"
    pattern = re.compile(rf"{re.escape(START_MARKER)}.*?{re.escape(END_MARKER)}", re.DOTALL)
    if not pattern.search(content):
        raise RuntimeError(f"Could not find {START_MARKER} ... {END_MARKER} markers in {readme_path}")
    readme_path.write_text(pattern.sub(lambda _: replacement, content, count=1), encoding="utf-8")


def write_all_language_svgs(
    assets_dir: Path,
    sections_data: list[tuple[str, str, str, list[tuple[str, int, str, str | None]]]],
    icon_paths: dict[str, str],
    repo_count: int,
    total_langs: int,
) -> tuple[str, bool, bool]:
    assets_dir.mkdir(parents=True, exist_ok=True)
    digest = hashlib.sha256()

    prog_sec = next((s for s in sections_data if s[0] == "programming"), None)
    other_secs = [s for s in sections_data if s[0] != "programming"]
    has_more_prog = bool(prog_sec and len(prog_sec[3]) > PRIMARY_GRID_LIMIT)
    has_secondary = bool(other_secs)

    for theme in ("dark", "light"):
        files: dict[str, str] = {}
        if prog_sec:
            _, title, hex_fb, items = prog_sec
            total_b = sum(b for _, b, _, _ in items)
            top_items = items[:PRIMARY_GRID_LIMIT]
            rest_items = items[PRIMARY_GRID_LIMIT:]

            files[f"languages-prog-{theme}.svg"] = generate_card_svg(
                theme,
                [("programming", title, hex_fb, top_items, total_b, items, "yes")],
                icon_paths,
                "prog",
                header_title="Technologies & Languages",
                right_badge=f"{repo_count} repos  •  {total_langs} langs",
                top_accent_bar=True,
            )
            if rest_items:
                files[f"languages-more-{theme}.svg"] = generate_card_svg(
                    theme,
                    [("programming", "Remaining Programming Languages", hex_fb, rest_items, total_b, items, "no")],
                    icon_paths,
                    "more",
                    header_title=None,
                    right_badge=None,
                    top_accent_bar=False,
                )
                files[f"toggle-dots-{theme}.svg"] = generate_toggle_dots_svg(theme)

        if other_secs:
            sec_specs = [
                (k, t_name, fb, items, sum(b for _, b, _, _ in items), items, "yes")
                for k, t_name, fb, items in other_secs
            ]
            files[f"languages-secondary-{theme}.svg"] = generate_card_svg(
                theme,
                sec_specs,
                icon_paths,
                "sec",
                header_title=None,
                right_badge=None,
                top_accent_bar=False,
            )

        for fname in sorted(files):
            xml_str = files[fname]
            ET.fromstring(xml_str)
            (assets_dir / fname).write_text(xml_str, encoding="utf-8")
            digest.update(xml_str.encode("utf-8"))

    return digest.hexdigest()[:8], has_more_prog, has_secondary


def main() -> int:
    owner = os.environ.get("REPO_OWNER", "IPOleksenko")
    repo_name = os.environ.get("REPO_NAME", owner)
    pat_token = os.environ.get("GH_PAT", "").strip() or None
    fallback_token = os.environ.get("GITHUB_TOKEN", "").strip() or None
    include_forks = os.environ.get("INCLUDE_FORKS", "false").lower() == "true"
    assets_dir = Path(os.environ.get("ASSETS_DIR", "assets"))
    readme_path = Path(os.environ.get("README_PATH", "README.md"))

    total_repos, pub_c, priv_c, lang_bytes = fetch_language_totals(owner, pat_token, fallback_token, include_forks)
    print(f"Found {total_repos} owned repositories ({pub_c} public, {priv_c} private).")

    linguist_meta = parse_linguist_meta(http_get_text(LINGUIST_YML_URL))
    icon_exact, icon_titles = build_simple_icons_index(http_get_json(SIMPLE_ICONS_JSON_URL))
    sections_data = build_sections_data(lang_bytes, linguist_meta, icon_exact, icon_titles)

    all_slugs = [slug for _, _, _, items in sections_data for _, _, _, slug in items if slug]
    icon_paths = fetch_icon_paths(all_slugs)

    svg_version, has_more_prog, has_secondary = write_all_language_svgs(
        assets_dir, sections_data, icon_paths, total_repos, len(lang_bytes),
    )
    update_readme(readme_path, render_readme_section(owner, repo_name, svg_version, has_more_prog, has_secondary))
    print(f"Generated language SVGs (v={svg_version}) and updated {readme_path} ({total_repos} repos, {len(lang_bytes)} langs).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Generate cohesive dark/light Hero Banner SVGs for IPOleksenko."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_languages import FONT_MONO, FONT_SANS, THEMES  # noqa: E402


def generate_banner_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 820, 154
    glow_op = "0.22" if theme_name == "dark" else "0.14"
    grid_col = "#1f2937" if theme_name == "dark" else "#e2e8f0"
    sigil_stroke = t["accent"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg']}"/>
    </linearGradient>
    <linearGradient id="accent-line-{theme_name}" x1="0" y1="0" x2="{w}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="60%" stop-color="{t['accent2']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="orb-{theme_name}" cx="79%" cy="50%" r="36%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="{glow_op}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </radialGradient>
    <pattern id="dots-{theme_name}" width="22" height="22" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1" fill="{grid_col}"/>
    </pattern>
    <clipPath id="banner-clip-{theme_name}">
      <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14"/>
    </clipPath>
  </defs>

  <g clip-path="url(#banner-clip-{theme_name})">
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#bg-{theme_name})"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#dots-{theme_name})"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#orb-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="3" fill="url(#accent-line-{theme_name})"/>

    <!-- Minimalist geometric motif echoing the profile avatar -->
    <g transform="translate(646, 12)" opacity="0.9">
      <circle cx="65" cy="65" r="54" stroke="{sigil_stroke}" stroke-width="2" stroke-opacity="0.35"/>
      <circle cx="65" cy="65" r="40" stroke="{t['accent2']}" stroke-width="1.2" stroke-dasharray="5 5" stroke-opacity="0.45"/>
      <polygon points="65,20 105,90 25,90" stroke="{sigil_stroke}" stroke-width="2.5" stroke-linejoin="round" stroke-opacity="0.75"/>
      <line x1="20" y1="65" x2="110" y2="65" stroke="{t['accent2']}" stroke-width="1.5" stroke-opacity="0.5"/>
      <circle cx="65" cy="65" r="4.5" fill="{sigil_stroke}"/>
    </g>
  </g>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" stroke="{t['border']}" stroke-width="1.2"/>

  <!-- Identity & Bio -->
  <rect x="32" y="24" width="128" height="24" rx="12" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <text x="96" y="40" text-anchor="middle" fill="{t['pill_text']}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">@IPOleksenko</text>

  <text x="32" y="90" fill="{t['text']}" font-family="{FONT_SANS}" font-size="34" font-weight="800" letter-spacing="-0.5">Ivan Oleksenko</text>
  <text x="32" y="122" fill="{t['muted']}" font-family="{FONT_MONO}" font-size="13.5" font-weight="600" letter-spacing="0.8">THE UNIVERSE DOESN'T MAKE SENSE.</text>
</svg>
"""


def main() -> None:
    assets_dir = Path("assets")
    assets_dir.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (assets_dir / f"banner-{theme}.svg").write_text(generate_banner_svg(theme), encoding="utf-8")
    print("Generated clean hero banners in assets/.")


if __name__ == "__main__":
    main()

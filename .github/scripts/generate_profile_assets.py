#!/usr/bin/env python3
"""Generate cohesive animated & responsive dark/light Hero Banner, Platforms, and Contacts Bento SVGs."""

from __future__ import annotations

import html
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from update_languages import FONT_MONO, FONT_SANS, TILE_1_H, TILE_1_W, TILE_H, TILE_W, THEMES, adapt_color_for_theme  # noqa: E402

SOCIAL_ICONS: dict[str, str] = {
    "windows": "M0 0h11.3v11.3H0zm12.7 0H24v11.3H12.7zM0 12.7h11.3V24H0zm12.7 0H24V24H12.7z",
    "linux": "M12.504 0c-.155 0-.315.008-.48.021-4.226.333-3.105 4.807-3.17 6.298-.076 1.092-.3 1.953-1.05 3.02-.885 1.051-2.127 2.75-2.716 4.521-.278.832-.41 1.684-.287 2.489a.424.424 0 00-.11.135c-.26.268-.45.6-.663.839-.199.199-.485.267-.797.4-.313.136-.658.269-.864.68-.09.189-.136.394-.132.602 0 .199.027.4.055.536.058.399.116.728.04.97-.249.68-.28 1.145-.106 1.484.174.334.535.47.94.601.81.2 1.91.135 2.774.6.926.466 1.866.67 2.616.47.526-.116.97-.464 1.208-.946.587-.003 1.23-.269 2.26-.334.699-.058 1.574.267 2.577.2.025.134.063.198.114.333l.003.003c.391.778 1.113 1.132 1.884 1.071.771-.06 1.592-.536 2.257-1.306.631-.765 1.683-1.084 2.378-1.503.348-.199.629-.469.649-.853.023-.4-.2-.811-.714-1.376v-.097l-.003-.003c-.17-.2-.25-.535-.338-.926-.085-.401-.182-.786-.492-1.046h-.003c-.059-.054-.123-.067-.188-.135a.357.357 0 00-.19-.064c.431-1.278.264-2.55-.173-3.694-.533-1.41-1.465-2.638-2.175-3.483-.796-1.005-1.576-1.957-1.56-3.368.026-2.152.236-6.133-3.544-6.139zm.529 3.405h.013c.213 0 .396.062.584.198.19.135.33.332.438.533.105.259.158.459.166.724 0-.02.006-.04.006-.06v.105a.086.086 0 01-.004-.021l-.004-.024a1.807 1.807 0 01-.15.706.953.953 0 01-.213.335.71.71 0 00-.088-.042c-.104-.045-.198-.064-.284-.133a1.312 1.312 0 00-.22-.066c.05-.06.146-.133.183-.198.053-.128.082-.264.088-.402v-.02a1.21 1.21 0 00-.061-.4c-.045-.134-.101-.2-.183-.333-.084-.066-.167-.132-.267-.132h-.016c-.093 0-.176.03-.262.132a.8.8 0 00-.205.334 1.18 1.18 0 00-.09.4v.019c.002.089.008.179.02.267-.193-.067-.438-.135-.607-.202a1.635 1.635 0 01-.018-.2v-.02a1.772 1.772 0 01.15-.768c.082-.22.232-.406.43-.533a.985.985 0 01.594-.2zm-2.962.059h.036c.142 0 .27.048.399.135.146.129.264.288.344.465.09.199.14.4.153.667v.004c.007.134.006.2-.002.266v.08c-.03.007-.056.018-.083.024-.152.055-.274.135-.393.2.012-.09.013-.18.003-.267v-.015c-.012-.133-.04-.2-.082-.333a.613.613 0 00-.166-.267.248.248 0 00-.183-.064h-.021c-.071.006-.13.04-.186.132a.552.552 0 00-.12.27.944.944 0 00-.023.33v.015c.012.135.037.2.08.334.046.134.098.2.166.268.01.009.02.018.034.024-.07.057-.117.07-.176.136a.304.304 0 01-.131.068 2.62 2.62 0 01-.275-.402 1.772 1.772 0 01-.155-.667 1.759 1.759 0 01.08-.668 1.43 1.43 0 01.283-.535c.128-.133.26-.2.418-.2zm1.37 1.706c.332 0 .733.065 1.216.399.293.2.523.269 1.052.468h.003c.255.136.405.266.478.399v-.131a.571.571 0 01.016.47c-.123.31-.516.643-1.063.842v.002c-.268.135-.501.333-.775.465-.276.135-.588.292-1.012.267a1.139 1.139 0 01-.448-.067 3.566 3.566 0 01-.322-.198c-.195-.135-.363-.332-.612-.465v-.005h-.005c-.4-.246-.616-.512-.686-.71-.07-.268-.005-.47.193-.6.224-.135.38-.271.483-.336.104-.074.143-.102.176-.131h.002v-.003c.169-.202.436-.47.839-.601.139-.036.294-.065.466-.065zm2.8 2.142c.358 1.417 1.196 3.475 1.735 4.473.286.534.855 1.659 1.102 3.024.156-.005.33.018.513.064.646-1.671-.546-3.467-1.089-3.966-.22-.2-.232-.335-.123-.335.59.534 1.365 1.572 1.646 2.757.13.535.16 1.104.021 1.67.067.028.135.06.205.067 1.032.534 1.413.938 1.23 1.537v-.043c-.06-.003-.12 0-.18 0h-.016c.151-.467-.182-.825-1.065-1.224-.915-.4-1.646-.336-1.77.465-.008.043-.013.066-.018.135-.068.023-.139.053-.209.064-.43.268-.662.669-.793 1.187-.13.533-.17 1.156-.205 1.869v.003c-.02.334-.17.838-.319 1.35-1.5 1.072-3.58 1.538-5.348.334a2.645 2.645 0 00-.402-.533 1.45 1.45 0 00-.275-.333c.182 0 .338-.03.465-.067a.615.615 0 00.314-.334c.108-.267 0-.697-.345-1.163-.345-.467-.931-.995-1.788-1.521-.63-.4-.986-.87-1.15-1.396-.165-.534-.143-1.085-.015-1.645.245-1.07.873-2.11 1.274-2.763.107-.065.037.135-.408.974-.396.751-1.14 2.497-.122 3.854a8.123 8.123 0 01.647-2.876c.564-1.278 1.743-3.504 1.836-5.268.048.036.217.135.289.202.218.133.38.333.59.465.21.201.477.335.876.335.039.003.075.006.11.006.412 0 .73-.134.997-.268.29-.134.52-.334.74-.4h.005c.467-.135.835-.402 1.044-.7zm2.185 8.958c.037.6.343 1.245.882 1.377.588.134 1.434-.333 1.791-.765l.211-.01c.315-.007.577.01.847.268l.003.003c.208.199.305.53.391.876.085.4.154.78.409 1.066.486.527.645.906.636 1.14l.003-.007v.018l-.003-.012c-.015.262-.185.396-.498.595-.63.401-1.746.712-2.457 1.57-.618.737-1.37 1.14-2.036 1.191-.664.053-1.237-.2-1.574-.898l-.005-.003c-.21-.4-.12-1.025.056-1.69.176-.668.428-1.344.463-1.897.037-.714.076-1.335.195-1.814.12-.465.308-.797.641-.984l.045-.022zm-10.814.049h.01c.053 0 .105.005.157.014.376.055.706.333 1.023.752l.91 1.664.003.003c.243.533.754 1.064 1.189 1.637.434.598.77 1.131.729 1.57v.006c-.057.744-.48 1.148-1.125 1.294-.645.135-1.52.002-2.395-.464-.968-.536-2.118-.469-2.857-.602-.369-.066-.61-.2-.723-.4-.11-.2-.113-.602.123-1.23v-.004l.002-.003c.117-.334.03-.752-.027-1.118-.055-.401-.083-.71.043-.94.16-.334.396-.4.69-.533.294-.135.64-.202.915-.47h.002v-.002c.256-.268.445-.601.668-.838.19-.201.38-.336.663-.336zm7.159-9.074c-.435.201-.945.535-1.488.535-.542 0-.97-.267-1.28-.466-.154-.134-.28-.268-.373-.335-.164-.134-.144-.333-.074-.333.109.016.129.134.199.2.096.066.215.2.36.333.292.2.68.467 1.167.467.485 0 1.053-.267 1.398-.466.195-.135.445-.334.648-.467.156-.136.149-.267.279-.267.128.016.034.134-.147.332a8.097 8.097 0 01-.69.468zm-1.082-1.583V5.64c-.006-.02.013-.042.029-.05.074-.043.18-.027.26.004.063 0 .16.067.15.135-.006.049-.085.066-.135.066-.055 0-.092-.043-.141-.068-.052-.018-.146-.008-.163-.065zm-.551 0c-.02.058-.113.049-.166.066-.047.025-.086.068-.14.068-.05 0-.13-.02-.136-.068-.01-.066.088-.133.15-.133.08-.031.184-.047.259-.005.019.009.036.03.03.05v.02h.003z",
    "android": "M18.4395 5.5586c-.675 1.1664-1.352 2.3318-2.0274 3.498-.0366-.0155-.0742-.0286-.1113-.043-1.8249-.6957-3.484-.8-4.42-.787-1.8551.0185-3.3544.4643-4.2597.8203-.084-.1494-1.7526-3.021-2.0215-3.4864a1.1451 1.1451 0 0 0-.1406-.1914c-.3312-.364-.9054-.4859-1.379-.203-.475.282-.7136.9361-.3886 1.5019 1.9466 3.3696-.0966-.2158 1.9473 3.3593.0172.031-.4946.2642-1.3926 1.0177C2.8987 12.176.452 14.772 0 18.9902h24c-.119-1.1108-.3686-2.099-.7461-3.0683-.7438-1.9118-1.8435-3.2928-2.7402-4.1836a12.1048 12.1048 0 0 0-2.1309-1.6875c.6594-1.122 1.312-2.2559 1.9649-3.3848.2077-.3615.1886-.7956-.0079-1.1191a1.1001 1.1001 0 0 0-.8515-.5332c-.5225-.0536-.9392.3128-1.0488.5449zm-.0391 8.461c.3944.5926.324 1.3306-.1563 1.6503-.4799.3197-1.188.0985-1.582-.4941-.3944-.5927-.324-1.3307.1563-1.6504.4727-.315 1.1812-.1086 1.582.4941zM7.207 13.5273c.4803.3197.5506 1.0577.1563 1.6504-.394.5926-1.1038.8138-1.584.4941-.48-.3197-.5503-1.0577-.1563-1.6504.4008-.6021 1.1087-.8106 1.584-.4941z",
    "github": "M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 24 12.297c0-6.627-5.373-12-12-12",
    "telegram": "M11.944 0A12 12 0 0 0 0 12a12 12 0 0 0 12 12 12 12 0 0 0 12-12A12 12 0 0 0 12 0a12 12 0 0 0-.056 0zm4.962 7.224c.1-.002.321.023.465.14a.506.506 0 0 1 .171.325c.016.093.036.306.02.472-.18 1.898-.962 6.502-1.36 8.627-.168.9-.499 1.201-.82 1.23-.696.065-1.225-.46-1.9-.902-1.056-.693-1.653-1.124-2.678-1.8-1.185-.78-.417-1.21.258-1.91.177-.184 3.247-2.977 3.307-3.23.007-.032.014-.15-.056-.212s-.174-.041-.249-.024c-.106.024-1.793 1.14-5.061 3.345-.48.33-.913.49-1.302.48-.428-.008-1.252-.241-1.865-.44-.752-.245-1.349-.374-1.297-.789.027-.216.325-.437.893-.663 3.498-1.524 5.83-2.529 6.998-3.014 3.332-1.386 4.025-1.627 4.476-1.635z",
    "gmail": "M24 5.457v13.909c0 .904-.732 1.636-1.636 1.636h-3.819V11.73L12 16.64l-6.545-4.91v9.273H1.636A1.636 1.636 0 0 1 0 19.366V5.457c0-2.023 2.309-3.178 3.927-1.964L5.455 4.64 12 9.548l6.545-4.91 1.528-1.145C21.69 2.28 24 3.434 24 5.457z",
}

ENV_CARDS = [
    ("env-windows", "Windows", "OS  •  Desktop", "windows", "#38bdf8"),
    ("env-linux", "Linux", "OS  •  System", "linux", "#f59e0b"),
    ("env-android", "Android", "OS  •  Mobile", "android", "#10b981"),
]

CONNECT_CARDS = [
    ("connect-github", "GitHub", "@IPOleksenko", "github", "#00d2c6"),
    ("connect-telegram", "Telegram", "@IPOleksenko", "telegram", "#38bdf8"),
    ("connect-email", "Email", "1ipooip1@gmail.com", "gmail", "#f43f5e"),
]


def _cyber_anarchy_markup(t: dict[str, str], tx: int, ty: int) -> str:
    """Raw sketched multi-stroke cyber-anarchy SVG with animated telemetry arcs and glitch echo."""
    a1, a2 = t["accent"], t["accent2"]
    return f"""
    <g transform="translate({tx}, {ty})">
      <g>
        <animateTransform attributeName="transform" type="rotate" from="0 82 82" to="360 82 82" dur="28s" repeatCount="indefinite"/>
        <path d="M 18 65 A 66 66 0 0 1 112 22" stroke="{a2}" stroke-width="1.3" stroke-opacity="0.48" fill="none"/>
        <path d="M 141 92 A 66 66 0 0 1 56 143" stroke="{a1}" stroke-width="1.3" stroke-dasharray="14 6 4 6" stroke-opacity="0.42" fill="none"/>
      </g>
      <g>
        <animateTransform attributeName="transform" type="rotate" from="360 82 82" to="0 82 82" dur="22s" repeatCount="indefinite"/>
        <circle cx="82" cy="82" r="56" stroke="{a2}" stroke-width="1.1" stroke-dasharray="4 9 18 9" stroke-opacity="0.38" fill="none"/>
      </g>

      <path d="M 96 34 C 122 41 136 65 132 92 C 129 116 108 134 81 134 C 52 134 31 112 31 83 C 31 59 46 39 71 34"
            stroke="{a1}" stroke-width="3.4" stroke-linecap="butt" stroke-opacity="0.88" fill="none"/>
      <path d="M 35 66 C 41 42 64 29 90 32 C 117 36 135 58 134 86 C 133 108 119 124 100 131"
            stroke="{a2}" stroke-width="1.6" stroke-linecap="butt" stroke-opacity="0.58" fill="none"/>
      <path d="M 48 124 C 36 113 30 98 31 81" stroke="{a1}" stroke-width="5.0" stroke-opacity="0.42" fill="none"/>

      <path d="M 88 9 Q 61 74 28 153" stroke="{a1}" stroke-width="4.4" stroke-linecap="butt" fill="none"/>
      <path d="M 85 11 L 106 82 L 103 86 L 128 155" stroke="{a1}" stroke-width="3.6" stroke-linecap="butt" stroke-linejoin="miter" fill="none"/>
      <path d="M 88 12 Q 66 72 39 144" stroke="{a2}" stroke-width="1.5" stroke-opacity="0.7" fill="none"/>

      <path d="M 6 109 Q 76 86 159 69" stroke="{a1}" stroke-width="4.2" stroke-linecap="butt" fill="none"/>
      <path d="M 14 101 L 146 77" stroke="{a2}" stroke-width="1.8" stroke-opacity="0.75" fill="none"/>

      <g class="glitch-a">
        <path d="M 91 9 Q 63 74 31 151 M 87 12 L 130 153 M 8 107 L 157 71" stroke="{a2}" stroke-width="1.6" stroke-opacity="0.65" fill="none"/>
      </g>

      <line x1="120" y1="30" x2="129" y2="21" stroke="{a2}" stroke-width="1.6" stroke-opacity="0.65"/>
      <line x1="20" y1="126" x2="10" y2="132" stroke="{a1}" stroke-width="1.8" stroke-opacity="0.65"/>
      <line x1="145" y1="88" x2="155" y2="91" stroke="{a2}" stroke-width="1.4" stroke-opacity="0.55"/>
    </g>"""


def generate_banner_svg(theme_name: str) -> str:
    t = THEMES[theme_name]
    w, h = 804, 210
    glow_op = "0.24" if theme_name == "dark" else "0.14"
    grid_col = "#1f2937" if theme_name == "dark" else "#e2e8f0"
    anarchy_group = _cyber_anarchy_markup(t, 590, 23)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  <defs>
    <linearGradient id="bg-{theme_name}" x1="0" y1="0" x2="{w}" y2="{h}" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['bg']}"/>
      <stop offset="100%" stop-color="{t['card_bg']}"/>
    </linearGradient>
    <linearGradient id="accent-line-{theme_name}" x1="0" y1="0" x2="{w}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{t['accent']}"/>
      <stop offset="65%" stop-color="{t['accent2']}"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="scan-beam-{theme_name}" x1="0" y1="0" x2="180" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.85"/>
      <stop offset="100%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <radialGradient id="orb-{theme_name}" cx="81%" cy="50%" r="34%">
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
  <style>
    .pill-text {{ font-size: 13px; }}
    .name-text {{ font-size: 40px; }}
    .bio-text {{ font-size: 15px; }}
    @keyframes glitchShift {{
      0%, 88%, 100% {{ transform: translate(0px, 0px); opacity: 0.25; }}
      90% {{ transform: translate(3px, -1px); opacity: 0.9; }}
      92% {{ transform: translate(-2px, 1px); opacity: 0.85; }}
      94% {{ transform: translate(2px, 0px); opacity: 0.5; }}
    }}
    .glitch-a {{ animation: glitchShift 4.5s steps(1) infinite; }}
    @media (max-width: 480px) {{
      .pill-text {{ font-size: 17.5px; }}
      .name-text {{ font-size: 48px; }}
      .bio-text {{ font-size: 21px; letter-spacing: 0.2px; }}
    }}
  </style>

  <g clip-path="url(#banner-clip-{theme_name})">
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" fill="url(#bg-{theme_name})"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#dots-{theme_name})"/>
    <rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#orb-{theme_name})"/>
    <rect x="0" y="0" width="{w}" height="3" fill="url(#accent-line-{theme_name})"/>
    <rect x="-180" y="0" width="180" height="3" fill="url(#scan-beam-{theme_name})">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{w + 180} 0" dur="5.5s" repeatCount="indefinite"/>
    </rect>
    {anarchy_group}
  </g>

  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="14" stroke="{t['border']}" stroke-width="1.2"/>

  <rect x="30" y="27" width="188" height="32" rx="16" fill="{t['pill_bg']}" stroke="{t['pill_border']}" stroke-width="1"/>
  <circle cx="48" cy="43" r="3.5" fill="{t['accent']}"/>
  <circle cx="48" cy="43" r="3.5" stroke="{t['accent']}" stroke-width="1.5" fill="none">
    <animate attributeName="r" values="3.5;8.5" dur="2.4s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0.85;0" dur="2.4s" repeatCount="indefinite"/>
  </circle>
  <text class="pill-text" x="130" y="48" text-anchor="middle" fill="{t['pill_text']}" font-family="{FONT_MONO}" font-weight="600">@IPOleksenko</text>

  <text class="name-text" x="30" y="118" fill="{t['text']}" font-family="{FONT_SANS}" font-weight="800" letter-spacing="-0.6">Ivan Oleksenko</text>
  <text class="bio-text" x="30" y="162" fill="{t['muted']}" font-family="{FONT_MONO}" font-weight="600" letter-spacing="0.6">THE UNIVERSE DOESN'T MAKE SENSE.</text>
</svg>
"""


def generate_section_divider_svg(
    theme_name: str,
    section_id: str,
    title: str,
    subtitle: str,
    accent_key: str = "accent",
) -> str:
    """Render an animated responsive 804px section header bar for Platforms / Contacts."""
    t = THEMES[theme_name]
    w, h = 804, 60
    dot_col = t[accent_key]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none">
  <defs>
    <linearGradient id="{section_id}-rule-{theme_name}" x1="24" y1="0" x2="{w - 24}" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{dot_col}" stop-opacity="0.9"/>
      <stop offset="50%" stop-color="{t['accent2']}" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="{t['border']}" stop-opacity="0.18"/>
    </linearGradient>
    <linearGradient id="{section_id}-beam-{theme_name}" x1="0" y1="0" x2="140" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="{dot_col}" stop-opacity="0"/>
      <stop offset="50%" stop-color="#ffffff" stop-opacity="0.75"/>
      <stop offset="100%" stop-color="{t['accent2']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="{section_id}-line-clip-{theme_name}">
      <rect x="24" y="44" width="{w - 48}" height="3" rx="1.5"/>
    </clipPath>
  </defs>
  <style>
    .sec-title {{ font-size: 15px; }}
    .sec-sub {{ font-size: 11.5px; }}
    @media (max-width: 480px) {{
      .sec-title {{ font-size: 26px; }}
      .sec-sub {{ font-size: 20px; }}
    }}
  </style>
  <rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="12" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1.2"/>
  <circle cx="29" cy="25" r="3.5" fill="{dot_col}">
    <animate attributeName="opacity" values="1;0.35;1" dur="2.8s" repeatCount="indefinite"/>
  </circle>
  <text class="sec-title" x="42" y="30" fill="{t['text']}" font-family="{FONT_SANS}" font-weight="700">{html.escape(title)}</text>
  <text class="sec-sub" x="{w - 24}" y="30" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-weight="600">{html.escape(subtitle)}</text>
  <rect x="24" y="44" width="{w - 48}" height="3" rx="1.5" fill="url(#{section_id}-rule-{theme_name})"/>
  <g clip-path="url(#{section_id}-line-clip-{theme_name})">
    <rect x="-140" y="44" width="140" height="3" fill="url(#{section_id}-beam-{theme_name})">
      <animateTransform attributeName="transform" type="translate" from="0 0" to="{w + 140} 0" dur="5.5s" repeatCount="indefinite"/>
    </rect>
  </g>
</svg>
"""


def generate_badge_tile_svg(
    theme_name: str,
    title: str,
    subtitle: str,
    icon_slug: str,
    raw_hex: str,
    delay_s: float = 0.0,
    tile_w: int = TILE_W,
) -> str:
    """Render a standalone responsive Bento badge tile matching paired (402px) or full-row (831px) tiles."""
    t = THEMES[theme_name]
    is_full = tile_w >= TILE_1_W
    tile_h = TILE_1_H if is_full else TILE_H
    col = adapt_color_for_theme(raw_hex, theme_name)
    icon_d = SOCIAL_ICONS[icon_slug]
    cw, ch = tile_w - 6, tile_h - 8

    style_block = (
        """  <style>
    .b-title { font-size: 14px; }
    .b-sub { font-size: 12px; }
    @media (max-width: 480px) {
      .b-title { font-size: 27px; }
      .b-sub { font-size: 23px; }
      .b-icon { transform: translate(15px, 11px) scale(1.3); }
    }
  </style>"""
        if is_full
        else """  <style>
    .b-title { font-size: 14px; }
    .b-sub { font-size: 12px; }
    @media (max-width: 360px) {
      .b-title { font-size: 17px; }
      .b-sub { font-size: 14.5px; }
    }
  </style>"""
    )
    y_text = 37 if is_full else 29
    text_x = 56 if is_full else 44

    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{tile_w}" height="{tile_h}" viewBox="0 0 {tile_w} {tile_h}" fill="none">
{style_block}
  <rect x="3" y="1" width="{cw}" height="{ch}" rx="9" fill="{t['card_bg']}" stroke="{t['border']}" stroke-width="1"/>
  <rect x="3" y="9" width="3" height="{ch - 18}" rx="1.5" fill="{col}">
    <animate attributeName="opacity" values="0.65;1;0.65" begin="{delay_s:.1f}s" dur="3.4s" repeatCount="indefinite"/>
  </rect>
  <g class="b-icon" transform="translate(17, {21 if is_full else 14}) scale(0.7917)"><path d="{icon_d}" fill="{col}"/></g>
  <text class="b-title" x="{text_x}" y="{y_text}" fill="{t['text']}" font-family="{FONT_SANS}" font-weight="700">{html.escape(title)}</text>
  <text class="b-sub" x="{3 + cw - 12}" y="{y_text}" text-anchor="end" fill="{t['muted']}" font-family="{FONT_MONO}" font-weight="600">{html.escape(subtitle)}</text>
</svg>
"""


def main() -> None:
    assets_dir = Path("assets")
    assets_dir.mkdir(parents=True, exist_ok=True)
    for theme in ("dark", "light"):
        (assets_dir / f"hero-{theme}.svg").write_text(generate_banner_svg(theme), encoding="utf-8")
        (assets_dir / f"platforms-header-{theme}.svg").write_text(
            generate_section_divider_svg(theme, "plat", "Platforms", "OS  •  ENVIRONMENTS", "accent2"),
            encoding="utf-8",
        )
        (assets_dir / f"contacts-header-{theme}.svg").write_text(
            generate_section_divider_svg(theme, "cont", "Contacts", "DIRECT  •  LINKS", "accent"),
            encoding="utf-8",
        )
        stale = assets_dir / f"connect-header-{theme}.svg"
        if stale.exists():
            stale.unlink()
        for group in (ENV_CARDS, CONNECT_CARDS):
            n = len(group)
            for idx, (slug_id, title, sub, icon_slug, hex_c) in enumerate(group):
                w = TILE_1_W if (n % 2 == 1 and idx == n - 1) else TILE_W
                (assets_dir / f"{slug_id}-{theme}.svg").write_text(
                    generate_badge_tile_svg(theme, title, sub, icon_slug, hex_c, delay_s=(idx % 3) * 0.5, tile_w=w),
                    encoding="utf-8",
                )
    print("Generated responsive 2-col desktop / full-width mobile hero, Platforms, and Contacts assets.")


if __name__ == "__main__":
    main()

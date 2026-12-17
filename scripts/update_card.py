#!/usr/bin/env python3
"""
Generates a dark crimson Asta Devil Union (Black Clover) HUD GitHub Profile Card SVG
with Anti-Magic aura, animated crimson embers, 3D dot-matrix typography,
live GitHub stats, and an embedded base64 portrait.
"""

from __future__ import annotations

import base64
import html
import json
import os
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AVATAR_PATH = ROOT / "assets" / "avatar-anime.jpg"
OUTPUT_SVG = ROOT / "assets" / "profile-card.svg"

USERNAME = os.environ.get("GITHUB_USERNAME", "DamascoBruno")
DISPLAY_FIRST = os.environ.get("PROFILE_FIRST_NAME", "Bruno")
DISPLAY_LAST = os.environ.get("PROFILE_LAST_NAME", "Damasco")
TAGLINE = os.environ.get("PROFILE_TAGLINE", "ANTI-MAGIC // DEVIL UNION")
STACK = os.environ.get("PROFILE_STACK", "Python / AI / Full-Stack / React / Node.js")
SUBTITLE = os.environ.get("PROFILE_SUBTITLE", "Brazil  •  Surpass your limits — 1% every day")

# 5x7 dot-matrix font for crisp 3D-extruded typography (zero external font dependencies)
FONT_5X7: dict[str, list[str]] = {
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "F": ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    "G": ["01110", "10001", "10000", "10111", "10001", "10001", "01110"],
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "J": ["00111", "00010", "00010", "00010", "10010", "10010", "01100"],
    "K": ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "N": ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "P": ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    "Q": ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "T": ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    "U": ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    "V": ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    "W": ["10001", "10001", "10001", "10101", "10101", "11011", "10001"],
    "X": ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "Z": ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    " ": ["000", "000", "000", "000", "000", "000", "000"],
}


def render_dot_3d_text(text: str, start_x: float, start_y: float, step: float = 6.8, r: float = 2.2) -> str:
    """Render 3D-extruded dot-matrix typography (ash-white front + crimson mid + blood-red depth)."""
    depth_layer: list[str] = []
    mid_layer: list[str] = []
    front_layer: list[str] = []

    cursor_x = start_x
    for ch in text.upper():
        grid = FONT_5X7.get(ch, FONT_5X7[" "])
        cols = len(grid[0])
        for row_idx, row in enumerate(grid):
            for col_idx, bit in enumerate(row):
                if bit == "1":
                    cx = cursor_x + col_idx * step
                    cy = start_y + row_idx * step
                    # Deep blood-red 3D extruded shadow
                    depth_layer.append(
                        f'<circle cx="{cx + 3.2:.1f}" cy="{cy + 3.2:.1f}" r="{r:.2f}" fill="#7f1d1d" opacity="0.82"/>'
                    )
                    # Scarlet mid-glow layer
                    mid_layer.append(
                        f'<circle cx="{cx + 1.5:.1f}" cy="{cy + 1.5:.1f}" r="{r:.2f}" fill="#ef4444" opacity="0.65"/>'
                    )
                    # Crisp ash-white front face
                    front_layer.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.2f}" fill="#fef2f2"/>'
                    )
        cursor_x += (cols + 1.35) * step

    return (
        '<g class="dot-title">\n'
        + "  <g>" + "".join(depth_layer) + "</g>\n"
        + "  <g>" + "".join(mid_layer) + "</g>\n"
        + "  <g>" + "".join(front_layer) + "</g>\n"
        + "</g>"
    )


def fetch_github_stats(username: str, token: str | None) -> dict[str, int]:
    """Fetch public repos, total stars, contributions (last year), and followers."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "devil-union-profile-card-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    stats = {
        "repositories": 0,
        "stars": 0,
        "contributions": 0,
        "followers": 0,
    }

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
              totalCount
              nodes { stargazerCount }
            }
            contributionsCollection {
              contributionCalendar { totalContributions }
            }
          }
        }
        """
        payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
        req = urllib.request.Request(
            "https://api.github.com/graphql",
            data=payload,
            headers={**headers, "Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                user = data.get("data", {}).get("user")
                if user:
                    repos_data = user["repositories"]
                    stats["repositories"] = repos_data["totalCount"]
                    stats["stars"] = sum(n["stargazerCount"] for n in repos_data["nodes"])
                    stats["contributions"] = user["contributionsCollection"]["contributionCalendar"]["totalContributions"]
                    stats["followers"] = user["followers"]["totalCount"]
                    return stats
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}")

    try:
        req = urllib.request.Request(f"https://api.github.com/users/{username}", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            user = json.loads(resp.read().decode("utf-8"))
            stats["repositories"] = int(user.get("public_repos", 0))
            stats["followers"] = int(user.get("followers", 0))

        req_repos = urllib.request.Request(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
            headers=headers,
        )
        with urllib.request.urlopen(req_repos, timeout=15) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
            stats["stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"[warn] REST fetch failed (using placeholder stats): {exc}")

    return stats


def load_avatar_data_uri(path: Path) -> str:
    if not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def fmt_num(value: int) -> str:
    return f"{value:,}" if value > 0 else "—"


def build_svg(stats: dict[str, int], avatar_uri: str) -> str:
    first_dots = render_dot_3d_text(DISPLAY_FIRST, start_x=44, start_y=116, step=6.8, r=2.2)
    last_dots = render_dot_3d_text(DISPLAY_LAST, start_x=44, start_y=178, step=6.8, r=2.2)

    avatar_markup = (
        f'<image href="{avatar_uri}" x="596" y="62" width="248" height="248" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#portraitClip)" opacity="0.97"/>'
        if avatar_uri
        else '<rect x="596" y="62" width="248" height="248" fill="#120508" clip-path="url(#portraitClip)"/>'
    )

    repos_str = fmt_num(stats["repositories"])
    stars_str = fmt_num(stats["stars"])
    contribs_str = fmt_num(stats["contributions"])
    followers_str = fmt_num(stats["followers"])

    tagline_esc = html.escape(TAGLINE)
    username_esc = html.escape(USERNAME)
    stack_esc = html.escape(STACK)
    subtitle_esc = html.escape(SUBTITLE)

    return f'''<svg width="900" height="440" viewBox="0 0 900 440" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <!-- Pitch-Black Obsidian + Deep Devil Crimson Background -->
    <linearGradient id="cardBg" x1="0" y1="0" x2="900" y2="440" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#050203"/>
      <stop offset="48%" stop-color="#0f0407"/>
      <stop offset="100%" stop-color="#050103"/>
    </linearGradient>

    <!-- Crimson Anti-Magic Aura Glows -->
    <radialGradient id="auraCrimson" cx="0.80" cy="0.43" r="0.48">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.34"/>
      <stop offset="45%" stop-color="#991b1b" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#050203" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="auraAbyss" cx="0.16" cy="0.78" r="0.46">
      <stop offset="0%" stop-color="#b91c1c" stop-opacity="0.22"/>
      <stop offset="55%" stop-color="#450a0a" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#050203" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="auraTopLeft" cx="0.12" cy="0.14" r="0.36">
      <stop offset="0%" stop-color="#dc2626" stop-opacity="0.18"/>
      <stop offset="100%" stop-color="#050203" stop-opacity="0"/>
    </radialGradient>

    <!-- Neon Crimson Border -->
    <linearGradient id="borderGlow" x1="0" y1="0" x2="900" y2="440" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.62"/>
      <stop offset="38%" stop-color="#7f1d1d" stop-opacity="0.35"/>
      <stop offset="68%" stop-color="#991b1b" stop-opacity="0.42"/>
      <stop offset="100%" stop-color="#ef4444" stop-opacity="0.68"/>
    </linearGradient>

    <!-- Crimson Energy Bar -->
    <linearGradient id="energyFill" x1="44" y1="0" x2="360" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7f1d1d"/>
      <stop offset="55%" stop-color="#dc2626"/>
      <stop offset="100%" stop-color="#f87171"/>
    </linearGradient>

    <!-- HUD Divider Line -->
    <linearGradient id="dividerGrad" x1="44" y1="0" x2="856" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#ef4444" stop-opacity="0.06"/>
      <stop offset="22%" stop-color="#ef4444" stop-opacity="0.48"/>
      <stop offset="78%" stop-color="#dc2626" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="#ef4444" stop-opacity="0.06"/>
    </linearGradient>

    <!-- Anti-Magic Smoke Tendril Gradient -->
    <linearGradient id="smokeGrad" x1="0" y1="440" x2="420" y2="80" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#7f1d1d" stop-opacity="0.28"/>
      <stop offset="60%" stop-color="#dc2626" stop-opacity="0.10"/>
      <stop offset="100%" stop-color="#050203" stop-opacity="0"/>
    </linearGradient>

    <!-- Subtle Crimson Tech Grid -->
    <pattern id="hudGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#ef4444" stroke-width="0.5" stroke-opacity="0.075"/>
    </pattern>

    <!-- Subtle Portrait Scanlines -->
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#050103" fill-opacity="0.20"/>
    </pattern>

    <!-- Octagonal / Chamfered HUD Clip for Portrait -->
    <clipPath id="portraitClip">
      <polygon points="618,62 822,62 844,84 844,288 822,310 618,310 596,288 596,84"/>
    </clipPath>

    <!-- Portrait Vignette -->
    <radialGradient id="portraitVignette" cx="0.5" cy="0.46" r="0.62">
      <stop offset="56%" stop-color="#050203" stop-opacity="0"/>
      <stop offset="100%" stop-color="#050203" stop-opacity="0.66"/>
    </radialGradient>

    <!-- Crimson Glow Filter -->
    <filter id="crimsonGlow" x="-35%" y="-35%" width="170%" height="170%">
      <feGaussianBlur stdDeviation="2.6" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
  </defs>

  <style>
    .mono {{
      font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', 'Fira Code', SFMono-Regular, Menlo, Consolas, monospace;
    }}
    .pulse-aura {{
      animation: auraPulse 4.2s ease-in-out infinite;
    }}
    .arc-flicker {{
      animation: arcFlicker 3.4s ease-in-out infinite;
    }}
    .arc-flicker-2 {{
      animation: arcFlicker 4.6s ease-in-out 1.2s infinite;
    }}
    .status-dot {{
      animation: statusBlink 2.0s ease-in-out infinite;
    }}
    .ember-1 {{
      animation: emberPulse 3.6s ease-in-out infinite;
    }}
    .ember-2 {{
      animation: emberPulse 4.4s ease-in-out 1.1s infinite;
    }}
    @keyframes auraPulse {{
      0%, 100% {{ opacity: 0.76; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes arcFlicker {{
      0%, 78%, 100% {{ opacity: 0.28; }}
      83% {{ opacity: 1; }}
      88% {{ opacity: 0.35; }}
      93% {{ opacity: 0.92; }}
    }}
    @keyframes statusBlink {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes emberPulse {{
      0%, 100% {{ opacity: 0.25; }}
      50% {{ opacity: 0.95; }}
    }}
  </style>

  <!-- Main Card Base -->
  <rect x="1" y="1" width="898" height="438" rx="18" fill="url(#cardBg)" stroke="url(#borderGlow)" stroke-width="1.5"/>
  <rect x="2" y="2" width="896" height="436" rx="17" fill="url(#hudGrid)"/>

  <!-- Ambient Devil Union Crimson & Abyss Aura -->
  <rect x="2" y="2" width="896" height="436" rx="17" fill="url(#auraAbyss)"/>
  <rect x="2" y="2" width="896" height="436" rx="17" fill="url(#auraTopLeft)"/>
  <rect class="pulse-aura" x="2" y="2" width="896" height="436" rx="17" fill="url(#auraCrimson)"/>

  <!-- Anti-Magic Dark Crimson Smoke Wisps & Diagonal Slash Accents -->
  <path d="M 2 438 C 75 385, 130 330, 215 315 C 145 352, 96 398, 42 438 Z" fill="url(#smokeGrad)"/>
  <path d="M 898 2 C 810 42, 742 88, 650 112 C 740 62, 815 24, 876 2 Z" fill="url(#smokeGrad)"/>
  <path d="M 488 2 L 568 438" stroke="#ef4444" stroke-width="0.6" stroke-opacity="0.10"/>
  <path d="M 516 2 L 596 438" stroke="#991b1b" stroke-width="0.6" stroke-opacity="0.09"/>

  <!-- Subtle HUD Crosshair Ticks -->
  <g stroke="#ef4444" stroke-width="0.9" stroke-opacity="0.28">
    <path d="M 320 60 L 320 68 M 316 64 L 324 64"/>
    <path d="M 512 124 L 512 132 M 508 128 L 516 128"/>
    <path d="M 480 284 L 480 292 M 476 288 L 484 288"/>
  </g>

  <!-- Floating Anti-Magic Crimson Embers -->
  <g filter="url(#crimsonGlow)">
    <circle class="ember-1" cx="468" cy="96" r="1.8" fill="#f87171"/>
    <circle class="ember-2" cx="542" cy="212" r="1.5" fill="#ef4444"/>
    <circle class="ember-1" cx="578" cy="318" r="1.7" fill="#fca5a5"/>
    <circle class="ember-2" cx="868" cy="144" r="1.8" fill="#ef4444"/>
    <circle class="ember-1" cx="122" cy="332" r="1.4" fill="#f87171"/>
    <circle class="ember-2" cx="844" cy="326" r="1.5" fill="#dc2626"/>
  </g>

  <!-- Sharp Corner HUD Brackets -->
  <path d="M 18 36 L 18 18 L 36 18" stroke="#ef4444" stroke-width="1.6" stroke-opacity="0.72" fill="none"/>
  <path d="M 882 36 L 882 18 L 864 18" stroke="#ef4444" stroke-width="1.6" stroke-opacity="0.72" fill="none"/>
  <path d="M 18 404 L 18 422 L 36 422" stroke="#ef4444" stroke-width="1.6" stroke-opacity="0.58" fill="none"/>
  <path d="M 882 404 L 882 422 L 864 422" stroke="#ef4444" stroke-width="1.6" stroke-opacity="0.58" fill="none"/>

  <!-- Top HUD Header Bar -->
  <circle class="status-dot" cx="48" cy="40" r="3.5" fill="#ef4444" filter="url(#crimsonGlow)"/>
  <text x="61" y="44" fill="#fca5a5" font-size="11" letter-spacing="2.8" class="mono" opacity="0.92">{tagline_esc}</text>
  <text x="854" y="44" fill="#a1a1aa" font-size="11" letter-spacing="1.4" text-anchor="end" class="mono">@{username_esc}</text>

  <!-- Grimoire Status Tag -->
  <text x="44" y="90" fill="#ef4444" font-size="11.5" letter-spacing="3.0" class="mono" opacity="0.95">[ GRIMOIRE // 5-LEAF ACTIVE ]</text>

  <!-- 3D Dot-Matrix Protagonist Name -->
  {first_dots}
  {last_dots}

  <!-- Tech Stack & Subtitle -->
  <text x="44" y="256" fill="#fef2f2" font-size="14.5" font-weight="500" letter-spacing="0.4" class="mono">{stack_esc}</text>
  <text x="44" y="280" fill="#a1a1aa" font-size="12" letter-spacing="0.4" class="mono">{subtitle_esc}</text>

  <!-- Limit Break 1% Energy Bar -->
  <text x="44" y="308" fill="#fca5a5" font-size="9.5" letter-spacing="2.2" class="mono" opacity="0.88">LIMIT BREAK // 1% EVERY DAY</text>
  <rect x="44" y="317" width="330" height="5" rx="2.5" fill="#1f0a0e" stroke="#7f1d1d" stroke-width="0.7"/>
  <rect x="44" y="317" width="276" height="5" rx="2.5" fill="url(#energyFill)" filter="url(#crimsonGlow)"/>
  <text x="384" y="322.5" fill="#ef4444" font-size="9.5" letter-spacing="1.2" class="mono">MAX</text>

  <!-- Portrait HUD Concentric Rings -->
  <circle cx="720" cy="186" r="146" stroke="#ef4444" stroke-width="0.9" stroke-opacity="0.20" stroke-dasharray="6 8"/>
  <circle cx="720" cy="186" r="136" stroke="#dc2626" stroke-width="0.9" stroke-opacity="0.24" stroke-dasharray="30 14"/>

  <!-- Portrait Frame + Embedded Smiling Devil Union Art -->
  <polygon points="618,62 822,62 844,84 844,288 822,310 618,310 596,288 596,84" fill="#090204"/>
  {avatar_markup}
  <polygon points="618,62 822,62 844,84 844,288 822,310 618,310 596,288 596,84" fill="url(#scanlines)"/>
  <polygon points="618,62 822,62 844,84 844,288 822,310 618,310 596,288 596,84" fill="url(#portraitVignette)"/>
  <polygon points="618,62 822,62 844,84 844,288 822,310 618,310 596,288 596,84" fill="none" stroke="#ef4444" stroke-width="1.5" stroke-opacity="0.78"/>

  <!-- Anti-Magic Crimson Energy Arcs Around Portrait -->
  <g class="arc-flicker" filter="url(#crimsonGlow)">
    <polyline points="582,108 596,120 587,131 601,146" stroke="#ef4444" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <polyline points="838,226 854,240 845,252 860,268" stroke="#f87171" stroke-width="1.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>
  <g class="arc-flicker-2" filter="url(#crimsonGlow)">
    <polyline points="784,48 795,59 788,67" stroke="#ef4444" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <polyline points="592,248 580,260 589,270" stroke="#dc2626" stroke-width="1.3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>

  <!-- Portrait Mini HUD Tag -->
  <rect x="640" y="300" width="160" height="21" rx="4" fill="#070204" stroke="#ef4444" stroke-width="1.0" stroke-opacity="0.75"/>
  <text x="720" y="314" fill="#fca5a5" font-size="9.5" letter-spacing="2.2" text-anchor="middle" class="mono">DEVIL UNION // 100%</text>

  <!-- Bottom Stats Divider -->
  <line x1="44" y1="346" x2="856" y2="346" stroke="url(#dividerGrad)" stroke-width="1.1"/>

  <!-- Live Stats Row -->
  <g>
    <text x="44" y="372" fill="#a1a1aa" font-size="10" letter-spacing="2.2" class="mono">REPOSITORIES</text>
    <text x="44" y="405" fill="#fef2f2" font-size="25" font-weight="700" class="mono">{repos_str}</text>

    <circle cx="230" cy="388" r="2.3" fill="#ef4444" opacity="0.80"/>

    <text x="260" y="372" fill="#a1a1aa" font-size="10" letter-spacing="2.2" class="mono">STARS</text>
    <text x="260" y="405" fill="#fef2f2" font-size="25" font-weight="700" class="mono">{stars_str}</text>

    <circle cx="446" cy="388" r="2.3" fill="#ef4444" opacity="0.80"/>

    <text x="476" y="372" fill="#a1a1aa" font-size="10" letter-spacing="2.2" class="mono">CONTRIBUTIONS</text>
    <text x="476" y="405" fill="#fef2f2" font-size="25" font-weight="700" class="mono">{contribs_str}</text>

    <circle cx="678" cy="388" r="2.3" fill="#ef4444" opacity="0.80"/>

    <text x="708" y="372" fill="#a1a1aa" font-size="10" letter-spacing="2.2" class="mono">FOLLOWERS</text>
    <text x="708" y="405" fill="#fef2f2" font-size="25" font-weight="700" class="mono">{followers_str}</text>
  </g>
</svg>
'''


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    stats = fetch_github_stats(USERNAME, token)
    avatar_uri = load_avatar_data_uri(AVATAR_PATH)
    svg = build_svg(stats, avatar_uri)
    OUTPUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_SVG.write_text(svg, encoding="utf-8")
    print(f"[ok] Wrote {OUTPUT_SVG} with stats: {stats}")


if __name__ == "__main__":
    main()

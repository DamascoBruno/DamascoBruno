#!/usr/bin/env python3
"""
Generates a dark anime-inspired HUD GitHub Profile Card SVG
(Solo Leveling [SYSTEM] x Killua Godspeed aesthetic)
with live GitHub stats and an embedded base64 portrait.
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
TAGLINE = os.environ.get("PROFILE_TAGLINE", "SYSTEM // SHADOW & VOLTAGE")
STACK = os.environ.get("PROFILE_STACK", "Python / AI / Full-Stack / React / Node.js")
SUBTITLE = os.environ.get("PROFILE_SUBTITLE", "Brazil  •  Building in the dark, shipping in light")

# 5x7 dot-matrix font for crisp 3D-dotted headline typography (works without external fonts)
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


def render_dot_3d_text(text: str, start_x: float, start_y: float, step: float = 7.2, r: float = 2.35) -> str:
    """Render 3D-extruded dot-matrix typography (electric ice front + deep blue/shadow depth)."""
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
                    # 3D extruded shadow layer (deep royal blue / indigo)
                    depth_layer.append(
                        f'<circle cx="{cx + 3.2:.1f}" cy="{cy + 3.2:.1f}" r="{r:.2f}" fill="#1e3a8a" opacity="0.72"/>'
                    )
                    # Mid glow layer (electric cyan-blue)
                    mid_layer.append(
                        f'<circle cx="{cx + 1.5:.1f}" cy="{cy + 1.5:.1f}" r="{r:.2f}" fill="#38bdf8" opacity="0.58"/>'
                    )
                    # Crisp bright front layer (ice white-blue)
                    front_layer.append(
                        f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.2f}" fill="#f0f9ff"/>'
                    )
        cursor_x += (cols + 1.35) * step

    return (
        "<g class=\"dot-title\">\n"
        + "  <g>" + "".join(depth_layer) + "</g>\n"
        + "  <g>" + "".join(mid_layer) + "</g>\n"
        + "  <g>" + "".join(front_layer) + "</g>\n"
        + "</g>"
    )


def fetch_github_stats(username: str, token: str | None) -> dict[str, int]:
    """Fetch public repos, total stars, contributions (last year), and followers."""
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "dark-profile-card-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    stats = {
        "repositories": 0,
        "stars": 0,
        "contributions": 0,
        "followers": 0,
    }

    # Try GraphQL first when token is available (gives exact contribution count)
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

    # REST fallback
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
    first_dots = render_dot_3d_text(DISPLAY_FIRST, start_x=44, start_y=124, step=7.0, r=2.25)
    last_dots = render_dot_3d_text(DISPLAY_LAST, start_x=44, start_y=188, step=7.0, r=2.25)

    avatar_markup = (
        f'<image href="{avatar_uri}" x="596" y="64" width="248" height="248" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#portraitClip)" opacity="0.96"/>'
        if avatar_uri
        else '<rect x="596" y="64" width="248" height="248" fill="#091224" clip-path="url(#portraitClip)"/>'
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
    <!-- Deep Obsidian + Midnight Blue Gradient -->
    <linearGradient id="cardBg" x1="0" y1="0" x2="900" y2="440" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#040711"/>
      <stop offset="52%" stop-color="#070d1f"/>
      <stop offset="100%" stop-color="#04060e"/>
    </linearGradient>

    <!-- Electric Blue + Subtle Shadow Aura Glows -->
    <radialGradient id="auraBlue" cx="0.80" cy="0.42" r="0.46">
      <stop offset="0%" stop-color="#0ea5e9" stop-opacity="0.28"/>
      <stop offset="48%" stop-color="#1d4ed8" stop-opacity="0.14"/>
      <stop offset="100%" stop-color="#040711" stop-opacity="0"/>
    </radialGradient>

    <radialGradient id="auraShadow" cx="0.18" cy="0.24" r="0.44">
      <stop offset="0%" stop-color="#312e81" stop-opacity="0.24"/>
      <stop offset="60%" stop-color="#0f172a" stop-opacity="0.08"/>
      <stop offset="100%" stop-color="#040711" stop-opacity="0"/>
    </radialGradient>

    <!-- Border Neon Gradient -->
    <linearGradient id="borderGlow" x1="0" y1="0" x2="900" y2="440" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.45"/>
      <stop offset="35%" stop-color="#1e3a8a" stop-opacity="0.28"/>
      <stop offset="70%" stop-color="#4338ca" stop-opacity="0.30"/>
      <stop offset="100%" stop-color="#0ea5e9" stop-opacity="0.50"/>
    </linearGradient>

    <!-- HUD Divider Line -->
    <linearGradient id="dividerGrad" x1="44" y1="0" x2="856" y2="0" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.05"/>
      <stop offset="20%" stop-color="#38bdf8" stop-opacity="0.35"/>
      <stop offset="80%" stop-color="#6366f1" stop-opacity="0.25"/>
      <stop offset="100%" stop-color="#38bdf8" stop-opacity="0.05"/>
    </linearGradient>

    <!-- Subtle Tech Grid Pattern -->
    <pattern id="hudGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#38bdf8" stroke-width="0.5" stroke-opacity="0.065"/>
    </pattern>

    <!-- Subtle Portrait Scanlines -->
    <pattern id="scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="1" fill="#020617" fill-opacity="0.22"/>
    </pattern>

    <!-- Octagonal / Chamfered HUD Clip for Portrait -->
    <clipPath id="portraitClip">
      <polygon points="618,64 822,64 844,86 844,290 822,312 618,312 596,290 596,86"/>
    </clipPath>

    <!-- Portrait Vignette -->
    <radialGradient id="portraitVignette" cx="0.5" cy="0.48" r="0.62">
      <stop offset="55%" stop-color="#040711" stop-opacity="0"/>
      <stop offset="100%" stop-color="#040711" stop-opacity="0.68"/>
    </radialGradient>

    <!-- Lightning Glow Filter -->
    <filter id="electricGlow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="2.5" result="blur"/>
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
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
    }}
    .pulse-aura {{
      animation: auraPulse 4.5s ease-in-out infinite;
    }}
    .bolt-flicker {{
      animation: boltFlicker 3.8s ease-in-out infinite;
    }}
    .status-dot {{
      animation: statusBlink 2.2s ease-in-out infinite;
    }}
    @keyframes auraPulse {{
      0%, 100% {{ opacity: 0.78; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes boltFlicker {{
      0%, 82%, 100% {{ opacity: 0.25; }}
      86% {{ opacity: 0.95; }}
      90% {{ opacity: 0.35; }}
      94% {{ opacity: 0.85; }}
    }}
    @keyframes statusBlink {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
  </style>

  <!-- Main Card Base -->
  <rect x="1" y="1" width="898" height="438" rx="18" fill="url(#cardBg)" stroke="url(#borderGlow)" stroke-width="1.4"/>
  <rect x="2" y="2" width="896" height="436" rx="17" fill="url(#hudGrid)"/>

  <!-- Ambient Shadow & Electric Aura -->
  <rect x="2" y="2" width="896" height="436" rx="17" fill="url(#auraShadow)"/>
  <rect class="pulse-aura" x="2" y="2" width="896" height="436" rx="17" fill="url(#auraBlue)"/>

  <!-- Subtle Corner HUD Brackets -->
  <path d="M 18 34 L 18 18 L 34 18" stroke="#38bdf8" stroke-width="1.5" stroke-opacity="0.55" fill="none"/>
  <path d="M 882 34 L 882 18 L 866 18" stroke="#38bdf8" stroke-width="1.5" stroke-opacity="0.55" fill="none"/>
  <path d="M 18 406 L 18 422 L 34 422" stroke="#38bdf8" stroke-width="1.5" stroke-opacity="0.45" fill="none"/>
  <path d="M 882 406 L 882 422 L 866 422" stroke="#38bdf8" stroke-width="1.5" stroke-opacity="0.45" fill="none"/>

  <!-- Top HUD Header Bar -->
  <circle class="status-dot" cx="48" cy="40" r="3.5" fill="#38bdf8" filter="url(#electricGlow)"/>
  <text x="61" y="44" fill="#7dd3fc" font-size="11" letter-spacing="2.8" class="mono" opacity="0.88">{tagline_esc}</text>
  <text x="854" y="44" fill="#94a3b8" font-size="11" letter-spacing="1.4" text-anchor="end" class="mono">@{username_esc}</text>

  <!-- Greeting Label -->
  <text x="44" y="96" fill="#38bdf8" font-size="11.5" letter-spacing="3.2" class="mono" opacity="0.92">[ PLAYER // ONLINE ]</text>

  <!-- 3D Dot-Matrix Protagonist Name -->
  {first_dots}
  {last_dots}

  <!-- Tech Stack & Subtitle -->
  <text x="44" y="276" fill="#e2e8f0" font-size="14.5" font-weight="500" letter-spacing="0.4" class="mono">{stack_esc}</text>
  <text x="44" y="301" fill="#64748b" font-size="12" letter-spacing="0.5" class="mono">{subtitle_esc}</text>

  <!-- Portrait HUD Concentric Rings (Reference-inspired) -->
  <circle cx="720" cy="188" r="146" stroke="#38bdf8" stroke-width="0.9" stroke-opacity="0.16" stroke-dasharray="6 8"/>
  <circle cx="720" cy="188" r="136" stroke="#6366f1" stroke-width="0.8" stroke-opacity="0.18" stroke-dasharray="28 14"/>

  <!-- Portrait Frame + Embedded Anime Art -->
  <polygon points="618,64 822,64 844,86 844,290 822,312 618,312 596,290 596,86" fill="#050b18"/>
  {avatar_markup}
  <polygon points="618,64 822,64 844,86 844,290 822,312 618,312 596,290 596,86" fill="url(#scanlines)"/>
  <polygon points="618,64 822,64 844,86 844,290 822,312 618,312 596,290 596,86" fill="url(#portraitVignette)"/>
  <polygon points="618,64 822,64 844,86 844,290 822,312 618,312 596,290 596,86" fill="none" stroke="#38bdf8" stroke-width="1.35" stroke-opacity="0.65"/>

  <!-- Killua-inspired Electric Sparks Around Portrait -->
  <g class="bolt-flicker" filter="url(#electricGlow)">
    <polyline points="586,112 598,122 590,132 602,145" stroke="#38bdf8" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <polyline points="840,232 852,244 845,254 858,268" stroke="#7dd3fc" stroke-width="1.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
    <polyline points="782,52 792,62 786,69" stroke="#38bdf8" stroke-width="1.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
  </g>

  <!-- Portrait Mini HUD Tag -->
  <rect x="652" y="302" width="136" height="20" rx="4" fill="#040711" stroke="#38bdf8" stroke-width="0.9" stroke-opacity="0.55"/>
  <text x="720" y="315.5" fill="#7dd3fc" font-size="9.5" letter-spacing="2.2" text-anchor="middle" class="mono">RANK S  //  DEV</text>

  <!-- Bottom Stats Divider -->
  <line x1="44" y1="346" x2="856" y2="346" stroke="url(#dividerGrad)" stroke-width="1"/>

  <!-- Live Stats Row -->
  <g>
    <text x="44" y="372" fill="#64748b" font-size="10" letter-spacing="2.2" class="mono">REPOSITORIES</text>
    <text x="44" y="405" fill="#f8fafc" font-size="25" font-weight="700" class="mono">{repos_str}</text>

    <circle cx="230" cy="388" r="2.2" fill="#38bdf8" opacity="0.65"/>

    <text x="260" y="372" fill="#64748b" font-size="10" letter-spacing="2.2" class="mono">STARS</text>
    <text x="260" y="405" fill="#f8fafc" font-size="25" font-weight="700" class="mono">{stars_str}</text>

    <circle cx="446" cy="388" r="2.2" fill="#38bdf8" opacity="0.65"/>

    <text x="476" y="372" fill="#64748b" font-size="10" letter-spacing="2.2" class="mono">CONTRIBUTIONS</text>
    <text x="476" y="405" fill="#f8fafc" font-size="25" font-weight="700" class="mono">{contribs_str}</text>

    <circle cx="678" cy="388" r="2.2" fill="#38bdf8" opacity="0.65"/>

    <text x="708" y="372" fill="#64748b" font-size="10" letter-spacing="2.2" class="mono">FOLLOWERS</text>
    <text x="708" y="405" fill="#f8fafc" font-size="25" font-weight="700" class="mono">{followers_str}</text>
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

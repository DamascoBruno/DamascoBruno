#!/usr/bin/env python3
"""
Generates a dark selective-color Japanese manga-style GitHub Profile Card SVG
(Black Clover / Asta Devil Union monochrome ink + selective crimson & emerald accents)
with clean professional editorial typography, embedded portrait, and live GitHub stats.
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
DISPLAY_NAME = os.environ.get("PROFILE_NAME", "Bruno Damasco")
ROLE_LABEL = os.environ.get("PROFILE_ROLE", "AI & FULL-STACK ENGINEER")
STACK = os.environ.get("PROFILE_STACK", "Python  ·  AI  ·  Full-Stack  ·  React  ·  Node.js")
BIO = os.environ.get("PROFILE_BIO", "Building intelligent systems and modern web products.")
META = os.environ.get("PROFILE_META", "Brazil  ·  1% better every day")


def fetch_github_stats(username: str, token: str | None) -> dict[str, int]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "dark-manga-profile-card-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    stats = {"repositories": 0, "stars": 0, "contributions": 0, "followers": 0}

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
        print(f"[warn] REST fetch failed: {exc}")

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
    avatar_markup = (
        f'<image href="{avatar_uri}" x="624" y="42" width="232" height="232" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#portraitClip)"/>'
        if avatar_uri
        else '<rect x="624" y="42" width="232" height="232" fill="#121214" clip-path="url(#portraitClip)"/>'
    )

    repos_str = fmt_num(stats["repositories"])
    stars_str = fmt_num(stats["stars"])
    contribs_str = fmt_num(stats["contributions"])
    followers_str = fmt_num(stats["followers"])

    name_esc = html.escape(DISPLAY_NAME)
    role_esc = html.escape(ROLE_LABEL)
    username_esc = html.escape(USERNAME)
    stack_esc = html.escape(STACK)
    bio_esc = html.escape(BIO)
    meta_esc = html.escape(META)

    return f'''<svg width="900" height="394" viewBox="0 0 900 394" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <!-- Subtle Japanese Manga Screentone Pattern -->
    <pattern id="mangaTone" width="8" height="8" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.0" fill="#ffffff" fill-opacity="0.045"/>
      <circle cx="6" cy="6" r="1.0" fill="#ffffff" fill-opacity="0.045"/>
    </pattern>

    <!-- Diagonal Mask for Subtle Corner Screentone -->
    <linearGradient id="toneMaskGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9"/>
      <stop offset="45%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="cornerToneMask">
      <rect x="0" y="0" width="900" height="394" fill="url(#toneMaskGrad)"/>
    </mask>

    <!-- Sharp Manga Panel Portrait Clip -->
    <clipPath id="portraitClip">
      <rect x="624" y="42" width="232" height="232" rx="2"/>
    </clipPath>
  </defs>

  <style>
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, Helvetica, Arial, sans-serif;
    }}
    .mono {{
      font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace;
    }}
  </style>

  <!-- Crisp Matte Manga Ink Base -->
  <rect x="1" y="1" width="898" height="392" rx="3" fill="#0a0a0b" stroke="#27272a" stroke-width="1.5"/>

  <!-- Subtle Printed Manga Screentone in Top-Left Corner -->
  <rect x="2" y="2" width="896" height="390" rx="2" fill="url(#mangaTone)" mask="url(#cornerToneMask)"/>

  <!-- Sharp Manga Ink Diagonal Speed/Slash Lines (Subtle Black & Crimson) -->
  <path d="M 556 2 L 604 302" stroke="#18181b" stroke-width="1.2"/>
  <path d="M 570 2 L 618 302" stroke="#dc2626" stroke-width="0.9" stroke-opacity="0.32"/>

  <!-- Selective-Color Crimson Top Ink Bar -->
  <rect x="1" y="1" width="124" height="3" fill="#e11d48"/>

  <!-- Top Row: Selective-Color Emerald Dot (Asta's Eyes) + Role + Handle -->
  <circle cx="52" cy="50" r="3.2" fill="#22c55e"/>
  <text x="65" y="54" fill="#a1a1aa" font-size="11" font-weight="600" letter-spacing="2.2" class="mono">{role_esc}</text>
  <text x="586" y="54" fill="#71717a" font-size="11.5" text-anchor="end" class="mono">@{username_esc}</text>

  <!-- Clean Editorial Display Name (No Dots) -->
  <text x="48" y="134" fill="#fafafa" font-size="52" font-weight="800" letter-spacing="-1.6" class="sans">{name_esc}</text>

  <!-- Authentic Asta Devil Union Red Cross-Stitch Mark (From Headband & Black Arm) -->
  <g transform="translate(48, 148)" fill="#e11d48">
    <!-- Horizontal jagged spine -->
    <polygon points="0,8 84,6.5 94,8 84,9.5 0,10.5"/>
    <!-- 4 iconic vertical stitch spikes (largest on left, tapering right like Asta's headband) -->
    <polygon points="18,0 23,0 20,17 15,17"/>
    <polygon points="39,2 43,2 41,15 37,15"/>
    <polygon points="57,3.5 60.5,3.5 59,13.5 55.5,13.5"/>
    <polygon points="73,5 76,5 75,12 72,12"/>
  </g>

  <!-- Stack, Bio & Discipline Meta -->
  <text x="48" y="198" fill="#f4f4f5" font-size="14.5" font-weight="500" class="sans">{stack_esc}</text>
  <text x="48" y="226" fill="#a1a1aa" font-size="13.5" font-weight="400" class="sans">{bio_esc}</text>
  <text x="48" y="256" fill="#71717a" font-size="11.5" letter-spacing="0.5" class="mono">{meta_esc}</text>

  <!-- Manga Panel Portrait Frame with Offset Crimson Ink Backing -->
  <rect x="630" y="48" width="232" height="232" rx="2" fill="none" stroke="#e11d48" stroke-width="1.5" stroke-opacity="0.72"/>
  <rect x="624" y="42" width="232" height="232" rx="2" fill="#0a0a0b"/>
  {avatar_markup}
  <rect x="624" y="42" width="232" height="232" rx="2" fill="none" stroke="#e4e4e7" stroke-width="1.5" stroke-opacity="0.82"/>

  <!-- Small Crimson Devil Union Corner Tag on Portrait Panel -->
  <rect x="624" y="254" width="84" height="20" fill="#0a0a0b"/>
  <rect x="624" y="254" width="3" height="20" fill="#e11d48"/>
  <text x="634" y="267.5" fill="#e4e4e7" font-size="9" font-weight="600" letter-spacing="1.6" class="mono">DEVIL UNION</text>

  <!-- Crisp Manga Panel Divider -->
  <line x1="1" y1="304" x2="899" y2="304" stroke="#27272a" stroke-width="1.2"/>

  <!-- Live Stats Row -->
  <g>
    <text x="48" y="332" fill="#71717a" font-size="10" font-weight="600" letter-spacing="1.8" class="mono">REPOSITORIES</text>
    <text x="48" y="362" fill="#fafafa" font-size="23" font-weight="700" class="sans">{repos_str}</text>

    <line x1="238" y1="304" x2="238" y2="393" stroke="#27272a" stroke-width="1.2"/>

    <text x="266" y="332" fill="#71717a" font-size="10" font-weight="600" letter-spacing="1.8" class="mono">STARS</text>
    <text x="266" y="362" fill="#fafafa" font-size="23" font-weight="700" class="sans">{stars_str}</text>

    <line x1="452" y1="304" x2="452" y2="393" stroke="#27272a" stroke-width="1.2"/>

    <text x="480" y="332" fill="#71717a" font-size="10" font-weight="600" letter-spacing="1.8" class="mono">CONTRIBUTIONS</text>
    <text x="480" y="362" fill="#fafafa" font-size="23" font-weight="700" class="sans">{contribs_str}</text>

    <line x1="680" y1="304" x2="680" y2="393" stroke="#27272a" stroke-width="1.2"/>

    <text x="708" y="332" fill="#71717a" font-size="10" font-weight="600" letter-spacing="1.8" class="mono">FOLLOWERS</text>
    <text x="708" y="362" fill="#fafafa" font-size="23" font-weight="700" class="sans">{followers_str}</text>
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

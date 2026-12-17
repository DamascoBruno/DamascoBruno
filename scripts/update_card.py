#!/usr/bin/env python3
"""
Generates a minimalist, professional dark GitHub Profile Card SVG
with subtle crimson accents, clean typography, embedded portrait,
and live GitHub stats.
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
        "User-Agent": "dark-profile-card-generator",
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
        f'<image href="{avatar_uri}" x="628" y="48" width="224" height="224" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#portraitClip)"/>'
        if avatar_uri
        else '<rect x="628" y="48" width="224" height="224" fill="#111114" clip-path="url(#portraitClip)"/>'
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

    return f'''<svg width="900" height="390" viewBox="0 0 900 390" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <!-- Matte Deep Dark Background (Restrained, High-Contrast, Non-Glossy) -->
    <linearGradient id="cardBg" x1="0" y1="0" x2="900" y2="390" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#09090b"/>
      <stop offset="100%" stop-color="#0d0a0c"/>
    </linearGradient>

    <clipPath id="portraitClip">
      <rect x="628" y="48" width="224" height="224" rx="14"/>
    </clipPath>

    <linearGradient id="portraitFade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="72%" stop-color="#09090b" stop-opacity="0"/>
      <stop offset="100%" stop-color="#09090b" stop-opacity="0.45"/>
    </linearGradient>
  </defs>

  <style>
    .sans {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, Helvetica, Arial, sans-serif;
    }}
    .mono {{
      font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace;
    }}
  </style>

  <!-- Base Card -->
  <rect x="0.75" y="0.75" width="898.5" height="388.5" rx="14" fill="url(#cardBg)" stroke="#23191b" stroke-width="1.2"/>

  <!-- Subtle Crimson Signature Accent Bar (Top Left) -->
  <rect x="48" y="0.75" width="76" height="2.2" rx="1.1" fill="#b91c1c"/>

  <!-- Top Eyebrow -->
  <circle cx="53" cy="52" r="3" fill="#dc2626"/>
  <text x="65" y="56" fill="#a1a1aa" font-size="11" font-weight="500" letter-spacing="2.2" class="mono">{role_esc}</text>
  <text x="588" y="56" fill="#52525b" font-size="11.5" text-anchor="end" class="mono">@{username_esc}</text>

  <!-- Clean Editorial Display Name -->
  <text x="48" y="138" fill="#fafafa" font-size="50" font-weight="800" letter-spacing="-1.4" class="sans">{name_esc}</text>

  <!-- Subtle Crimson Underline Accent -->
  <rect x="48" y="156" width="44" height="2.5" rx="1.25" fill="#b91c1c"/>

  <!-- Stack & Bio -->
  <text x="48" y="194" fill="#e4e4e7" font-size="14.5" font-weight="500" class="sans">{stack_esc}</text>
  <text x="48" y="224" fill="#a1a1aa" font-size="13.5" font-weight="400" class="sans">{bio_esc}</text>
  <text x="48" y="254" fill="#71717a" font-size="11.5" letter-spacing="0.4" class="mono">{meta_esc}</text>

  <!-- Clean Portrait Frame -->
  <rect x="628" y="48" width="224" height="224" rx="14" fill="#111114"/>
  {avatar_markup}
  <rect x="628" y="48" width="224" height="224" rx="14" fill="url(#portraitFade)"/>
  <rect x="628" y="48" width="224" height="224" rx="14" fill="none" stroke="#2d1c20" stroke-width="1.2"/>

  <!-- Hairline Divider -->
  <line x1="48" y1="302" x2="852" y2="302" stroke="#1f1a1c" stroke-width="1"/>

  <!-- Live Stats Row -->
  <g>
    <text x="48" y="328" fill="#71717a" font-size="10" font-weight="500" letter-spacing="1.8" class="mono">REPOSITORIES</text>
    <text x="48" y="357" fill="#f4f4f5" font-size="22" font-weight="700" class="sans">{repos_str}</text>

    <line x1="238" y1="320" x2="238" y2="360" stroke="#1f1a1c" stroke-width="1"/>

    <text x="266" y="328" fill="#71717a" font-size="10" font-weight="500" letter-spacing="1.8" class="mono">STARS</text>
    <text x="266" y="357" fill="#f4f4f5" font-size="22" font-weight="700" class="sans">{stars_str}</text>

    <line x1="452" y1="320" x2="452" y2="360" stroke="#1f1a1c" stroke-width="1"/>

    <text x="480" y="328" fill="#71717a" font-size="10" font-weight="500" letter-spacing="1.8" class="mono">CONTRIBUTIONS</text>
    <text x="480" y="357" fill="#f4f4f5" font-size="22" font-weight="700" class="sans">{contribs_str}</text>

    <line x1="680" y1="320" x2="680" y2="360" stroke="#1f1a1c" stroke-width="1"/>

    <text x="708" y="328" fill="#71717a" font-size="10" font-weight="500" letter-spacing="1.8" class="mono">FOLLOWERS</text>
    <text x="708" y="357" fill="#f4f4f5" font-size="22" font-weight="700" class="sans">{followers_str}</text>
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

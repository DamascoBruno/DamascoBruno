#!/usr/bin/env python3
"""
Generates a cohesive dark selective-color Japanese manga GitHub Profile suite
(Black Clover: Asta x Liebe / Devil Union monochrome ink + selective crimson & emerald accents):
  1. assets/profile-card.svg         (900x394 Hero card with live stats & embedded portrait)
  2. assets/contributions-graph.svg  (900x194 Real 52-week crimson/black manga contribution heatmap)
  3. assets/project-1.svg .. 3.svg   (292x142 Individually clickable featured project manga cards)
"""

from __future__ import annotations

import base64
import html
import json
import os
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "assets"
AVATAR_PATH = ASSETS_DIR / "avatar-anime.jpg"

USERNAME = os.environ.get("GITHUB_USERNAME", "DamascoBruno")
DISPLAY_NAME = os.environ.get("PROFILE_NAME", "Bruno Damasco")
ROLE_LABEL = os.environ.get("PROFILE_ROLE", "ASTA × LIEBE  ·  AI & FULL-STACK ENGINEER")
STACK = os.environ.get("PROFILE_STACK", "Python  ·  FastAPI  ·  Next.js  ·  AI & Automations")
BIO = os.environ.get("PROFILE_BIO", "Building intelligent systems and modern web products.")
META = os.environ.get("PROFILE_META", "Brazil  ·  1% better every day")

FEATURED_REPOS = [
    {
        "name": "Projeto_TechLearn",
        "fallback_desc": "Plataforma de treinamento Toyota",
        "fallback_lang": "HTML",
        "chapter": "CH. 01",
    },
    {
        "name": "OgasaiEngine",
        "fallback_desc": "Interactive web engine & architecture experiment.",
        "fallback_lang": "HTML",
        "chapter": "CH. 02",
    },
    {
        "name": "docaudit-ai",
        "fallback_desc": "AI-powered document auditing & analysis.",
        "fallback_lang": "Python",
        "chapter": "CH. 03",
    },
]

# Crimson selective-color manga heatmap ramp
HEATMAP_COLORS = {
    0: "#141416",
    1: "#450a0a",
    2: "#881337",
    3: "#be123c",
    4: "#e11d48",
}

MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def fetch_github_data(username: str, token: str | None) -> dict:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "dark-manga-profile-generator",
    }
    if token:
        headers["Authorization"] = f"Bearer {token}"

    result = {
        "repositories": 0,
        "stars": 0,
        "contributions": 0,
        "followers": 0,
        "weeks": [],
        "repo_map": {},
    }

    if token:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(ownerAffiliations: OWNER, isFork: false, first: 100) {
              totalCount
              nodes {
                name
                description
                stargazerCount
                primaryLanguage { name color }
              }
            }
            contributionsCollection {
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays {
                    contributionCount
                    date
                    weekday
                  }
                }
              }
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
                    result["repositories"] = repos_data["totalCount"]
                    result["stars"] = sum(n["stargazerCount"] for n in repos_data["nodes"])
                    cal = user["contributionsCollection"]["contributionCalendar"]
                    result["contributions"] = cal["totalContributions"]
                    result["weeks"] = cal["weeks"]
                    result["followers"] = user["followers"]["totalCount"]
                    for n in repos_data["nodes"]:
                        lang = n.get("primaryLanguage") or {}
                        result["repo_map"][n["name"]] = {
                            "description": n.get("description") or "",
                            "stars": n.get("stargazerCount", 0),
                            "language": lang.get("name") or "",
                        }
                    return result
        except (urllib.error.URLError, KeyError, json.JSONDecodeError) as exc:
            print(f"[warn] GraphQL fetch failed, falling back to REST: {exc}")

    try:
        req = urllib.request.Request(f"https://api.github.com/users/{username}", headers=headers)
        with urllib.request.urlopen(req, timeout=15) as resp:
            user = json.loads(resp.read().decode("utf-8"))
            result["repositories"] = int(user.get("public_repos", 0))
            result["followers"] = int(user.get("followers", 0))

        req_repos = urllib.request.Request(
            f"https://api.github.com/users/{username}/repos?per_page=100&type=owner",
            headers=headers,
        )
        with urllib.request.urlopen(req_repos, timeout=15) as resp:
            repos = json.loads(resp.read().decode("utf-8"))
            result["stars"] = sum(int(r.get("stargazers_count", 0)) for r in repos if not r.get("fork"))
            for r in repos:
                result["repo_map"][r["name"]] = {
                    "description": r.get("description") or "",
                    "stars": int(r.get("stargazers_count", 0)),
                    "language": r.get("language") or "",
                }
    except (urllib.error.URLError, json.JSONDecodeError) as exc:
        print(f"[warn] REST fetch failed: {exc}")

    return result


def load_avatar_data_uri(path: Path) -> str:
    if not path.exists():
        return ""
    ext = path.suffix.lower().lstrip(".")
    mime = "image/jpeg" if ext in ("jpg", "jpeg") else f"image/{ext}"
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{b64}"


def fmt_num(value: int) -> str:
    return f"{value:,}" if value > 0 else "—"


def truncate(text: str, max_len: int) -> str:
    text = " ".join(text.split())
    return text if len(text) <= max_len else text[: max_len - 1].rstrip() + "…"


def build_profile_card_svg(data: dict, avatar_uri: str) -> str:
    avatar_markup = (
        f'<image href="{avatar_uri}" x="624" y="42" width="232" height="232" '
        f'preserveAspectRatio="xMidYMid slice" clip-path="url(#portraitClip)"/>'
        if avatar_uri
        else '<rect x="624" y="42" width="232" height="232" fill="#121214" clip-path="url(#portraitClip)"/>'
    )

    repos_str = fmt_num(data["repositories"])
    stars_str = fmt_num(data["stars"])
    contribs_str = fmt_num(data["contributions"])
    followers_str = fmt_num(data["followers"])

    name_esc = html.escape(DISPLAY_NAME)
    role_esc = html.escape(ROLE_LABEL)
    username_esc = html.escape(USERNAME)
    stack_esc = html.escape(STACK)
    bio_esc = html.escape(BIO)
    meta_esc = html.escape(META)

    return f'''<svg width="900" height="394" viewBox="0 0 900 394" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <pattern id="mangaTone" width="8" height="8" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.0" fill="#ffffff" fill-opacity="0.045"/>
      <circle cx="6" cy="6" r="1.0" fill="#ffffff" fill-opacity="0.045"/>
    </pattern>
    <linearGradient id="toneMaskGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.9"/>
      <stop offset="45%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="cornerToneMask">
      <rect x="0" y="0" width="900" height="394" fill="url(#toneMaskGrad)"/>
    </mask>
    <clipPath id="portraitClip">
      <rect x="624" y="42" width="232" height="232" rx="2"/>
    </clipPath>
  </defs>

  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>

  <!-- Crisp Matte Manga Ink Base -->
  <rect x="1" y="1" width="898" height="392" rx="3" fill="#0a0a0b" stroke="#27272a" stroke-width="1.5"/>
  <rect x="2" y="2" width="896" height="390" rx="2" fill="url(#mangaTone)" mask="url(#cornerToneMask)"/>

  <!-- Subtle Printed 5-Leaf Black Clover Grimoire Watermark (Matte Dark Ink) -->
  <g transform="translate(468, 168) scale(1.12)" fill="#141417">
    <ellipse cx="0" cy="-38" rx="18" ry="26"/>
    <ellipse cx="36" cy="-12" rx="18" ry="26" transform="rotate(72 36 -12)"/>
    <ellipse cx="22" cy="30" rx="18" ry="26" transform="rotate(144 22 30)"/>
    <ellipse cx="-22" cy="30" rx="18" ry="26" transform="rotate(216 -22 30)"/>
    <ellipse cx="-36" cy="-12" rx="18" ry="26" transform="rotate(288 -36 -12)"/>
    <rect x="-3" y="28" width="6" height="36" rx="2"/>
  </g>

  <!-- Minimalist Demon-Slayer Sword Silhouette (Manga Ink) -->
  <g transform="translate(566, 36)" opacity="0.9">
    <!-- Wide blade -->
    <polygon points="10,0 18,16 18,194 2,194 2,16" fill="#131316" stroke="#222226" stroke-width="1"/>
    <line x1="10" y1="12" x2="10" y2="192" stroke="#1e1e22" stroke-width="1"/>
    <!-- Crossguard -->
    <rect x="-4" y="194" width="28" height="5" fill="#1c1c20"/>
    <!-- Grip with crimson pact wrap -->
    <rect x="7" y="199" width="6" height="36" fill="#18181b"/>
    <rect x="7" y="206" width="6" height="4" fill="#e11d48"/>
    <rect x="7" y="218" width="6" height="4" fill="#e11d48"/>
    <!-- Pommel -->
    <rect x="5" y="235" width="10" height="5" fill="#27272a"/>
  </g>

  <!-- Sharp Manga Ink Diagonal Accent Line -->
  <path d="M 596 2 L 614 304" stroke="#e11d48" stroke-width="0.9" stroke-opacity="0.28"/>

  <!-- Selective-Color Crimson Top Ink Bar -->
  <rect x="1" y="1" width="136" height="3" fill="#e11d48"/>

  <!-- Top Row: Dual Pact Dots (Emerald Asta + Crimson Liebe) + Role + Handle -->
  <circle cx="51" cy="50" r="3" fill="#22c55e"/>
  <circle cx="61" cy="50" r="3" fill="#e11d48"/>
  <text x="74" y="54" fill="#a1a1aa" font-size="11" font-weight="600" letter-spacing="2.0" class="mono">{role_esc}</text>
  <text x="548" y="54" fill="#71717a" font-size="11.5" text-anchor="end" class="mono">@{username_esc}</text>

  <!-- Clean Editorial Display Name -->
  <text x="48" y="134" fill="#fafafa" font-size="52" font-weight="800" letter-spacing="-1.6" class="sans">{name_esc}</text>

  <!-- Authentic Asta Devil Union Red Cross-Stitch Mark + 4-Point Devil Star -->
  <g transform="translate(48, 148)" fill="#e11d48">
    <polygon points="0,8 84,6.5 94,8 84,9.5 0,10.5"/>
    <polygon points="18,0 23,0 20,17 15,17"/>
    <polygon points="39,2 43,2 41,15 37,15"/>
    <polygon points="57,3.5 60.5,3.5 59,13.5 55.5,13.5"/>
    <polygon points="73,5 76,5 75,12 72,12"/>
    <!-- 4-point Devil Union star -->
    <path d="M 112 2 L 113.8 6.8 L 118.5 8.5 L 113.8 10.2 L 112 15 L 110.2 10.2 L 105.5 8.5 L 110.2 6.8 Z" fill="#e4e4e7"/>
  </g>

  <!-- Stack, Bio & Discipline Meta -->
  <text x="48" y="198" fill="#f4f4f5" font-size="14.5" font-weight="500" class="sans">{stack_esc}</text>
  <text x="48" y="226" fill="#a1a1aa" font-size="13.5" font-weight="400" class="sans">{bio_esc}</text>
  <text x="48" y="256" fill="#71717a" font-size="11.5" letter-spacing="0.5" class="mono">{meta_esc}</text>

  <!-- Manga Margin Vertical Katakana Caption (反魔法 = Anti-Magic) -->
  <text x="874" y="106" fill="#52525b" font-size="10.5" letter-spacing="4" writing-mode="tb" class="mono">反魔法</text>
  <rect x="872.5" y="168" width="2.5" height="24" fill="#e11d48" opacity="0.75"/>

  <!-- Manga Panel Portrait Frame with Offset Crimson Ink Backing -->
  <rect x="630" y="48" width="232" height="232" rx="2" fill="none" stroke="#e11d48" stroke-width="1.5" stroke-opacity="0.75"/>
  <rect x="624" y="42" width="232" height="232" rx="2" fill="#0a0a0b"/>
  {avatar_markup}
  <rect x="624" y="42" width="232" height="232" rx="2" fill="none" stroke="#e4e4e7" stroke-width="1.5" stroke-opacity="0.85"/>

  <!-- Manga Caption Tag on Portrait Panel -->
  <rect x="624" y="254" width="114" height="20" fill="#0a0a0b"/>
  <rect x="624" y="254" width="3" height="20" fill="#e11d48"/>
  <text x="634" y="267.5" fill="#e4e4e7" font-size="9" font-weight="600" letter-spacing="1.4" class="mono">DEVIL UNION · PACT</text>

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


def _level_for_count(count: int, max_count: int) -> int:
    if count <= 0:
        return 0
    if max_count <= 4:
        return min(count, 4)
    ratio = count / max_count
    if ratio <= 0.25:
        return 1
    if ratio <= 0.50:
        return 2
    if ratio <= 0.75:
        return 3
    return 4


def build_contributions_svg(data: dict) -> str:
    weeks = data.get("weeks") or []
    total = data.get("contributions", 0)

    # Keep last 52 weeks cleanly centered inside 900px width
    weeks = weeks[-52:]
    all_counts = [
        d["contributionCount"]
        for w in weeks
        for d in w.get("contributionDays", [])
    ]
    max_count = max(all_counts) if all_counts else 1

    cell = 11.5
    gap = 3.5
    step = cell + gap  # 15px * 52 = 780px
    start_x = 74
    start_y = 66

    cells_svg: list[str] = []
    month_labels: list[str] = []
    last_month = -1

    if weeks:
        for w_idx, week in enumerate(weeks):
            x = start_x + w_idx * step
            days = week.get("contributionDays", [])
            if days:
                try:
                    dt = datetime.strptime(days[0]["date"], "%Y-%m-%d")
                    if dt.month != last_month and w_idx < 50:
                        month_labels.append(
                            f'<text x="{x:.1f}" y="54" fill="#71717a" font-size="9.5" class="mono">{MONTH_NAMES[dt.month - 1]}</text>'
                        )
                        last_month = dt.month
                except ValueError:
                    pass
            for day in days:
                row = int(day.get("weekday", 0))
                y = start_y + row * step
                lvl = _level_for_count(int(day.get("contributionCount", 0)), max_count)
                fill = HEATMAP_COLORS[lvl]
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="1.5" fill="{fill}"/>'
                )
    else:
        # Clean fallback grid if run offline without token
        for w_idx in range(52):
            x = start_x + w_idx * step
            for row in range(7):
                y = start_y + row * step
                cells_svg.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{cell:.1f}" height="{cell:.1f}" rx="1.5" fill="#141416"/>'
                )

    total_label = f"{total:,} CONTRIBUTIONS IN THE LAST YEAR" if total > 0 else "CONTRIBUTION ACTIVITY"

    return f'''<svg width="900" height="202" viewBox="0 0 900 202" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <pattern id="actTone" width="8" height="8" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.0" fill="#ffffff" fill-opacity="0.04"/>
      <circle cx="6" cy="6" r="1.0" fill="#ffffff" fill-opacity="0.04"/>
    </pattern>
    <linearGradient id="actMaskG" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ffffff" stop-opacity="0.8"/>
      <stop offset="40%" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
    <mask id="actMask">
      <rect x="0" y="0" width="900" height="202" fill="url(#actMaskG)"/>
    </mask>
  </defs>

  <style>
    .mono {{ font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>

  <!-- Unified Manga Ink Panel -->
  <rect x="1" y="1" width="898" height="200" rx="3" fill="#0a0a0b" stroke="#27272a" stroke-width="1.5"/>
  <rect x="2" y="2" width="896" height="198" rx="2" fill="url(#actTone)" mask="url(#actMask)"/>
  <rect x="1" y="1" width="88" height="3" fill="#e11d48"/>

  <!-- Header -->
  <rect x="34" y="22" width="3" height="14" fill="#e11d48"/>
  <text x="46" y="33" fill="#f4f4f5" font-size="11" font-weight="600" letter-spacing="1.8" class="mono">{total_label}</text>
  <text x="854" y="33" fill="#71717a" font-size="10" letter-spacing="1.4" text-anchor="end" class="mono">ANTI-MAGIC LOG  ·  1% EVERY DAY</text>

  <!-- Month Labels -->
  {"".join(month_labels)}

  <!-- Day Labels -->
  <text x="34" y="91" fill="#52525b" font-size="9.5" class="mono">Mon</text>
  <text x="34" y="121" fill="#52525b" font-size="9.5" class="mono">Wed</text>
  <text x="34" y="151" fill="#52525b" font-size="9.5" class="mono">Fri</text>

  <!-- 52-Week Crimson Contribution Grid -->
  <g>
    {"".join(cells_svg)}
  </g>

  <!-- Bottom Legend -->
  <text x="738" y="187" fill="#71717a" font-size="9.5" class="mono">Less</text>
  <rect x="768" y="178" width="10" height="10" rx="1.5" fill="#141416"/>
  <rect x="781" y="178" width="10" height="10" rx="1.5" fill="#450a0a"/>
  <rect x="794" y="178" width="10" height="10" rx="1.5" fill="#881337"/>
  <rect x="807" y="178" width="10" height="10" rx="1.5" fill="#be123c"/>
  <rect x="820" y="178" width="10" height="10" rx="1.5" fill="#e11d48"/>
  <text x="836" y="187" fill="#71717a" font-size="9.5" class="mono">More</text>
</svg>
'''


def build_project_card_svg(repo_cfg: dict, live_info: dict | None) -> str:
    name = repo_cfg["name"]
    desc = (live_info or {}).get("description") or repo_cfg["fallback_desc"]
    lang = (live_info or {}).get("language") or repo_cfg["fallback_lang"]
    stars = int((live_info or {}).get("stars", 0))
    chapter = repo_cfg["chapter"]

    name_esc = html.escape(truncate(name, 24))
    desc_esc = html.escape(truncate(desc, 42))
    lang_esc = html.escape(lang)
    stars_str = f"{stars}" if stars > 0 else "0"

    return f'''<svg width="292" height="136" viewBox="0 0 292 136" fill="none" xmlns="http://www.w3.org/2000/svg">
  <style>
    .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Inter', Roboto, Helvetica, Arial, sans-serif; }}
    .mono {{ font-family: ui-monospace, 'Cascadia Code', 'JetBrains Mono', SFMono-Regular, Menlo, Consolas, monospace; }}
  </style>

  <!-- Crisp Manga Project Panel -->
  <rect x="1" y="1" width="290" height="134" rx="3" fill="#0a0a0b" stroke="#27272a" stroke-width="1.5"/>
  <rect x="1" y="1" width="52" height="3" fill="#e11d48"/>

  <!-- Chapter Tag & Public Pill -->
  <text x="20" y="28" fill="#e11d48" font-size="9.5" font-weight="600" letter-spacing="1.6" class="mono">{chapter}</text>
  <text x="272" y="28" fill="#52525b" font-size="9.5" text-anchor="end" class="mono">PUBLIC</text>

  <!-- Repo Title -->
  <text x="20" y="58" fill="#fafafa" font-size="16" font-weight="700" class="sans">{name_esc}</text>

  <!-- Short Description -->
  <text x="20" y="82" fill="#a1a1aa" font-size="12" class="sans">{desc_esc}</text>

  <!-- Bottom Rule -->
  <line x1="1" y1="102" x2="291" y2="102" stroke="#1f1f23" stroke-width="1"/>

  <!-- Language & Star Count -->
  <circle cx="24" cy="119" r="3" fill="#e11d48"/>
  <text x="34" y="123" fill="#d4d4d8" font-size="11" class="mono">{lang_esc}</text>
  <text x="272" y="123" fill="#71717a" font-size="11" text-anchor="end" class="mono">★ {stars_str}</text>
</svg>
'''


def main() -> None:
    token = os.environ.get("GITHUB_TOKEN")
    data = fetch_github_data(USERNAME, token)
    avatar_uri = load_avatar_data_uri(AVATAR_PATH)

    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    (ASSETS_DIR / "profile-card.svg").write_text(
        build_profile_card_svg(data, avatar_uri), encoding="utf-8"
    )
    (ASSETS_DIR / "contributions-graph.svg").write_text(
        build_contributions_svg(data), encoding="utf-8"
    )

    repo_map = data.get("repo_map") or {}
    for idx, repo_cfg in enumerate(FEATURED_REPOS, start=1):
        live = repo_map.get(repo_cfg["name"])
        (ASSETS_DIR / f"project-{idx}.svg").write_text(
            build_project_card_svg(repo_cfg, live), encoding="utf-8"
        )

    print(
        f"[ok] Updated SVGs in {ASSETS_DIR} "
        f"(repos={data['repositories']}, contribs={data['contributions']}, weeks={len(data['weeks'])})"
    )


if __name__ == "__main__":
    main()

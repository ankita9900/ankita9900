import json
import os
import urllib.request
from collections import Counter
from datetime import datetime, timezone

USERNAME = os.environ.get("GITHUB_USERNAME", "ankita9900")
TOKEN = os.environ.get("GITHUB_TOKEN", "")


def fetch_json(url: str):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ankita9900-trophy-updater",
    }
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def calc_rank(value: int, thresholds: list[tuple[int, str]]) -> str:
    for limit, rank in thresholds:
        if value >= limit:
            return rank
    return "C"


def calc_bar(value: int, max_val: int) -> int:
    if max_val <= 0:
        return 24
    ratio = min(max(value / max_val, 0.15), 1.0)
    return int(round(ratio * 116))


def main() -> None:
    user = fetch_json(f"https://api.github.com/users/{USERNAME}")
    repos = fetch_json(f"https://api.github.com/users/{USERNAME}/repos?per_page=100")

    name = user.get("name") or USERNAME
    public_repos = int(user.get("public_repos", 0))
    followers = int(user.get("followers", 0))
    following = int(user.get("following", 0))
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)

    lang_counts = Counter(r.get("language") for r in repos if r.get("language"))
    top_langs = [lang for lang, _ in lang_counts.most_common(3)]
    lang_count = len(lang_counts)
    langs_badge = " · ".join(l.upper() for l in top_langs) if top_langs else "DEVELOPER"

    created_str = user.get("created_at", "2025-01-29T00:00:00Z")
    created_dt = datetime.fromisoformat(created_str.replace("Z", "+00:00"))
    joined_label = created_dt.strftime("Since %b %Y")
    years_active = max(1, (datetime.now(timezone.utc) - created_dt).days // 365 + 1)

    repo_rank = calc_rank(public_repos, [(50, "S"), (20, "A+"), (10, "A"), (5, "A+"), (1, "B+")])
    star_rank = calc_rank(total_stars, [(100, "S"), (50, "A+"), (20, "A"), (3, "B+"), (1, "B")])
    comm_rank = calc_rank(followers, [(100, "S"), (50, "A+"), (20, "A"), (10, "B+"), (1, "B")])
    poly_rank = calc_rank(lang_count, [(6, "S"), (3, "S"), (2, "A+"), (1, "A")])
    vet_rank = calc_rank(years_active, [(5, "S"), (3, "A+"), (2, "A"), (1, "B+")])

    repo_bar = calc_bar(public_repos, 10)
    star_bar = calc_bar(total_stars, 10)
    comm_bar = calc_bar(followers, 10)
    poly_bar = calc_bar(lang_count, 4)
    vet_bar = calc_bar(years_active, 3)

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" width="880" height="330" viewBox="0 0 880 330" fill="none">
  <defs>
    <!-- Background & Card Gradients -->
    <linearGradient id="bgGrad" x1="0" y1="0" x2="880" y2="330" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#090d16"/>
      <stop offset="50%" stop-color="#0f172a"/>
      <stop offset="100%" stop-color="#130f26"/>
    </linearGradient>

    <linearGradient id="borderGrad" x1="0" y1="0" x2="880" y2="330" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#38bdf8" stop-opacity="0.7"/>
      <stop offset="50%" stop-color="#a855f7" stop-opacity="0.7"/>
      <stop offset="100%" stop-color="#ec4899" stop-opacity="0.7"/>
    </linearGradient>

    <linearGradient id="cardBg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#1e293b" stop-opacity="0.65"/>
      <stop offset="100%" stop-color="#0f172a" stop-opacity="0.85"/>
    </linearGradient>

    <!-- Ambient Glows -->
    <radialGradient id="glowCyan" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#06b6d4" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#06b6d4" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="glowPurple" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#a855f7" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#a855f7" stop-opacity="0"/>
    </radialGradient>

    <!-- Trophy Accent Gradients -->
    <linearGradient id="grad1" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#38bdf8"/>
      <stop offset="100%" stop-color="#3b82f6"/>
    </linearGradient>
    <linearGradient id="grad2" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#fde047"/>
      <stop offset="100%" stop-color="#f59e0b"/>
    </linearGradient>
    <linearGradient id="grad3" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#f472b6"/>
      <stop offset="100%" stop-color="#e11d48"/>
    </linearGradient>
    <linearGradient id="grad4" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#c084fc"/>
      <stop offset="100%" stop-color="#7c3aed"/>
    </linearGradient>
    <linearGradient id="grad5" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#34d399"/>
      <stop offset="100%" stop-color="#059669"/>
    </linearGradient>

    <filter id="softGlow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="4" result="blur"/>
      <feComposite in="SourceGraphic" in2="blur" operator="over"/>
    </filter>
  </defs>

  <style>
    .font-sans {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }}
    .font-mono {{ font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace; }}

    @keyframes floatSlow {{
      0%, 100% {{ transform: translateY(0px); }}
      50% {{ transform: translateY(-4px); }}
    }}
    @keyframes pulseOpacity {{
      0%, 100% {{ opacity: 0.45; }}
      50% {{ opacity: 1; }}
    }}
    @keyframes shimmerBar {{
      0% {{ opacity: 0.75; }}
      50% {{ opacity: 1; }}
      100% {{ opacity: 0.75; }}
    }}

    .float-1 {{ animation: floatSlow 3.6s ease-in-out infinite; }}
    .float-2 {{ animation: floatSlow 4.0s ease-in-out 0.4s infinite; }}
    .float-3 {{ animation: floatSlow 3.8s ease-in-out 0.8s infinite; }}
    .float-4 {{ animation: floatSlow 4.2s ease-in-out 1.2s infinite; }}
    .float-5 {{ animation: floatSlow 3.7s ease-in-out 1.6s infinite; }}

    .sparkle {{ animation: pulseOpacity 2.8s ease-in-out infinite; }}
    .bar-anim {{ animation: shimmerBar 3s ease-in-out infinite; }}
  </style>

  <!-- Main Outer Container -->
  <rect x="2" y="2" width="876" height="326" rx="20" fill="url(#bgGrad)" stroke="url(#borderGrad)" stroke-width="1.5"/>

  <!-- Subtle Background Grid & Ambient Orbs -->
  <circle cx="150" cy="80" r="140" fill="url(#glowCyan)"/>
  <circle cx="730" cy="240" r="160" fill="url(#glowPurple)"/>

  <!-- Decorative Sparkles -->
  <circle cx="82" cy="48" r="1.5" fill="#38bdf8" class="sparkle"/>
  <circle cx="790" cy="54" r="1.8" fill="#c084fc" class="sparkle"/>
  <circle cx="440" cy="298" r="1.4" fill="#f472b6" class="sparkle"/>
  <circle cx="640" cy="42" r="1.2" fill="#fde047" class="sparkle"/>

  <!-- Header Section -->
  <g transform="translate(32, 30)">
    <rect x="0" y="2" width="6" height="28" rx="3" fill="url(#grad4)"/>
    <text x="16" y="18" class="font-sans" font-size="18" font-weight="700" fill="#f8fafc" letter-spacing="0.4">
      {name} <tspan fill="#64748b" font-weight="500" font-size="14"> // @{USERNAME}</tspan>
    </text>
    <text x="16" y="34" class="font-mono" font-size="11" fill="#94a3b8" letter-spacing="1.2">
      HOLOGRAPHIC TROPHY CABINET
    </text>

    <g transform="translate(604, 4)">
      <rect x="0" y="0" width="212" height="28" rx="14" fill="#1e293b" fill-opacity="0.8" stroke="#334155" stroke-width="1"/>
      <circle cx="16" cy="14" r="4" fill="#34d399"/>
      <text x="28" y="18" class="font-mono" font-size="11" font-weight="600" fill="#e2e8f0">
        {langs_badge}
      </text>
    </g>
  </g>

  <line x1="32" y1="80" x2="848" y2="80" stroke="#1e293b" stroke-width="1.2"/>

  <!-- ==================== TROPHY 1: REPO ARCHITECT ==================== -->
  <g transform="translate(32, 98)">
    <rect x="0" y="0" width="152" height="190" rx="14" fill="url(#cardBg)" stroke="#38bdf8" stroke-opacity="0.35" stroke-width="1.2"/>
    <rect x="106" y="10" width="36" height="20" rx="10" fill="#0ea5e9" fill-opacity="0.2" stroke="#38bdf8" stroke-opacity="0.6" stroke-width="1"/>
    <text x="124" y="24" text-anchor="middle" class="font-mono" font-size="11" font-weight="700" fill="#38bdf8">{repo_rank}</text>

    <g class="float-1" transform="translate(76, 62)">
      <circle cx="0" cy="0" r="28" fill="#0ea5e9" fill-opacity="0.12"/>
      <path d="M-14 -14 H14 V-2 C14 7 8 13 0 13 C-8 13 -14 7 -14 -2 Z" fill="url(#grad1)" filter="url(#softGlow)"/>
      <path d="M-14 -10 H-20 C-21 -10 -21 -2 -14 0" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round" fill="none"/>
      <path d="M14 -10 H20 C21 -10 21 -2 14 0" stroke="#38bdf8" stroke-width="2.2" stroke-linecap="round" fill="none"/>
      <rect x="-3" y="13" width="6" height="8" fill="#38bdf8"/>
      <rect x="-11" y="21" width="22" height="4" rx="2" fill="#38bdf8"/>
      <path d="M-5 -5 L-8 -2 L-5 1 M5 -5 L8 -2 L5 1" stroke="#090d16" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </g>

    <text x="76" y="118" text-anchor="middle" class="font-sans" font-size="13" font-weight="700" fill="#f1f5f9">Repo Architect</text>
    <text x="76" y="136" text-anchor="middle" class="font-mono" font-size="12" font-weight="600" fill="#38bdf8">{public_repos} Public Repos</text>
    <text x="76" y="153" text-anchor="middle" class="font-sans" font-size="10" fill="#94a3b8">Active Builder</text>

    <rect x="18" y="168" width="116" height="6" rx="3" fill="#0f172a"/>
    <rect x="18" y="168" width="{repo_bar}" height="6" rx="3" fill="url(#grad1)" class="bar-anim"/>
  </g>

  <!-- ==================== TROPHY 2: STARGAZER ==================== -->
  <g transform="translate(198, 98)">
    <rect x="0" y="0" width="152" height="190" rx="14" fill="url(#cardBg)" stroke="#f59e0b" stroke-opacity="0.35" stroke-width="1.2"/>
    <rect x="106" y="10" width="36" height="20" rx="10" fill="#f59e0b" fill-opacity="0.2" stroke="#fde047" stroke-opacity="0.6" stroke-width="1"/>
    <text x="124" y="24" text-anchor="middle" class="font-mono" font-size="11" font-weight="700" fill="#fde047">{star_rank}</text>

    <g class="float-2" transform="translate(76, 62)">
      <circle cx="0" cy="0" r="28" fill="#f59e0b" fill-opacity="0.12"/>
      <path d="M0 -18 L5 -6 L18 -5 L8 4 L11 17 L0 10 L-11 17 L-8 4 L-18 -5 L-5 -6 Z" fill="url(#grad2)" filter="url(#softGlow)"/>
      <rect x="-10" y="20" width="20" height="4" rx="2" fill="#f59e0b"/>
    </g>

    <text x="76" y="118" text-anchor="middle" class="font-sans" font-size="13" font-weight="700" fill="#f1f5f9">Stargazer</text>
    <text x="76" y="136" text-anchor="middle" class="font-mono" font-size="12" font-weight="600" fill="#fde047">{total_stars} Stars Earned</text>
    <text x="76" y="153" text-anchor="middle" class="font-sans" font-size="10" fill="#94a3b8">Rising Spark</text>

    <rect x="18" y="168" width="116" height="6" rx="3" fill="#0f172a"/>
    <rect x="18" y="168" width="{star_bar}" height="6" rx="3" fill="url(#grad2)" class="bar-anim"/>
  </g>

  <!-- ==================== TROPHY 3: COMMUNITY ==================== -->
  <g transform="translate(364, 98)">
    <rect x="0" y="0" width="152" height="190" rx="14" fill="url(#cardBg)" stroke="#ec4899" stroke-opacity="0.35" stroke-width="1.2"/>
    <rect x="106" y="10" width="36" height="20" rx="10" fill="#ec4899" fill-opacity="0.2" stroke="#f472b6" stroke-opacity="0.6" stroke-width="1"/>
    <text x="124" y="24" text-anchor="middle" class="font-mono" font-size="11" font-weight="700" fill="#f472b6">{comm_rank}</text>

    <g class="float-3" transform="translate(76, 62)">
      <circle cx="0" cy="0" r="28" fill="#ec4899" fill-opacity="0.12"/>
      <path d="M-16 8 L-18 -8 L-8 0 L0 -14 L8 0 L18 -8 L16 8 Z" fill="url(#grad3)" filter="url(#softGlow)"/>
      <rect x="-15" y="12" width="30" height="5" rx="2.5" fill="#f472b6"/>
      <circle cx="-18" cy="-10" r="2.5" fill="#fbcfe8"/>
      <circle cx="0" cy="-16" r="2.8" fill="#fbcfe8"/>
      <circle cx="18" cy="-10" r="2.5" fill="#fbcfe8"/>
    </g>

    <text x="76" y="118" text-anchor="middle" class="font-sans" font-size="13" font-weight="700" fill="#f1f5f9">Community</text>
    <text x="76" y="136" text-anchor="middle" class="font-mono" font-size="12" font-weight="600" fill="#f472b6">{followers} Followers</text>
    <text x="76" y="153" text-anchor="middle" class="font-sans" font-size="10" fill="#94a3b8">{following} Following</text>

    <rect x="18" y="168" width="116" height="6" rx="3" fill="#0f172a"/>
    <rect x="18" y="168" width="{comm_bar}" height="6" rx="3" fill="url(#grad3)" class="bar-anim"/>
  </g>

  <!-- ==================== TROPHY 4: POLYGLOT ==================== -->
  <g transform="translate(530, 98)">
    <rect x="0" y="0" width="152" height="190" rx="14" fill="url(#cardBg)" stroke="#a855f7" stroke-opacity="0.45" stroke-width="1.2"/>
    <rect x="106" y="10" width="36" height="20" rx="10" fill="#a855f7" fill-opacity="0.25" stroke="#c084fc" stroke-opacity="0.7" stroke-width="1"/>
    <text x="124" y="24" text-anchor="middle" class="font-mono" font-size="11" font-weight="700" fill="#c084fc">{poly_rank}</text>

    <g class="float-4" transform="translate(76, 62)">
      <circle cx="0" cy="0" r="28" fill="#a855f7" fill-opacity="0.14"/>
      <polygon points="0,-18 16,-4 0,18 -16,-4" fill="url(#grad4)" filter="url(#softGlow)"/>
      <polygon points="0,-18 16,-4 0,-2 -16,-4" fill="#e9d5ff" fill-opacity="0.35"/>
      <line x1="0" y1="-18" x2="0" y2="18" stroke="#f3e8ff" stroke-opacity="0.4" stroke-width="1"/>
    </g>

    <text x="76" y="118" text-anchor="middle" class="font-sans" font-size="13" font-weight="700" fill="#f1f5f9">Polyglot Dev</text>
    <text x="76" y="136" text-anchor="middle" class="font-mono" font-size="12" font-weight="600" fill="#c084fc">{lang_count} Languages</text>
    <text x="76" y="153" text-anchor="middle" class="font-sans" font-size="10" fill="#94a3b8">Multi-Stack</text>

    <rect x="18" y="168" width="116" height="6" rx="3" fill="#0f172a"/>
    <rect x="18" y="168" width="{poly_bar}" height="6" rx="3" fill="url(#grad4)" class="bar-anim"/>
  </g>

  <!-- ==================== TROPHY 5: VETERAN ==================== -->
  <g transform="translate(696, 98)">
    <rect x="0" y="0" width="152" height="190" rx="14" fill="url(#cardBg)" stroke="#10b981" stroke-opacity="0.35" stroke-width="1.2"/>
    <rect x="106" y="10" width="36" height="20" rx="10" fill="#10b981" fill-opacity="0.2" stroke="#34d399" stroke-opacity="0.6" stroke-width="1"/>
    <text x="124" y="24" text-anchor="middle" class="font-mono" font-size="11" font-weight="700" fill="#34d399">{vet_rank}</text>

    <g class="float-5" transform="translate(76, 62)">
      <circle cx="0" cy="0" r="28" fill="#10b981" fill-opacity="0.12"/>
      <path d="M0 -18 L15 -11 V2 C15 11 8 17 0 20 C-8 17 -15 11 -15 2 V-11 Z" fill="url(#grad5)" filter="url(#softGlow)"/>
      <path d="M-6 1 L-1 6 L7 -4" stroke="#090d16" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
    </g>

    <text x="76" y="118" text-anchor="middle" class="font-sans" font-size="13" font-weight="700" fill="#f1f5f9">GitHub Journey</text>
    <text x="76" y="136" text-anchor="middle" class="font-mono" font-size="12" font-weight="600" fill="#34d399">{joined_label}</text>
    <text x="76" y="153" text-anchor="middle" class="font-sans" font-size="10" fill="#94a3b8">Consistent Coder</text>

    <rect x="18" y="168" width="116" height="6" rx="3" fill="#0f172a"/>
    <rect x="18" y="168" width="{vet_bar}" height="6" rx="3" fill="url(#grad5)" class="bar-anim"/>
  </g>

  <!-- Footer -->
  <text x="32" y="311" class="font-mono" font-size="10" fill="#64748b">
    CUSTOM EDITION • AUTO-UPDATED FOR @{USERNAME}
  </text>
  <text x="848" y="311" text-anchor="end" class="font-mono" font-size="10" fill="#64748b">
    RANK SYSTEM: S / A+ / A / B+ / B
  </text>
</svg>
"""
    with open("trophies.svg", "w", encoding="utf-8") as f:
        f.write(svg)


if __name__ == "__main__":
    main()

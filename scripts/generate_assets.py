#!/usr/bin/env python3
"""Generate dark and light editorial SVG assets for Asad Jafri's GitHub profile."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {
        "bg": "#0B0C0E",
        "panel": "#111316",
        "border": "#23262C",
        "divider": "#1D2025",
        "dot": "#EDEDE8",
        "dot_opacity": "0.055",
        "text": "#F4F4EF",
        "sub": "#B0B0A8",
        "muted": "#75756E",
        "accent": "#CFFF4D",
        "accent_soft": "#1A220D",
        "accent_border": "#364A16",
        "bar_empty": "#1B1E23",
        "bar_low": "#3A4E17",
        "bar_mid": "#6E9921",
        "bar_high": "#A8DC33",
        "bar_peak": "#CFFF4D",
        "glow": "#CFFF4D",
        "glow_opacity": "0.08",
    },
    "light": {
        "bg": "#FFFFFF",
        "panel": "#F9FAFB",
        "border": "#E4E4E7",
        "divider": "#ECECEE",
        "dot": "#18181B",
        "dot_opacity": "0.05",
        "text": "#09090B",
        "sub": "#3F3F46",
        "muted": "#71717A",
        "accent": "#3F6212",
        "accent_soft": "#F1FADF",
        "accent_border": "#BEF264",
        "bar_empty": "#ECEEF1",
        "bar_low": "#D9F99D",
        "bar_mid": "#A3E635",
        "bar_high": "#65A30D",
        "bar_peak": "#3F6212",
        "glow": "#84CC16",
        "glow_opacity": "0.07",
    },
}

SANS = "-apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', Arial, sans-serif"
MONO = "'SF Mono', 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace"

GRAPHQL_QUERY = """{
  user(login: "Asadjafri9") {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
    }
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            contributionCount
            date
          }
        }
      }
      totalCommitContributions
      totalPullRequestContributions
    }
  }
}"""


def render_hero(theme_name: str, t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 284" width="880" height="284" role="img" aria-label="Asad Jafri — Software Engineer building backend, full-stack, and AI systems">
  <defs>
    <pattern id="dots-{theme_name}" width="20" height="20" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.1" fill="{t['dot']}" fill-opacity="{t['dot_opacity']}" />
    </pattern>
    <radialGradient id="glow-{theme_name}" cx="86%" cy="18%" r="48%">
      <stop offset="0%" stop-color="{t['glow']}" stop-opacity="{t['glow_opacity']}" />
      <stop offset="100%" stop-color="{t['glow']}" stop-opacity="0" />
    </radialGradient>
    <clipPath id="card-{theme_name}">
      <rect x="0.5" y="0.5" width="879" height="283" rx="16" />
    </clipPath>
  </defs>

  <g clip-path="url(#card-{theme_name})">
    <!-- Base Surface -->
    <rect width="880" height="284" fill="{t['bg']}" />
    <rect x="440" y="0" width="440" height="215" fill="url(#dots-{theme_name})" />
    <rect width="880" height="284" fill="url(#glow-{theme_name})" />

    <!-- Subtle Editorial Top Accent Rule -->
    <rect x="0" y="0" width="880" height="2.5" fill="{t['accent']}" fill-opacity="0.85" />

    <!-- Top Status & Monogram Row -->
    <g transform="translate(40, 34)">
      <rect x="0" y="0" width="218" height="26" rx="13" fill="{t['accent_soft']}" stroke="{t['accent_border']}" stroke-width="1" />
      <circle cx="15" cy="13" r="3.5" fill="{t['accent']}" />
      <text x="27" y="16.5" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.1" fill="{t['accent']}">BUILDING PRODUCTION AI</text>

      <text x="234" y="16.5" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{t['muted']}">KARACHI, PK · UTC+5</text>
    </g>

    <!-- Signature AJ Geometric Mark -->
    <g transform="translate(772, 30)">
      <rect x="0" y="0" width="68" height="36" rx="8" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1" />
      <g transform="translate(15, 8) scale(0.175)" fill="none" stroke="{t['accent']}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round">
        <path d="M8 114 L56 12 L104 114" />
        <path d="M26 78 H86" />
        <path d="M150 12 H206" />
        <path d="M186 12 V88 Q186 114 160 114 Q138 114 134 94" />
      </g>
    </g>

    <!-- Main Editorial Typography -->
    <text x="40" y="118" font-family="{SANS}" font-size="44" font-weight="800" letter-spacing="-1.4" fill="{t['text']}">Asad Jafri</text>
    <text x="40" y="150" font-family="{SANS}" font-size="18.5" font-weight="500" letter-spacing="-0.2" fill="{t['sub']}">
      Software Engineer <tspan fill="{t['muted']}">—</tspan> Backend, Full-Stack &amp; AI Systems
    </text>
    <text x="40" y="182" font-family="{SANS}" font-size="14" font-weight="400" fill="{t['muted']}">
      Shipping voice agents, RAG pipelines, OCR workflows, and multi-tenant SaaS.
    </text>

    <!-- Bottom Metadata Strip -->
    <line x1="40" y1="214" x2="840" y2="214" stroke="{t['divider']}" stroke-width="1" />

    <g transform="translate(40, 238)">
      <text x="0" y="0" font-family="{MONO}" font-size="9.5" letter-spacing="1.4" fill="{t['muted']}">ROLE</text>
      <text x="0" y="19" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">Neospark Solutions</text>

      <line x1="196" y1="-10" x2="196" y2="24" stroke="{t['divider']}" stroke-width="1" />
      <text x="218" y="0" font-family="{MONO}" font-size="9.5" letter-spacing="1.4" fill="{t['muted']}">EDUCATION</text>
      <text x="218" y="19" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">BS CS · FAST NUCES</text>

      <line x1="414" y1="-10" x2="414" y2="24" stroke="{t['divider']}" stroke-width="1" />
      <text x="436" y="0" font-family="{MONO}" font-size="9.5" letter-spacing="1.4" fill="{t['muted']}">RECOGNITION</text>
      <text x="436" y="19" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">ICPC Asia Regional Bronze</text>

      <line x1="664" y1="-10" x2="664" y2="24" stroke="{t['divider']}" stroke-width="1" />
      <text x="686" y="0" font-family="{MONO}" font-size="9.5" letter-spacing="1.4" fill="{t['muted']}">ALGORITHMS</text>
      <text x="686" y="19" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['accent']}">700+ DSA Solved</text>
    </g>
  </g>

  <!-- Outer Crisp Border -->
  <rect x="0.5" y="0.5" width="879" height="283" rx="16" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def format_month(date_str: str) -> str:
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%b %y").upper()


def parse_stats(payload: dict) -> dict:
    raw = payload["data"]["user"]
    cal = raw["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    weekly = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in weeks]
    start_label = format_month(weeks[0]["contributionDays"][0]["date"])
    end_label = format_month(weeks[-1]["contributionDays"][-1]["date"])
    return {
        "contributions": cal["totalContributions"],
        "commits": raw["contributionsCollection"]["totalCommitContributions"],
        "repos": raw["repositories"]["totalCount"],
        "weekly": weekly,
        "start_label": start_label,
        "end_label": end_label,
    }


def load_stats(stats_path: Path | None, live: bool) -> dict:
    if live:
        out = subprocess.check_output(
            ["gh", "api", "graphql", "-f", f"query={GRAPHQL_QUERY}"],
            text=True,
        )
        return parse_stats(json.loads(out))
    if stats_path and stats_path.exists():
        return parse_stats(json.loads(stats_path.read_text()))
    return {
        "contributions": 1415,
        "commits": 1368,
        "repos": 43,
        "weekly": [12] * 52,
        "start_label": "JAN 26",
        "end_label": "DEC 26",
    }


def bar_color(val: int, max_val: int, t: dict[str, str]) -> str:
    if val <= 0:
        return t["bar_empty"]
    ratio = val / max(max_val, 1)
    if ratio < 0.20:
        return t["bar_low"]
    if ratio < 0.45:
        return t["bar_mid"]
    if ratio < 0.75:
        return t["bar_high"]
    return t["bar_peak"]


def render_bento(theme_name: str, t: dict[str, str], stats: dict) -> str:
    weekly = stats["weekly"]
    max_w = max(weekly) if weekly else 1

    # Span 52 bars cleanly across 380px inner width (x=26..406): 52 * 4.8px + 51 * 2.557px = 380.0px
    bars_svg = []
    chart_h = 46
    count = len(weekly)
    bar_w = 4.8
    step = (380.0 - bar_w) / max(count - 1, 1)
    for i, val in enumerate(weekly):
        x = i * step
        if val == 0:
            h = 4
        else:
            scaled = (val / max(max_w, 1)) ** 0.62
            h = max(7, round(scaled * chart_h))
        y = chart_h - h
        fill = bar_color(val, max_w, t)
        bars_svg.append(f'<rect x="{x:.1f}" y="{y}" width="{bar_w}" height="{h}" rx="1.8" fill="{fill}" />')
    bars_markup = "\n        ".join(bars_svg)

    contrib_str = f"{stats['contributions']:,}"
    commits_str = f"{stats['commits']:,}"
    repos_str = f"{stats['repos']}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 218" width="880" height="218" role="img" aria-label="GitHub Activity and Milestones">
  <!-- Left Card: GitHub Cadence -->
  <g>
    <rect x="0.5" y="0.5" width="432" height="217" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />
    <text x="26" y="34" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.5" fill="{t['muted']}">01 — GITHUB CADENCE (12M)</text>
    <text x="406" y="34" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{t['accent']}">52W PULSE</text>

    <!-- Primary Metrics Row -->
    <g transform="translate(26, 68)">
      <text x="0" y="0" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.8" fill="{t['text']}">{contrib_str}</text>
      <text x="0" y="18" font-family="{SANS}" font-size="11.5" fill="{t['muted']}">Contributions</text>

      <text x="142" y="0" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.8" fill="{t['text']}">{commits_str}</text>
      <text x="142" y="18" font-family="{SANS}" font-size="11.5" fill="{t['muted']}">Commits</text>

      <text x="278" y="0" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.8" fill="{t['text']}">{repos_str}</text>
      <text x="278" y="18" font-family="{SANS}" font-size="11.5" fill="{t['muted']}">Repositories</text>
    </g>

    <!-- 52-Week Contribution Sparkline -->
    <g transform="translate(26, 128)">
      {bars_markup}
    </g>
    <line x1="26" y1="178" x2="406" y2="178" stroke="{t['divider']}" stroke-width="1" />

    <text x="26" y="196" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t['muted']}">{stats['start_label']}</text>
    <text x="216" y="196" text-anchor="middle" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t['muted']}">WEEKLY CONTRIBUTION DENSITY</text>
    <text x="406" y="196" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t['muted']}">{stats['end_label']}</text>
  </g>

  <!-- Right Card: Milestones & Focus -->
  <g transform="translate(447, 0)">
    <rect x="0.5" y="0.5" width="432" height="217" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />
    <text x="26" y="34" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.5" fill="{t['muted']}">02 — MILESTONES &amp; IMPACT</text>

    <g transform="translate(26, 62)">
      <circle cx="4" cy="4" r="3" fill="{t['accent']}" />
      <text x="18" y="8" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">ICPC Asia Regional 2026</text>
      <text x="380" y="8" text-anchor="end" font-family="{MONO}" font-size="11" font-weight="600" fill="{t['accent']}">BRONZE MEDAL</text>
      <line x1="0" y1="22" x2="380" y2="22" stroke="{t['divider']}" stroke-width="1" />

      <circle cx="4" cy="42" r="3" fill="{t['accent']}" />
      <text x="18" y="46" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">IBA Pro Battle Vibe Coding</text>
      <text x="380" y="46" text-anchor="end" font-family="{MONO}" font-size="11" font-weight="600" fill="{t['sub']}">1ST PLACE · 2026</text>
      <line x1="0" y1="60" x2="380" y2="60" stroke="{t['divider']}" stroke-width="1" />

      <circle cx="4" cy="80" r="3" fill="{t['sub']}" />
      <text x="18" y="84" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">FAST Coder's Cup</text>
      <text x="380" y="84" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t['muted']}">3× RUNNER-UP</text>
      <line x1="0" y1="98" x2="380" y2="98" stroke="{t['divider']}" stroke-width="1" />

      <circle cx="4" cy="118" r="3" fill="{t['sub']}" />
      <text x="18" y="122" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">ACM FAST Karachi</text>
      <text x="380" y="122" text-anchor="end" font-family="{MONO}" font-size="11" fill="{t['muted']}">COMPETITIONS HEAD</text>
    </g>
  </g>
</svg>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate GitHub profile SVG assets.")
    parser.add_argument("--stats-json", type=Path, help="Path to cached gh api graphql JSON.")
    parser.add_argument("--live", action="store_true", help="Fetch live metrics via gh CLI.")
    args = parser.parse_args()

    ASSETS.mkdir(parents=True, exist_ok=True)
    stats = load_stats(args.stats_json, args.live)

    for theme_name, palette in THEMES.items():
        (ASSETS / f"hero-{theme_name}.svg").write_text(render_hero(theme_name, palette))
        (ASSETS / f"bento-{theme_name}.svg").write_text(render_bento(theme_name, palette, stats))

    print("Generated dark & light SVG assets in", ASSETS)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Generate dark and light editorial SVG assets for Asad Jafri's GitHub profile."""

from __future__ import annotations

import argparse
import json
import subprocess
from datetime import datetime
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {
        "bg": "#0B0C0E",
        "panel": "#111316",
        "chip_bg": "#15181C",
        "chip_border": "#262A31",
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
        "chip_bg": "#F4F4F5",
        "chip_border": "#E4E4E7",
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

PROJECTS = [
    {
        "slug": "keyspeak",
        "idx": "01",
        "title": "KeySpeak",
        "badge": "OPEN SOURCE",
        "accent_badge": True,
        "line1": "100% local macOS menu bar speech-to-text app",
        "line2": "powered by whisper.cpp (Metal) & Apple Speech.",
        "tags": ["Swift", "whisper.cpp", "Metal", "macOS"],
    },
    {
        "slug": "khatalens",
        "idx": "02",
        "title": "KhataLens",
        "badge": "LIVE · OSS",
        "accent_badge": True,
        "line1": "AI ledger platform extracting handwritten records",
        "line2": "via Gemini OCR with bilingual RAG search.",
        "tags": ["FastAPI", "React", "TypeScript", "PostgreSQL"],
    },
    {
        "slug": "skillprep",
        "idx": "03",
        "title": "SkillPrep",
        "badge": "LIVE",
        "accent_badge": True,
        "line1": "Real-time AI voice interview practice using Gemini",
        "line2": "Live over WebSockets with deep feedback.",
        "tags": ["Next.js", "FastAPI", "MongoDB", "WebSockets"],
    },
    {
        "slug": "ajaia-docs",
        "idx": "04",
        "title": "Ajaia Docs",
        "badge": "LIVE · OSS",
        "accent_badge": False,
        "line1": "Collaborative rich-text editor with WebSocket",
        "line2": "presence, RBAC, and .docx / .md workflows.",
        "tags": ["TypeScript", "TipTap", "FastAPI", "PostgreSQL"],
    },
    {
        "slug": "voice-receptionist",
        "idx": "05",
        "title": "AI Voice Receptionist",
        "badge": "LIVE · OSS",
        "accent_badge": False,
        "line1": "24/7 HVAC voice agent handling calls, zip checks,",
        "line2": "bookings, and transcripts with admin analytics.",
        "tags": ["Next.js", "FastAPI", "MongoDB", "Vapi"],
    },
    {
        "slug": "restaurant-agent",
        "idx": "06",
        "title": "Restaurant AI Agent",
        "badge": "OPEN SOURCE",
        "accent_badge": False,
        "line1": "Automated customer interaction and order agent",
        "line2": "built for WhatsApp workflows and LLM routing.",
        "tags": ["Python", "LLMs", "WhatsApp", "Automation"],
    },
]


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
    <rect width="880" height="284" fill="{t['bg']}" />
    <rect x="440" y="0" width="440" height="215" fill="url(#dots-{theme_name})" />
    <rect width="880" height="284" fill="url(#glow-{theme_name})" />
    <rect x="0" y="0" width="880" height="2.5" fill="{t['accent']}" fill-opacity="0.85" />

    <g transform="translate(40, 34)">
      <rect x="0" y="0" width="218" height="26" rx="13" fill="{t['accent_soft']}" stroke="{t['accent_border']}" stroke-width="1" />
      <circle cx="15" cy="13" r="3.5" fill="{t['accent']}" />
      <text x="27" y="16.5" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.1" fill="{t['accent']}">BUILDING PRODUCTION AI</text>
      <text x="234" y="16.5" font-family="{MONO}" font-size="10.5" letter-spacing="1.2" fill="{t['muted']}">KARACHI, PK · UTC+5</text>
    </g>

    <g transform="translate(772, 30)">
      <rect x="0" y="0" width="68" height="36" rx="8" fill="{t['panel']}" stroke="{t['border']}" stroke-width="1" />
      <g transform="translate(15, 8) scale(0.175)" fill="none" stroke="{t['accent']}" stroke-width="14" stroke-linecap="round" stroke-linejoin="round">
        <path d="M8 114 L56 12 L104 114" />
        <path d="M26 78 H86" />
        <path d="M150 12 H206" />
        <path d="M186 12 V88 Q186 114 160 114 Q138 114 134 94" />
      </g>
    </g>

    <text x="40" y="118" font-family="{SANS}" font-size="44" font-weight="800" letter-spacing="-1.4" fill="{t['text']}">Asad Jafri</text>
    <text x="40" y="150" font-family="{SANS}" font-size="18.5" font-weight="500" letter-spacing="-0.2" fill="{t['sub']}">
      Software Engineer <tspan fill="{t['muted']}">—</tspan> Backend, Full-Stack &amp; AI Systems
    </text>
    <text x="40" y="182" font-family="{SANS}" font-size="14" font-weight="400" fill="{t['muted']}">
      Shipping voice agents, RAG pipelines, OCR workflows, and multi-tenant SaaS.
    </text>

    <line x1="40" y1="214" x2="840" y2="214" stroke="{t['divider']}" stroke-width="1" />

    <g transform="translate(40, 238)">
      <text x="0" y="0" font-family="{MONO}" font-size="9.5" letter-spacing="1.4" fill="{t['muted']}">EXPERIENCE</text>
      <text x="0" y="19" font-family="{SANS}" font-size="13" font-weight="600" fill="{t['text']}">1+ Year · Production</text>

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

  <rect x="0.5" y="0.5" width="879" height="283" rx="16" fill="none" stroke="{t['border']}" stroke-width="1" />
</svg>
"""


def render_pill(label: str, width: int, accent: bool, t: dict[str, str]) -> str:
    bg = t["accent_soft"] if accent else t["panel"]
    border = t["accent_border"] if accent else t["border"]
    fg = t["accent"] if accent else t["text"]
    arrow_fg = t["accent"] if accent else t["muted"]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} 34" width="{width}" height="34" role="img" aria-label="{escape(label)}">
  <rect x="0.5" y="0.5" width="{width - 1}" height="33" rx="17" fill="{bg}" stroke="{border}" stroke-width="1" />
  <text x="16" y="21" font-family="{MONO}" font-size="11.5" font-weight="600" letter-spacing="0.4" fill="{fg}">{escape(label)}</text>
  <text x="{width - 16}" y="21" text-anchor="end" font-family="{SANS}" font-size="12" font-weight="600" fill="{arrow_fg}">↗</text>
</svg>
"""


def render_section_header(num: str, title: str, right: str, t: dict[str, str]) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 34" width="880" height="34" role="img" aria-label="{escape(title)}">
  <circle cx="5" cy="17" r="3" fill="{t['accent']}" />
  <text x="17" y="21" font-family="{MONO}" font-size="11" font-weight="700" letter-spacing="1.6" fill="{t['text']}">{escape(num)} — {escape(title)}</text>
  <text x="880" y="21" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1.2" fill="{t['muted']}">{escape(right)}</text>
  <line x1="0" y1="33" x2="880" y2="33" stroke="{t['divider']}" stroke-width="1" />
</svg>
"""


def format_month(date_str: str) -> str:
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%b %y").upper()


def parse_stats(payload: dict) -> dict:
    raw = payload["data"]["user"]
    cal = raw["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    weekly = [sum(day["contributionCount"] for day in w["contributionDays"]) for w in weeks]
    return {
        "contributions": cal["totalContributions"],
        "commits": raw["contributionsCollection"]["totalCommitContributions"],
        "repos": raw["repositories"]["totalCount"],
        "weekly": weekly,
        "start_label": format_month(weeks[0]["contributionDays"][0]["date"]),
        "end_label": format_month(weeks[-1]["contributionDays"][-1]["date"]),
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


def render_bento(t: dict[str, str], stats: dict) -> str:
    weekly = stats["weekly"]
    max_w = max(weekly) if weekly else 1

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
  <g>
    <rect x="0.5" y="0.5" width="432" height="217" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />
    <text x="26" y="34" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.5" fill="{t['muted']}">01 — GITHUB CADENCE (12M)</text>
    <text x="406" y="34" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{t['accent']}">52W PULSE</text>

    <g transform="translate(26, 68)">
      <text x="0" y="0" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.8" fill="{t['text']}">{contrib_str}</text>
      <text x="0" y="18" font-family="{SANS}" font-size="11.5" fill="{t['muted']}">Contributions</text>

      <text x="142" y="0" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.8" fill="{t['text']}">{commits_str}</text>
      <text x="142" y="18" font-family="{SANS}" font-size="11.5" fill="{t['muted']}">Commits</text>

      <text x="278" y="0" font-family="{SANS}" font-size="26" font-weight="800" letter-spacing="-0.8" fill="{t['text']}">{repos_str}</text>
      <text x="278" y="18" font-family="{SANS}" font-size="11.5" fill="{t['muted']}">Repositories</text>
    </g>

    <g transform="translate(26, 128)">
      {bars_markup}
    </g>
    <line x1="26" y1="178" x2="406" y2="178" stroke="{t['divider']}" stroke-width="1" />

    <text x="26" y="196" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t['muted']}">{stats['start_label']}</text>
    <text x="216" y="196" text-anchor="middle" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t['muted']}">WEEKLY CONTRIBUTION DENSITY</text>
    <text x="406" y="196" text-anchor="end" font-family="{MONO}" font-size="9.5" letter-spacing="0.8" fill="{t['muted']}">{stats['end_label']}</text>
  </g>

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


def render_chips(tags: list[str], x_start: int, y_top: int, t: dict[str, str], max_x: int = 408) -> str:
    parts = []
    cx = x_start
    cy = y_top
    for tag in tags:
        w = max(46, round(len(tag) * 6.9 + 18))
        if cx + w > max_x:
            cx = x_start
            cy += 27
        parts.append(
            f'<rect x="{cx}" y="{cy}" width="{w}" height="21" rx="6" fill="{t["chip_bg"]}" stroke="{t["chip_border"]}" stroke-width="1" />'
        )
        parts.append(
            f'<text x="{cx + w / 2:.1f}" y="{cy + 14}" text-anchor="middle" font-family="{MONO}" font-size="10" fill="{t["sub"]}">{escape(tag)}</text>'
        )
        cx += w + 7
    return "\n    ".join(parts)


def render_project_card(proj: dict, t: dict[str, str]) -> str:
    badge_bg = t["accent_soft"] if proj["accent_badge"] else t["chip_bg"]
    badge_border = t["accent_border"] if proj["accent_badge"] else t["chip_border"]
    badge_fg = t["accent"] if proj["accent_badge"] else t["muted"]
    badge_w = max(56, round(len(proj["badge"]) * 6.7 + 20))
    badge_x = 380 - badge_w
    chips = render_chips(proj["tags"], 24, 124, t, max_x=408)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 432 168" width="432" height="168" role="img" aria-label="{escape(proj['title'])}">
  <rect x="0.5" y="0.5" width="431" height="167" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />

  <!-- Top Row: Index + Badge + Arrow -->
  <text x="24" y="30" font-family="{MONO}" font-size="10.5" font-weight="600" letter-spacing="1.2" fill="{t['muted']}">{escape(proj['idx'])}</text>
  <rect x="{badge_x}" y="15" width="{badge_w}" height="21" rx="10.5" fill="{badge_bg}" stroke="{badge_border}" stroke-width="1" />
  <text x="{badge_x + badge_w / 2:.1f}" y="29" text-anchor="middle" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="0.8" fill="{badge_fg}">{escape(proj['badge'])}</text>
  <text x="408" y="30" text-anchor="end" font-family="{SANS}" font-size="15" font-weight="600" fill="{t['muted']}">↗</text>

  <!-- Title & Description -->
  <text x="24" y="62" font-family="{SANS}" font-size="18.5" font-weight="750" letter-spacing="-0.4" fill="{t['text']}">{escape(proj['title'])}</text>
  <text x="24" y="85" font-family="{SANS}" font-size="12.5" fill="{t['sub']}">{escape(proj['line1'])}</text>
  <text x="24" y="103" font-family="{SANS}" font-size="12.5" fill="{t['sub']}">{escape(proj['line2'])}</text>

  <!-- Stack Pills -->
  <g>
    {chips}
  </g>
</svg>
"""


def render_experience_stack(t: dict[str, str]) -> str:
    row1 = render_chips(["Python", "FastAPI", "Flask", "WebSockets", "REST"], 26, 68, t, max_x=408)
    row2 = render_chips(["Voice AI (Vapi)", "AI Agents", "MCP", "RAG", "OCR"], 26, 124, t, max_x=408)
    row3 = render_chips(["TypeScript", "React", "Next.js", "Flutter", "Swift"], 26, 180, t, max_x=408)
    row4 = render_chips(["PostgreSQL", "MongoDB", "Redis", "Docker", "Stripe"], 26, 236, t, max_x=408)

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 282" width="880" height="282" role="img" aria-label="Experience and Core Stack">
  <!-- Left Card: Experience -->
  <g>
    <rect x="0.5" y="0.5" width="432" height="281" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />
    <text x="26" y="34" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.5" fill="{t['muted']}">EXPERIENCE · REMOTE (AU)</text>
    <text x="406" y="34" text-anchor="end" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1" fill="{t['accent']}">1+ YR PRODUCTION</text>

    <g transform="translate(26, 64)">
      <circle cx="4" cy="5" r="3.5" fill="{t['accent']}" />
      <text x="18" y="9" font-family="{SANS}" font-size="14.5" font-weight="700" fill="{t['text']}">Software Developer</text>
      <text x="380" y="9" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t['muted']}">2026</text>
      <text x="18" y="28" font-family="{SANS}" font-size="12.5" font-weight="500" fill="{t['sub']}">Neospark Solutions (Past)</text>
      <text x="18" y="47" font-family="{SANS}" font-size="12" fill="{t['muted']}">Multi-tenant SaaS, Stripe/Xero payments, adaptive</text>
      <text x="18" y="63" font-family="{SANS}" font-size="12" fill="{t['muted']}">learning workflows &amp; Chrome MV3 extensions.</text>

      <!-- Impact Highlight Pill -->
      <rect x="18" y="75" width="320" height="24" rx="6" fill="{t['accent_soft']}" stroke="{t['accent_border']}" stroke-width="1" />
      <text x="28" y="91" font-family="{MONO}" font-size="10.5" font-weight="600" fill="{t['accent']}">8h → &lt;1h</text>
      <text x="95" y="91" font-family="{SANS}" font-size="11.5" fill="{t['sub']}">Automated tenant provisioning pipeline</text>

      <line x1="0" y1="115" x2="380" y2="115" stroke="{t['divider']}" stroke-width="1" />

      <circle cx="4" cy="138" r="3.5" fill="{t['sub']}" />
      <text x="18" y="142" font-family="{SANS}" font-size="14" font-weight="700" fill="{t['text']}">Software Development Intern</text>
      <text x="380" y="142" text-anchor="end" font-family="{MONO}" font-size="10" fill="{t['muted']}">2025 — 2026</text>
      <text x="18" y="161" font-family="{SANS}" font-size="12.5" font-weight="500" fill="{t['sub']}">Neospark Solutions</text>
      <text x="18" y="180" font-family="{SANS}" font-size="12" fill="{t['muted']}">Resumable AI document translation, page-aware</text>
      <text x="18" y="196" font-family="{SANS}" font-size="12" fill="{t['muted']}">OCR pipelines, and SSE usage billing.</text>
    </g>
  </g>

  <!-- Right Card: Core Stack -->
  <g transform="translate(447, 0)">
    <rect x="0.5" y="0.5" width="432" height="281" rx="14" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1" />
    <text x="26" y="34" font-family="{MONO}" font-size="10" font-weight="600" letter-spacing="1.5" fill="{t['muted']}">CORE STACK</text>
    <text x="406" y="34" text-anchor="end" font-family="{MONO}" font-size="10" letter-spacing="1" fill="{t['muted']}">PRODUCTION</text>

    <text x="26" y="59" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t['accent']}">BACKEND &amp; SYSTEMS</text>
    {row1}

    <text x="26" y="115" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t['accent']}">AI &amp; VOICE AGENTS</text>
    {row2}

    <text x="26" y="171" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t['accent']}">FRONTEND &amp; NATIVE</text>
    {row3}

    <text x="26" y="227" font-family="{MONO}" font-size="9.5" font-weight="600" letter-spacing="1.2" fill="{t['accent']}">DATA &amp; INFRASTRUCTURE</text>
    {row4}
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
        (ASSETS / f"bento-{theme_name}.svg").write_text(render_bento(palette, stats))
        (ASSETS / f"stack-{theme_name}.svg").write_text(render_experience_stack(palette))

        # Navigation Pills
        (ASSETS / f"pill-site-{theme_name}.svg").write_text(render_pill("asadjafri.me", 142, True, palette))
        (ASSETS / f"pill-linkedin-{theme_name}.svg").write_text(render_pill("LinkedIn", 112, False, palette))
        (ASSETS / f"pill-email-{theme_name}.svg").write_text(render_pill("s.asadjafri9@gmail.com", 214, False, palette))

        # Section Headers
        (ASSETS / f"sec-work-{theme_name}.svg").write_text(
            render_section_header("03", "SELECTED WORK", "OPEN SOURCE & LIVE PRODUCTION", palette)
        )
        (ASSETS / f"sec-exp-{theme_name}.svg").write_text(
            render_section_header("04", "EXPERIENCE & ARCHITECTURE", "1+ YEAR PRODUCTION", palette)
        )

        # Project Cards
        for proj in PROJECTS:
            (ASSETS / f"proj-{proj['slug']}-{theme_name}.svg").write_text(render_project_card(proj, palette))

    print("Generated all dark & light SVG assets in", ASSETS)


if __name__ == "__main__":
    main()

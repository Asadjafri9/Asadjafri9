#!/usr/bin/env python3
"""Compile dual-theme (dark & light) modular Bento SVG assets for Asad Jafri's GitHub Profile."""

from __future__ import annotations

import argparse
import json
import os
import urllib.error
import urllib.request
from datetime import datetime
from html import escape
from pathlib import Path

try:
    import requests  # type: ignore
except ImportError:  # pragma: no cover - stdlib fallback
    requests = None

ROOT = Path(__file__).resolve().parent.parent
TOKENS_PATH = ROOT / "tokens.json"
CONFIG_PATH = ROOT / "config.json"
ASSETS_DIR = ROOT / "assets"

GRAPHQL_ENDPOINT = "https://api.github.com/graphql"
GRAPHQL_QUERY = """query($login: String!) {
  user(login: $login) {
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
      totalCount
      nodes {
        name
        stargazerCount
      }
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
    }
  }
}"""

# Simple Icons 24x24 monochrome SVG path geometry
SIMPLE_ICONS: dict[str, str] = {
    "python": (
        "M11.914 0C5.82 0 6.2 2.656 6.2 2.656l.007 2.752h5.814v.826H3.9S0 5.789 0 11.969"
        "c0 6.18 3.403 5.96 3.403 5.96h2.03v-2.867s-.109-3.402 3.348-3.402h5.766s3.24.052"
        " 3.24-3.148V3.199S18.28 0 11.914 0zM8.708 1.85a1.045 1.045 0 1 1 0 2.09 1.045 1.045"
        " 0 0 1 0-2.09zm3.378 22.15c6.094 0 5.714-2.656 5.714-2.656l-.007-2.752h-5.814v-.826"
        "h8.121S24 18.211 24 12.031c0-6.18-3.403-5.96-3.403-5.96h-2.03v2.867s.109 3.402-3.348"
        " 3.402H9.453s-3.24-.052-3.24 3.148v5.313S5.72 24 12.086 24zm3.206-1.85a1.045 1.045"
        " 0 1 1 0-2.09 1.045 1.045 0 0 1 0 2.09z"
    ),
    "fastapi": (
        "M12 0C5.375 0 0 5.375 0 12s5.375 12 12 12 12-5.375 12-12S18.625 0 12 0zm-.624"
        " 21.62v-7.528H7.19L13.203 2.38v7.528h4.029L11.376 21.62z"
    ),
    "typescript": (
        "M1.125 0C.502 0 0 .502 0 1.125v21.75C0 23.498.502 24 1.125 24h21.75c.623 0 1.125"
        "-.502 1.125-1.125V1.125C24 .502 23.498 0 22.875 0zm17.363 9.75c.612 0 1.154.037"
        " 1.627.111a6.38 6.38 0 0 1 1.306.34v2.458a3.95 3.95 0 0 0-.643-.361 5.093 5.093"
        " 0 0 0-.717-.26 5.453 5.453 0 0 0-1.426-.2c-.3 0-.573.028-.819.086a2.1 2.1 0 0"
        " 0-.623.242c-.17.104-.3.229-.393.374a.888.888 0 0 0-.14.49c0 .196.053.373.156.529"
        ".104.156.252.304.443.444s.423.276.696.41c.273.135.582.274.926.416.47.197.892.407"
        " 1.266.628.374.222.695.473.963.753.268.279.472.598.614.957.142.359.214.776.214"
        " 1.253 0 .657-.125 1.21-.373 1.656a3.033 3.033 0 0 1-1.012 1.085 4.38 4.38 0 0"
        " 1-1.487.596c-.566.12-1.163.18-1.79.18a9.916 9.916 0 0 1-1.84-.164 5.544 5.544"
        " 0 0 1-1.512-.493v-2.63c.502.339 1.045.596 1.628.771.584.175 1.158.262 1.724.262"
        ".628 0 1.106-.112 1.434-.336.328-.224.492-.557.492-.998a1.15 1.15 0 0 0-.17-.613"
        " 2.13 2.13 0 0 0-.487-.514 4.24 4.24 0 0 0-.759-.446 19.6 19.6 0 0 0-.985-.433"
        " 9.31 9.31 0 0 1-1.266-.628 3.84 3.84 0 0 1-.957-.765 3.04 3.04 0 0 1-.608-.98"
        " 3.59 3.59 0 0 1-.208-1.26c0-.617.12-1.148.361-1.594a3.13 3.13 0 0 1 .985-1.085"
        " 4.36 4.36 0 0 1 1.454-.612 7.5 7.5 0 0 1 1.773-.196zM12.91 12.192H9.692v9.51H6.939"
        "v-9.51H3.74V9.974h9.17z"
    ),
    "nextjs": (
        "M18.665 21.978C16.758 23.255 14.465 24 12 24 5.377 24 0 18.623 0 12S5.377 0 12 0"
        "s12 5.377 12 12c0 3.583-1.574 6.801-4.067 9.001L9.219 7.2H7.2v9.596h1.615V9.251"
        "l9.85 12.727Zm-3.332-8.533 1.6 2.061V7.2h-1.6v6.245Z"
    ),
    "react": (
        "M14.23 12.004a2.236 2.236 0 0 1-2.235 2.235 2.236 2.236 0 0 1-2.235-2.235 2.236"
        " 2.236 0 0 1 2.235-2.236 2.236 2.236 0 0 1 2.235 2.236zm2.648-10.69c-1.346 0-3.107"
        ".96-4.888 2.622-1.78-1.653-3.542-2.602-4.887-2.602-.41 0-.783.093-1.106.278-1.375"
        ".793-1.683 3.264-.973 6.365C1.98 8.917 0 10.42 0 12.004c0 1.59 1.99 3.097 5.043"
        " 4.03-.704 3.113-.39 5.588.988 6.38.32.187.69.275 1.102.275 1.345 0 3.107-.96 4.888"
        "-2.624 1.78 1.654 3.542 2.603 4.887 2.603.41 0 .783-.09 1.106-.275 1.374-.792"
        " 1.683-3.263.973-6.365C22.02 15.096 24 13.59 24 12.004c0-1.59-1.99-3.097-5.043"
        "-4.032.704-3.11.39-5.587-.988-6.38-.318-.184-.688-.277-1.092-.278z"
    ),
    "swift": (
        "M21.985 16.584c-.014.041-.027.081-.042.122a7.584 7.584 0 0 1-.464 1.011c-.21.404"
        "-.466.79-.774 1.147a13.2 13.2 0 0 1-.312.341c-.257.27-.542.517-.854.739.176.53.173"
        " 1.123.025 1.663a.5.5 0 0 1-.066.153c-.03.047-.08.075-.135.069a.394.394 0 0 1"
        "-.127-.046 5.93 5.93 0 0 1-.441-.278 4.432 4.432 0 0 0-2.616-.757c-.685.016-1.351"
        ".232-1.961.545a11.09 11.09 0 0 1-3.329 1.089 12.838 12.838 0 0 1-3.428-.028"
        " 12.712 12.712 0 0 1-4.888-1.933 13.791 13.791 0 0 1-2.501-2.111c-.075-.083-.035"
        "-.138.04-.093.643.388 1.32.725 2.022 1.003 1.491.592 3.105.908 4.712.893 1.635"
        "-.015 3.249-.445 4.712-1.158.133-.064.265-.132.395-.202-.488-.278-.968-.572-1.438"
        "-.882-2.669-1.766-5.125-3.854-7.259-6.25a.396.396 0 0 1-.052-.072c-.02-.045.014"
        "-.09.06-.074a.466.466 0 0 1 .081.038c2.444 1.482 5.018 2.753 7.674 3.806.276.109"
        ".553.214.83.316a29.754 29.754 0 0 1-3.391-3.175c-1.269-1.367-2.426-2.837-3.457"
        "-4.395a.169.169 0 0 1-.027-.085c-.002-.04.032-.065.069-.054.027.008.053.025.075"
        ".042 2.416 1.775 4.97 3.37 7.624 4.777 1.157.614 2.339 1.186 3.539 1.716.068-.27"
        ".121-.543.157-.819.162-1.25.039-2.536-.343-3.738a10.427 10.427 0 0 0-1.696-3.27"
        " 10.742 10.742 0 0 0-2.163-2.163c-.051-.039-.127-.111-.07-.175.041-.046.122-.019"
        ".171-.001 1.674.614 3.249 1.481 4.651 2.578a11.941 11.941 0 0 1 2.987 3.346"
        "c.847 1.43 1.387 3.035 1.547 4.688.144 1.488-.038 3.005-.49 4.426z"
    ),
    "postgresql": (
        "M17.128 0a9.95 9.95 0 0 0-3.133.495c-.61.202-1.18.497-1.693.876a7.175 7.175 0 0"
        " 0-1.856-.69C9.307.448 8.07.507 6.943.877 5.218 1.445 3.746 2.753 2.948 4.405"
        "c-.886 1.833-1.01 4.027-.431 5.968.587 1.969 1.981 3.553 2.382 5.565.172.866.161"
        " 1.766.335 2.633.173.864.616 1.737 1.416 2.131.694.342 1.539.266 2.266.038.807"
        "-.253 1.517-.754 2.094-1.376.437.272.931.442 1.441.487.848.076 1.711-.189 2.393"
        "-.71.491-.375.876-.881 1.132-1.442.495.075 1.007.015 1.47-.175.675-.277 1.219"
        "-.826 1.517-1.494.289-.648.361-1.379.286-2.083.394-.762.587-1.622.587-2.487 0"
        "-1.182-.376-2.34-1.028-3.321.454-1.158.613-2.433.428-3.669-.248-1.653-1.132-3.204"
        "-2.444-4.239A6.917 6.917 0 0 0 17.128 0zm-.138 1.584c.894.01 1.787.285 2.521.816"
        " 1.056.764 1.741 1.988 1.91 3.285.15 1.153-.082 2.353-.624 3.376-.106.2-.224.394"
        "-.352.581.539.776.847 1.707.847 2.656 0 .749-.189 1.494-.545 2.154a3.22 3.22 0 0"
        " 1-1.438 1.437c.046.473-.041.959-.265 1.383-.232.439-.634.777-1.106.935-.416.139"
        "-.875.154-1.298.04-.271.565-.685 1.06-1.201 1.416-.527.364-1.179.558-1.819.501"
        "-.451-.041-.89-.202-1.26-.464-.503.541-1.133.972-1.832 1.204-.501.166-1.069.218"
        "-1.552-.019-.441-.217-.693-.694-.803-1.166-.167-.718-.143-1.471-.278-2.198-.357"
        "-1.923-1.693-3.479-2.251-5.348-.479-1.605-.375-3.401.351-4.906.647-1.341 1.855"
        "-2.393 3.268-2.859.93-.307 1.951-.347 2.893-.116.588.144 1.15.394 1.648.736.469"
        "-.379 1.015-.662 1.594-.828a5.88 5.88 0 0 1 1.584-.216z"
    ),
    "redis": (
        "M22.971 14.375c-1.213.633-7.503 3.237-8.842 3.937-1.34.7-2.083.694-3.139.188"
        "-1.057-.505-7.721-3.208-8.95-3.8-.609-.292-.943-.535-.943-.78v1.918c0 .257.334.504"
        ".943.796 1.229.591 7.893 3.294 8.95 3.8 1.056.506 1.799.512 3.139-.189 1.339-.7"
        " 7.629-3.303 8.842-3.936.609-.318.929-.582.929-.839v-1.918c0 .257-.32.521-.929"
        ".839zm0-3.835c-1.213.633-7.503 3.237-8.842 3.937-1.34.7-2.083.694-3.139.188-1.057"
        "-.505-7.721-3.208-8.95-3.8-.609-.292-.943-.535-.943-.78v1.918c0 .257.334.504.943"
        ".796 1.229.591 7.893 3.294 8.95 3.8 1.056.506 1.799.512 3.139-.189 1.339-.7 7.629"
        "-3.303 8.842-3.936.609-.318.929-.582.929-.839V9.701c0 .257-.32.521-.929.839z"
        "M22.971 6.722c-1.213-.591-7.893-3.294-8.95-3.8-1.056-.505-1.799-.511-3.139.189"
        "-1.339.7-7.629 3.303-8.842 3.936-1.213.633-1.249 1.084-.014 1.676 1.229.591 7.893"
        " 3.294 8.95 3.8 1.056.506 1.799.512 3.139-.189 1.339-.7 7.629-3.303 8.842-3.936"
        " 1.213-.633 1.249-1.084.014-1.676z"
    ),
    "docker": (
        "M13.983 11.078h2.119a.186.186 0 0 0 .186-.185V9.006a.186.186 0 0 0-.186-.186h-2.119"
        "a.185.185 0 0 0-.185.185v1.888c0 .102.083.185.185.185m-2.954-5.43h2.118a.186.186"
        " 0 0 0 .186-.186V3.574a.186.186 0 0 0-.186-.185h-2.118a.185.185 0 0 0-.185.185"
        "v1.888c0 .102.082.185.185.186m0 2.716h2.118a.187.187 0 0 0 .186-.186V6.29a.186"
        ".186 0 0 0-.186-.185h-2.118a.185.185 0 0 0-.185.185v1.888c0 .102.082.185.185.186"
        "m-2.93 0h2.12a.186.186 0 0 0 .184-.186V6.29a.185.185 0 0 0-.185-.185H8.1a.185.185"
        " 0 0 0-.185.185v1.888c0 .102.083.185.185.186m-2.964 0h2.119a.186.186 0 0 0 .185"
        "-.186V6.29a.185.185 0 0 0-.185-.185H5.136a.186.186 0 0 0-.186.185v1.888c0 .102.084"
        ".185.186.186m5.893 2.715h2.118a.186.186 0 0 0 .186-.185V9.006a.186.186 0 0 0"
        "-.186-.186h-2.118a.185.185 0 0 0-.185.185v1.888c0 .102.082.185.185.185m-2.93 0"
        "h2.12a.185.185 0 0 0 .184-.185V9.006a.185.185 0 0 0-.184-.186h-2.12a.185.185 0 0"
        " 0-.184.185v1.888c0 .102.083.185.185.185m-2.964 0h2.119a.185.185 0 0 0 .185-.185"
        "V9.006a.185.185 0 0 0-.184-.186h-2.12a.186.186 0 0 0-.186.186v1.887c0 .102.084"
        ".185.186.185m-2.92 0h2.12a.185.185 0 0 0 .184-.185V9.006a.185.185 0 0 0-.184-.186"
        "h-2.12a.185.185 0 0 0-.184.185v1.888c0 .102.082.185.185.185M23.763 9.89c-.065"
        "-.051-.672-.51-1.954-.51-.338.001-.676.03-1.01.087-.248-1.7-1.653-2.53-1.716-2.566"
        "l-.344-.199-.226.327c-.284.438-.49.922-.612 1.43-.23.97-.09 1.882.403 2.661-.595"
        ".332-1.55.413-1.744.42H.751a.751.751 0 0 0-.75.748 11.376 11.376 0 0 0 .692 4.062"
        "c.545 1.428 1.355 2.48 2.41 3.124 1.18.723 3.1 1.137 5.275 1.137.983.003 1.963"
        "-.086 2.93-.266a12.248 12.248 0 0 0 3.823-1.389c.98-.567 1.86-1.288 2.61-2.136"
        " 1.252-1.418 1.998-2.997 2.553-4.4h.221c1.372 0 2.215-.549 2.68-1.009.309-.293"
        ".55-.65.707-1.046l.098-.288z"
    ),
}


def card_shell(uid: str, w: int, h: int, t: dict, specular_id: str, extra_defs: str = "") -> str:
    return f"""  <defs>
    <linearGradient id="{specular_id}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['specular']}" stop-opacity="{t['specularOpacity']}" />
      <stop offset="22%" stop-color="{t['specular']}" stop-opacity="0" />
    </linearGradient>
    <clipPath id="clip-{uid}">
      <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" />
    </clipPath>
{extra_defs}
  </defs>
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="14" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <rect x="1.5" y="1.5" width="{w - 3}" height="{h - 3}" rx="13" fill="none" stroke="url(#{specular_id})" stroke-width="1" />"""


def shared_styles(typo: dict) -> str:
    return f"""  <style>
    .sans {{ font-family: {typo['sans']}; }}
    .mono {{ font-family: {typo['mono']}; font-variant-numeric: tabular-nums; }}
    .num {{ font-variant-numeric: tabular-nums; }}
    @keyframes pulseDot {{
      0%, 100% {{ opacity: 1; transform: scale(1); }}
      50% {{ opacity: 0.42; transform: scale(0.86); }}
    }}
    @keyframes pulseRing {{
      0% {{ opacity: 0.55; transform: scale(0.85); }}
      100% {{ opacity: 0; transform: scale(1.9); }}
    }}
    @keyframes barGrow {{
      from {{ transform: scaleY(0.15); opacity: 0.45; }}
      to {{ transform: scaleY(1); opacity: 1; }}
    }}
    @keyframes dashFlow {{
      to {{ stroke-dashoffset: -24; }}
    }}
    .pulse-dot {{ transform-box: fill-box; transform-origin: center; animation: pulseDot 2.4s ease-in-out infinite; }}
    .pulse-ring {{ transform-box: fill-box; transform-origin: center; animation: pulseRing 2.4s ease-out infinite; }}
    .bar-anim {{ transform-box: fill-box; transform-origin: bottom; animation: barGrow 0.7s cubic-bezier(.16,1,.3,1) both; }}
    .signal-flow {{ animation: dashFlow 3s linear infinite; }}
    @media (prefers-reduced-motion: reduce) {{
      .pulse-dot, .pulse-ring, .bar-anim, .signal-flow {{ animation: none !important; }}
    }}
  </style>"""


def render_badge(x_right: int, y_top: int, label: str, kind: str, t: dict, pulse: bool = False) -> tuple[str, int]:
    dot_space = 14 if pulse else 0
    w = max(62, round(len(label) * 7.2 + 22 + dot_space))
    x = x_right - w
    if kind == "live":
        fill, fop, stroke, sop, fg = t["liveSoft"], t["liveSoftOpacity"], t["liveBorder"], t["liveBorderOpacity"], t["live"]
    elif kind == "oss":
        fill, fop, stroke, sop, fg = t["ossSoft"], t["ossSoftOpacity"], t["ossBorder"], t["ossBorderOpacity"], t["oss"]
    elif kind == "gold":
        fill, fop, stroke, sop, fg = t["goldSoft"], t["goldSoftOpacity"], t["goldBorder"], t["goldBorderOpacity"], t["gold"]
    elif kind == "bronze":
        fill, fop, stroke, sop, fg = t["bronzeSoft"], t["bronzeSoftOpacity"], t["bronzeBorder"], t["bronzeBorderOpacity"], t["bronze"]
    elif kind == "accent":
        fill, fop, stroke, sop, fg = t["accentSoft"], t["accentSoftOpacity"], t["accentBorder"], t["accentBorderOpacity"], t["accent"]
    else:
        fill, fop, stroke, sop, fg = t["slateSoft"], t["slateSoftOpacity"], t["slateBorder"], "0.7", t["textSecondary"]

    dot_svg = ""
    text_x = x + w / 2
    if pulse:
        dot_svg = f"""
  <circle cx="{x + 14}" cy="{y_top + 12}" r="3.2" fill="{fg}" class="pulse-dot" />"""
        text_x = x + 22 + (w - 22) / 2

    svg = f"""  <rect x="{x}" y="{y_top}" width="{w}" height="24" rx="12" fill="{fill}" fill-opacity="{fop}" stroke="{stroke}" stroke-opacity="{sop}" stroke-width="1" />{dot_svg}
  <text x="{text_x:.1f}" y="{y_top + 16}" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" letter-spacing="0.6" fill="{fg}">{escape(label)}</text>"""
    return svg, x


def render_hero(theme_name: str, t: dict, typo: dict, cfg: dict) -> str:
    ident = cfg["identity"]
    kpis = ident["kpis"]
    extra_defs = f"""    <pattern id="dot-pat-{theme_name}" width="18" height="18" patternUnits="userSpaceOnUse">
      <circle cx="2" cy="2" r="1.15" fill="{t['dotMatrix']}" fill-opacity="{t['dotOpacity']}" />
    </pattern>
    <radialGradient id="dot-mask-grad-{theme_name}" cx="78%" cy="32%" r="58%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="1" />
      <stop offset="65%" stop-color="#FFFFFF" stop-opacity="0.35" />
      <stop offset="100%" stop-color="#FFFFFF" stop-opacity="0" />
    </radialGradient>
    <mask id="dot-mask-{theme_name}">
      <rect width="840" height="286" fill="url(#dot-mask-grad-{theme_name})" />
    </mask>
    <radialGradient id="aj-mesh-{theme_name}" cx="90%" cy="22%" r="42%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0.16" />
      <stop offset="50%" stop-color="{t['oss']}" stop-opacity="0.06" />
      <stop offset="100%" stop-color="{t['surface']}" stop-opacity="0" />
    </radialGradient>"""

    kpi_cols = [24, 214, 412, 650]
    kpi_svg = []
    for i, item in enumerate(kpis):
        x = kpi_cols[i]
        if i > 0:
            kpi_svg.append(f'<line x1="{x - 18}" y1="224" x2="{x - 18}" y2="262" stroke="{t["divider"]}" stroke-width="1" />')
        val_color = t["accent"] if item["accent"] else t["textPrimary"]
        kpi_svg.append(
            f'<text x="{x}" y="238" class="mono" font-size="11.5" letter-spacing="1.1" fill="{t["textMuted"]}">{escape(item["label"])}</text>'
        )
        kpi_svg.append(
            f'<text x="{x}" y="259" class="sans num" font-size="13.5" font-weight="650" fill="{val_color}">{escape(item["value"])}</text>'
        )

    status_w = round(len(ident["status"]) * 7.9 + 46)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 286" width="840" height="286" role="img" aria-label="{escape(ident['name'])} — {escape(ident['role'])}">
{shared_styles(typo)}
{card_shell(f"hero-{theme_name}", 840, 286, t, f"spec-hero-{theme_name}", extra_defs)}
  <g clip-path="url(#clip-hero-{theme_name})">
    <rect width="840" height="286" fill="url(#dot-pat-{theme_name})" mask="url(#dot-mask-{theme_name})" />
    <rect width="840" height="286" fill="url(#aj-mesh-{theme_name})" />
    <rect x="0" y="0" width="840" height="2.5" fill="{t['accent']}" fill-opacity="0.88" />

    <!-- Status Pill + Location -->
    <g transform="translate(24, 24)">
      <rect x="0" y="0" width="{status_w}" height="28" rx="14" fill="{t['accentSoft']}" fill-opacity="{t['accentSoftOpacity']}" stroke="{t['accentBorder']}" stroke-opacity="{t['accentBorderOpacity']}" stroke-width="1" />
      <circle cx="16" cy="14" r="4" fill="{t['accent']}" fill-opacity="0.35" class="pulse-ring" />
      <circle cx="16" cy="14" r="3.5" fill="{t['accent']}" class="pulse-dot" />
      <text x="29" y="18" class="mono" font-size="11.5" font-weight="600" letter-spacing="0.8" fill="{t['accent']}">{escape(ident['status'])}</text>
      <text x="{status_w + 16}" y="18" class="mono" font-size="11.5" letter-spacing="1.0" fill="{t['textMuted']}">{escape(ident['location'])}</text>
    </g>

    <!-- Precision [AJ] Vector Emblem with Corner Reticles -->
    <g transform="translate(734, 22)">
      <rect x="0" y="0" width="82" height="44" rx="10" fill="{t['nested']}" stroke="{t['border']}" stroke-width="1" />
      <path d="M5 11 V5 H11 M71 5 H77 V11 M5 33 V39 H11 M71 39 H77 V33" fill="none" stroke="{t['accent']}" stroke-opacity="0.55" stroke-width="1.2" stroke-linecap="round" />
      <g transform="translate(19, 10) scale(0.195)" fill="none" stroke="{t['accent']}" stroke-width="13.5" stroke-linecap="round" stroke-linejoin="round">
        <path d="M8 114 L56 12 L104 114" />
        <path d="M26 78 H86" />
        <path d="M150 12 H206" />
        <path d="M186 12 V88 Q186 114 160 114 Q138 114 134 94" />
      </g>
    </g>

    <!-- Editorial Title Lockup -->
    <text x="24" y="116" class="sans" font-size="42" font-weight="800" letter-spacing="-1.3" fill="{t['textPrimary']}">{escape(ident['name'])}</text>
    <text x="24" y="149" class="sans" font-size="18.5" font-weight="500" letter-spacing="-0.2" fill="{t['textSecondary']}">
      Software Engineer <tspan fill="{t['textMuted']}">—</tspan> Backend, Full-Stack &amp; AI Systems
    </text>
    <text x="24" y="180" class="sans" font-size="14" fill="{t['textMuted']}">{escape(ident['tagline'])}</text>

    <line x1="24" y1="210" x2="816" y2="210" stroke="{t['divider']}" stroke-width="1" />
    {"".join(kpi_svg)}
  </g>
</svg>
"""


def render_cta_pill(theme_name: str, label: str, width: int, primary: bool, t: dict, typo: dict) -> str:
    h = 36
    if primary:
        bg, bop, border, bdrop = t["accentSoft"], t["accentSoftOpacity"], t["accentBorder"], t["accentBorderOpacity"]
        fg, arrow_fg = t["accent"], t["accent"]
    else:
        bg, bop, border, bdrop = t["surface"], "1", t["border"], "1"
        fg, arrow_fg = t["textPrimary"], t["textMuted"]

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img" aria-label="{escape(label)}">
{shared_styles(typo)}
  <rect x="0.5" y="0.5" width="{width - 1}" height="{h - 1}" rx="18" fill="{bg}" fill-opacity="{bop}" stroke="{border}" stroke-opacity="{bdrop}" stroke-width="1" />
  <text x="16" y="22" class="mono" font-size="12" font-weight="600" fill="{fg}">{escape(label)}</text>
  <text x="{width - 16}" y="22" text-anchor="end" class="sans" font-size="13" font-weight="600" fill="{arrow_fg}">↗</text>
</svg>
"""


def render_section_header(theme_name: str, num: str, title: str, right: str, t: dict, typo: dict) -> str:
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 36" width="840" height="36" role="img" aria-label="{escape(title)}">
{shared_styles(typo)}
  <circle cx="5" cy="18" r="3.2" fill="{t['accent']}" />
  <text x="18" y="22" class="mono" font-size="12" font-weight="700" letter-spacing="1.4" fill="{t['textPrimary']}">{escape(num)} — {escape(title)}</text>
  <text x="840" y="22" text-anchor="end" class="mono" font-size="11.5" letter-spacing="1.0" fill="{t['textMuted']}">{escape(right)}</text>
  <line x1="0" y1="35" x2="840" y2="35" stroke="{t['divider']}" stroke-width="1" />
</svg>
"""


def bar_color(val: int, max_val: int, t: dict) -> str:
    if val <= 0:
        return t["barEmpty"]
    r = val / max(max_val, 1)
    if r < 0.22:
        return t["barLow"]
    if r < 0.48:
        return t["barMid"]
    if r < 0.78:
        return t["barHigh"]
    return t["barPeak"]


def smooth_trend_path(points: list[tuple[float, float]]) -> str:
    if len(points) < 2:
        return ""
    d = [f"M {points[0][0]:.1f} {points[0][1]:.1f}"]
    for i in range(1, len(points)):
        x0, y0 = points[i - 1]
        x1, y1 = points[i]
        mx = (x0 + x1) / 2
        d.append(f"Q {x0:.1f} {y0:.1f}, {mx:.1f} {(y0 + y1) / 2:.1f}")
    d.append(f"T {points[-1][0]:.1f} {points[-1][1]:.1f}")
    return " ".join(d)


def render_cadence(theme_name: str, t: dict, typo: dict, m: dict) -> str:
    w, h = 478, 242
    weekly: list[int] = m["weekly"][-52:]
    max_w = max(weekly) if weekly else 1
    peak_idx = weekly.index(max_w)

    # Chart bounding box: x=24..454 (width=430), y=126..184 (height=58)
    chart_x, chart_y, chart_w, chart_h = 24.0, 126.0, 430.0, 58.0
    bar_w = 5.4
    step = (chart_w - bar_w) / max(len(weekly) - 1, 1)

    extra_defs = f"""    <linearGradient id="bar-grad-{theme_name}" x1="0%" y1="0%" x2="0%" y2="100%">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="1" />
      <stop offset="100%" stop-color="{t['barMid']}" stop-opacity="0.75" />
    </linearGradient>
    <clipPath id="spark-clip-{theme_name}">
      <rect x="{chart_x}" y="{chart_y - 12}" width="{chart_w}" height="{chart_h + 14}" />
    </clipPath>"""

    # Horizontal baseline gridlines
    grid_svg = []
    for frac in (0.25, 0.55, 1.0):
        gy = chart_y + chart_h * (1.0 - frac)
        grid_svg.append(
            f'<line x1="{chart_x}" y1="{gy:.1f}" x2="{chart_x + chart_w}" y2="{gy:.1f}" stroke="{t["divider"]}" stroke-width="1" stroke-dasharray="2 3" />'
        )

    # 52 bars + 4-week rolling average trend points
    bars_svg = []
    trend_pts: list[tuple[float, float]] = []
    for i, val in enumerate(weekly):
        bx = chart_x + i * step
        if val == 0:
            bh = 4.0
        else:
            bh = max(7.0, ((val / max_w) ** 0.62) * chart_h)
        by = chart_y + chart_h - bh
        fill = f"url(#bar-grad-{theme_name})" if i == peak_idx else bar_color(val, max_w, t)
        delay = (i * 0.014)
        bars_svg.append(
            f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bar_w}" height="{bh:.1f}" rx="2" fill="{fill}" class="bar-anim" style="animation-delay:{delay:.2f}s" />'
        )
        window = weekly[max(0, i - 3) : i + 1]
        avg = sum(window) / len(window)
        avg_h = ((avg / max_w) ** 0.62) * chart_h if avg > 0 else 2.0
        trend_pts.append((bx + bar_w / 2, chart_y + chart_h - avg_h))

    trend_d = smooth_trend_path(trend_pts)

    # Peak callout positioned safely near peak bar
    peak_x = chart_x + peak_idx * step + bar_w / 2
    callout_w = 88
    callout_x = min(max(chart_x, peak_x - callout_w / 2), chart_x + chart_w - callout_w)

    contrib_str = f"{m['contributions']:,}"
    commits_str = f"{m['commits']:,}"
    repos_str = f"{m['repos']}"
    stars_str = f"{m['stars']}"

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="01 — GitHub Cadence (12M)">
{shared_styles(typo)}
{card_shell(f"cadence-{theme_name}", w, h, t, f"spec-cad-{theme_name}", extra_defs)}
  <text x="24" y="34" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="{t['textMuted']}">01 — GITHUB CADENCE (12M)</text>
  <text x="{w - 24}" y="34" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{t['accent']}">52W PULSE</text>

  <!-- Primary KPIs -->
  <g transform="translate(24, 68)">
    <text x="0" y="0" class="sans num" font-size="26" font-weight="800" letter-spacing="-0.7" fill="{t['textPrimary']}">{contrib_str}</text>
    <text x="0" y="19" class="sans" font-size="12" fill="{t['textMuted']}">Contributions</text>

    <text x="150" y="0" class="sans num" font-size="26" font-weight="800" letter-spacing="-0.7" fill="{t['textPrimary']}">{commits_str}</text>
    <text x="150" y="19" class="sans" font-size="12" fill="{t['textMuted']}">Commits</text>

    <text x="300" y="0" class="sans num" font-size="26" font-weight="800" letter-spacing="-0.7" fill="{t['textPrimary']}">{repos_str} <tspan fill="{t['textMuted']}" font-weight="500">/</tspan> {stars_str}<tspan font-size="18" dy="-2" fill="{t['gold']}">★</tspan></text>
    <text x="300" y="19" class="sans" font-size="12" fill="{t['textMuted']}">Repos · Stars</text>
  </g>

  <!-- Peak Callout -->
  <rect x="{callout_x:.1f}" y="102" width="{callout_w}" height="19" rx="6" fill="{t['nested']}" stroke="{t['border']}" stroke-width="1" />
  <text x="{callout_x + callout_w / 2:.1f}" y="115" text-anchor="middle" class="mono" font-size="11.5" font-weight="600" fill="{t['accent']}">PEAK {max_w}/W</text>

  <!-- Sparkline & Moving Average -->
  <g clip-path="url(#spark-clip-{theme_name})">
    {"".join(grid_svg)}
    {"".join(bars_svg)}
    <path d="{trend_d}" fill="none" stroke="{t['trendLine']}" stroke-opacity="0.78" stroke-width="1.6" stroke-linecap="round" />
  </g>
  <line x1="24" y1="186" x2="454" y2="186" stroke="{t['divider']}" stroke-width="1" />

  <text x="24" y="216" class="mono" font-size="11.5" fill="{t['textMuted']}">{escape(m['startLabel'])}</text>
  <text x="239" y="216" text-anchor="middle" class="mono" font-size="11.5" fill="{t['textMuted']}">4W TREND · 52W DENSITY</text>
  <text x="454" y="216" text-anchor="end" class="mono" font-size="11.5" fill="{t['textMuted']}">{escape(m['endLabel'])}</text>
</svg>
"""


def render_milestones(theme_name: str, t: dict, typo: dict, cfg: dict) -> str:
    w, h = 346, 242
    rows_svg = []
    y_positions = [68, 112, 156, 200]
    short_badges = {
        "BRONZE MEDAL": "BRONZE",
        "1ST PLACE · 2026": "1ST · 2026",
        "3× RUNNER-UP": "3× 2ND",
        "COMPETITIONS HEAD": "TECH HEAD",
    }
    short_titles = {
        "ICPC Asia Regional 2026": "ICPC Asia Regional",
        "IBA Pro Battle Vibe Coding": "IBA Vibe Coding '26",
        "FAST Coder's Cup": "FAST Coder's Cup",
        "ACM FAST Karachi": "ACM FAST Karachi",
    }

    for i, item in enumerate(cfg["milestones"]):
        y = y_positions[i]
        tier = item["tier"]
        node_color = t["gold"] if tier == "gold" else (t["bronze"] if tier == "bronze" else t["textMuted"])
        badge_label = short_badges.get(item["badge"], item["badge"])
        title_label = short_titles.get(item["title"], item["title"])
        badge_markup, _ = render_badge(w - 24, y - 16, badge_label, tier, t, pulse=False)
        rows_svg.append(f"""  <circle cx="28" cy="{y - 4}" r="3.2" fill="{node_color}" />
  <text x="40" y="{y}" class="sans" font-size="13" font-weight="600" fill="{t['textPrimary']}">{escape(title_label)}</text>
{badge_markup}""")
        if i < len(cfg["milestones"]) - 1:
            rows_svg.append(f'  <line x1="24" y1="{y + 18}" x2="{w - 24}" y2="{y + 18}" stroke="{t["divider"]}" stroke-width="1" />')

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="02 — Milestones and Impact">
{shared_styles(typo)}
{card_shell(f"mile-{theme_name}", w, h, t, f"spec-mile-{theme_name}")}
  <text x="24" y="34" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="{t['textMuted']}">02 — MILESTONES &amp; IMPACT</text>
{chr(10).join(rows_svg)}
</svg>
"""


def render_chips_row(tags: list[str], x_start: int, y_top: int, t: dict, max_x: int) -> str:
    parts = []
    cx = x_start
    for tag in tags:
        tw = max(52, round(len(tag) * 7.2 + 20))
        if cx + tw > max_x:
            break
        parts.append(
            f'<rect x="{cx}" y="{y_top}" width="{tw}" height="24" rx="6" fill="{t["nested"]}" stroke="{t["border"]}" stroke-width="1" />'
        )
        parts.append(
            f'<text x="{cx + tw / 2:.1f}" y="{y_top + 16}" text-anchor="middle" class="mono" font-size="11.5" fill="{t["textSecondary"]}">{escape(tag)}</text>'
        )
        cx += tw + 7
    return "\n  ".join(parts)


def render_flagship_glyph(kind: str, t: dict) -> str:
    if kind == "ocr":
        return f"""  <g transform="translate(332, 46)">
    <rect x="0" y="0" width="56" height="40" rx="9" fill="{t['nested']}" stroke="{t['border']}" stroke-width="1" />
    <path d="M12 15 V9 H18 M38 9 H44 V15 M12 25 V31 H18 M38 31 H44 V25" fill="none" stroke="{t['live']}" stroke-width="1.5" stroke-linecap="round" />
    <line x1="16" y1="16" x2="36" y2="16" stroke="{t['textSecondary']}" stroke-width="1.5" stroke-linecap="round" />
    <line x1="16" y1="21" x2="40" y2="21" stroke="{t['accent']}" stroke-width="1.8" stroke-linecap="round" />
    <line x1="16" y1="26" x2="30" y2="26" stroke="{t['textMuted']}" stroke-width="1.5" stroke-linecap="round" />
  </g>"""
    return f"""  <g transform="translate(332, 46)">
    <rect x="0" y="0" width="56" height="40" rx="9" fill="{t['nested']}" stroke="{t['border']}" stroke-width="1" />
    <rect x="13" y="17" width="3.5" height="8" rx="1.7" fill="{t['textMuted']}" />
    <rect x="20" y="11" width="3.5" height="19" rx="1.7" fill="{t['live']}" />
    <rect x="27" y="7" width="3.5" height="26" rx="1.7" fill="{t['accent']}" />
    <rect x="34" y="12" width="3.5" height="17" rx="1.7" fill="{t['live']}" />
    <rect x="41" y="16" width="3.5" height="9" rx="1.7" fill="{t['textMuted']}" />
  </g>"""


def render_flagship_card(theme_name: str, proj: dict, t: dict, typo: dict, stars: int) -> str:
    w, h = 412, 220
    badge_svg, _ = render_badge(w - 46, 16, proj["badge"], proj["kind"], t, pulse=True)
    glyph = render_flagship_glyph(proj["glyph"], t)
    chips = render_chips_row(proj["tags"], 24, 174, t, max_x=w - 24)
    star_chip = ""
    if stars > 0:
        star_chip = f'<text x="52" y="32" class="mono" font-size="11.5" font-weight="600" fill="{t["gold"]}">★ {stars}</text>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(proj['title'])} — {escape(proj['hook'])}">
{shared_styles(typo)}
{card_shell(f"flag-{proj['slug']}-{theme_name}", w, h, t, f"spec-flag-{proj['slug']}-{theme_name}")}
  <text x="24" y="32" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.0" fill="{t['textMuted']}">{escape(proj['idx'])}</text>
  {star_chip}
{badge_svg}
  <text x="388" y="33" text-anchor="end" class="sans" font-size="15" font-weight="600" fill="{t['textMuted']}">↗</text>

{glyph}
  <text x="24" y="74" class="sans" font-size="21" font-weight="750" letter-spacing="-0.4" fill="{t['textPrimary']}">{escape(proj['title'])}</text>
  <text x="24" y="106" class="mono" font-size="11.5" font-weight="600" fill="{t['accent']}">{escape(proj['hook'])}</text>

  <text x="24" y="132" class="sans" font-size="12.5" fill="{t['textSecondary']}">{escape(proj['line1'])}</text>
  <text x="24" y="150" class="sans" font-size="12.5" fill="{t['textSecondary']}">{escape(proj['line2'])}</text>

  {chips}
</svg>
"""


def render_compact_card(theme_name: str, proj: dict, t: dict, typo: dict, stars: int) -> str:
    w, h = 412, 168
    is_live = proj["kind"] == "live"
    badge_svg, _ = render_badge(w - 46, 16, proj["badge"], proj["kind"], t, pulse=is_live)
    chips = render_chips_row(proj["tags"], 24, 124, t, max_x=w - 24)
    star_chip = ""
    if stars > 0:
        star_chip = f'<text x="52" y="32" class="mono" font-size="11.5" font-weight="600" fill="{t["gold"]}">★ {stars}</text>'

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(proj['title'])}">
{shared_styles(typo)}
{card_shell(f"proj-{proj['slug']}-{theme_name}", w, h, t, f"spec-proj-{proj['slug']}-{theme_name}")}
  <text x="24" y="32" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.0" fill="{t['textMuted']}">{escape(proj['idx'])}</text>
  {star_chip}
{badge_svg}
  <text x="388" y="33" text-anchor="end" class="sans" font-size="15" font-weight="600" fill="{t['textMuted']}">↗</text>

  <text x="24" y="64" class="sans" font-size="18.5" font-weight="750" letter-spacing="-0.4" fill="{t['textPrimary']}">{escape(proj['title'])}</text>
  <text x="24" y="88" class="sans" font-size="12.5" fill="{t['textSecondary']}">{escape(proj['line1'])}</text>
  <text x="24" y="106" class="sans" font-size="12.5" fill="{t['textSecondary']}">{escape(proj['line2'])}</text>

  {chips}
</svg>
"""


def render_live_label(theme_name: str, t: dict, typo: dict) -> str:
    w, h = 114, 34
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Live URLs">
{shared_styles(typo)}
  <circle cx="10" cy="17" r="3.5" fill="{t['live']}" class="pulse-dot" />
  <text x="22" y="21" class="mono" font-size="11.5" font-weight="700" letter-spacing="1.0" fill="{t['textMuted']}">LIVE URLS</text>
</svg>
"""


def render_live_pill(theme_name: str, label: str, width: int, t: dict, typo: dict) -> str:
    h = 34
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img" aria-label="{escape(label)}">
{shared_styles(typo)}
  <rect x="0.5" y="0.5" width="{width - 1}" height="{h - 1}" rx="10" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <circle cx="14" cy="17" r="2.8" fill="{t['live']}" />
  <text x="25" y="21" class="mono" font-size="11.5" font-weight="600" fill="{t['textSecondary']}">{escape(label)}</text>
  <text x="{width - 13}" y="21" text-anchor="end" class="sans" font-size="12" fill="{t['textMuted']}">↗</text>
</svg>
"""


def render_experience(theme_name: str, t: dict, typo: dict, cfg: dict) -> str:
    w, h = 412, 304
    exp0, exp1 = cfg["experience"][0], cfg["experience"][1]
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Experience — Neospark Solutions">
{shared_styles(typo)}
{card_shell(f"exp-{theme_name}", w, h, t, f"spec-exp-{theme_name}")}
  <text x="24" y="34" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="{t['textMuted']}">EXPERIENCE</text>
  <text x="{w - 24}" y="34" text-anchor="end" class="mono" font-size="11.5" font-weight="600" fill="{t['textSecondary']}">1+ YR PRODUCTION</text>

  <!-- Animated Past Timeline Connector -->
  <line x1="30" y1="73" x2="30" y2="213" stroke="{t['pastNode']}" stroke-opacity="0.45" stroke-width="1.5" stroke-dasharray="4 4" class="signal-flow" />

  <!-- Past Role 1 (Hollow Slate Node) -->
  <circle cx="30" cy="68" r="4.5" fill="{t['surface']}" stroke="{t['pastNode']}" stroke-width="2" />
  <text x="46" y="72" class="sans" font-size="14.5" font-weight="700" fill="{t['textPrimary']}">{escape(exp0['role'])}</text>
  <text x="{w - 24}" y="72" text-anchor="end" class="mono" font-size="11.5" fill="{t['textMuted']}">{escape(exp0['period'])}</text>
  <text x="46" y="92" class="sans" font-size="12.5" font-weight="500" fill="{t['textSecondary']}">{escape(exp0['company'])}</text>
  <text x="46" y="114" class="sans" font-size="12.5" fill="{t['textMuted']}">{escape(exp0['line1'])}</text>
  <text x="46" y="132" class="sans" font-size="12.5" fill="{t['textMuted']}">{escape(exp0['line2'])}</text>

  <!-- Quantified Impact Chip -->
  <rect x="46" y="144" width="328" height="28" rx="7" fill="{t['accentSoft']}" fill-opacity="{t['accentSoftOpacity']}" stroke="{t['accentBorder']}" stroke-opacity="{t['accentBorderOpacity']}" stroke-width="1" />
  <text x="58" y="162" class="mono" font-size="11.5" font-weight="700" fill="{t['accent']}">{escape(exp0['impactMetric'])}</text>
  <text x="122" y="162" class="sans" font-size="12" fill="{t['textSecondary']}">{escape(exp0['impactLabel'])}</text>

  <line x1="46" y1="188" x2="{w - 24}" y2="188" stroke="{t['divider']}" stroke-width="1" />

  <!-- Past Role 2 (Hollow Slate Node) -->
  <circle cx="30" cy="216" r="4.5" fill="{t['surface']}" stroke="{t['pastNode']}" stroke-width="2" />
  <text x="46" y="220" class="sans" font-size="14.5" font-weight="700" fill="{t['textPrimary']}">{escape(exp1['role'])}</text>
  <text x="{w - 24}" y="220" text-anchor="end" class="mono" font-size="11.5" fill="{t['textMuted']}">{escape(exp1['period'])}</text>
  <text x="46" y="240" class="sans" font-size="12.5" font-weight="500" fill="{t['textSecondary']}">{escape(exp1['company'])}</text>
  <text x="46" y="262" class="sans" font-size="12.5" fill="{t['textMuted']}">{escape(exp1['line1'])}</text>
  <text x="46" y="280" class="sans" font-size="12.5" fill="{t['textMuted']}">{escape(exp1['line2'])}</text>
</svg>
"""


def render_stack(theme_name: str, t: dict, typo: dict, cfg: dict) -> str:
    w, h = 412, 304
    tier_y = [60, 122, 184, 246]
    tiers_svg = []

    for idx, tier in enumerate(cfg["stack"]):
        y_lbl = tier_y[idx]
        y_chip = y_lbl + 10
        tiers_svg.append(
            f'  <text x="24" y="{y_lbl}" class="mono" font-size="11.5" font-weight="700" letter-spacing="1.0" fill="{t["accent"]}">{escape(tier["category"])}</text>'
        )
        cx = 24
        for item in tier["items"]:
            icon_key = item.get("icon")
            has_icon = icon_key in SIMPLE_ICONS
            icon_pad = 18 if has_icon else 0
            cw = round(len(item["label"]) * 7.1 + 18 + icon_pad)
            if cx + cw > w - 24:
                break
            tiers_svg.append(
                f'  <rect x="{cx}" y="{y_chip}" width="{cw}" height="26" rx="7" fill="{t["nested"]}" stroke="{t["border"]}" stroke-width="1" />'
            )
            if has_icon:
                tiers_svg.append(
                    f'  <g transform="translate({cx + 8}, {y_chip + 6.5}) scale(0.54)"><path d="{SIMPLE_ICONS[icon_key]}" fill="{t["textSecondary"]}" /></g>'
                )
            text_x = cx + (26 if has_icon else 10)
            tiers_svg.append(
                f'  <text x="{text_x}" y="{y_chip + 17}" class="mono" font-size="11.5" fill="{t["textPrimary"]}">{escape(item["label"])}</text>'
            )
            cx += cw + 7

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="Core Engineering Stack">
{shared_styles(typo)}
{card_shell(f"stack-{theme_name}", w, h, t, f"spec-stack-{theme_name}")}
  <text x="24" y="34" class="mono" font-size="11.5" font-weight="600" letter-spacing="1.2" fill="{t['textMuted']}">CORE STACK</text>
  <text x="{w - 24}" y="34" text-anchor="end" class="mono" font-size="11.5" fill="{t['textMuted']}">PRODUCTION</text>
{chr(10).join(tiers_svg)}
</svg>
"""


def render_footer_status(theme_name: str, t: dict, typo: dict, cfg: dict) -> str:
    w, h = 516, 44
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(cfg['identity']['footerStatus'])}">
{shared_styles(typo)}
  <rect x="0.5" y="0.5" width="{w - 1}" height="{h - 1}" rx="12" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <circle cx="18" cy="22" r="3.5" fill="{t['accent']}" class="pulse-dot" />
  <text x="32" y="26" class="mono" font-size="11.5" font-weight="600" letter-spacing="0.6" fill="{t['textSecondary']}">{escape(cfg['identity']['footerStatus'])}</text>
</svg>
"""


def render_footer_pill(theme_name: str, label: str, width: int, t: dict, typo: dict) -> str:
    h = 44
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {h}" width="{width}" height="{h}" role="img" aria-label="{escape(label)}">
{shared_styles(typo)}
  <rect x="0.5" y="0.5" width="{width - 1}" height="{h - 1}" rx="12" fill="{t['surface']}" stroke="{t['border']}" stroke-width="1" />
  <text x="14" y="26" class="mono" font-size="11.5" font-weight="600" fill="{t['textPrimary']}">{escape(label)}</text>
  <text x="{width - 13}" y="26" text-anchor="end" class="sans" font-size="12" fill="{t['textMuted']}">↗</text>
</svg>
"""


def format_month(date_str: str) -> str:
    return datetime.strptime(date_str, "%Y-%m-%d").strftime("%b %y").upper()


def parse_graphql_user(user: dict) -> dict:
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = cal["weeks"][-52:]
    weekly = [sum(d["contributionCount"] for d in w["contributionDays"]) for w in weeks]
    repos = user["repositories"]["nodes"]
    return {
        "contributions": cal["totalContributions"],
        "commits": user["contributionsCollection"]["totalCommitContributions"],
        "repos": user["repositories"]["totalCount"],
        "stars": sum(r["stargazerCount"] for r in repos),
        "repoStars": {r["name"]: r["stargazerCount"] for r in repos},
        "startLabel": format_month(weeks[0]["contributionDays"][0]["date"]),
        "endLabel": format_month(weeks[-1]["contributionDays"][-1]["date"]),
        "weekly": weekly,
    }


def fetch_live_metrics(username: str, token: str) -> dict:
    payload = json.dumps({"query": GRAPHQL_QUERY, "variables": {"login": username}}).encode("utf-8")
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
        "User-Agent": "Asadjafri9-Profile-Generator",
    }
    if requests is not None:
        resp = requests.post(GRAPHQL_ENDPOINT, data=payload, headers=headers, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    else:
        req = urllib.request.Request(GRAPHQL_ENDPOINT, data=payload, headers=headers, method="POST")
        with urllib.request.urlopen(req, timeout=15) as res:
            data = json.loads(res.read().decode("utf-8"))

    if "errors" in data:
        raise RuntimeError(f"GraphQL error: {data['errors']}")
    return parse_graphql_user(data["data"]["user"])


def resolve_metrics(cfg: dict, use_mock: bool, stats_json: Path | None) -> dict:
    fallback = cfg["fallbackMetrics"]
    if stats_json and stats_json.exists():
        return parse_graphql_user(json.loads(stats_json.read_text())["data"]["user"])
    if use_mock:
        return fallback

    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if not token:
        print("No GH_TOKEN/GITHUB_TOKEN set; using fallbackMetrics from config.json.")
        return fallback

    try:
        live = fetch_live_metrics(cfg["username"], token)
        # Guard against GITHUB_TOKEN omitting private repo contributions in CI
        if live["contributions"] < fallback["contributions"]:
            print(
                f"Live token returned {live['contributions']} contributions (< baseline {fallback['contributions']}); "
                "keeping baseline calendar while updating repo stars & count."
            )
            merged = dict(fallback)
            merged["repos"] = max(live["repos"], fallback["repos"])
            merged["stars"] = max(live["stars"], fallback["stars"])
            merged["repoStars"] = {**fallback.get("repoStars", {}), **live["repoStars"]}
            return merged
        return live
    except (urllib.error.URLError, RuntimeError, OSError) as exc:
        print(f"Live GraphQL fetch failed ({exc}); using fallbackMetrics.")
        return fallback


def main() -> None:
    parser = argparse.ArgumentParser(description="Compile dual-theme GitHub Profile Bento SVGs.")
    parser.add_argument("--mock", action="store_true", help="Use fallbackMetrics without calling GitHub API.")
    parser.add_argument("--stats-json", type=Path, help="Optional cached GraphQL JSON response.")
    args = parser.parse_args()

    tokens = json.loads(TOKENS_PATH.read_text())
    cfg = json.loads(CONFIG_PATH.read_text())
    metrics = resolve_metrics(cfg, args.mock, args.stats_json)
    typo = tokens["typography"]
    repo_stars = metrics.get("repoStars", {})

    footer_widths = {"site": 122, "linkedin": 96, "email": 76}

    for theme_name, theme_tokens in tokens["themes"].items():
        out_dir = ASSETS_DIR / theme_name
        out_dir.mkdir(parents=True, exist_ok=True)

        (out_dir / "hero.svg").write_text(render_hero(theme_name, theme_tokens, typo, cfg))
        for cta in cfg["ctas"]:
            (out_dir / f"cta-{cta['id']}.svg").write_text(
                render_cta_pill(theme_name, cta["label"], cta["width"], cta["primary"], theme_tokens, typo)
            )

        (out_dir / "cadence.svg").write_text(render_cadence(theme_name, theme_tokens, typo, metrics))
        (out_dir / "milestones.svg").write_text(render_milestones(theme_name, theme_tokens, typo, cfg))

        (out_dir / "sec-work.svg").write_text(
            render_section_header(theme_name, "03", "SELECTED WORK", "FLAGSHIPS · OPEN SOURCE · LIVE", theme_tokens, typo)
        )
        for proj in cfg["flagships"]:
            stars = repo_stars.get(proj["repo"], 0) if proj.get("repo") else 0
            (out_dir / f"proj-{proj['slug']}.svg").write_text(
                render_flagship_card(theme_name, proj, theme_tokens, typo, stars)
            )
        for proj in cfg["projects"]:
            stars = repo_stars.get(proj["repo"], 0) if proj.get("repo") else 0
            (out_dir / f"proj-{proj['slug']}.svg").write_text(
                render_compact_card(theme_name, proj, theme_tokens, typo, stars)
            )

        (out_dir / "live-label.svg").write_text(render_live_label(theme_name, theme_tokens, typo))
        for dep in cfg["liveDeployments"]:
            (out_dir / f"live-{dep['id']}.svg").write_text(
                render_live_pill(theme_name, dep["label"], dep["width"], theme_tokens, typo)
            )

        (out_dir / "sec-exp.svg").write_text(
            render_section_header(theme_name, "04", "EXPERIENCE & ARCHITECTURE", "1+ YEAR PRODUCTION", theme_tokens, typo)
        )
        (out_dir / "experience.svg").write_text(render_experience(theme_name, theme_tokens, typo, cfg))
        (out_dir / "stack.svg").write_text(render_stack(theme_name, theme_tokens, typo, cfg))

        (out_dir / "footer-status.svg").write_text(render_footer_status(theme_name, theme_tokens, typo, cfg))
        for link in cfg["footerLinks"]:
            (out_dir / f"footer-{link['id']}.svg").write_text(
                render_footer_pill(theme_name, link["label"], footer_widths[link["id"]], theme_tokens, typo)
            )

    print("Compiled dark & light Bento SVGs into", ASSETS_DIR)


if __name__ == "__main__":
    main()

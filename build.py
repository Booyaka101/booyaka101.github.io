#!/usr/bin/env python3
"""Render the site from the figures the profile repo already computed.

Booyaka101/Booyaka101 fetches HACS, npm and ESLint every morning and commits
the result as data/figures.json. Reading that rather than re-fetching keeps the
site and the profile from ever disagreeing, and means this build is one request.
"""
from __future__ import annotations

import json
import os
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.parse import quote, urlencode

USER = "Booyaka101"
AUTHOR = "Christo Bosch"
SITE = "https://booyaka101.github.io/"
FIGURES = (
    "https://raw.githubusercontent.com/Booyaka101/Booyaka101/main/data/figures.json"
)
HERO = (
    "https://raw.githubusercontent.com/Booyaka101/Booyaka101/main/assets/hero-{}.svg"
)
ROOT = Path(__file__).resolve().parent
# Search Console ownership. The page is regenerated daily, so this has to live
# in the builder; pasting it into index.html would survive exactly one rebuild.
GOOGLE_VERIFY = "qVjvha3r2cO1Vwd_ZyE-ctq_6IDq6ePVEOO98VFVRn8"

FAVICON_DATA_URI = (
    "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'"
    " fill='none'%3E%3Crect x='0.75' y='0.75' width='14.5' height='14.5' rx='2'"
    " fill='%23ffffff' stroke='%23111113' stroke-width='1.25'/%3E"
    "%3Crect x='3' y='3' width='5.5' height='5.5' rx='0.75' fill='%23d94e2a'/%3E"
    "%3Cline x1='10.25' y1='3.5' x2='13' y2='3.5' stroke='%23111113'"
    " stroke-width='1.25'/%3E%3Cline x1='10.25' y1='6.5' x2='13' y2='6.5'"
    " stroke='%23111113' stroke-width='1.25'/%3E%3Cline x1='3' y1='11.5'"
    " x2='13' y2='11.5' stroke='%23111113' stroke-width='1.25'/%3E%3C/svg%3E"
)

BRAND_SVG = (
    '<svg class="brand-mark" width="16" height="16" viewBox="0 0 16 16"'
    ' fill="none" aria-hidden="true">'
    '<rect x="0.75" y="0.75" width="14.5" height="14.5" rx="2"'
    ' stroke="currentColor" stroke-width="1.25"/>'
    '<rect x="3" y="3" width="5.5" height="5.5" rx="0.75" fill="var(--accent)"/>'
    '<line x1="10.25" y1="3.5" x2="13" y2="3.5" stroke="currentColor"'
    ' stroke-width="1.25" stroke-linecap="square"/>'
    '<line x1="10.25" y1="6.5" x2="13" y2="6.5" stroke="currentColor"'
    ' stroke-width="1.25" stroke-linecap="square"/>'
    '<line x1="3" y1="11.5" x2="13" y2="11.5" stroke="currentColor"'
    ' stroke-width="1.25" stroke-linecap="square"/>'
    "</svg>"
)

SUN_SVG = (
    '<svg id="icon-sun" class="hidden" width="15" height="15" viewBox="0 0 16 16"'
    ' fill="none" aria-hidden="true">'
    '<circle cx="8" cy="8" r="3" stroke="currentColor" stroke-width="1.35"/>'
    '<path d="M8 1.75v1.5M8 12.75v1.5M1.75 8h1.5M12.75 8h1.5'
    "M3.6 3.6l1.05 1.05M11.35 11.35l1.05 1.05"
    'M12.4 3.6l-1.05 1.05M4.65 11.35L3.6 12.4"'
    ' stroke="currentColor" stroke-width="1.3" stroke-linecap="round"/>'
    "</svg>"
)

MOON_SVG = (
    '<svg id="icon-moon" width="15" height="15" viewBox="0 0 16 16"'
    ' fill="none" aria-hidden="true">'
    '<path d="M12.75 9.9A5.25 5.25 0 0 1 6.1 3.25a5.5 5.5 0 1 0 6.65 6.65z"'
    ' stroke="currentColor" stroke-width="1.35" stroke-linejoin="round"/>'
    "</svg>"
)

COPY_SVG = (
    '<svg class="copy-ico" width="12" height="12" viewBox="0 0 16 16"'
    ' fill="none" aria-hidden="true">'
    '<rect x="5.5" y="5.5" width="8" height="8" rx="1.5"'
    ' stroke="currentColor" stroke-width="1.35"/>'
    '<path d="M3 10.5H2.5A1 1 0 0 1 1.5 9.5v-7A1 1 0 0 1 2.5 1.5h7'
    'a1 1 0 0 1 1 1V3" stroke="currentColor" stroke-width="1.35"'
    ' stroke-linecap="round"/>'
    "</svg>"
)

SEARCH_SVG = (
    '<svg class="search-ico" width="13" height="13" viewBox="0 0 16 16"'
    ' fill="none" aria-hidden="true">'
    '<circle cx="7" cy="7" r="4.5" stroke="currentColor" stroke-width="1.35"/>'
    '<path d="M10.5 10.5L14 14" stroke="currentColor" stroke-width="1.35"'
    ' stroke-linecap="round"/>'
    "</svg>"
)


def get(url: str, token: str | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": f"{USER}-site"})
    if token and "api.github.com" in url:
        req.add_header("Authorization", f"Bearer {token}")
        req.add_header("Accept", "application/vnd.github+json")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def repos(token: str | None) -> list[dict]:
    out = []
    for page in range(1, 3):
        rows = json.loads(
            get(
                f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}",
                token,
            )
        )
        out.extend(rows)
        if len(rows) < 100:
            break
    return out


def package_of(repo: dict) -> str | None:
    home = repo.get("homepage") or ""
    if "npmjs.com/package/" in home:
        return home.split("npmjs.com/package/", 1)[1].strip("/")
    if "pypi.org/project/" in home:
        return home.split("pypi.org/project/", 1)[1].strip("/")
    return None


def ecosystem_of(repo: dict) -> str:
    home = repo.get("homepage") or ""
    return "pypi" if "pypi.org" in home else "npm"


def install_line(repo: dict) -> str:
    pkg = package_of(repo)
    if not pkg:
        return ""
    return f"pip install {pkg}" if ecosystem_of(repo) == "pypi" else f"npm i {pkg}"


def plural(count: int, singular: str, plural_word: str | None = None) -> str:
    return f"{count:,} {singular if count == 1 else (plural_word or singular + 's')}"


def answers(fig: dict) -> list[dict]:
    """The three questions the crawlers exist to answer, already answered."""
    out = []
    radar, eslint, census = fig.get("radar"), fig.get("eslint"), fig.get("census")

    if radar:
        nxt = ""
        meta = [
            f"{radar['scanned']:,} scanned",
            f"core {radar['core']}",
            f"{radar['affected']:,} affected",
            f"{radar['clean']:,} clean",
        ]
        if radar.get("next_release"):
            nxt = (
                f" The next {radar['next_count']} break in Home Assistant "
                f"{radar['next_release']}."
            )
            meta.append(f"next: {radar['next_count']} in {radar['next_release']}")
        out.append(
            {
                "id": "home-assistant",
                "tag": "Radar",
                "sev": "warn" if radar.get("next_count") else "info",
                "q": "Which of my Home Assistant integrations are about to break?",
                "a": (
                    f"Of {radar['scanned']:,} HACS integrations crawled today against "
                    f"core {radar['core']}, {radar['affected']:,} use an API that is "
                    f"going away and {radar['clean']:,} are clean.{nxt}"
                ),
                "meta": meta,
                "href": "https://booyaka101.github.io/hass-breakage-radar/",
                "cta": "Search your integrations",
                "repo": "hass-breakage-radar",
            }
        )

    if eslint:
        out.append(
            {
                "id": "eslint-10",
                "tag": "Matrix",
                "sev": "info",
                "q": "Can I upgrade to ESLint 10 yet?",
                "a": (
                    f"{eslint['clean']} of {eslint['total']} plugins run clean on "
                    f"ESLint {eslint['v10']}, measured by actually executing them "
                    f"rather than reading a peer range. "
                    f"{eslint['broke']} worked on {eslint['v9']} and no longer do."
                ),
                "meta": [
                    f"{eslint['clean']}/{eslint['total']} clean",
                    f"v{eslint['v10']}",
                    f"{eslint['broke']} regressed from {eslint['v9']}",
                ],
                "href": "https://booyaka101.github.io/eslint10-matrix/",
                "cta": "Check your plugins",
                "repo": "eslint10-matrix",
            }
        )

    if census:
        top = ""
        meta = [
            f"{census['total']:,} audited",
            f"{census['scripted']} scripted",
            f"{census['high']} high risk",
        ]
        if census.get("top_name"):
            top = (
                f" The biggest is {census['top_name']} at "
                f"{census['top_downloads'] / 1e6:.0f}M installs a week."
            )
            meta.append(f"top: {census['top_name']}")
        out.append(
            {
                "id": "npm-install",
                "tag": "Census",
                "sev": "err" if census.get("high") else "ok",
                "q": "What actually runs when I npm install?",
                "a": (
                    f"Of {census['total']:,} packages audited from a download-ranked "
                    f"sample today, {census['scripted']} run an install script and "
                    f"{census['high']} of those score HIGH risk.{top}"
                ),
                "meta": meta,
                "href": "https://booyaka101.github.io/npm-install-census/",
                "cta": "Browse the approval queue",
                "repo": "npm-install-census",
            }
        )
    return out


# Inline Booyaka Design System v3 (Pure Paper / Crisp Obsidian + Signal Terracotta).
# Zero external CDN dependencies.
CSS = """
:root {
  color-scheme: light;
  --bg: #f8f8f9;
  --surface: #ffffff;
  --surface-2: #ffffff;
  --surface-subtle: #f1f1f3;
  --surface-hover: #e8e8ec;
  --border: rgba(15, 15, 20, 0.08);
  --border-strong: rgba(15, 15, 20, 0.16);
  --ink: #111113;
  --ink-2: #52525b;
  --ink-3: #71717a;
  --accent: #d94e2a;
  --accent-hover: #c2411f;
  --accent-soft: rgba(217, 78, 42, 0.10);
  --accent-ink: #9f3216;
  --on-accent: #ffffff;
  --forest: #15803d;
  --forest-soft: rgba(21, 128, 61, 0.10);
  --forest-ink: #14532d;
  --ochre: #b45309;
  --ochre-soft: rgba(180, 83, 9, 0.11);
  --ochre-ink: #78350f;
  --crimson: #dc2626;
  --crimson-soft: rgba(220, 38, 38, 0.10);
  --crimson-ink: #991b1b;
  --steel: #0369a1;
  --steel-soft: rgba(3, 105, 161, 0.10);
  --steel-ink: #0c4a6e;
  --pause: #52525b;
  --pause-soft: #f1f1f3;
  --pause-ink: #27272a;
  --scrim: rgba(15, 15, 20, 0.34);
  --dot-grid: rgba(15, 15, 20, 0.06);
  --shadow-sm: 0 1px 2px rgba(15, 15, 20, 0.05);
  --shadow-md: 0 10px 28px rgba(15, 15, 20, 0.10);
  --radius-sm: 6px;
  --radius: 10px;
  --topbar-h: 46px;
  --font-ui: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  accent-color: var(--accent);
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --bg: #0c0c0d;
    --surface: #131315;
    --surface-2: #1a1a1d;
    --surface-subtle: #1f1f23;
    --surface-hover: #27272c;
    --border: rgba(255, 255, 255, 0.08);
    --border-strong: rgba(255, 255, 255, 0.15);
    --ink: #f4f4f6;
    --ink-2: #a1a1aa;
    --ink-3: #7c7c86;
    --accent: #f06a43;
    --accent-hover: #f5805d;
    --accent-soft: rgba(240, 106, 67, 0.14);
    --accent-ink: #ffb39b;
    --on-accent: #0c0c0d;
    --forest: #34d399;
    --forest-soft: rgba(52, 211, 153, 0.13);
    --forest-ink: #a7f3d0;
    --ochre: #fbbf24;
    --ochre-soft: rgba(251, 191, 36, 0.14);
    --ochre-ink: #fde68a;
    --crimson: #f87171;
    --crimson-soft: rgba(248, 113, 113, 0.14);
    --crimson-ink: #fecaca;
    --steel: #60a5fa;
    --steel-soft: rgba(96, 165, 250, 0.14);
    --steel-ink: #bfdbfe;
    --pause: #a1a1aa;
    --pause-soft: #1f1f23;
    --pause-ink: #d4d4d8;
    --scrim: rgba(0, 0, 0, 0.56);
    --dot-grid: rgba(255, 255, 255, 0.06);
    --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.35), 0 1px 0 rgba(255, 255, 255, 0.04) inset;
    --shadow-md: 0 12px 32px rgba(0, 0, 0, 0.50);
  }
}
html[data-theme="dark"] {
  color-scheme: dark;
  --bg: #0c0c0d;
  --surface: #131315;
  --surface-2: #1a1a1d;
  --surface-subtle: #1f1f23;
  --surface-hover: #27272c;
  --border: rgba(255, 255, 255, 0.08);
  --border-strong: rgba(255, 255, 255, 0.15);
  --ink: #f4f4f6;
  --ink-2: #a1a1aa;
  --ink-3: #7c7c86;
  --accent: #f06a43;
  --accent-hover: #f5805d;
  --accent-soft: rgba(240, 106, 67, 0.14);
  --accent-ink: #ffb39b;
  --on-accent: #0c0c0d;
  --forest: #34d399;
  --forest-soft: rgba(52, 211, 153, 0.13);
  --forest-ink: #a7f3d0;
  --ochre: #fbbf24;
  --ochre-soft: rgba(251, 191, 36, 0.14);
  --ochre-ink: #fde68a;
  --crimson: #f87171;
  --crimson-soft: rgba(248, 113, 113, 0.14);
  --crimson-ink: #fecaca;
  --steel: #60a5fa;
  --steel-soft: rgba(96, 165, 250, 0.14);
  --steel-ink: #bfdbfe;
  --pause: #a1a1aa;
  --pause-soft: #1f1f23;
  --pause-ink: #d4d4d8;
  --scrim: rgba(0, 0, 0, 0.56);
  --dot-grid: rgba(255, 255, 255, 0.06);
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.35), 0 1px 0 rgba(255, 255, 255, 0.04) inset;
  --shadow-md: 0 12px 32px rgba(0, 0, 0, 0.50);
}

*, *::before, *::after { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font: 13.5px/1.5 var(--font-ui);
  background: var(--bg);
  color: var(--ink);
  -webkit-font-smoothing: antialiased;
}
button, input, select { font: inherit; color: inherit; }
a { color: var(--accent-ink); text-decoration: none; }
a:hover { color: var(--accent); text-decoration: underline; text-underline-offset: 2px; }
:focus-visible { outline: 2px solid var(--accent); outline-offset: 1px; }
.hidden { display: none !important; }
.mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
code {
  font-family: var(--font-mono);
  font-size: 12px;
  background: var(--surface-subtle);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 1px 5px;
  color: var(--ink);
}

/* Sticky 46px Top Instrument Bar */
.radar-header {
  position: sticky;
  top: 0;
  z-index: 30;
  background: var(--surface);
}
.topbar {
  height: var(--topbar-h);
  display: grid;
  grid-template-columns: 1fr auto 1fr;
  align-items: center;
  padding: 0 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}
.topbar-left {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.brand-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  color: var(--ink);
  text-decoration: none;
}
.brand-link:hover { color: var(--ink); text-decoration: none; }
.brand-mark { display: block; width: 16px; height: 16px; color: var(--ink); flex-shrink: 0; }
.brand-name {
  font-size: 14px;
  font-weight: 650;
  letter-spacing: -0.025em;
  color: var(--ink);
  line-height: 1;
  white-space: nowrap;
}
.brand-sep { color: var(--border-strong); font-family: var(--font-mono); font-size: 11px; }
.brand-sub {
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--ink-3);
  white-space: nowrap;
}
.topbar-tabs {
  display: flex;
  align-items: stretch;
  height: var(--topbar-h);
  gap: 2px;
}
.mode-tab {
  position: relative;
  border: 0;
  background: transparent;
  color: var(--ink-2);
  padding: 0 14px;
  height: 100%;
  display: inline-flex;
  align-items: center;
  font-size: 13px;
  font-weight: 600;
  letter-spacing: -0.01em;
  cursor: pointer;
  white-space: nowrap;
  transition: color 0.12s ease, background 0.12s ease;
}
.mode-tab:hover { color: var(--ink); background: var(--surface-subtle); }
.mode-tab.active { color: var(--ink); box-shadow: inset 0 -2px 0 var(--accent); }
.topbar-right {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 7px;
}
.telemetry-btn {
  display: inline-flex;
  align-items: center;
  padding: 0;
  height: 28px;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface-subtle);
  cursor: pointer;
  overflow: hidden;
  transition: border-color 0.12s ease, background 0.12s ease;
}
.telemetry-btn:hover { border-color: var(--border-strong); background: var(--surface-hover); }
.telem-seg {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 0 9px;
  height: 100%;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.03em;
  color: var(--ink-2);
  white-space: nowrap;
}
.telem-seg + .telem-seg { border-left: 1px solid var(--border); }
.telem-dot { width: 6px; height: 6px; border-radius: 50%; background: var(--forest); flex-shrink: 0; }
.telem-ok { color: var(--forest-ink); }
.icon-btn {
  width: 28px;
  height: 28px;
  padding: 0;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface);
  color: var(--ink-2);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 600;
  transition: color 0.12s ease, border-color 0.12s ease, background 0.12s ease;
}
.icon-btn:hover { color: var(--ink); border-color: var(--border-strong); background: var(--surface-subtle); }

/* Hairline Metric Ledger */
.metric-bar {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 8px 16px;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
  overflow-x: auto;
}
.metric-ledger {
  width: 100%;
  max-width: 1080px;
  display: inline-flex;
  align-items: center;
  flex-wrap: nowrap;
  gap: 0;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 11.5px;
  color: var(--ink-2);
}
.metric-seg {
  display: inline-flex;
  align-items: baseline;
  gap: 6px;
  white-space: nowrap;
  padding-right: 16px;
}
.metric-seg + .metric-seg {
  padding-left: 16px;
  border-left: 1px solid var(--border);
}
.metric-k {
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-3);
  font-weight: 600;
}
.metric-v { font-weight: 700; color: var(--ink); }
.metric-ok { color: var(--forest); }
.metric-ochre { color: var(--ochre); }
.metric-warn { color: var(--crimson); }
.metric-info { color: var(--steel); }
.metric-accent { color: var(--accent); }

/* Main Workspace */
.radar-main {
  max-width: 1116px;
  margin: 0 auto;
  padding: 20px 18px 48px;
}
.index-section { margin-bottom: 28px; }
.index-section:last-of-type { margin-bottom: 0; }

.sec-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}
.sec-title {
  margin: 0;
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--ink-3);
}
.sec-hint {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 11px;
  color: var(--ink-3);
}

/* Hero Band */
.hero-band {
  display: grid;
  grid-template-columns: minmax(0, 1fr);
  gap: 14px;
  margin-bottom: 28px;
}
.hero-copy {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.hero-title {
  margin: 0 0 4px;
  font-size: 22px;
  font-weight: 700;
  letter-spacing: -0.03em;
  line-height: 1.2;
  color: var(--ink);
}
.hero-title .sep { color: var(--ink-3); font-weight: 400; margin: 0 6px; }
.hero-lede {
  margin: 0;
  max-width: 68ch;
  font-size: 13.5px;
  color: var(--ink-2);
}
.hero-links {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  flex-shrink: 0;
}
.hero-frame {
  background: var(--surface-2);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}
.hero-img { display: block; width: 100%; height: auto; }
.hero-img-light { display: block; }
.hero-img-dark { display: none; }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) .hero-img-light { display: none; }
  :root:not([data-theme="light"]) .hero-img-dark { display: block; }
}
html[data-theme="dark"] .hero-img-light { display: none; }
html[data-theme="dark"] .hero-img-dark { display: block; }
html[data-theme="light"] .hero-img-light { display: block; }
html[data-theme="light"] .hero-img-dark { display: none; }

/* Panels & Semantic Rows */
.ledger-panel {
  border: 1px solid var(--border);
  border-radius: var(--radius);
  background: var(--surface-2);
  box-shadow: var(--shadow-sm);
  overflow: hidden;
}
.semantic-row {
  border-left: 3px solid var(--border-strong);
  transition: background 0.12s ease, border-left-color 0.12s ease;
}
.semantic-row[data-severity="err"] { border-left-color: var(--crimson); }
.semantic-row[data-severity="warn"] { border-left-color: var(--ochre); }
.semantic-row[data-severity="ok"] { border-left-color: var(--forest); }
.semantic-row[data-severity="info"] { border-left-color: var(--steel); }
.semantic-row[data-severity="accent"] { border-left-color: var(--accent); }

.status-pill {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 2px 7px;
  border-radius: 4px;
  font-family: var(--font-mono);
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.04em;
  text-transform: uppercase;
  background: var(--surface-subtle);
  color: var(--ink-2);
  white-space: nowrap;
}
.status-ok { background: var(--forest-soft); color: var(--forest-ink); }
.status-warn { background: var(--ochre-soft); color: var(--ochre-ink); }
.status-err { background: var(--crimson-soft); color: var(--crimson-ink); }
.status-info { background: var(--steel-soft); color: var(--steel-ink); }
.status-accent { background: var(--accent-soft); color: var(--accent-ink); }
.pill-dot { width: 5px; height: 5px; border-radius: 50%; background: currentColor; flex-shrink: 0; }

/* Answer Rows */
.answer-row {
  display: grid;
  grid-template-columns: 120px minmax(0, 1fr) auto;
  gap: 14px;
  align-items: start;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border);
}
.answer-row:last-child { border-bottom: 0; }
.answer-row:hover { background: var(--surface-subtle); }
.row-id-col {
  display: flex;
  flex-direction: column;
  align-items: flex-start;
  gap: 6px;
  padding-top: 2px;
}
.row-slug {
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: var(--ink-3);
  word-break: break-word;
}
.row-title {
  margin: 0 0 4px;
  font-size: 14.5px;
  font-weight: 650;
  letter-spacing: -0.015em;
  color: var(--ink);
}
.row-detail {
  margin: 0;
  font-size: 13px;
  color: var(--ink-2);
  max-width: 72ch;
}
.row-meta {
  margin-top: 8px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 6px 12px;
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 11px;
  color: var(--ink-3);
}
.row-actions {
  display: flex;
  flex-direction: column;
  align-items: stretch;
  gap: 6px;
  min-width: 170px;
}

/* Buttons */
.bar-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--ink);
  font-size: 12px;
  font-weight: 600;
  text-decoration: none;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.12s ease, border-color 0.12s ease, color 0.12s ease;
}
.bar-btn:hover {
  background: var(--surface-subtle);
  border-color: var(--ink-3);
  color: var(--ink);
  text-decoration: none;
}
.bar-btn-primary {
  background: var(--accent);
  border-color: var(--accent);
  color: var(--on-accent);
}
.bar-btn-primary:hover {
  background: var(--accent-hover);
  border-color: var(--accent-hover);
  color: var(--on-accent);
}
.bar-btn:disabled {
  background: var(--surface-subtle);
  color: var(--ink-3);
  border-color: var(--border);
  opacity: 1;
  cursor: not-allowed;
}

/* Toolbar & Filter Controls */
.toolbar {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.seg-bar {
  display: inline-flex;
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  background: var(--surface-subtle);
  padding: 2px;
  gap: 2px;
}
.seg-opt {
  border: 1px solid transparent;
  background: transparent;
  color: var(--ink-2);
  padding: 3px 9px;
  border-radius: 4px;
  font-size: 11.5px;
  font-weight: 600;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.1s ease, color 0.1s ease, border-color 0.1s ease;
}
.seg-opt:hover { color: var(--ink); }
.seg-opt.active {
  background: var(--surface);
  color: var(--ink);
  border-color: var(--border-strong);
  box-shadow: 0 1px 1px rgba(0, 0, 0, 0.04);
}
.search-wrap {
  position: relative;
  margin-left: auto;
  flex: 0 1 280px;
  min-width: 190px;
  display: flex;
  align-items: center;
}
.search-ico {
  position: absolute;
  left: 9px;
  color: var(--ink-3);
  pointer-events: none;
}
.search-input {
  width: 100%;
  border: 1px solid var(--border-strong);
  background: var(--surface);
  color: var(--ink);
  border-radius: var(--radius-sm);
  padding: 5px 28px 5px 28px;
  font-size: 12.5px;
}
.search-input::placeholder { color: var(--ink-3); }
.search-input:focus { outline: 2px solid var(--accent); outline-offset: -1px; }
.search-kbd {
  position: absolute;
  right: 7px;
  font-family: var(--font-mono);
  font-size: 10px;
  line-height: 1;
  padding: 2px 5px;
  border-radius: 4px;
  border: 1px solid var(--border-strong);
  background: var(--surface-subtle);
  color: var(--ink-3);
  pointer-events: none;
}

/* Package Index Rows */
.pkg-head, .pkg-row {
  display: grid;
  grid-template-columns: minmax(0, 1fr) auto 108px;
  gap: 14px;
  align-items: center;
  padding: 10px 14px;
}
.pkg-head {
  background: var(--surface-subtle);
  border-bottom: 1px solid var(--border);
  border-left: 3px solid transparent;
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-3);
}
.pkg-head-num { text-align: right; }
.pkg-row {
  border-bottom: 1px solid var(--border);
  border-left-color: transparent;
}
.pkg-row:last-child { border-bottom: 0; }
.pkg-row:hover,
.pkg-row:focus-within {
  background: var(--surface-subtle);
  border-left-color: var(--accent);
}
.pkg-main { min-width: 0; }
.pkg-top {
  display: flex;
  align-items: baseline;
  flex-wrap: wrap;
  gap: 6px 8px;
}
.pkg-name {
  font-size: 13.5px;
  font-weight: 650;
  color: var(--ink);
  letter-spacing: -0.01em;
}
.pkg-name:hover { color: var(--accent); text-decoration: none; }
.pkg-tag {
  font-family: var(--font-mono);
  font-size: 10.5px;
  color: var(--ink-3);
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 4px;
  padding: 0 5px;
  line-height: 1.55;
  white-space: nowrap;
}
.pkg-date {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 11px;
  color: var(--ink-3);
  white-space: nowrap;
}
.pkg-desc {
  display: block;
  margin-top: 2px;
  font-size: 12.5px;
  color: var(--ink-2);
  line-height: 1.45;
}
.install-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 3px 4px 3px 8px;
  max-width: 100%;
}
.install-chip code {
  background: transparent;
  border: 0;
  padding: 0;
  font-size: 11.5px;
  color: var(--ink-2);
  white-space: nowrap;
}
.copy-btn {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 22px;
  height: 22px;
  border: 1px solid transparent;
  border-radius: 4px;
  background: transparent;
  color: var(--ink-3);
  cursor: pointer;
  flex-shrink: 0;
  transition: color 0.12s ease, background 0.12s ease, border-color 0.12s ease;
}
.copy-btn:hover {
  color: var(--ink);
  background: var(--surface-hover);
  border-color: var(--border);
}
.copy-btn.copied {
  color: var(--forest);
  background: var(--forest-soft);
  border-color: transparent;
}
.pkg-weekly {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 4px;
}
.weekly-num {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 12.5px;
  font-weight: 700;
  color: var(--ink);
  line-height: 1;
}
.weekly-track {
  width: 72px;
  height: 3px;
  border-radius: 999px;
  background: var(--surface-hover);
  overflow: hidden;
}
.weekly-fill {
  display: block;
  height: 100%;
  border-radius: 999px;
  background: var(--accent);
}
.empty-state {
  padding: 28px 18px;
  text-align: center;
  color: var(--ink-3);
  font-family: var(--font-mono);
  font-size: 12px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
}

/* Info Callout / Single Ledger Rows */
.callout-panel {
  border: 1px solid var(--border);
  border-left: 3px solid var(--accent);
  border-radius: var(--radius);
  background: var(--surface-2);
  box-shadow: var(--shadow-sm);
  padding: 15px 18px;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.callout-body { max-width: 70ch; }
.callout-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 5px;
}
.callout-title {
  margin: 0;
  font-size: 14.5px;
  font-weight: 650;
  color: var(--ink);
}
.callout-text {
  margin: 0;
  font-size: 13px;
  color: var(--ink-2);
}
.callout-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.note-row {
  padding: 14px 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.note-row p { margin: 0; font-size: 13px; color: var(--ink-2); max-width: 72ch; }
.note-row strong { color: var(--ink); }
.chip-row {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 7px;
}

/* Footer */
.radar-footer {
  margin-top: 36px;
  padding-top: 14px;
  border-top: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  font-family: var(--font-mono);
  font-size: 11px;
  color: var(--ink-3);
}
.footer-links { display: inline-flex; align-items: center; gap: 10px; flex-wrap: wrap; }
.footer-links a { color: var(--ink-2); }
.footer-links a:hover { color: var(--accent); }
.footer-sep { color: var(--border-strong); }

/* Slide-Over Snapshot Drawer & Shortcuts Popover */
.drawer-scrim {
  position: fixed;
  inset: 0;
  background: var(--scrim);
  z-index: 60;
}
.slide-drawer {
  position: fixed;
  top: 0;
  right: 0;
  bottom: 0;
  width: min(400px, 100vw);
  background: var(--surface);
  border-left: 1px solid var(--border-strong);
  box-shadow: var(--shadow-md);
  z-index: 70;
  display: flex;
  flex-direction: column;
  transform: translateX(100%);
  transition: transform 0.18s cubic-bezier(0.2, 0.8, 0.2, 1);
}
.slide-drawer.open { transform: translateX(0); }
.drawer-head {
  height: var(--topbar-h);
  padding: 0 14px;
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}
.drawer-head h2 {
  margin: 0;
  font-family: var(--font-mono);
  font-size: 11px;
  font-weight: 700;
  letter-spacing: 0.09em;
  text-transform: uppercase;
  color: var(--ink-2);
}
.drawer-summary {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  border-bottom: 1px solid var(--border);
  background: var(--surface-subtle);
}
.drawer-stat { padding: 10px 14px; display: flex; flex-direction: column; gap: 2px; }
.drawer-stat + .drawer-stat { border-left: 1px solid var(--border); }
.drawer-stat-k {
  font-family: var(--font-mono);
  font-size: 10px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-3);
}
.drawer-stat-v {
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 12px;
  font-weight: 700;
  color: var(--ink);
}
.drawer-body { flex: 1; min-height: 0; overflow: auto; padding: 14px; }
.code-pre {
  margin: 0;
  padding: 12px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  font-family: var(--font-mono);
  font-variant-numeric: tabular-nums;
  font-size: 11.5px;
  line-height: 1.6;
  overflow-x: auto;
  white-space: pre-wrap;
  color: var(--ink-2);
}
.shortcuts-popover {
  position: fixed;
  right: 16px;
  top: 54px;
  width: 280px;
  background: var(--surface);
  border: 1px solid var(--border-strong);
  border-radius: var(--radius);
  box-shadow: var(--shadow-md);
  padding: 12px 14px;
  z-index: 55;
}
.shortcuts-popover h2 {
  margin: 0 0 8px;
  padding-bottom: 7px;
  border-bottom: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 10.5px;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--ink-2);
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.shortcut-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 4px 0;
  font-size: 12px;
  color: var(--ink-2);
}
kbd {
  font-family: var(--font-mono);
  font-size: 11px;
  padding: 1px 5px;
  border-radius: 4px;
  border: 1px solid var(--border-strong);
  background: var(--surface-subtle);
  color: var(--ink);
}

/* Embed Mode (?embed=1) */
html[data-embed="1"] [data-hide-embed] { display: none !important; }

/* Responsive */
@media (max-width: 780px) {
  .topbar { grid-template-columns: 1fr auto; height: auto; padding: 8px 12px 0; }
  .topbar-tabs {
    grid-column: 1 / -1;
    order: 3;
    height: 38px;
    margin-top: 6px;
    border-top: 1px solid var(--border);
  }
  .mode-tab { padding: 0 11px; }
  .answer-row { grid-template-columns: 1fr; }
  .row-actions { flex-direction: row; min-width: 0; }
  .pkg-head { display: none; }
  .pkg-row { grid-template-columns: 1fr; gap: 8px; }
  .pkg-weekly { flex-direction: row; align-items: center; justify-content: flex-start; gap: 10px; }
  .search-wrap { margin-left: 0; flex: 1 1 100%; }
  .telem-label { display: none; }
}
""".strip()


HEAD_SCRIPT = (
    "<script>"
    "(function(){try{"
    "var p=new URLSearchParams(window.location.search);"
    "if(p.get('embed')==='1'){document.documentElement.dataset.embed='1';}"
    "var t=window.localStorage.getItem('booyaka:theme');"
    "if(t==='dark'||t==='light'){document.documentElement.dataset.theme=t;}"
    "}catch(e){}})();"
    "</script>"
)


APP_SCRIPT = """
(function () {
  "use strict";

  var themeBtn = document.getElementById("theme-toggle");
  var iconSun = document.getElementById("icon-sun");
  var iconMoon = document.getElementById("icon-moon");

  function writeStorage(k, v) {
    try { window.localStorage.setItem(k, v); } catch (e) {}
  }
  function currentTheme() {
    var t = document.documentElement.dataset.theme;
    if (t === "dark" || t === "light") { return t; }
    return window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches
      ? "dark" : "light";
  }
  function syncThemeUI() {
    var dark = currentTheme() === "dark";
    if (iconSun) { iconSun.classList.toggle("hidden", !dark); }
    if (iconMoon) { iconMoon.classList.toggle("hidden", dark); }
    if (themeBtn) {
      themeBtn.title = dark ? "Switch to Pure Paper (light)" : "Switch to Crisp Obsidian (dark)";
    }
  }
  syncThemeUI();

  if (themeBtn) {
    themeBtn.addEventListener("click", function () {
      var next = currentTheme() === "dark" ? "light" : "dark";
      document.documentElement.dataset.theme = next;
      writeStorage("booyaka:theme", next);
      syncThemeUI();
    });
  }
  window.addEventListener("message", function (ev) {
    if (ev.origin !== window.location.origin) { return; }
    var msg = ev.data;
    if (msg && msg.type === "booyaka:theme" && (msg.theme === "dark" || msg.theme === "light")) {
      document.documentElement.dataset.theme = msg.theme;
      syncThemeUI();
    }
  });

  // View tabs
  var tabs = Array.prototype.slice.call(document.querySelectorAll(".mode-tab"));
  var sections = Array.prototype.slice.call(document.querySelectorAll("[data-section]"));
  var activeTab = "all";
  function setTab(target) {
    activeTab = target;
    tabs.forEach(function (t) {
      var on = t.dataset.tab === target;
      t.classList.toggle("active", on);
      t.setAttribute("aria-selected", String(on));
    });
    sections.forEach(function (sec) {
      var group = sec.dataset.section;
      var show = target === "all" || group === target;
      sec.classList.toggle("hidden", !show);
    });
  }
  tabs.forEach(function (tab) {
    tab.addEventListener("click", function () { setTab(tab.dataset.tab || "all"); });
  });

  // Package filter + sort
  var pkgList = document.getElementById("pkg-list");
  var pkgRows = pkgList ? Array.prototype.slice.call(pkgList.querySelectorAll(".pkg-row")) : [];
  var searchInput = document.getElementById("search-input");
  var matchCount = document.getElementById("match-count");
  var emptyState = document.getElementById("empty-state");
  var clearBtn = document.getElementById("clear-filter");
  var activeEco = "all";
  var activeSort = "weekly";

  function applyPkgFilters() {
    if (!pkgList) { return; }
    var q = searchInput ? (searchInput.value || "").trim().toLowerCase() : "";
    var visible = 0;
    pkgRows.forEach(function (row) {
      var eco = row.dataset.eco || "npm";
      var okEco = activeEco === "all" || eco === activeEco;
      var okText = !q || (row.dataset.search || "").indexOf(q) !== -1;
      var show = okEco && okText;
      row.classList.toggle("hidden", !show);
      if (show) { visible += 1; }
    });
    if (matchCount) {
      matchCount.textContent = visible + " of " + pkgRows.length + " visible";
    }
    if (emptyState) {
      emptyState.classList.toggle("hidden", visible > 0);
    }
  }

  function applyPkgSort() {
    if (!pkgList) { return; }
    var sorted = pkgRows.slice().sort(function (a, b) {
      if (activeSort === "name") {
        return (a.dataset.name || "").localeCompare(b.dataset.name || "");
      }
      if (activeSort === "updated") {
        return (b.dataset.updated || "").localeCompare(a.dataset.updated || "");
      }
      return Number(b.dataset.weekly || 0) - Number(a.dataset.weekly || 0);
    });
    sorted.forEach(function (row) { pkgList.appendChild(row); });
  }

  document.querySelectorAll("[data-eco-filter]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeEco = btn.dataset.ecoFilter || "all";
      document.querySelectorAll("[data-eco-filter]").forEach(function (b) {
        var on = (b.dataset.ecoFilter || "all") === activeEco;
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      applyPkgFilters();
    });
  });

  document.querySelectorAll("[data-sort]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      activeSort = btn.dataset.sort || "weekly";
      document.querySelectorAll("[data-sort]").forEach(function (b) {
        var on = (b.dataset.sort || "weekly") === activeSort;
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      applyPkgSort();
    });
  });

  if (searchInput) {
    searchInput.addEventListener("input", applyPkgFilters);
  }
  if (clearBtn) {
    clearBtn.addEventListener("click", function () {
      if (searchInput) { searchInput.value = ""; searchInput.focus(); }
      activeEco = "all";
      document.querySelectorAll("[data-eco-filter]").forEach(function (b) {
        var on = (b.dataset.ecoFilter || "all") === "all";
        b.classList.toggle("active", on);
        b.setAttribute("aria-pressed", String(on));
      });
      applyPkgFilters();
    });
  }

  // Copy install commands
  document.querySelectorAll("[data-copy]").forEach(function (btn) {
    btn.addEventListener("click", function () {
      var cmd = btn.dataset.copy || "";
      if (!cmd) { return; }
      function markCopied() {
        btn.classList.add("copied");
        btn.setAttribute("title", "Copied");
        window.setTimeout(function () {
          btn.classList.remove("copied");
          btn.setAttribute("title", "Copy install command");
        }, 1200);
      }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(cmd).then(markCopied, function () {});
      }
    });
  });

  // Snapshot slide-over drawer
  var scrim = document.getElementById("drawer-scrim");
  var drawer = document.getElementById("snapshot-drawer");
  function setDrawer(open) {
    if (!scrim || !drawer) { return; }
    scrim.classList.toggle("hidden", !open);
    drawer.classList.toggle("open", open);
    drawer.setAttribute("aria-hidden", String(!open));
  }
  var openSummary = document.getElementById("open-summary");
  var closeSummary = document.getElementById("drawer-close");
  if (openSummary) { openSummary.addEventListener("click", function () { setDrawer(true); }); }
  if (closeSummary) { closeSummary.addEventListener("click", function () { setDrawer(false); }); }
  if (scrim) { scrim.addEventListener("click", function () { setDrawer(false); }); }

  // Shortcuts popover & keyboard handling
  var shortcutsPop = document.getElementById("shortcuts-popover");
  function toggleShortcuts(force) {
    if (!shortcutsPop) { return; }
    var next = typeof force === "boolean" ? force : shortcutsPop.classList.contains("hidden");
    shortcutsPop.classList.toggle("hidden", !next);
  }
  var scOpen = document.getElementById("shortcuts-toggle");
  var scClose = document.getElementById("shortcuts-close");
  if (scOpen) { scOpen.addEventListener("click", function () { toggleShortcuts(); }); }
  if (scClose) { scClose.addEventListener("click", function () { toggleShortcuts(false); }); }

  document.addEventListener("keydown", function (ev) {
    var tag = (ev.target && ev.target.tagName) || "";
    var editing = tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT";
    if (ev.key === "Escape") {
      setDrawer(false);
      toggleShortcuts(false);
      if (editing && ev.target && ev.target.blur) { ev.target.blur(); }
      return;
    }
    if (!editing && ev.key === "/" && searchInput) {
      ev.preventDefault();
      if (activeTab === "answers") { setTab("packages"); }
      searchInput.focus();
      searchInput.select();
    } else if (!editing && ev.key === "?") {
      ev.preventDefault();
      toggleShortcuts();
    }
  });
})();
""".strip()


def team_monitoring(sec_num: int) -> list[str]:
    """Render the zero-backend early-access callout for org monitoring."""
    prompt_body = (
        "Org or repo:\n"
        "Alert target (Slack / Discord / webhook / email):\n"
        "Checks (npm-script-lens / runner-drift):"
    )
    issue_url = f"https://github.com/{USER}/{USER.lower()}.github.io/issues/new?" + urlencode(
        {"title": "Team monitoring early access", "body": prompt_body}
    )
    mailto_url = "mailto:cbosch101@gmail.com?" + urlencode(
        {"subject": "Team monitoring early access", "body": prompt_body},
        quote_via=quote,
    )
    return [
        '<section class="index-section" data-section="overview" id="team-monitoring">',
        f'<div class="sec-head"><h2 class="sec-title">{sec_num:02d} / TEAM MONITORING</h2>'
        '<span class="sec-hint">early access</span></div>',
        '<div class="callout-panel">',
        '<div class="callout-body">',
        '<div class="callout-title-row">'
        '<h3 class="callout-title">Team monitoring</h3>'
        '<span class="status-pill status-accent">$19/mo per org</span>'
        "</div>",
        (
            '<p class="callout-text">Per-PR CI catches changes you commit, not changes '
            "shipped upstream between commits. Get Slack, Discord, or webhook alerts "
            "when a locked npm dependency gains an install script or "
            "<code>binding.gyp</code> channel (<code>npm-script-lens</code>), or when "
            "GitHub updates <code>runner-images</code> under your workflows "
            "(<code>runner-drift</code>).</p>"
        ),
        "</div>",
        (
            f'<div class="callout-actions">'
            f'<a class="bar-btn bar-btn-primary" href="{escape(issue_url)}">Request on GitHub</a>'
            f'<a class="bar-btn" href="{escape(mailto_url)}">Email</a>'
            "</div>"
        ),
        "</div>",
        "</section>",
    ]


def metric_bar_html(
    answer_rows: list[dict], fig: dict, rows: list[dict], stamp: str
) -> str:
    segs: list[tuple[str, str, str]] = []
    segs.append(("RADARS", str(len(answer_rows)), ""))
    radar = fig.get("radar") or {}
    if radar.get("scanned"):
        segs.append(("HACS", f"{radar['scanned']:,}", ""))
    if radar.get("affected") is not None:
        segs.append(("AFFECTED", f"{radar['affected']:,}", " metric-ochre"))
    if rows:
        segs.append(("PACKAGES", str(len(rows)), ""))
        weekly = (fig.get("npm") or {}).get("weekly") or sum(r["weekly"] for r in rows)
        if weekly:
            segs.append(("WEEKLY", f"{weekly:,}", " metric-accent"))
    up = fig.get("upstream") or {}
    if up.get("merged"):
        segs.append(("UPSTREAM", str(up["merged"]), " metric-ok"))
    segs.append(("UPDATED", stamp, ""))

    parts = [
        f'<span class="metric-seg"><span class="metric-k">{escape(k)}</span>'
        f'<span class="metric-v{cls}">{escape(v)}</span></span>'
        for k, v, cls in segs
    ]
    return (
        '<div class="metric-bar" aria-label="Site telemetry">'
        f'<div class="metric-ledger">{"".join(parts)}</div></div>'
    )


def render(fig: dict, rows: list[dict], stamp: str) -> str:
    up = fig.get("upstream") or {}
    npm = fig.get("npm") or {}
    fable = fig.get("fable") or {}
    radar = fig.get("radar") or {}
    answer_rows = answers(fig)

    weekly_total = npm.get("weekly") or sum(r["weekly"] for r in rows)
    max_weekly = max((r["weekly"] for r in rows), default=1) or 1
    ecosystems = sorted({r.get("eco", "npm") for r in rows})
    has_dates = any(r.get("updated") for r in rows)

    title = "Booyaka101: breaking-change watch for Home Assistant, ESLint and npm"
    desc = (
        "Which of your dependencies break in the next release, answered daily. "
        "HACS integrations against Home Assistant core, ESLint plugins actually "
        "executed against ESLint 10, and what runs at npm install time."
    )

    out = [
        "<!doctype html>",
        '<html lang="en"><head><meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width,initial-scale=1">',
        f"<title>{escape(title)}</title>",
        f'<meta name="description" content="{escape(desc)}">',
        f'<link rel="canonical" href="{SITE}">',
        f'<link rel="icon" type="image/svg+xml" href="{FAVICON_DATA_URI}">',
        f'<meta name="google-site-verification" content="{GOOGLE_VERIFY}">',
        '<meta property="og:type" content="website">',
        f'<meta property="og:title" content="{escape(title)}">',
        f'<meta property="og:description" content="{escape(desc)}">',
        f'<meta property="og:url" content="{SITE}">',
        f'<meta property="og:image" content="{SITE}assets/og.png">',
        '<meta name="twitter:card" content="summary_large_image">',
        HEAD_SCRIPT,
        f"<style>{CSS}</style></head><body>",
        '<div class="radar-header">',
        '<header class="topbar">',
        f'<div class="topbar-left" data-hide-embed>'
        f'<a class="brand-link" href="{SITE}">'
        f"{BRAND_SVG}"
        f'<span class="brand-name">{USER.lower()}</span>'
        '<span class="brand-sep" aria-hidden="true">/</span>'
        '<span class="brand-sub">INDEX</span>'
        "</a></div>",
        '<nav class="topbar-tabs" role="tablist" aria-label="Index views">'
        '<button type="button" class="mode-tab active" role="tab" aria-selected="true" data-tab="all">Overview</button>'
        '<button type="button" class="mode-tab" role="tab" aria-selected="false" data-tab="answers">Answers</button>'
        '<button type="button" class="mode-tab" role="tab" aria-selected="false" data-tab="packages">Packages</button>'
        "</nav>",
        '<div class="topbar-right">',
        f'<button type="button" class="telemetry-btn" id="open-summary" title="Snapshot metadata">'
        '<span class="telem-seg telem-ok"><span class="telem-dot"></span>'
        '<span class="telem-label">REBUILT</span></span>'
        f'<span class="telem-seg">{escape(stamp)}</span>'
        "</button>",
        '<button type="button" class="icon-btn" id="shortcuts-toggle"'
        ' aria-label="Keyboard shortcuts" title="Keyboard shortcuts (?)">?</button>',
        '<button type="button" class="icon-btn" id="theme-toggle" data-hide-embed'
        ' aria-label="Switch light or dark theme" title="Switch light or dark theme">'
        f"{SUN_SVG}{MOON_SVG}</button>",
        "</div></header>",
        metric_bar_html(answer_rows, fig, rows, stamp),
        "</div>",
        '<main class="radar-main">',
        '<section class="hero-band" data-section="overview">',
        '<div class="hero-copy">',
        "<div>",
        f'<h1 class="hero-title">{AUTHOR}<span class="sep">/</span>{USER}</h1>',
        '<p class="hero-lede">Hong Kong. I build guardrails for dependency and '
        "toolchain risk. Everything below is crawled on a schedule, so the answer "
        "is already here rather than something you have to go and measure.</p>",
        "</div>",
        '<div class="hero-links" data-hide-embed>'
        f'<a class="bar-btn" href="https://github.com/{USER}">GitHub</a>'
        '<a class="bar-btn" href="https://www.npmjs.com/~booyaka">npm</a>'
        f'<a class="bar-btn" href="https://github.com/sponsors/{USER}">Sponsor</a>'
        "</div>",
        "</div>",
        '<div class="hero-frame">'
        '<img class="hero-img hero-img-light" src="assets/hero-light.svg"'
        ' alt="Live project figures over a flow field seeded by today\'s date">'
        '<img class="hero-img hero-img-dark" src="assets/hero-dark.svg"'
        ' alt="Live project figures over a flow field seeded by today\'s date">'
        "</div>",
        "</section>",
    ]

    sec_num = 1
    out.append(
        f'<section class="index-section" data-section="answers" id="answers">'
        f'<div class="sec-head"><h2 class="sec-title">{sec_num:02d} / DAILY ANSWERS</h2>'
        f'<span class="sec-hint">{plural(len(answer_rows), "live crawler")}</span></div>'
        '<div class="ledger-panel">'
    )
    for a in answer_rows:
        pill_cls = f"status-{a['sev']}"
        meta_html = "".join(f"<span>{escape(m)}</span>" for m in a["meta"])
        out.append(
            f'<article class="answer-row semantic-row" id="{escape(a["id"])}"'
            f' data-severity="{escape(a["sev"])}">'
            '<div class="row-id-col">'
            f'<span class="status-pill {pill_cls}"><span class="pill-dot"></span>{escape(a["tag"])}</span>'
            f'<span class="row-slug">{escape(a["repo"])}</span>'
            "</div>"
            "<div>"
            f'<h3 class="row-title">{escape(a["q"])}</h3>'
            f'<p class="row-detail">{escape(a["a"])}</p>'
            f'<div class="row-meta">{meta_html}</div>'
            "</div>"
            '<div class="row-actions">'
            f'<a class="bar-btn bar-btn-primary" href="{escape(a["href"])}">{escape(a["cta"])}</a>'
            f'<a class="bar-btn" href="https://github.com/{USER}/{escape(a["repo"])}">Source</a>'
            "</div>"
            "</article>"
        )
    out.append("</div></section>")
    sec_num += 1

    if rows:
        note = (
            f"{weekly_total:,} weekly installs (includes CI and mirrors)."
            if weekly_total
            else ""
        )
        out.append(
            f'<section class="index-section" data-section="packages" id="packages">'
            f'<div class="sec-head"><h2 class="sec-title">{sec_num:02d} / PUBLISHED PACKAGES</h2>'
            f'<span class="sec-hint" id="match-count">{len(rows)} of {len(rows)} visible</span></div>'
        )
        out.append('<div class="toolbar">')
        if len(ecosystems) > 1:
            out.append('<div class="seg-bar" role="group" aria-label="Ecosystem filter">')
            out.append(
                '<button type="button" class="seg-opt active" data-eco-filter="all" aria-pressed="true">All</button>'
            )
            for eco in ecosystems:
                label = "PyPI" if eco == "pypi" else "npm"
                out.append(
                    f'<button type="button" class="seg-opt" data-eco-filter="{escape(eco)}" aria-pressed="false">{label}</button>'
                )
            out.append("</div>")
        out.append('<div class="seg-bar" role="group" aria-label="Sort packages">')
        out.append(
            '<button type="button" class="seg-opt active" data-sort="weekly" aria-pressed="true">Weekly</button>'
        )
        out.append(
            '<button type="button" class="seg-opt" data-sort="name" aria-pressed="false">A-Z</button>'
        )
        if has_dates:
            out.append(
                '<button type="button" class="seg-opt" data-sort="updated" aria-pressed="false">Recent</button>'
            )
        out.append("</div>")
        out.append(
            f'<div class="search-wrap">{SEARCH_SVG}'
            '<input type="search" id="search-input" class="search-input"'
            ' aria-label="Filter packages"'
            ' placeholder="Filter packages, commands, or stack">'
            '<span class="search-kbd" aria-hidden="true">/</span></div>'
        )
        out.append("</div>")

        out.append('<div class="ledger-panel">')
        out.append(
            '<div class="pkg-head"><span>Package</span>'
            '<span>Install</span><span class="pkg-head-num">Weekly</span></div>'
        )
        out.append('<div id="pkg-list">')
        for r in rows:
            pct = max(2, round((r["weekly"] / max_weekly) * 100)) if r["weekly"] else 0
            lang = r.get("lang") or ""
            updated = r.get("updated") or ""
            eco = r.get("eco") or "npm"
            search_blob = " ".join(
                [r["repo"], r["desc"], r["install"], lang, eco, updated]
            ).lower()
            meta_tags = []
            if lang:
                meta_tags.append(f'<span class="pkg-tag">{escape(lang)}</span>')
            if updated:
                meta_tags.append(f'<span class="pkg-date">{escape(updated)}</span>')
            out.append(
                f'<div class="pkg-row semantic-row" data-eco="{escape(eco)}"'
                f' data-name="{escape(r["repo"].lower())}"'
                f' data-weekly="{int(r["weekly"])}"'
                f' data-updated="{escape(updated)}"'
                f' data-search="{escape(search_blob)}">'
                '<div class="pkg-main">'
                '<div class="pkg-top">'
                f'<a class="pkg-name" href="https://github.com/{USER}/{escape(r["repo"])}">'
                f'{escape(r["repo"])}</a>'
                f'{"".join(meta_tags)}'
                "</div>"
                f'<span class="pkg-desc">{escape(r["desc"])}</span>'
                "</div>"
                '<div class="install-chip">'
                f'<code>{escape(r["install"])}</code>'
                f'<button type="button" class="copy-btn" data-copy="{escape(r["install"])}"'
                f' aria-label="Copy {escape(r["install"])}" title="Copy install command">'
                f"{COPY_SVG}</button>"
                "</div>"
                '<div class="pkg-weekly">'
                f'<span class="weekly-num">{r["weekly"]:,}</span>'
                f'<span class="weekly-track" aria-hidden="true">'
                f'<span class="weekly-fill" style="width:{pct}%"></span></span>'
                "</div>"
                "</div>"
            )
        out.append("</div>")
        out.append(
            '<div class="empty-state hidden" id="empty-state">'
            "<span>No packages match the active filter.</span>"
            '<button type="button" class="bar-btn" id="clear-filter">Clear filter</button>'
            "</div>"
        )
        out.append("</div>")
        if note:
            out.append(f'<p class="sec-hint" style="margin:8px 2px 0">{escape(note)}</p>')
        out.append("</section>")
        sec_num += 1

    out.extend(team_monitoring(sec_num))
    sec_num += 1

    if up.get("merged"):
        top_repos = [repo.split("/")[-1] for repo, _ in (up.get("top") or [])[:8]]
        chips = "".join(f'<span class="pkg-tag">{escape(name)}</span>' for name in top_repos)
        out.append(
            f'<section class="index-section" data-section="overview" id="upstream">'
            f'<div class="sec-head"><h2 class="sec-title">{sec_num:02d} / UPSTREAM</h2>'
            f'<span class="sec-hint">{plural(up.get("open", 0), "open PR", "open PRs")}</span></div>'
            '<div class="ledger-panel"><div class="note-row semantic-row" data-severity="ok">'
            "<div>"
            "<p>When I depend on something and hit a real bug, I send the fix back. "
            f"<strong>{plural(up['merged'], 'merged pull request')} across "
            f"{plural(up['projects'], 'project')}</strong>. "
            f"{up.get('open', 0)} more open.</p>"
            f'{f"<div class=chip-row>{chips}</div>" if chips else ""}'
            "</div>"
            f'<a class="bar-btn" href="https://github.com/issues?q=author%3A{USER}+is%3Apr">'
            "Every PR opened</a>"
            "</div></div></section>"
        )
        sec_num += 1

    if fable.get("link"):
        fable_date = fable.get("date") or ""
        fable_date_html = f", {escape(fable_date)}" if fable_date else ""
        out.append(
            f'<section class="index-section" data-section="overview" id="elsewhere">'
            f'<div class="sec-head"><h2 class="sec-title">{sec_num:02d} / ELSEWHERE</h2></div>'
            '<div class="ledger-panel"><div class="note-row semantic-row" data-severity="info">'
            f'<p><a href="https://booyaka101.github.io/thedailyfable/">The Daily Fable</a> '
            "is one brand-new generative piece every day, made end to end by an AI. "
            f'Latest: <a href="{escape(fable["link"])}">{escape(fable["title"])}</a>'
            f"{fable_date_html}.</p>"
            f'<a class="bar-btn" href="{escape(fable["link"])}">Read latest</a>'
            "</div></div></section>"
        )

    out.extend(
        [
            "</main>",
            '<footer class="radar-footer" data-hide-embed>',
            f'<span>{AUTHOR} / {USER}</span>',
            '<div class="footer-links">'
            f'<a href="https://github.com/{USER}">GitHub</a>'
            '<span class="footer-sep" aria-hidden="true">/</span>'
            '<a href="https://www.npmjs.com/~booyaka">npm</a>'
            '<span class="footer-sep" aria-hidden="true">/</span>'
            f'<a href="https://github.com/sponsors/{USER}">Sponsor</a>'
            '<span class="footer-sep" aria-hidden="true">/</span>'
            f'<a href="https://github.com/{USER}/{USER}">Source data</a>'
            '<span class="footer-sep" aria-hidden="true">/</span>'
            "<span>Zero CDN</span>"
            "</div>",
            "</footer>",
        ]
    )

    payload_lines = [
        f"author: {AUTHOR} ({USER})",
        f"rebuilt: {stamp}",
        f"radars: {len(answer_rows)}",
        f"packages: {len(rows)}",
        f"weekly_installs: {weekly_total:,}",
    ]
    if radar.get("scanned"):
        payload_lines.append(
            f"hacs: {radar['scanned']:,} scanned (core {radar.get('core', '-')})"
        )
    if up.get("merged"):
        payload_lines.append(
            f"upstream_prs: {up['merged']} merged, {up.get('open', 0)} open"
        )
    payload_lines.append(f"source: {FIGURES}")

    out.extend(
        [
            '<div class="drawer-scrim hidden" id="drawer-scrim"></div>',
            '<aside class="slide-drawer" id="snapshot-drawer" role="dialog"'
            ' aria-modal="true" aria-label="Snapshot metadata" aria-hidden="true">',
            '<div class="drawer-head"><h2>Snapshot Metadata</h2>'
            '<button type="button" class="icon-btn" id="drawer-close"'
            ' aria-label="Close snapshot drawer">&times;</button></div>',
            '<div class="drawer-summary">'
            f'<div class="drawer-stat"><span class="drawer-stat-k">Rebuilt</span>'
            f'<span class="drawer-stat-v">{escape(stamp)}</span></div>'
            f'<div class="drawer-stat"><span class="drawer-stat-k">Packages</span>'
            f'<span class="drawer-stat-v">{len(rows)}</span></div>'
            "</div>",
            '<div class="drawer-body">'
            '<div class="sec-head"><h3 class="sec-title">Build Ledger</h3></div>'
            f'<pre class="code-pre">{escape(chr(10).join(payload_lines))}</pre>'
            "</div></aside>",
            '<div class="shortcuts-popover hidden" id="shortcuts-popover"'
            ' role="dialog" aria-label="Keyboard shortcuts">'
            '<h2><span>Shortcuts</span>'
            '<button type="button" class="icon-btn" id="shortcuts-close"'
            ' aria-label="Close shortcuts">&times;</button></h2>'
            '<div class="shortcut-row"><span>Filter packages</span><kbd>/</kbd></div>'
            '<div class="shortcut-row"><span>Toggle shortcuts</span><kbd>?</kbd></div>'
            '<div class="shortcut-row"><span>Close drawer or popover</span><kbd>Esc</kbd></div>'
            "</div>",
            f"<script>{APP_SCRIPT}</script>",
            "</body></html>",
        ]
    )
    return "\n".join(out)


def main() -> int:
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    fig = json.loads(get(FIGURES))

    each = (fig.get("npm") or {}).get("each") or {}
    by_pkg = {}
    for repo in repos(token):
        pkg = package_of(repo)
        if pkg:
            by_pkg[pkg] = repo

    rows = []
    for pkg, weekly in sorted(each.items(), key=lambda kv: -kv[1]):
        repo = by_pkg.get(pkg)
        if not repo:
            continue
        pushed = (repo.get("pushed_at") or "")[:10]
        rows.append(
            {
                "repo": repo["name"],
                "desc": (repo.get("description") or "").strip(),
                "install": install_line(repo),
                "weekly": weekly,
                "eco": ecosystem_of(repo),
                "lang": (repo.get("language") or "").strip(),
                "updated": pushed,
            }
        )

    assets = ROOT / "assets"
    assets.mkdir(exist_ok=True)
    for mode in ("dark", "light"):
        try:
            (assets / f"hero-{mode}.svg").write_bytes(get(HERO.format(mode)))
        except (urllib.error.URLError, TimeoutError):
            # Keep yesterday's banner rather than shipping a broken image.
            pass

    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    (ROOT / "index.html").write_text(render(fig, rows, stamp), encoding="utf-8")
    (ROOT / "robots.txt").write_text(
        f"User-agent: *\nAllow: /\nSitemap: {SITE}sitemap.xml\n", encoding="utf-8"
    )
    (ROOT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{SITE}</loc><lastmod>{stamp}</lastmod></url>\n"
        "</urlset>\n",
        encoding="utf-8",
    )
    (ROOT / ".nojekyll").write_text("", encoding="utf-8")

    print(f"built {len(rows)} package rows, {len(answers(fig))} answers, stamp {stamp}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

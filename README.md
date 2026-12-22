<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/banner-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/banner-light.svg">
  <img alt="Booyaka101: Landing page for daily breaking-change telemetry across Home Assistant, ESLint 10, and npm install scripts." src=".github/assets/banner-dark.svg" width="100%">
</picture>

<p align="center">
  <a href="https://booyaka101.github.io/">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-1-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset=".github/assets/btn-1-light.svg">
      <img alt="LIVE SITE" src=".github/assets/btn-1-dark.svg" height="34">
    </picture>
  </a>&nbsp;
  <a href="https://github.com/Booyaka101/Booyaka101/blob/main/data/figures.json">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-2-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset=".github/assets/btn-2-light.svg">
      <img alt="DATA SOURCE" src=".github/assets/btn-2-dark.svg" height="34">
    </picture>
  </a>&nbsp;
  <a href="https://github.com/sponsors/Booyaka101">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset=".github/assets/btn-3-dark.svg">
      <source media="(prefers-color-scheme: light)" srcset=".github/assets/btn-3-light.svg">
      <img alt="SPONSOR" src=".github/assets/btn-3-dark.svg" height="34">
    </picture>
  </a>
</p>

<p align="center">
  <a href="https://github.com/Booyaka101/booyaka101.github.io/actions/workflows/build.yml"><img alt="build site" src="https://img.shields.io/github/actions/workflow/status/Booyaka101/booyaka101.github.io/build.yml?branch=main&style=flat-square&label=build%20site&labelColor=181816&color=1f6f4a"></a>
  <a href="https://github.com/Booyaka101/booyaka101.github.io/actions/workflows/readme-telemetry.yml"><img alt="README Telemetry" src="https://img.shields.io/github/actions/workflow/status/Booyaka101/booyaka101.github.io/readme-telemetry.yml?branch=main&style=flat-square&label=readme%20telemetry&labelColor=181816&color=5c5a54"></a>
  <a href="https://booyaka101.github.io/"><img alt="Site" src="https://img.shields.io/badge/site-booyaka101.github.io-c24d2c?style=flat-square&labelColor=181816"></a>
  <img alt="Python 3.12 stdlib" src="https://img.shields.io/badge/python-3.12%20stdlib-5c5a54?style=flat-square&labelColor=181816">
</p>

<p align="center">
  <a href="#quick-start">Quick Start</a>&nbsp;&middot;&nbsp;
  <a href="#pipeline">Pipeline</a>&nbsp;&middot;&nbsp;
  <a href="#daily-answers">Daily Answers</a>&nbsp;&middot;&nbsp;
  <a href="#telemetry">Telemetry</a>&nbsp;&middot;&nbsp;
  <a href="#reference">Reference</a>
</p>

The landing page for my tools, at [booyaka101.github.io](https://booyaka101.github.io/). It answers three breaking-change questions with numbers measured every morning rather than written down once: which Home Assistant integrations break next, whether you can upgrade to ESLint 10 yet, and what actually runs at `npm install` time.

<table>
  <tr>
    <td width="50%">
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
        <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
        <img alt="Live project figures over a flow field seeded by today's date" src="assets/hero-dark.svg" width="100%">
      </picture>
    </td>
    <td width="50%">
      <img alt="booyaka101.github.io OpenGraph card" src="assets/og.png" width="100%">
    </td>
  </tr>
</table>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/demo-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/demo-light.svg">
  <img alt="Terminal replay of python build.py" src=".github/assets/demo-dark.svg" width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/divider-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/divider-light.svg">
  <img alt="" src=".github/assets/divider-dark.svg" width="100%">
</picture>

## Quick Start

`build.py` uses only the Python 3.12 standard library, with no third-party dependencies or install step.

```bash
git clone https://github.com/Booyaka101/booyaka101.github.io.git
cd booyaka101.github.io
python build.py
```

Setting `GITHUB_TOKEN` (or `GH_TOKEN`) authenticates the `api.github.com/users/Booyaka101/repos` request to avoid unauthenticated rate limits.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/divider-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/divider-light.svg">
  <img alt="" src=".github/assets/divider-dark.svg" width="100%">
</picture>

## Pipeline

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/pipeline-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/pipeline-light.svg">
  <img alt="Five-stage build pipeline from Profile Crawl to GitHub Pages" src=".github/assets/pipeline-dark.svg" width="100%">
</picture>

`build.py` reads [`data/figures.json`](https://github.com/Booyaka101/Booyaka101/blob/main/data/figures.json), which the profile repo commits every morning after it crawls HACS, npm, and ESLint. Reading that instead of re-fetching means the site and the profile can never disagree, and the build is one JSON request plus the repo list. A scheduled workflow rebuilds at `11:30 UTC`, half an hour after the profile refresh.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/divider-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/divider-light.svg">
  <img alt="" src=".github/assets/divider-dark.svg" width="100%">
</picture>

## Daily Answers

Snapshot rendered from `index.html` (rebuilt `2026-12-22`):

| Question | Current Reading | Tool & Source |
| :--- | :--- | :--- |
| Which Home Assistant integrations break next? | 8,136 HACS integrations crawled against core `2027.1`: 1,713 affected, 6,423 clean, next 2 break in `2027.1` | [hass-breakage-radar](https://booyaka101.github.io/hass-breakage-radar/) &middot; [source](https://github.com/Booyaka101/hass-breakage-radar) |
| Can I upgrade to ESLint 10 yet? | 46 of 54 plugins run clean on ESLint `10.17.0` when executed; 6 worked on `9.39.5` and no longer do | [eslint10-matrix](https://booyaka101.github.io/eslint10-matrix/) &middot; [source](https://github.com/Booyaka101/eslint10-matrix) |
| What actually runs when I `npm install`? | 3,839 packages audited from a download-ranked sample: 37 run an install script, 27 score HIGH risk | [npm-install-census](https://booyaka101.github.io/npm-install-census/) &middot; [source](https://github.com/Booyaka101/npm-install-census) |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/divider-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/divider-light.svg">
  <img alt="" src=".github/assets/divider-dark.svg" width="100%">
</picture>

## Telemetry

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/metrics-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/metrics-light.svg">
  <img alt="Measured breaking-change telemetry from the 2026-12-22 snapshot" src=".github/assets/metrics-dark.svg" width="100%">
</picture>

As of `2026-12-22`, the generated package table tracks **18 published packages** totaling **7,587 weekly installs** (including CI and mirrors), plus **3 merged upstream PRs** across 3 projects (`core`, `Library`, `blueline`) with 5 open.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/divider-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/divider-light.svg">
  <img alt="" src=".github/assets/divider-dark.svg" width="100%">
</picture>

## Reference

<details>
<summary><strong>Generated outputs and data sources</strong></summary>

Running `python build.py` fetches three inputs and writes five tracked site artifacts:

| Direction | Path or URL | Purpose |
| :--- | :--- | :--- |
| Input | `raw.githubusercontent.com/Booyaka101/Booyaka101/main/data/figures.json` | Daily crawled numbers for HACS, ESLint 10, npm census, upstream PRs, and package downloads |
| Input | `api.github.com/users/Booyaka101/repos?per_page=100` | Repository descriptions and npm/PyPI homepage URLs (up to 2 pages) |
| Input | `raw.githubusercontent.com/Booyaka101/Booyaka101/main/assets/hero-{dark,light}.svg` | Date-seeded flow field banner SVGs (keeps prior copy on network error) |
| Output | `index.html` | Single-page static landing page with inline CSS, light/dark media query, OG tags, and Search Console verification |
| Output | `assets/hero-dark.svg`, `assets/hero-light.svg` | Cached copies of the profile hero SVGs |
| Output | `robots.txt` | Allows crawling and points to `sitemap.xml` |
| Output | `sitemap.xml` | Root URL entry stamped with today's UTC date |
| Output | `.nojekyll` | Empty marker so GitHub Pages serves files directly without Jekyll |

Note: `assets/og.png` is stored in `assets/` and referenced by `og:image` in `index.html`; `build.py` does not overwrite it.

</details>

<details>
<summary><strong>GitHub Actions workflows</strong></summary>

| Workflow | Schedule / Trigger | What it does |
| :--- | :--- | :--- |
| [`.github/workflows/build.yml`](.github/workflows/build.yml) | Daily `30 11 * * *` UTC, push to `main`, `workflow_dispatch` | Runs `python build.py` with `GITHUB_TOKEN`, commits changes to `index.html`, `assets`, `sitemap.xml`, and `robots.txt`, retries up to 3 times on push conflict |
| [`.github/workflows/readme-telemetry.yml`](.github/workflows/readme-telemetry.yml) | Weekly `24 5 * * 1` UTC, `release` published, `workflow_dispatch` | Calls `Booyaka101/.github/.github/workflows/readme-telemetry.yml@main` to refresh `.github/assets` from `.github/readme-spec.json` |

</details>

<details>
<summary><strong>Environment variables and package matching</strong></summary>

- `GITHUB_TOKEN` or `GH_TOKEN`: optional bearer token sent only to `api.github.com` requests.
- `package_of(repo)` in `build.py` extracts a package identifier when a repo's `homepage` contains `npmjs.com/package/` or `pypi.org/project/`.
- `install_line(repo)` formats `pip install <pkg>` for PyPI packages and `npm i <pkg>` for npm packages.
- Rows are sorted descending by weekly downloads from `figures.json`'s `npm.each` map.
- `GOOGLE_VERIFY` is kept directly in `build.py` so Search Console verification survives every daily rebuild.

</details>

<details>
<summary><strong>Links and early-access monitoring</strong></summary>

- Live site: <https://booyaka101.github.io/>
- GitHub profile and crawler repo: <https://github.com/Booyaka101/Booyaka101>
- npm author profile: <https://www.npmjs.com/~booyaka>
- Sponsors: <https://github.com/sponsors/Booyaka101>
- Team monitoring early access ($19/mo per org for Slack, Discord, webhook, or email alerts on `npm-script-lens` and `runner-drift`): open an issue via the link on the live site or email `cbosch101@gmail.com`.

</details>

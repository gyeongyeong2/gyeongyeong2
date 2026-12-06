# Maintenance

## Layout

```
README.md                      profile page
assets/banner/                 skyline footer; the approved hero banner goes here as banner.png (do not edit)
assets/sections/               masthead, section headers and divider
assets/icons/                  expertise and method icons; icons/stack/ holds the Tech Stack tiles
assets/figures/                key-figure tiles shown in the project cards
assets/projects/               project covers and the app screens
assets/activity/               activity skyline and its data snapshot
scripts/brand.py               design tokens, text outlining, SVG helpers
scripts/build_assets.py        builds every static graphic
scripts/update_activity.py     fetches contributions and draws the skyline
scripts/check_readme.py        pre-publish checks
scripts/vendor_icons.py        refreshes the vendored Simple Icons paths
scripts/data/                  vendored Simple Icons paths; figures.json holds the key-figure tiles
scripts/fonts/                 Plus Jakarta Sans (OFL)
.github/workflows/activity.yml daily skyline refresh
```

## Set up

```bash
python -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt      # Windows: .venv\Scripts\python.exe
```

## Common tasks

| Task | What to change | Then run |
| --- | --- | --- |
| Edit text | `README.md` | `python scripts/check_readme.py` |
| Change a colour, font size or spacing | `scripts/brand.py` | `python scripts/build_assets.py` and `python scripts/update_activity.py --offline` |
| Add or remove a Tech Stack tool | `TECH` in `build_assets.py`, plus `SLUGS` in `vendor_icons.py` for a Simple Icons logo. The logo takes its Simple Icons colour; add a `LOGO_FILLS` entry only for a multi-colour logo or one too dark for the navy tile | `python scripts/vendor_icons.py`, `python scripts/build_assets.py`, then add the `<img>` to the table |
| Change a Tech Stack logo's colours | `LOGO_FILLS` (brand logos) or `custom_glyphs` (original pictograms) in `build_assets.py` | `python scripts/build_assets.py` |
| Add a project | A `thumb_*` function in `build_assets.py` and a card in `README.md` | `python scripts/build_assets.py` |
| Change a project number | The sentence in `README.md` and the matching entry in `scripts/data/figures.json` (`value` is what the tile shows, `text` is the README phrase that states it) | `python scripts/build_assets.py`, then `python scripts/check_readme.py`, which fails if a tile shows a number the text does not state |
| Refresh the activity graphic now | none | `python scripts/update_activity.py`, or run the workflow by hand |

Edit the generators, never the generated SVG. A rebuild overwrites hand edits.

## Activity automation

`activity.yml` runs every day at 06:17 KST and can also be started from the Actions tab.

1. It reads the contribution calendar through the GraphQL API with the built-in `GITHUB_TOKEN`. No personal token is stored. If the API call fails, it falls back to the public calendar that the profile page itself renders.
2. It redraws `assets/activity/skyline-{light,dark}.svg` and saves `contributions.json`, but only when the graphic would change. A run that would change nothing but the date leaves the files alone.
3. It runs `check_readme.py` and commits as `github-actions[bot]` only when files changed. Bot commits do not count as profile contributions.

Private contributions appear only if *Include private contributions on my profile* is enabled in GitHub settings.

GitHub can disable scheduled workflows in a public repository after 60 days without activity. If the graphic stops updating, re-enable the workflow in the Actions tab and run it once.

## Data provenance

| File | Source | Status |
| --- | --- | --- |
| `assets/activity/contributions.json` | GitHub contribution calendar | Live data |
| `assets/projects/development-lab-screen.png` | v0.45.1 candidate, captured by the project's hosted Windows Server 2025 check on a synthetic experiment | Actual screen |
| `assets/projects/development-lab-ledger.png` | v0.43.0 smoke test, PF interest-reserve ledger of a synthetic project | Actual screen |

Project figures in the README were checked on 6 Dec 2026 against the project records. The date beside a test count in the README is the day that count was last re-run locally. Update this date when a figure changes.

## Before publishing

1. To add the hero banner, save the approved original unchanged as `assets/banner/banner.png` and replace the masthead `<picture>` inside the `<h1>` at the top of `README.md` with `<img src="assets/banner/banner.png" width="100%" alt="…" />`. `check_readme.py` fails when README points to a missing image.
2. `python scripts/build_assets.py`
3. `python scripts/update_activity.py`
4. `python scripts/check_readme.py --online`
5. Review the page in GitHub light and dark themes on desktop and on a phone.
6. Confirm that no private repository is linked and that no internal company material, personal identifier or local path is included.

GitHub caches images briefly. After a push, a hard refresh may be needed before new graphics appear.

# Changelog

All notable changes to Docs Quest are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html). While the major version is 0, minor releases may change behaviour and saved-data details.

## [Unreleased]

## [0.3.0] - 2026-12-18

### Added
- **Scannable QR code on the Share Card** (`SCAN TO JOIN`), generated offline in pure JS (ISO/IEC 18004, Versions 1–6) and pointing to the live GitHub Pages URL.
- **GitHub Docs** button under **Menu → Help** linking directly to the repository documentation.
- Dedicated `DEVELOPMENT.md` for local server setup, n8n data rebuild pipeline, art scripts, and GitHub Pages self-hosting.
- Mobile portrait preview screenshots (`assets/preview-mobile-*.jpg`) showcased in `README.md`.

### Changed
- Page `<title>` now displays `Docs Quest Map vX.Y.Z — 16-Bit RPG Overworld for Learning Any Docs Site` and stays in sync via `scripts/set_version.py`.
- Focused `README.md` on the live GitHub Pages app (`https://ranggakd.github.io/docs-quest-map/`), with updated Share Card preview and cleaner multi-line bullet formatting.

## [0.2.0] - 2026-12-18

### Added
- **Real left-facing hero views.** The hero is asymmetric, so mirroring showed the same side of him in both directions. The side, front three-quarter and back three-quarter views now each have a drawn left-facing version (24 new sprites). The white streak stays on his left side, the jade sash keeps its direction, and the black pauldron stays on his right shoulder.
- **Next** button (➡️) on a page, beside **Previous** and **Next Unseen**. **Next Unseen** now uses ⏩ everywhere. Keyboard: **N** next, **P** previous, **U** next unseen (the Controls dialog lists them).

### Changed
- The hero sheet (export and import) is now **eight views** wide, 256×144 px (any exact multiple still works). Sheets from 0.1.0 (five views, 160×144) still import, and their left-facing views are mirrored. Hero sheets made with 0.2.0 or later do not import into 0.1.0.
- The white streak moved to his left side in the back and back three-quarter views, and facing right the side view only shows where the streak starts. Pure front and back views are never mirrored.
- `scripts/hero_gen.py` builds eight views (`LEFT`, `patch_left()`); `assets/hero-*.png` now has 24 files.
- Share card footer now includes the app version beside the game name (`DOCS QUEST MAP vX.Y.Z`) and auto-fits the GitHub Pages URL so they never overlap.
- Updated README preview screenshots to showcase dusk overworld, night mode with rowboat, refreshed Worlds dialog, and the share card.

## [0.1.0] - 2026-12-18

First tagged release.

### Added
- 16-bit Mode 7 overworld for any docs site: eight-direction movement, Q/E camera turn, mobile thumbstick, compass and minimap.
- Skill-tree world layout, landmark colour variants, and a rowboat with spray when the hero walks into the sea.
- n8n docs world (parsed from `llms.txt` and the sitemap, no LLM), plus sitemap import for your own worlds.
- Day and night: the sky follows the real clock through eight phases, with Auto, Day and Night modes. The sun rises in the east and sets in the west, and at night there are stars, torches, window glow and fireflies.
- Synthesised sound with three toggles (effects, ambience, music). Ambience crossfades between land and sea. The music is an original pentatonic loop.
- Title screen, icon set and web manifest.
- Hero sprite import and export, a 1200x630 progress share card, backup and restore, and a Controls modal.
- Version shown on the title screen and in the menu. Backups record the app version (`ver`).

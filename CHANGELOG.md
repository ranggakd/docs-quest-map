# Changelog

All notable changes to Docs Quest are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html). While the major version is 0, minor releases may change behaviour and saved-data details.

## [Unreleased]

## [0.5.1] - 2026-12-19

### Changed
- **Green primary buttons.** Main action buttons (Import Sitemap, Create World, Press Start, Choose Files, Open Page, the selected tab) are now a mid green with white text and a dark-green drop shadow instead of red. On the blue panels the old red was 2.2:1 against the lighter blue; the green is 2.7:1 there and 4.7:1 against the darker blue, and each button also keeps its dark pixel outline. The drop shadow is what keeps the white text legible. Red stays for destructive and progress cues (Reset Progress, the navigation underline, quest bars).
- The **import group** (Import Sitemap and the two generator links) now uses one consistent layout: Import Sitemap on its own full-width row, and the two generator buttons below it in equal columns with the same height and font size. The same two buttons in the Import window match.
- Disabled buttons look grey instead of a muddy teal.
- Active and progress accents are green too: the underline under the current top tab, the region progress bars, the current-page marker in the quest tree, the nearby-region label on the map, the on-screen joystick knob, and the selected option on the Share card. Red is kept for Reset Progress, the compass north mark and the minimap arrow.
- The **Walk** button on each region row uses a running figure (🏃) instead of a compass. The compass stays on **Travel** in Worlds.
- The on-screen **door button** (enter a region) is green like the others, and its door icon is centred vertically.

### Fixed
- The three **sound icons** in Menu are centred in their buttons.

## [0.5.0] - 2026-12-19

### Added
- **Gamelan and angklung study music**: a new original 2-minute loop in the five-note slendro scale, led by soft angklung over saron, gender, kenong and gong, with a quiet pad, a faint bamboo flute and a hushed beat. About 66 BPM by day and 60 at night, with vinyl crackle, tape wobble and echo. All sounds are synthesised, with no samples.
- **Sitemap generator links**: **Worlds** and the **Import** window now show two buttons, **🕸️ XML-Sitemaps** and **🔎 Ahrefs Generator**, which open a free online generator in a new tab, plus a short hint about their free limits. Use them to prepare a sitemap, then import the file.

### Changed
- The music is no longer the F-major pulse and strings loop from 0.4.0, which is replaced. Loudness is about the same (music and ambience together near −38 dB RMS).
- `README.md` and `DEVELOPMENT.md` describe the new music, its tuning and how to edit it, and the generator buttons.

### Removed
- The reference-MIDI check notes for the earlier brief, which no longer apply: nothing in the music is based on an existing song.

## [0.4.0] - 2026-12-19

### Added
- **New background music**: an original lo-fi, SNES-style loop, 32 bars at about 76 BPM (70 at night). It has a pulse-wave lead with gentle vibrato, warm string pads, a triangle bass, soft retro drums and an arpeggio, with vinyl crackle, tape wobble and saturation, and a tempo-synced echo. At night the drums thin out and bell notes appear. The melody is written from scratch (the mood of classic Indonesian folk songs was the only inspiration) and was checked against reference MIDI files so it does not reuse any phrase.
- Browser-free **preview screenshot** of the game in `README.md`, right after the flow diagram.
- `DEVELOPMENT.md`: **where the art, sound and data come from** (pxcli-mcp, Pillow and code-drawn sprites, synthesised audio, data and font sources) and **how to edit the music**.

### Changed
- The music replaces the short pentatonic loop. Overall loudness is about the same as before (music and ambience together peak near 0.06 of full scale), and it still fades in slowly.
- `README.md` Sound section describes the new music, and the Day and night bullet no longer mentions the hero lantern halo, which was removed from night mode.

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

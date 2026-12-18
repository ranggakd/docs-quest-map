# Changelog

All notable changes to Docs Quest are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and the project follows [Semantic Versioning](https://semver.org/spec/v2.0.0.html). While the major version is 0, minor releases may change behaviour and saved-data details.

## [Unreleased]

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

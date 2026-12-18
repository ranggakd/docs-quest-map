# Docs quest map

A 16-bit role-playing-game overworld for learning a documentation site page by page. It ships with the n8n docs and can turn any other site's sitemap into a world of its own.

- **World map.** A tilted, Mode 7-style overworld you walk in eight directions with WASD/arrow keys or the on-screen thumbstick (A and D step sideways), turn the camera with Q/E, the ↶ ↷ buttons or a sideways swipe, and tap the compass to face north. Each docs section is a landmark; tap one, its label or a spot on the minimap to travel there.
- **Skill trees.** Enter a landmark to see its pages as a tree. Mark each page Learned, Skimmed, Reference, Later or Skipped (or leave it Unseen). Fog lifts from a region as you chart it.
- **Progress.** XP and a level that carry across every world, a quest log (next up, most linked, later, recent), search, a journal per page, and undo.
- **Any sitemap.** Worlds → Import takes a `sitemap.xml` (or `.xml.gz`), an `llms.txt`, a plain list of URLs, or a world exported from here. Updating a world from a newer sitemap keeps your progress and marks new pages as New.
- **Export.** Writes a standard sitemap with extra `q:` tags (title, region, parent, status, note) in its own namespace, so other sitemap tools ignore them and this page can import it back with your progress. The download is a `.zip` holding `sitemap.xml`, because the artifact host does not allow `.xml` downloads.

## Layout

| Path | What it is |
|---|---|
| `site/index.html` | The whole page: markup, styles, sprite drawing, the Mode 7 renderer, sitemap parsing, sync. |
| `site/data.json` | The n8n docs world: 1,468 pages, their tree, short descriptions, reading times and 7,024 page-to-page links. |
| `scripts/` | Rebuilds `data.json` from the live docs (`make data`). |
| `assets/` | Pixel-art sources: `sprites.json` (the 9 landmark sprites and the hero's rows and palettes), their PNG renders (`lm-*.png`, `hero-*.png`), the 9-slice buttons `btn.png` / `btn-down.png` and the starfield `bg-tile.png`. PNGs are drawn through the [pxcli-mcp](https://github.com/adrianoamaral/pixel-mcp) pixel-art MCP server (`npm install && npm run draw`). |
| `scripts/make_sprites.mjs` | Draws the landmarks with a small shading toolkit and writes `assets/sprites.json` (`node scripts/make_sprites.mjs`). Edit this to restyle a landmark. |
| `scripts/hero_gen.py` and `scripts/hero_views.mjs` | The hero: 5 views by 3 walk frames at 32 by 48 pixels. `hero_gen.py` builds every frame from small shapes plus hand-placed pixels and writes `hero_views.mjs` and the 15 `assets/hero-*.png` renders (`python3 scripts/hero_gen.py`, Pillow for the PNGs). Run `node scripts/make_sprites.mjs` and `make assets` afterwards to embed it. |
| `scripts/embed_assets.py` | Inlines the button/background PNGs (as data URIs) and `sprites.json` into `site/index.html`, so the page stays one self-contained file (`make assets`). |
| `test/` | Playwright checks that take screenshots on phone and desktop sizes (`make test` with `make serve` running). |

## How the n8n data is built

1. `fetch_n8n.py` reads every sub-sitemap of `docs.n8n.io/sitemap.xml` and downloads the full docs corpus (`llms-full.txt` and its parts).
2. `tree.py` walks `llms.txt` and the nested indexes it links to, which give the docs' own navigation tree and titles, and checks them against the sitemap.
3. `links.py` splits the corpus into pages and extracts links between docs pages (the content links, not the navigation, so you see real "this page builds on that page" paths).
4. `build_data.py` assigns pages to the nine regions, trims boilerplate descriptions, estimates reading time and writes the compact `data.json`.

## Saving

When the page runs as a Claude artifact, progress is saved to your own private space in the artifact's database, so it follows you between devices. Elsewhere it is kept in the browser's local storage only.

## How the map is laid out

The regions of a site (its top-level sections) are put in learning order, then grown into a skill tree: the start sits at the bottom and each region hangs off an earlier one, so branches fork, rejoin and climb. `layoutTree()` in `site/index.html` places each layer with a seeded random generator keyed on the site's id, so a given site always gets the same map and saved positions stay valid, while different sites get different trees. Regions are kept at least 165 units apart in a 768 x 768 world and roads are raised into land bridges so every branch can be walked.

## Landmark styles for other sites

There are 9 landmark shapes. Built-in n8n keeps its original colours; every imported site gets its own look: each region's roof hue is spread around the colour wheel from a seed based on the site id, the walls share one of six stone tones, and the region names are generated (for example "Cinder Hamlet", "Umber Smithy"). Colours are applied at runtime from the `roles` table in `assets/sprites.json`, so adding a shape means one more entry in `scripts/make_sprites.mjs`, not a new set of colour variants. Map labels are capped at 14 characters; the full name shows on hover, in the "Enter" prompt and in the region list.

## Sound

Two separate toggles in the menu: **Sound effects** (the little chiptune blips) and **Ambience** (soft wind, waves and an occasional bird). Both are synthesised live with the Web Audio API, so there are no audio files to load. Ambience waits for your first tap or key press (browsers require that), pauses when the tab is hidden, and is remembered per device.

## Make your own hero

Menu, then **Hero sprite…** exports every pose as one transparent PNG, `hero-sheet.png`, and imports an edited one back. The hero is saved in your browser, so it stays on that device, and you can pass the PNG to someone else to use.

| | back | back 3/4 | side | front 3/4 | front |
|---|---|---|---|---|---|
| row 1 | standing | | | | |
| row 2 | step | | | | |
| row 3 | step | | | | |

- Columns left to right: back, back three-quarter, side, front three-quarter, front. Rows top to bottom: standing, step, step.
- Each cell is 32 by 48 pixels, so the sheet is 160 by 144. An exact multiple (for example 640 by 576, handy when your editor is zoomed) also works. A sheet from the first, 16 by 24 version of the hero (80 by 72) is still accepted and is doubled in size.
- The side and three-quarter views face right. Walking left mirrors them, so you only draw five views.
- Pixels that are at least half opaque count as drawn; the rest are transparent. The background must be transparent, and every cell needs some pixels in it.
- Feet go on the bottom row of each cell. The walk cycle plays standing, step, standing, step.
- **Reset to default** brings the original hero back.

## Share your progress

Menu, then **Share my journey…** draws a 1200 by 630 PNG card (the size LinkedIn and most social sites show best) with the site name, your level and XP, how much is charted, the status counts, your hero, and the overworld with each region's progress. **Show my name** can be switched off. Download it, copy it, or use the share sheet on a phone. On GitHub Pages the card also carries the site's address.

## The default hero

An original character, drawn at 32 by 48 so the face and body can show some expression: long black hair swept back off the forehead with a white streak, tied at the nape with a jade band into a ponytail that sways as he walks, green eyes, a black-and-white goatee (mustache joined around the mouth to a pointed chin beard), a violet coat with a jade sash, a black pauldron, a white collar and cuffs, and black boots. To change him, edit `scripts/hero_gen.py` (colours are in `PAL`, hair shape in the `FH`/`BH`/`SHH` tables, the white streak in `STREAKS`, the ponytail and jade tie in `tail()`, the face in `head_front` and its siblings), re-run it, then rebuild.


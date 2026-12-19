# Local Development & Self-Hosting

This guide covers running **Docs Quest Map** locally, rebuilding the built-in n8n dataset, customizing pixel-art assets, running tests, and hosting your own copy on GitHub Pages.

For playing the live app or importing any docs site's sitemap, see [README.md](README.md) or launch **[https://ranggakd.github.io/docs-quest-map/](https://ranggakd.github.io/docs-quest-map/)**.

---

## Run locally

The app is **100% static** (`site/index.html` + `site/data.json`), but it **must be served over HTTP** because the page loads `data.json` with `fetch()` (opening `site/index.html` directly via `file://` is blocked by **browser CORS**).

```bash
make serve
```

Then open **http://localhost:8765** in your browser. The built-in **n8n Docs** world (**1,468 pages**) loads automatically.

---

## Host your own copy on GitHub Pages

Because the publishable files live in `site/` (`site/index.html`, `site/data.json`, icons, and `manifest.webmanifest`) and GitHub Pages' **"Deploy from a branch"** only supports `/` or `/docs`, this repo deploys `site/` via **GitHub Actions** ([`.github/workflows/pages.yml`](.github/workflows/pages.yml)):

1. Fork or push this repo to **`main`**.
2. In your GitHub repo, open **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
3. Wait for the **Deploy to GitHub Pages** workflow in the **Actions** tab to finish — your copy will be live at **`https://<username>.github.io/<repo>/`**.
4. The **Share my journey** card automatically detects any `*.github.io` host and updates both the footer URL and the **embedded QR code** to point to your own deployment.

---

## Built-in n8n world vs. importing `docs.n8n.io`

The built-in **n8n Docs** world (`site/data.json`, **1,468 pages**) is richer than importing n8n's top-level `llms.txt` alone (**~500 pages**) because `make data` runs the full **four-stage pipeline**:

1. **`scripts/fetch_n8n.py`**
   Reads every sub-sitemap of `docs.n8n.io/sitemap.xml` and downloads the **full docs corpus** (`llms-full.txt` and all of its parts).
2. **`scripts/tree.py`**
   Recursively walks `https://docs.n8n.io/llms.txt` **and every nested `...llms.txt` sub-index it links to** (including all Nodes / Integrations / Credentials pages), producing the full **1,468-page navigation tree and titles**, cross-checked against the sitemap.
3. **`scripts/links.py`**
   Splits the corpus into pages and extracts **content-only cross-links** between docs pages (ignoring navigation chrome, revealing real "this page builds on that page" paths) plus **word counts for reading times**.
4. **`scripts/build_data.py`**
   Assigns pages to n8n's **nine custom regions**, trims boilerplate descriptions, estimates reading time, and writes the compact **`site/data.json`**.

To refresh `site/data.json` from the live n8n docs:

```bash
make data
```

---

## Repository layout

| Path | What it is |
|---|---|
| `site/index.html` | **The whole app**: markup, styles, sprite drawing, Mode 7 renderer, sitemap parser, QR encoder, Web Audio synth, and sync. |
| `site/favicon.ico`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`, `manifest.webmanifest` | **App icon set**: hero portrait on a violet-to-jade tile. The page also embeds the 32 px icon so single-file builds have a favicon too. |
| `site/data.json` | **Built-in n8n docs world**: **1,468 pages**, navigation tree, short descriptions, reading times, and **7,024 page-to-page links**. |
| `scripts/` | Rebuilds `site/data.json` from the live n8n docs (`make data`). |
| `assets/` | **Pixel-art sources** (`sprites.json`, `lm-*.png`, `hero-*.png`, `boat-*.png`, `btn.png`, `btn-down.png`, `bg-tile.png`, `banner.png`, `logo.png`, `title-bg.png`, `icon.png`) and **README preview screenshots** (`preview-*.png`). |
| `scripts/make_sprites.mjs` | Draws the **landmarks** with a small shading toolkit and writes `assets/sprites.json` (`node scripts/make_sprites.mjs`). Edit this to restyle a landmark. |
| `scripts/hero_gen.py` and `scripts/hero_views.mjs` | **The hero**: **8 views × 3 walk frames** at **32 × 48 px** (five facing right or front/back, plus three facing left). `hero_gen.py` writes `hero_views.mjs` and the 24 `assets/hero-*.png` renders (`python3 scripts/hero_gen.py`, requires Pillow). Run `node scripts/make_sprites.mjs && make assets` afterwards to embed. |
| `scripts/boat_gen.py` | Draws the **rowboat** at each heading with 2:1 isometric tilt in two layers (hull + near rim drawn after the hero). Writes `assets/boat-*.png` and embeds the rows into `site/index.html` between `BOAT` markers (`python3 -I scripts/boat_gen.py`). |
| `scripts/make_brand.py` | Draws the **brand art** with Pillow (no fonts or external assets): **icon**, **DOCS QUEST** wordmark (`assets/logo.png`), **title backdrop** (`assets/title-bg.png`), and **README banner** (`assets/banner.png`, 1280 × 640). Writes icon files into `site/` and embeds logo, backdrop, and favicon into `site/index.html` (`python3 -I scripts/make_brand.py`). |
| `scripts/embed_assets.py` | Inlines UI PNGs (as data URIs) and `sprites.json` into `site/index.html` so the page stays **one self-contained file** (`make assets`). |
| `scripts/set_version.py` | Copies `version` from `package.json` into `site/index.html` (`VERSION`, `<title>`, and `#tver` on the title screen). |
| `.github/workflows/pages.yml` | **GitHub Pages workflow** deploying `site/` on pushes to `main`. |
| `test/` | **Playwright checks** (`make test` with `make serve` running) and **sample sitemaps** (`test/samples/`) for testing import and update flows. |
| `CHANGELOG.md` | Release history in [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format. |

---

## Architecture & art internals

### How the map is laid out

The **regions** of a site (its top-level sections) are ordered for learning and grown into a **skill tree**: the start sits at the bottom and each region hangs off an earlier one, so branches **fork, rejoin, and climb**. `layoutTree()` in `site/index.html` places each layer using a **seeded random generator** keyed on the site's ID, so a given site **always gets the same map** (keeping saved positions valid) while different sites get unique trees. Regions are spaced at least **165 units apart** in a **768 × 768 world**, with roads raised into **walkable land bridges**.

### Landmark styles for other sites

There are **9 landmark shapes**. Built-in n8n keeps its original colours; every imported site gets its **own generated look** — each region's **roof hue** is spread around the colour wheel from a seed based on the site ID, walls share one of **six stone tones**, and **region names are procedurally generated** (e.g. *"Cinder Hamlet"*, *"Umber Smithy"*). Colours apply at runtime from the `roles` table in `assets/sprites.json`, so adding a shape only takes one entry in `scripts/make_sprites.mjs`. Map labels cap at **14 characters** (full names appear on hover, in the **Enter** prompt, and in the region list).

### The default hero

An original **32 × 48** pixel-art character with expressive face details: long black hair swept back with a **white streak**, tied at the nape with a **jade band** into a swaying ponytail, green eyes, a black-and-white goatee, a **violet coat with a jade sash**, a black pauldron, white collar and cuffs, and black boots. To customize the built-in default, edit `scripts/hero_gen.py` (colours in `PAL`, hair in `FH`/`BH`/`SHH`, white streak in `STREAKS`, ponytail in `tail()`, face in `head_front` and siblings; left-facing views are built by `LEFT` and `patch_left()`), re-run it, then rebuild with `node scripts/make_sprites.mjs && make assets`.

---

## Where the art, sound and data come from

Everything in `site/index.html` is original to this project or generated by the scripts in `scripts/`. Nothing is copied from another game, sprite sheet or recording.

### Pixel art

| Asset | How it is made |
|---|---|
| **Landmarks** (`assets/lm-*.png`, `assets/sprites.json`) | Drawn **in code** by `scripts/make_sprites.mjs`, a small JavaScript shading toolkit (palettes, outline, light and shade helpers) that writes 32 × 32 sprites into `sprites.json`. |
| **UI pieces** (`btn.png`, `btn-down.png`, `bg-tile.png`) | Drawn by `scripts/draw_assets.mjs`, which drives the [`pxcli-mcp`](https://www.npmjs.com/package/pxcli-mcp) pixel-art MCP server over stdio (`npm install`, then `node scripts/draw_assets.mjs`). `pxcli-mcp` and `@modelcontextprotocol/sdk` are the only dev dependencies. |
| **Hero** (`assets/hero-*.png`) | Drawn by `scripts/hero_gen.py` with Pillow from small shapes plus hand-placed pixels, at 32 × 48. The design (hair, goatee, palette, 3/4 face alignment, eyebrows) was art-directed by the project owner over many iterations; every pixel is original. |
| **Rowboat** (`assets/boat-*.png`) | Drawn by `scripts/boat_gen.py` as a small 3D hull projected with the old **2:1 isometric** pixel-art step, one drawing per heading. |
| **Brand art** (icon, wordmark, title backdrop, README banner) | Drawn pixel by pixel with Pillow by `scripts/make_brand.py`; no fonts or outside images. |
| **Overworld terrain, sky, sun, moon, torches, fireflies** | Rendered live by the Mode 7 canvas renderer in `site/index.html`. |

[SpriteCook](https://www.spritecook.ai) was tried first for sprite generation, but its MCP server never connected in the build session, so **no asset in this repository comes from SpriteCook**.

### Sound and music

All audio is **synthesised live with the Web Audio API**; there are **no audio files** and no samples.

- **Sound effects and ambience** (wind, waves, leaves, birds, crickets): oscillators and filtered noise in the *sound* section of `site/index.html`.
- **Music** is an **original composition** written for this game, in the block between `/*MUSIC:begin*/` and `/*MUSIC:end*/`. The brief was a peaceful, lo-fi, 16-bit **study** loop led by **Indonesian gamelan and angklung**, with other instruments kept soft and few. It uses **no existing melody**. Every sound is synthesised, and none is sampled:
  - **Tuning**: a five-note **slendro** scale, `SLN(i) = 233.08 * 2^(i/5)`, so each step is an equal 240 cents. Numbers 1, 2, 3, 5, 6 are the five degrees, and a trailing `'` raises one octave.
  - **Metallophones** (saron, gender, bonang, kenong, kempul, gong) are sine partials with a different ring time per partial, from the `MET` table.
  - **Angklung** is a triangle plus a quiet octave sine with a fast shaken flutter and a faint rattle. The **suling** (bamboo flute) is a soft sine and triangle with breath noise and vibrato. The **pad** is two detuned saws, and the percussion is a soft "dung" and a bamboo "tak".
  - **Lo-fi chain**: tape saturation, wow and flutter, a tempo-synced echo, a gentle low-pass, and a vinyl crackle loop.
- **Structure**: a beat is 4 sixteenth-note steps, a **gongan** (one cycle ending on the big gong) is 16 beats, and the loop is 8 gongans. Four different gongans are played twice, first as a sparse pass and then as a fuller one that adds the second angklung voice, the flute and the dung.

### Data and fonts

- **n8n Docs world** (`site/data.json`): page titles, URLs, short descriptions and link structure built from the public `docs.n8n.io` sitemap and `llms.txt` by `make data` (no LLM involved). The documentation text itself belongs to its authors; the app only links to it.
- **Fonts**: [Press Start 2P](https://fonts.google.com/specimen/Press+Start+2P) and [DotGothic16](https://fonts.google.com/specimen/DotGothic16), loaded from Google Fonts (SIL Open Font License). The **share card** and **QR code** are generated offline in the page (the QR encoder is written in plain JavaScript, ISO/IEC 18004 versions 1 to 6).

---

## Editing the music

Everything lives in one block of `site/index.html`, between `/*MUSIC:begin*/` and `/*MUSIC:end*/`:

| Name | What it controls |
|---|---|
| `SLN()` | The **slendro tuning**. Change the base frequency (`233.08`) to transpose the whole piece. |
| `BAL` | The **balungan**, the skeleton tune: four gongans of 16 numbers, one per beat. The saron plays it, and the pad and gong follow its last note. |
| `MEL` | The **angklung melody**: four gongans, each a list of `beat:length` pairs written with the same numbers. |
| `MET` | The **metallophone timbres**: a ratio, a loudness and a ring time for each partial. |
| `muMet`, `muAng`, `muSul`, `muPad`, `muDung` | The **voices**: gamelan metal, angklung, flute, pad and soft drum. |
| `musStep()` | The **arrangement**: which instrument plays on which beat, what changes in the full pass and what drops out at night. |
| `musTick()` | The **tempo**: `66` BPM by day, `60` at night. |
| `musOn()` | The **lo-fi chain** and the master volume (`setTargetAtTime(.34, …)`). |

After editing, reload the page with **Menu → Sound → 🎵** on. Keep the master volume low: music and ambience together peak at about **0.09 of full scale** (roughly **−38 dB RMS**), so a change that sounds fine on headphones is not too loud on a phone.

---|---|
| `MELB` | The **melody**: 32 bars, one string per bar, written as `pitch:steps` (16 steps a bar, so `4` is a quarter note). Pitches use note names such as `a4`, `bb4`, `f#5`. |
| `CHT` and `CHD` | The **chord for each bar** (two chords in a bar are comma-separated) and each chord's bass note and pad notes (MIDI numbers). |
| `musStep()` | The **arrangement**: which voices play in which section (bars 1–8, 9–16, 17–24, 25–32), the drum pattern, the arpeggio, and the thinner night version. |
| `musTick()` | The **tempo**: `76` BPM by day, `70` at night. |
| `musOn()` | The **lo-fi chain**: tape saturation, wow and flutter, echo, vinyl crackle, and the master volume (`setTargetAtTime(.3, …)`). |

After editing, reload the page with **Menu → Sound → 🎵** on. Keep the master volume low: music and ambience together peak at about **0.06 of full scale** (roughly **−38 dB RMS**), so a change that sounds fine on headphones is not too loud on a phone.

---

## Testing

With `make serve` running in one terminal, run the Playwright screenshot/smoke checks in another:

```bash
make test
```

---

## Versioning & releases

Docs Quest uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html) (`MAJOR.MINOR.PATCH`). It is currently **0.x**, so minor releases may still change behaviour. `package.json` is the single source of truth; the version shows in the page **`<title>`**, on the **title screen** (bottom right), in the **menu** footer, on every **share card** (`DOCS QUEST MAP vX.Y.Z`), and in every **backup** (`ver`).

```bash
# 1. Add your notes under [Unreleased] in CHANGELOG.md, then move them under the new version
# 2. Bump, sync site/index.html, commit, and tag in one go:
npm version minor          # or patch / major; add --no-git-tag-version to skip the commit and tag
git push origin main --follow-tags
```

- **Patch (`0.x.Y`)**
  Bug fixes, docs, and small visual polish.
- **Minor (`0.X.0`)**
  New features or backwards-compatible enhancements.
- **Major (`X.0.0`)**
  Changes that break saved data or sitemap imports.

Without npm, edit `version` in `package.json` and run `python3 -I scripts/set_version.py`.

# Docs Quest Map

<p align="center"><img src="assets/banner.png" alt="Docs Quest: a pixel-art island of landmarks at night, with the hero seen from behind" width="720"></p>

Turn flat, sprawling documentation into a **16-bit RPG overworld** designed to be **traversed as a guided learning path** — section by section, page by page. Instead of getting lost in endless sidebars, every docs topic becomes a **landmark and skill tree** with fog-of-war charting, XP, and clear next steps. Ships with the **n8n docs built in** and transforms any other site's **sitemap**, `llms.txt`, or **URL list** into an interactive pixel-art world of its own.

```mermaid
flowchart LR
    A["Any Docs Site"] -->|"extract"| B["Sitemap / llms.txt"]
    B -->|"import"| C["Visual Docs Quest Map"]
    C -->|"traverse & chart"| D["Guided Learning Path"]
    D -.->|"export / update"| B
```

| Overworld & skill tree (dusk) | Night mode & rowboat on water |
|:---:|:---:|
| ![Docs quest map overworld and Hearth Village skill tree](assets/preview-overworld.png) | ![Night mode with flickering torches, fireflies, and rowboat on water](assets/preview-night-boat.png) |

- **Title screen.** The page opens on a **dusk scene** (twinkling stars, moon glow, fireflies, your hero from behind) with a pixel-art **Docs Quest** logo. Press **Enter**, **Space**, or tap to start; the button reads **Continue** once you have progress. **Skip this screen next time** is remembered per device, and **Menu → Title screen** brings it back.
- **Day and night.** The sky follows your **real clock** through eight phases (late night, dawn, morning, noon, afternoon, evening, dusk, night), blending colour smoothly between them. **Menu → Time** has **Auto Time**, **Day Mode** and **Night Mode**. At night the stars come out, windows glow, every landmark gets a pair of flickering torches, the hero carries a small lantern halo, and fireflies drift over the land. It costs one cheap full-canvas tint pass plus a few additive sprites.
- **Boat on water.** Walk into the sea and the hero steps into a rowboat. It has its own drawing for each of the five views (mirrored for left), drawn with 2:1 isometric steps, a foam ring and ripples under it, and spray from the bow while you move.
- **World map.** A tilted, **Mode 7-style overworld** you walk in eight directions with **WASD / arrow keys** or the **on-screen thumbstick** (**A** and **D** step sideways), turn the camera with **Q / E**, the **↶ ↷ buttons**, or a **sideways swipe**, and tap the **compass** to face north. Each docs section is a **landmark** — tap one, its label, or a spot on the **minimap** to travel there.
- **Skill trees.** Enter a landmark to view its pages as a **tree**. Mark each page **Learned**, **Skimmed**, **Reference**, **Later**, or **Skipped** (or leave it **Unseen**). **Fog lifts** from a region as you chart it.
- **Progress.** **XP and a level** that carry across every world, a **quest log** (next up, most linked, later, recent), **search**, a **journal per page**, and **undo**.
- **Any sitemap.** **Worlds → Import** takes a `sitemap.xml` (or `.xml.gz`), an `llms.txt`, a **plain list of URLs**, or a world exported from here (`.zip`). **Updating a world** from a newer sitemap **keeps your progress** and marks new pages as `New`.
- **Export.** Writes a **standard sitemap** with extra `q:` tags (title, region, parent, status, note) in its own namespace, so other sitemap tools ignore them and this page can **import it back with your progress**.

---

## Quick start (run locally)

The app is **100% static** (`site/index.html` + `site/data.json`), but it **must be served over HTTP** because the page loads `data.json` with `fetch()` (opening `site/index.html` directly via `file://` is blocked by **browser CORS**).

```bash
make serve
```

Then open **http://localhost:8765** in your browser. The built-in **n8n Docs** world (**1,468 pages**) loads automatically.

---

## Step-by-step: Turn any docs site into a visual world map

The app runs **100% client-side** in your browser and **does not fetch remote URLs directly** (due to browser CORS). To turn a site into a world: **extract** its sitemap/index locally, **import** it into the app, and let Docs quest map **generate the overworld**.

### Step 1: Extract the site's sitemap or `llms.txt`

Pick whichever format the docs site publishes:

- **Single `sitemap.xml`** *(most docs sites)*:
  ```bash
  curl -fsSL https://example.com/sitemap.xml -o /tmp/sitemap.xml
  ```

- **Split sitemap index** *(`<sitemapindex>` pointing to multiple sub-sitemaps, like `docs.n8n.io/sitemap.xml`)*:
  ```bash
  mkdir -p /tmp/sitemaps
  curl -fsSL https://docs.n8n.io/sitemap.xml \
    | grep -oE 'https://[^<]+' \
    | xargs -n1 -I{} sh -c 'curl -fsSL "$1" -o "/tmp/sitemaps/$(basename "$1")"' _ {}
  ```
  *(If you upload a `<sitemapindex>` file on its own, the importer **lists the sub-sitemap links** for you to download and add together.)*

- **`llms.txt`** *(gives **cleaner titles and descriptions** than raw XML URLs)*:
  ```bash
  curl -fsSL https://example.com/llms.txt -o /tmp/llms.txt
  ```
  > **Note on nested `llms.txt` files:** Large sites like `docs.n8n.io` split their `llms.txt` across **nested sub-indexes** (e.g. for integrations/nodes). Downloading only the top-level `llms.txt` captures **only its direct links** (~500 pages for n8n); download **all sub-sitemaps** above (or run `make data` for n8n) for the **full catalog**.

- **Plain URL list:** Skip downloading files and paste a **plain list of page URLs** (one `https://...` URL per line) directly into the importer.

### Step 2: Import into Docs quest map

1. Open the app (**http://localhost:8765**) and click **Worlds** in the top bar.
2. Click **Import a sitemap as a new world**.
3. Either:
   - Click **Files** and select your downloaded file(s) — `.xml`, `.xml.gz`, `.txt`, `.md`, or an exported `.zip`. If a site splits its sitemap across multiple `.xml` files, **select all of them at once**.
   - Or paste **XML** (`<urlset>…</urlset>`), **`llms.txt` contents**, or **one page URL per line** into **Or paste it here**.
4. Review the **live preview** (total pages and auto-grouped regions), enter a **World name**, and click **Create world**.

<p align="center"><img src="assets/preview-worlds.png" alt="Worlds dialog showing built-in n8n docs and an imported docs.n8n.io world" width="720"></p>

### Step 3: Explore, track progress, update, and export

- **Generated visual world:** Automatically arranges top-level sections into a **seeded skill-tree overworld**, raises **walkable land bridges** between regions, assigns each landmark a **unique roof/stone palette**, and covers uncharted regions in **fog**.
- **Chart pages:** Walk or click a landmark → click **Enter** → mark pages as **Learned**, **Skimmed**, **Reference**, **Later**, or **Skipped**, and jot notes in each page's **journal**. Progress saves automatically to **`localStorage`**.
- **Update later without losing progress:** Download the site's newer sitemap, open **Worlds → Update from sitemap**, and upload it. **Existing progress is preserved** and newly added URLs are flagged **`New`**.
- **Export / back up:** Open **Worlds → Export sitemap** to save your world + progress as a **standard sitemap with `q:` tags**, then re-import on another device with **"Use the statuses saved in the file"** checked.

---

## Host on GitHub Pages

Because the publishable files live in `site/` (`site/index.html` and `site/data.json`) and GitHub Pages' **"Deploy from a branch"** only supports `/` or `/docs`, the cleanest setup (without breaking `Makefile` or `scripts/`) is deploying `site/` via **GitHub Actions**:

1. Add `.github/workflows/pages.yml`:
   ```yaml
   name: Deploy to GitHub Pages
   on:
     push:
       branches: [main]
     workflow_dispatch:
   permissions:
     contents: read
     pages: write
     id-token: write
   concurrency:
     group: pages
     cancel-in-progress: true
   jobs:
     deploy:
       environment:
         name: github-pages
         url: ${{ steps.deployment.outputs.page_url }}
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: actions/configure-pages@v5
         - uses: actions/upload-pages-artifact@v3
           with:
             path: site
         - id: deployment
           uses: actions/deploy-pages@v4
   ```
2. Push to **`main`**.
3. In your GitHub repo, open **Settings → Pages → Build and deployment → Source** and choose **GitHub Actions**.
4. Once the workflow finishes, your site is live at **`https://<username>.github.io/<repo>/`** — and the **Share my journey** card automatically includes your GitHub Pages address.

---

## Built-in n8n world vs. importing `docs.n8n.io`

The built-in **n8n Docs** world (`site/data.json`, **1,468 pages**) is richer than importing n8n's top-level `llms.txt` alone (**~500 pages**) because `make data` runs the full **four-stage pipeline**:

1. **`scripts/fetch_n8n.py`** — reads every sub-sitemap of `docs.n8n.io/sitemap.xml` and downloads the **full docs corpus** (`llms-full.txt` and all of its parts).
2. **`scripts/tree.py`** — recursively walks `https://docs.n8n.io/llms.txt` **and every nested `...llms.txt` sub-index it links to** (including all Nodes / Integrations / Credentials pages), producing the full **1,468-page navigation tree and titles**, cross-checked against the sitemap.
3. **`scripts/links.py`** — splits the corpus into pages and extracts **content-only cross-links** between docs pages (ignoring navigation chrome, revealing real "this page builds on that page" paths) plus **word counts for reading times**.
4. **`scripts/build_data.py`** — assigns pages to n8n's **nine custom regions**, trims boilerplate descriptions, estimates reading time, and writes the compact **`site/data.json`**.

To refresh `site/data.json` from the live n8n docs:

```bash
make data
```

---

## Layout

| Path | What it is |
|---|---|
| `site/index.html` | **The whole app**: markup, styles, sprite drawing, Mode 7 renderer, sitemap parser, Web Audio synth, and sync. |
| `site/favicon.ico`, `icon-192.png`, `icon-512.png`, `apple-touch-icon.png`, `manifest.webmanifest` | The **app icon set**: the hero's portrait on a violet-to-jade tile. The page also embeds the 32 px icon, so the single-file artifact has a favicon too. |
| `site/data.json` | **Built-in n8n docs world**: **1,468 pages**, navigation tree, short descriptions, reading times, and **7,024 page-to-page links**. |
| `scripts/` | Rebuilds `site/data.json` from the live n8n docs (`make data`). |
| `assets/` | **Pixel-art sources** (`sprites.json`, `lm-*.png`, `hero-*.png`, `btn.png`, `btn-down.png`, `bg-tile.png`) and **README preview screenshots** (`preview-*.png`). Sprite PNGs are drawn through the [pxcli-mcp](https://github.com/adrianoamaral/pixel-mcp) pixel-art MCP server (`npm install && npm run draw`). |
| `scripts/make_sprites.mjs` | Draws the **landmarks** with a small shading toolkit and writes `assets/sprites.json` (`node scripts/make_sprites.mjs`). Edit this to restyle a landmark. |
| `scripts/hero_gen.py` and `scripts/hero_views.mjs` | **The hero**: **8 views × 3 walk frames** at **32 × 48 px** (five facing right or front/back, plus three facing left). `hero_gen.py` writes `hero_views.mjs` and the 24 `assets/hero-*.png` renders (`python3 scripts/hero_gen.py`, requires Pillow). Run `node scripts/make_sprites.mjs` and `make assets` afterwards to embed. |
| `scripts/make_brand.py` | Draws the **brand art** with Pillow (no fonts or outside assets): the **icon**, the **DOCS QUEST** wordmark (`assets/logo.png`), the **title backdrop** (`assets/title-bg.png`) and the **README banner** (`assets/banner.png`, 1280 × 640, also the right size for a GitHub social preview). Writes the icon files into `site/` and embeds the logo, backdrop and favicon into `site/index.html` between the `BRAND` and `ICON` markers (`python3 -I scripts/make_brand.py`). |
| `scripts/set_version.py` | Copies the version from `package.json` into `site/index.html`, so the title screen and menu always show the real number. |
| `CHANGELOG.md` | What changed in each release ([Keep a Changelog](https://keepachangelog.com/en/1.1.0/) format). |
| `scripts/boat_gen.py` | Draws the **boat**: a small 3D hull projected at each heading with the 2:1 isometric tilt, in two layers (whole boat, and the near rim drawn after the hero so he stands inside). Writes `assets/boat-*.png` and a contact sheet, and embeds the rows into `site/index.html` between the `BOAT` markers (`python3 -I scripts/boat_gen.py`). |
| `scripts/embed_assets.py` | Inlines UI PNGs (as data URIs) and `sprites.json` into `site/index.html` so the page stays **one self-contained file** (`make assets`). |
| `test/` | **Playwright checks** (`make test` with `make serve` running; they click Start on the title screen first) and **sample sitemaps** (`test/samples/`) for testing import and update flows. |

---

## Versioning

Docs Quest uses [Semantic Versioning](https://semver.org/spec/v2.0.0.html) (`MAJOR.MINOR.PATCH`). It is currently **0.x**, so minor releases may still change behaviour. `package.json` is the single source of truth; the number shows on the **title screen** (bottom right), in the **menu** footer, on every **share card** (`DOCS QUEST MAP vX.Y.Z`), and in every **backup** (`ver`).

```bash
# 1. add your notes under [Unreleased] in CHANGELOG.md, then move them under the new version
# 2. bump, sync the page, commit and tag in one go:
npm version minor          # or patch / major; add --no-git-tag-version to skip the commit and tag
git push --follow-tags
```

Use **patch** for fixes, **minor** for new features, **major** for changes that break saved data or sitemap imports. Without npm, edit `version` in `package.json` and run `python3 -I scripts/set_version.py`.

## Saving

When running as a **Claude artifact**, progress is saved to your private space in the **artifact's database** so it follows you between devices. Elsewhere (**local server** or **GitHub Pages**), progress is stored in browser **`localStorage`**, and you can move it between devices with **Worlds → Export sitemap** or **Menu → Backup**.

## How the map is laid out

The **regions** of a site (its top-level sections) are ordered for learning and grown into a **skill tree**: the start sits at the bottom and each region hangs off an earlier one, so branches **fork, rejoin, and climb**. `layoutTree()` in `site/index.html` places each layer using a **seeded random generator** keyed on the site's ID, so a given site **always gets the same map** (keeping saved positions valid) while different sites get unique trees. Regions are spaced at least **165 units apart** in a **768 × 768 world**, with roads raised into **walkable land bridges**.

## Landmark styles for other sites

There are **9 landmark shapes**. Built-in n8n keeps its original colours; every imported site gets its **own generated look** — each region's **roof hue** is spread around the colour wheel from a seed based on the site ID, walls share one of **six stone tones**, and **region names are procedurally generated** (e.g. *"Cinder Hamlet"*, *"Umber Smithy"*). Colours apply at runtime from the `roles` table in `assets/sprites.json`, so adding a shape only takes one entry in `scripts/make_sprites.mjs`. Map labels cap at **14 characters** (full names appear on hover, in the **Enter** prompt, and in the region list).

## Sound

Three toggles in **Menu → Sound**, shown as icons: 🔊 **sound effects** (chiptune blips), 🌿 **ambience** and 🎵 **music**. All of it is **synthesised live with the Web Audio API**, so there are **zero audio files** to load.

- **Ambience** follows where you stand: on land it is a faint breath of air, leaves and **plenty of birdsong** by day (**crickets** at night); near water it crossfades into gentle waves and a soft sea breeze. It fades in slowly so nothing jumps out at you.
- **Music** is a short, **original** pentatonic loop in a calm 16-bit style (pulse lead, triangle bass, soft arpeggio, an echo). It slows down and gains a few bell notes at night. It is **not** a transcription of any existing song.
- Audio waits for your **first tap or key press** (browser autoplay policy), **pauses when the tab is hidden**, and each toggle is remembered per device and synced with your account.

## Make your own hero

**Menu → Hero sprite…** exports every pose as one **transparent PNG** (`hero-sheet.png`) and imports an edited sheet back. Your custom hero is **saved in your browser** on that device, and you can share the PNG with a friend.

| | **back** | **back 3/4 →** | **side →** | **front 3/4 →** | **front** | **front 3/4 ←** | **side ←** | **back 3/4 ←** |
|---|---|---|---|---|---|---|---|---|
| **row 1** | standing | | | | | | | |
| **row 2** | step | | | | | | | |
| **row 3** | step | | | | | | | |

- **Grid layout:** Columns left to right: **back, back 3/4, side, front 3/4** (all facing right), **front**, then **front 3/4, side, back 3/4 facing left**. Rows top to bottom: **standing, step, step**.
- **Dimensions:** Each cell is **32 × 48 px** (**256 × 144** total). Any **exact integer multiple** (such as **1024 × 576**) also works, and the legacy **128 × 72** sheet (16 × 24 cells) is automatically doubled.
- **Left-facing views are drawn, not mirrored.** The default hero is asymmetric: the **white streak** is on his left side, the **jade sash** runs from his right shoulder to his left hip, and the **black pauldron** is on his right shoulder. Mirroring would swap all three, so each left-facing view is its own drawing (facing left you see his left side; the pauldron is a sliver on the far shoulder). Pure front and back are never mirrored.
- **Older sheets still work.** A **160 × 144** sheet with five views (from version 0.1.0) imports fine; its left-facing views are then **mirrored** from the right-facing ones, and the next export is the full eight-view sheet.
- **Transparency:** Pixels at least **half opaque** count as drawn; the background must be **transparent**, and every cell needs drawn pixels.
- **Alignment:** Put **feet on the bottom row** of each cell. The walk cycle plays `standing → step → standing → step`.
- Click **Reset to default** anytime to restore the original hero.

## Share your progress

**Menu → Share my journey…** renders a **1200 × 630 PNG card** (sized for LinkedIn and social previews) with the site name, your **level and XP**, percent charted, status counts, your **hero**, the **overworld** with per-region progress, and the **app version** (`DOCS QUEST MAP vX.Y.Z`). **Show my name** can be toggled off. Download it, copy it, or use the mobile share sheet. On **GitHub Pages**, the card automatically displays your site's address.

<p align="center"><img src="assets/preview-share-card.png" alt="Sample 1200x630 Share my journey card" width="720"></p>

## The default hero

An original **32 × 48** pixel-art character with expressive face details: long black hair swept back with a **white streak**, tied at the nape with a **jade band** into a swaying ponytail, green eyes, a black-and-white goatee, a **violet coat with a jade sash**, a black pauldron, white collar and cuffs, and black boots. To customize the built-in default, edit `scripts/hero_gen.py` (colours in `PAL`, hair in `FH`/`BH`/`SHH`, white streak in `STREAKS`, ponytail in `tail()`, face in `head_front` and siblings; the left-facing views are built by `LEFT` and `patch_left()`), re-run it, then rebuild with `node scripts/make_sprites.mjs && make assets`.

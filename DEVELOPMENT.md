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

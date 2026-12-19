# Docs Quest Map

<p align="center"><img src="assets/banner.png" alt="Docs Quest: a pixel-art island of landmarks at night, with the hero seen from behind" width="720"></p>

<p align="center">
  <strong>Play live on GitHub Pages → <a href="https://ranggakd.github.io/docs-quest-map/">https://ranggakd.github.io/docs-quest-map/</a></strong>
</p>

Turn flat, sprawling documentation into a **16-bit RPG overworld** designed to be **traversed as a guided learning path** — section by section, page by page. Instead of getting lost in endless sidebars, every docs topic becomes a **landmark and skill tree** with fog-of-war charting, XP, and clear next steps. Ships with the **n8n docs built in** (**1,468 pages**) and transforms any other site's **sitemap**, `llms.txt`, or **URL list** into an interactive pixel-art world of its own.

```mermaid
flowchart LR
    A["Any Docs Site"] -->|"extract"| B["Sitemap / llms.txt"]
    B -->|"import"| C["Visual Docs Quest Map"]
    C -->|"traverse & chart"| D["Guided Learning Path"]
    D -.->|"export / update"| B
```

<p align="center"><img src="assets/preview-game.jpg" alt="Docs Quest Map in the browser: the Mode 7 overworld with landmarks, the hero, minimap and compass, beside the n8n Docs region list" width="900"></p>

| Overworld & skill tree (dusk) | Night mode & rowboat on water |
|:---:|:---:|
| ![Docs quest map overworld and Hearth Village skill tree](assets/preview-overworld.png) | ![Night mode with flickering torches, fireflies, and rowboat on water](assets/preview-night-boat.png) |

| Mobile title screen | Mobile overworld | Mobile sailing |
|:---:|:---:|:---:|
| <img src="assets/preview-mobile-title.jpg" alt="Mobile title screen with Docs Quest logo and Continue button" width="240"> | <img src="assets/preview-mobile-map.jpg" alt="Mobile overworld with on-screen thumbstick, compass, and minimap" width="240"> | <img src="assets/preview-mobile-boat.jpg" alt="Mobile overworld sailing the rowboat across water" width="240"> |

- **Title screen**
  The page opens on a **dusk scene** (twinkling stars, moon glow, fireflies, your hero from behind) with a pixel-art **Docs Quest** logo. Press **Enter**, **Space**, or tap to start; the button reads **Continue** once you have progress. **Skip this screen next time** is remembered per device, and **Menu → Title screen** brings it back.
- **Day and night**
  The sky follows your **real clock** through eight phases (late night, dawn, morning, noon, afternoon, evening, dusk, night), blending colour smoothly between them. **Menu → Time** has **Auto Time**, **Day Mode**, and **Night Mode**. At night the stars come out, windows glow, every landmark gets a pair of flickering torches, and fireflies drift over the land.
- **Boat on water**
  Walk into the sea and the hero steps into a **rowboat** with its own 2:1 isometric pixel art, a foam ring and ripples underneath, and bow spray while sailing.
- **World map**
  A tilted, **Mode 7-style overworld** you walk in eight directions with **WASD / arrow keys** or the **on-screen thumbstick** (**A** and **D** step sideways), turn the camera with **Q / E**, the **↶ ↷ buttons**, or a **sideways swipe**, and tap the **compass** to face north. Each docs section is a **landmark** — tap one, its label, or a spot on the **minimap** to travel there.
- **Skill trees**
  Enter a landmark to view its pages as a **tree**. Mark each page **Learned**, **Skimmed**, **Reference**, **Later**, or **Skipped** (or leave it **Unseen**). **Fog lifts** from a region as you chart it.
- **Progress**
  **XP and a level** that carry across every world, a **quest log** (next up, most linked, later, recent), **search**, a **journal per page**, and **undo**.
- **Any sitemap**
  **Worlds → Import** takes a `sitemap.xml` (or `.xml.gz`), an `llms.txt`, a **plain list of URLs**, or a world exported from here (`.zip`). **Updating a world** from a newer sitemap **keeps your progress** and marks new pages as `New`.
- **Export**
  Writes a **standard sitemap** with extra `q:` tags (title, region, parent, status, note) in its own namespace, so other sitemap tools ignore them and this page can **import it back with your progress**.

---

## Step-by-step: Turn any docs site into a visual world map

The live site (**https://ranggakd.github.io/docs-quest-map/**) runs **100% client-side** in your browser — it **cannot fetch remote URLs directly** due to browser CORS. To turn any docs site into a world: **save** its sitemap/`llms.txt`, **import** it in **Worlds**, and let Docs Quest Map **generate the overworld**.

### Step 1: Extract the site's sitemap or `llms.txt`

> **No terminal?** Under **Worlds** (and in the **Import** window) there are two buttons that open a free online sitemap generator in a new tab, no sign-up needed: **🕸️ XML-Sitemaps** (crawls your site live, up to 500 pages) and **🔎 Ahrefs Generator** (lists up to 1,000 URLs Ahrefs already knows about). Download the XML file it gives you, then import it here. The free limits are the tools' own and may change.

You can save a site's `/sitemap.xml` or `/llms.txt` right from your browser (**Ctrl/Cmd + S**), or pull it via terminal:

- **Single `sitemap.xml`** *(most docs sites)*
  ```bash
  curl -fsSL https://example.com/sitemap.xml -o /tmp/sitemap.xml
  ```

- **Split sitemap index** *(`<sitemapindex>` pointing to multiple sub-sitemaps, like `docs.n8n.io/sitemap.xml`)*
  ```bash
  mkdir -p /tmp/sitemaps
  curl -fsSL https://docs.n8n.io/sitemap.xml \
    | grep -oE 'https://[^<]+' \
    | xargs -n1 -I{} sh -c 'curl -fsSL "$1" -o "/tmp/sitemaps/$(basename "$1")"' _ {}
  ```
  *(If you upload a `<sitemapindex>` file on its own, the importer **lists the sub-sitemap links** for you to download and add together.)*

- **`llms.txt`** *(gives **cleaner titles and descriptions** than raw XML URLs)*
  ```bash
  curl -fsSL https://example.com/llms.txt -o /tmp/llms.txt
  ```
  > **Note on nested `llms.txt` files:** Large sites like `docs.n8n.io` split their `llms.txt` across **nested sub-indexes** (e.g. for integrations/nodes). Downloading only the top-level `llms.txt` captures **only its direct links** (~500 pages for n8n); download **all sub-sitemaps** above — or use the built-in **n8n Docs** world (**1,468 pages**) — for the full catalog.

- **Plain URL list**
  Skip downloading files and paste a **plain list of page URLs** (one `https://...` URL per line) directly into the importer.

### Step 2: Import into Docs Quest Map

1. Open **[https://ranggakd.github.io/docs-quest-map/](https://ranggakd.github.io/docs-quest-map/)** and click **Worlds** in the top bar.
2. Click **Import Sitemap**.
3. Either:
   - Click **Files** and select your downloaded file(s) — `.xml`, `.xml.gz`, `.txt`, `.md`, or an exported `.zip`. If a site splits its sitemap across multiple `.xml` files, **select all of them at once**.
   - Or paste **XML** (`<urlset>…</urlset>`), **`llms.txt` contents**, or **one page URL per line** into **Or paste it here**.
4. Review the **live preview** (total pages and auto-grouped regions), enter a **World name**, and click **Create world**.

<p align="center"><img src="assets/preview-worlds.png" alt="Worlds dialog showing built-in n8n docs and an imported docs.n8n.io world" width="720"></p>

### Step 3: Explore, track progress, update, and export

- **Generated visual world**
  Automatically arranges top-level sections into a **seeded skill-tree overworld**, raises **walkable land bridges** between regions, assigns each landmark a **unique roof/stone palette**, and covers uncharted regions in **fog**.
- **Chart pages**
  Walk or click a landmark → click **Enter** → mark pages as **Learned**, **Skimmed**, **Reference**, **Later**, or **Skipped**, and jot notes in each page's **journal**. Progress saves automatically to **`localStorage`**.
- **Update later without losing progress**
  Download the site's newer sitemap, open **Worlds → Update**, and upload it. **Existing progress is preserved** and newly added URLs are flagged **`New`**.
- **Export / back up**
  Open **Worlds → Export** to save your world + progress as a **standard sitemap with `q:` tags**, then re-import on another device with **"Use the statuses saved in the file"** checked.

---

## Saving

On **GitHub Pages** (or a local server), progress is stored in browser **`localStorage`** and can be moved between devices via **Worlds → Export** or **Menu → Copy Backup / Restore Backup**. When running as a **Claude artifact**, progress syncs automatically to your private space in the artifact's database.

## Sound

Three toggles in **Menu → Sound**, shown as icons: 🔊 **sound effects** (chiptune blips), 🌿 **ambience**, and 🎵 **music**. All audio is **synthesised live with the Web Audio API** — **zero audio files** to load.

- **Ambience**
  Follows where you stand: on land it plays gentle air, leaves, and **birdsong** by day (**crickets** at night); near water it crossfades into waves and a soft sea breeze.
- **Music**
  An **original** lo-fi study loop, built from **Indonesian gamelan** sounds: soft **angklung** (shaken bamboo) carry the tune over **saron, gender, kenong and a low gong**, all tuned to the five-note **slendro** scale. A quiet pad, a faint bamboo flute and a hushed beat sit underneath, with a little vinyl crackle and tape wobble. It plays at about 66 BPM (60 at night, when the beat thins out), in a 2-minute loop. The tune is **written from scratch** for this game, and the sounds are synthesised live rather than sampled.
- **Playback & sync**
  Audio waits for your **first tap or key press** (browser autoplay policy), **pauses when the tab is hidden**, and remembers each toggle per device.

## Make your own hero

**Menu → Hero → Customize** exports every pose as one **transparent PNG** (`hero-sheet.png`) and imports an edited sheet back. Your custom hero is **saved in your browser** on that device, and you can share the PNG with a friend.

| | **back ⬆️** | **back 3/4 ↗️** | **side ➡️** | **front 3/4 ↘️** | **front ⬇️** | **front 3/4 ↙️** | **side ⬅️** | **back 3/4 ↖️** |
|---|:---:|:---:|:---:|:---:|:---:|:---:|:---:|:---:|
| **row 1** (standing) | <img src="assets/hero-back-0.png" alt="back standing" width="32" height="48"> | <img src="assets/hero-back3q-0.png" alt="back 3/4 right standing" width="32" height="48"> | <img src="assets/hero-side-0.png" alt="side right standing" width="32" height="48"> | <img src="assets/hero-front3q-0.png" alt="front 3/4 right standing" width="32" height="48"> | <img src="assets/hero-front-0.png" alt="front standing" width="32" height="48"> | <img src="assets/hero-front3q_l-0.png" alt="front 3/4 left standing" width="32" height="48"> | <img src="assets/hero-side_l-0.png" alt="side left standing" width="32" height="48"> | <img src="assets/hero-back3q_l-0.png" alt="back 3/4 left standing" width="32" height="48"> |
| **row 2** (step) | <img src="assets/hero-back-1.png" alt="back step 1" width="32" height="48"> | <img src="assets/hero-back3q-1.png" alt="back 3/4 right step 1" width="32" height="48"> | <img src="assets/hero-side-1.png" alt="side right step 1" width="32" height="48"> | <img src="assets/hero-front3q-1.png" alt="front 3/4 right step 1" width="32" height="48"> | <img src="assets/hero-front-1.png" alt="front step 1" width="32" height="48"> | <img src="assets/hero-front3q_l-1.png" alt="front 3/4 left step 1" width="32" height="48"> | <img src="assets/hero-side_l-1.png" alt="side left step 1" width="32" height="48"> | <img src="assets/hero-back3q_l-1.png" alt="back 3/4 left step 1" width="32" height="48"> |
| **row 3** (step) | <img src="assets/hero-back-2.png" alt="back step 2" width="32" height="48"> | <img src="assets/hero-back3q-2.png" alt="back 3/4 right step 2" width="32" height="48"> | <img src="assets/hero-side-2.png" alt="side right step 2" width="32" height="48"> | <img src="assets/hero-front3q-2.png" alt="front 3/4 right step 2" width="32" height="48"> | <img src="assets/hero-front-2.png" alt="front step 2" width="32" height="48"> | <img src="assets/hero-front3q_l-2.png" alt="front 3/4 left step 2" width="32" height="48"> | <img src="assets/hero-side_l-2.png" alt="side left step 2" width="32" height="48"> | <img src="assets/hero-back3q_l-2.png" alt="back 3/4 left step 2" width="32" height="48"> |

- **Grid layout**
  Columns left to right: **back, back 3/4, side, front 3/4** (all facing right), **front**, then **front 3/4, side, back 3/4 facing left**. Rows top to bottom: **standing, step, step**.
- **Dimensions**
  Each cell is **32 × 48 px** (**256 × 144** total). Any **exact integer multiple** (such as **1024 × 576**) also works, and the legacy **128 × 72** sheet (16 × 24 cells) is automatically doubled.
- **Left-facing views are drawn, not mirrored**
  The default hero is asymmetric (white streak on his left, jade sash right-to-left, black pauldron on his right), so each left-facing view is drawn separately. Pure front and back are never mirrored.
- **Older sheets still work**
  A **160 × 144** five-view sheet (from `v0.1.0`) imports fine; left-facing views are mirrored automatically, and the next export is the full eight-view sheet.
- **Transparency**
  Pixels at least **half opaque** count as drawn; the background must be **transparent**, and every cell needs drawn pixels.
- **Alignment**
  Put **feet on the bottom row** of each cell. The walk cycle plays `standing → step → standing → step`.
- **Reset**
  Click **Reset to default** anytime to restore the original hero.

## Share your progress

**Menu → Journey → Share** renders a **1200 × 630 PNG card** (sized for LinkedIn and social previews) with the site name, your **level and XP**, percent charted, status counts, your **hero**, the **overworld** with per-region progress, the **app version** (`DOCS QUEST MAP vX.Y.Z`), and a **scannable QR code** (`SCAN TO JOIN`) linking straight to the live map. **Show my name** can be toggled off. Download it, copy it, or use the mobile share sheet.

<p align="center"><img src="assets/preview-share-card.png" alt="Sample 1200x630 Share my journey card" width="720"></p>

---

## Run locally, rebuild data, or self-host

Want to run a local server (`make serve`), rebuild the built-in n8n dataset (`make data`), customize sprites/branding or the music, run Playwright tests, host your own GitHub Pages fork, or see **where the art and sound come from**?

→ See **[DEVELOPMENT.md](DEVELOPMENT.md)** for the full local development, architecture, and self-hosting guide, and **[CHANGELOG.md](CHANGELOG.md)** for release notes.

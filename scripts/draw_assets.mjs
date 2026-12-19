// Draws assets/btn.png, btn-down.png, bg-tile.png and every sprite PNG (lm-*.png, hero-*.png) by driving the pxcli-mcp pixel-art
// MCP server over stdio. Usage: npm install && node scripts/draw_assets.mjs && make assets
import { Client } from '@modelcontextprotocol/sdk/client/index.js';
import { StdioClientTransport } from '@modelcontextprotocol/sdk/client/stdio.js';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import fs from 'node:fs';

const out = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'assets');
const c = new Client({ name: 'draw-assets', version: '1' });
await c.connect(new StdioClientTransport({ command: 'npx', args: ['--no-install', 'pxcli-mcp', '--export-dir', out] }));
const call = (name, arguments_) => c.callTool({ name, arguments: arguments_ });
const canvas = (n, w, h) => call('create_canvas', { name: n, width: w, height: h });
const px = (n, x, y, color) => call('set_pixel', { canvas: n, x, y, color });
const rect = (n, x, y, w, h, color) => call('fill_rect', { canvas: n, x, y, width: w, height: h, color });

const D = '#070820'; // page's --deep

// 12x12 button, 4px 9-slice borders, filled centre (used with border-image-slice: 4 fill)
async function button(n, file, body, hi, mid, lo) {
  await canvas(n, 12, 12);
  await rect(n, 1, 1, 10, 10, body);
  for (const [x, y, w, h] of [[1,0,10,1],[1,11,10,1],[0,1,1,10],[11,1,1,10]]) await rect(n, x, y, w, h, D);
  for (const [x, y] of [[0,0],[11,0],[0,11],[11,11]]) await px(n, x, y, 'transparent'); // chamfered corners
  await rect(n, 2, 1, 8, 1, hi); await rect(n, 1, 2, 1, 8, hi); await px(n, 2, 2, hi);   // top/left bevel
  await rect(n, 2, 10, 8, 1, lo); await rect(n, 10, 2, 1, 8, lo);                        // bottom/right edge
  await rect(n, 3, 9, 7, 1, mid); await rect(n, 9, 3, 1, 7, mid);                        // bottom/right shade
  await call('export_png', { canvas: n, filename: file });
}
await button('btn', 'btn.png', '#2fb85a', '#9ae9b0', '#249a4a', '#155c2c');
await button('btnd', 'btn-down.png', '#249a4a', '#155c2c', '#1f8a40', '#9ae9b0'); // pressed: bevel inverted

// 32x32 seamless starfield tile (no sparkle within 2px of an edge)
await canvas('bg', 32, 32);
await rect('bg', 0, 0, 32, 32, '#0d0f2b');
let s = 20261218; const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 4294967296;
for (const [col, k] of [['#1a1f55', 9], ['#2c3478', 6], ['#5a66b8', 3]])
  for (let i = 0; i < k; i++) await px('bg', Math.floor(rnd() * 32), Math.floor(rnd() * 32), col);
for (const [x, y] of [[7, 6], [22, 19], [13, 25]]) {
  await px('bg', x, y, '#e9edff');
  for (const [dx, dy] of [[1,0],[-1,0],[0,1],[0,-1]]) await px('bg', x + dx, y + dy, '#5a66b8');
}
await call('export_png', { canvas: 'bg', filename: 'bg-tile.png' });

// sprite PNGs from assets/sprites.json (run scripts/make_sprites.mjs first)
const spr = JSON.parse(fs.readFileSync(path.join(out, 'sprites.json'), 'utf8'));
async function sprite(n, file, rows, pal) {
  await canvas(n, Math.max(...rows.map(r => r.length)), rows.length);
  for (let y = 0; y < rows.length; y++) {
    for (let x = 0; x < rows[y].length;) {
      const ch = rows[y][x]; let e = x; while (e < rows[y].length && rows[y][e] === ch) e++;
      if (pal[ch]) await rect(n, x, y, e - x, 1, pal[ch]);
      x = e;
    }
  }
  await call('export_png', { canvas: n, filename: file });
}
for (const [id, rows] of Object.entries(spr.landmarks)) await sprite('lm-' + id, `lm-${id}.png`, rows, spr.palette);
// the hero's 15 PNGs come from scripts/hero_gen.py (Pillow), so they are not drawn here
await c.close();

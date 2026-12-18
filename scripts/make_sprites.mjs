// Generates assets/sprites.json: the 9 landmark sprites (32x32) and the hero (32x48, 5 views x 3 walk frames).
// Run: node scripts/make_sprites.mjs  (then `npm run draw` for PNG previews and `make assets` to embed).
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const K = '#1b1530'; // outline
const ST = { L: '#f1eff9', M: '#b8b3d0', D: '#7d78a0', X: '#a29dc2' };   // light stone
const SL = { L: '#a9a6bd', M: '#7c7996', D: '#504d6a', X: '#6a6788' };   // dark slate stone
const PL = { L: '#fff6dc', M: '#f0d9a8', D: '#c6a46e', X: '#dfc590' };   // plaster
const WD = { L: '#e2aa6a', M: '#b0743a', D: '#6e4320', X: '#98602c' };   // wood
const WH = { L: '#ffffff', M: '#f2f2f6', D: '#c4c4d8', X: '#e0e0ec' };   // whitewash
const ROOF = {
  red:    { L: '#ff8a6e', M: '#e0483e', M2: '#cb3a3c', D: '#8f2430' },
  orange: { L: '#ffbb55', M: '#e08a2e', M2: '#c97424', D: '#8a4e18' },
  blue:   { L: '#8fb4ff', M: '#3f6fe0', M2: '#365fc8', D: '#233b85' },
  teal:   { L: '#6ae6c4', M: '#2aa88a', M2: '#239578', D: '#14634f' },
  rose:   { L: '#ff86b2', M: '#c0396b', M2: '#ac3060', D: '#701b40' },
  slate:  { L: '#8d8aa8', M: '#5e5a78', M2: '#524e6c', D: '#383552' },
};
const GOLD = '#ffd23f', GOLD_L = '#fff0a0', GOLD_D = '#c99a10';
const GLOW = ['#fff1a8', '#ffd25a', '#ff9f30'];
const GREEN = ['#6fcf4a', '#3f9a32', '#2a6e28'];

class Grid {
  constructor(w = 32, h = 32) { this.w = w; this.h = h; this.g = Array.from({ length: h }, () => Array(w).fill(null)); }
  p(x, y, c) { if (x >= 0 && y >= 0 && x < this.w && y < this.h) this.g[y][x] = c; }
  r(x, y, w, h, c) { for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) this.p(x + i, y + j, c); }
  get(x, y) { return x >= 0 && y >= 0 && x < this.w && y < this.h ? this.g[y][x] : null; }
  // lit-from-top-left block with outline, optional texture
  block(x, y, w, h, pal, tex = 'plain') {
    this.r(x - 1, y - 1, w + 2, h + 2, K); this.r(x, y, w, h, pal.M);
    if (tex === 'brick') for (let yy = y + 2, row = 0; yy < y + h; yy += 3, row++) {
      this.r(x, yy, w, 1, pal.X);
      for (let xx = x + (row & 1 ? 1 : 3); xx < x + w; xx += 4) this.p(xx, yy + 1, pal.X);
    }
    if (tex === 'plank') for (let xx = x + 2; xx < x + w - 1; xx += 3) this.r(xx, y + 1, 1, h - 2, pal.X);
    this.r(x, y, w, 1, pal.L); this.r(x, y, 1, h, pal.L);
    const s = Math.max(1, w >> 2); this.r(x + w - s, y + 1, s, h - 1, pal.D);
    this.r(x, y + h - 1, w, 1, pal.D);
  }
  gable(x, y, w, pal, step = 2) {
    const n = Math.ceil(w / step);
    for (let i = 0; i < n; i++) {
      const ww = Math.min(w, step * (i + 1)), xx = x + Math.floor((w - ww) / 2), s = Math.max(1, ww >> 2);
      this.r(xx - 1, y + i, ww + 2, 1, K); this.r(xx, y + i, ww, 1, i % 2 ? pal.M2 : pal.M);
      for (let t = xx + (i % 2 ? 1 : 3); t < xx + ww - s; t += 4) this.p(t, y + i, pal.M2 === pal.M ? pal.D : (i % 2 ? pal.M : pal.M2));
      this.p(xx, y + i, pal.L); this.r(xx + ww - s, y + i, s, 1, pal.D);
    }
    this.r(x - 1, y + n, w + 2, 1, K); this.r(x, y + n - 1, w, 1, pal.D);
    this.r(x, y + n - 1, 2, 1, pal.M); // eave
  }
  merl(x, y, w, pal) {
    for (let i = 0; i < w; i += 3) this.r(x + i - 1, y - 3, 4, 3, K);
    for (let i = 0; i < w; i += 3) { this.r(x + i, y - 2, 2, 2, pal.M); this.p(x + i, y - 2, pal.L); }
  }
  win(x, y, lit = true) {
    this.r(x - 1, y - 1, 4, 5, K);
    if (lit) { this.r(x, y, 2, 1, GLOW[0]); this.r(x, y + 1, 2, 1, GLOW[1]); this.r(x, y + 2, 2, 1, GLOW[2]); }
    else { this.r(x, y, 2, 3, '#2a2350'); this.p(x, y, '#4a4488'); }
  }
  door(x, y, w, h, wood = WD) {
    this.r(x - 1, y - 1, w + 2, h + 1, K); this.r(x, y, w, h - 1, wood.D); this.r(x, y, w, 1, wood.M);
    this.r(x, y, 1, h - 1, wood.M); this.p(x + w - 2, y + (h >> 1), GOLD);
    this.p(x - 1, y - 1, null); this.p(x + w, y - 1, null);
  }
  flag(x, y, len, col, dk) {
    this.r(x, y, 1, len + 2, K); this.p(x, y, GOLD);
    this.r(x + 1, y + 1, 5, 3, K); this.r(x + 1, y + 1, 4, 2, col); this.p(x + 1, y + 1, '#ffffff'); this.r(x + 3, y + 2, 2, 1, dk);
  }
  late(x, y, c) { (this.later ||= []).push([x, y, c]); } // drawn after the outline pass (smoke, sparks)
  tuft(x, y = 31) { this.p(x, y, GREEN[1]); this.p(x - 1, y, GREEN[2]); this.p(x + 1, y, GREEN[2]); this.p(x, y - 1, GREEN[0]); }
  outline() {
    const add = [];
    for (let y = 0; y < this.h; y++) for (let x = 0; x < this.w; x++) if (!this.g[y][x])
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const c = this.get(x + dx, y + dy); if (c && c !== K) { add.push([x, y]); break; } }
    for (const [x, y] of add) this.p(x, y, K);
  }
}

const L = {};
const lm = (id, f) => { const g = new Grid(); f(g); g.outline(); for (const [x, y, c] of g.later || []) g.p(x, y, c); L[id] = g; };

lm('village', g => {
  // back cottage with chimney and smoke
  g.block(22, 7, 3, 7, ST, 'brick'); g.r(21, 6, 5, 1, K); g.r(22, 6, 3, 1, ST.L);
  g.late(23, 4, '#eef1fa'); g.late(24, 3, '#e2e6f4'); g.late(23, 2, '#d8dcec'); g.late(24, 1, '#cfd4e6'); g.late(25, 0, '#e2e6f4');
  g.block(16, 20, 12, 11, PL); g.gable(14, 12, 16, ROOF.red);
  g.win(18, 23, true); g.win(23, 23, true); g.r(17, 27, 4, 1, '#e8508a'); g.p(18, 27, GOLD); g.p(20, 27, '#ff7ab6');
  // front cottage
  g.block(3, 24, 11, 7, PL); g.gable(1, 17, 15, ROOF.red);
  g.win(4, 26, true); g.door(9, 26, 3, 5);
  // flowers and tufts
  g.p(5, 30, '#ff7ab6'); g.p(7, 30, GOLD); g.p(14, 30, '#ff7ab6'); g.p(29, 30, GOLD);
  for (const x of [0, 2, 15, 27, 30, 13]) g.tuft(x);
});

lm('build', g => {
  g.block(6, 10, 13, 21, ST, 'brick'); g.merl(6, 10, 13, ST);
  g.r(5, 17, 15, 1, K); g.r(6, 17, 13, 1, ST.L); // ledge
  g.flag(12, 0, 5, '#ff4f4f', '#b02222');
  // gear emblem
  g.r(9, 12, 7, 5, K); g.r(10, 12, 5, 5, GOLD); g.r(11, 13, 3, 3, K); g.p(12, 14, GOLD_L); g.r(9, 14, 1, 1, GOLD); g.r(15, 14, 1, 1, GOLD);
  g.p(10, 12, GOLD_L); g.p(14, 16, GOLD_D);
  g.r(8, 21, 1, 4, K); g.r(16, 21, 1, 4, K); g.r(8, 21, 1, 1, GLOW[1]); g.r(16, 21, 1, 1, GLOW[1]);
  g.door(11, 25, 4, 6);
  // workshop
  g.block(21, 11, 3, 7, SL, 'brick'); g.r(20, 10, 5, 1, K); g.r(21, 10, 3, 1, SL.L);
  g.late(22, 8, '#eef1fa'); g.late(23, 7, '#d8dcec'); g.late(24, 5, '#e2e6f4');
  g.block(20, 24, 11, 7, WD, 'plank'); g.gable(19, 18, 13, ROOF.orange);
  g.win(22, 26, true); g.r(26, 27, 3, 3, K); g.r(26, 27, 3, 3, WD.D); g.r(26, 27, 3, 1, GOLD_D);
  // barrel
  g.block(1, 26, 4, 5, WD, 'plank'); g.r(1, 27, 4, 1, GOLD_D); g.r(1, 29, 4, 1, GOLD_D);
  g.late(28, 22, '#ff9f30'); g.late(30, 21, GOLD);
  for (const x of [8, 19, 31, 1]) g.tuft(x);
});

lm('connect', g => {
  // water
  g.r(0, 25, 32, 7, '#3a80dc'); g.r(0, 29, 32, 3, '#2d68bd');
  for (const [x, y, w] of [[2, 27, 5], [20, 28, 6], [10, 26, 4], [26, 26, 3], [6, 30, 5], [18, 31, 6]]) g.r(x, y, w, 1, '#82c6f8');
  g.p(12, 27, '#ffffff'); g.p(24, 29, '#ffffff'); g.p(4, 29, '#ffffff');
  // piers and deck
  g.block(3, 20, 5, 11, ST, 'brick'); g.block(24, 20, 5, 11, ST, 'brick');
  g.block(0, 16, 32, 3, ST); g.r(0, 15, 32, 1, K);
  for (let x = 1; x < 32; x += 3) g.r(x, 14, 1, 2, ST.D); g.r(0, 14, 32, 1, K);
  g.r(8, 19, 16, 6, ST.M);
  for (const [y, x0, x1] of [[20, 11, 20], [21, 9, 22], [22, 8, 23], [23, 8, 23], [24, 8, 23]]) g.r(x0, y, x1 - x0 + 1, 1, y < 23 ? '#2a2350' : '#2d68bd');
  g.r(8, 19, 16, 1, ST.D); g.r(10, 19, 12, 1, ST.L);
  // lighthouse
  g.block(13, 4, 6, 10, WH); g.r(13, 6, 6, 2, '#e0483e'); g.r(13, 10, 6, 2, '#e0483e'); g.r(13, 6, 1, 2, '#ff7a63'); g.r(13, 10, 1, 2, '#ff7a63');
  g.r(11, 13, 10, 1, K); g.r(12, 13, 8, 1, ST.M);
  g.r(12, 1, 8, 3, K); g.r(13, 2, 6, 2, '#fff1a8'); g.p(15, 2, '#ffffff'); g.p(16, 3, '#ffd25a');
  g.r(13, 0, 6, 1, K); g.r(14, 0, 4, 1, '#e0483e'); g.p(16, -1, K);
  g.p(11, 2, '#fff1a8'); g.p(20, 2, '#fff1a8');
});

lm('forge', g => {
  g.block(18, 5, 5, 15, SL, 'brick'); g.r(17, 3, 7, 3, K); g.r(18, 4, 5, 2, SL.L); g.r(18, 5, 5, 1, SL.M);
  g.late(19, 2, '#dfe3ef'); g.late(20, 1, '#eef1fa'); g.late(21, 0, '#cfd4e6'); g.late(22, 1, '#dfe3ef');
  g.block(3, 22, 17, 9, WD, 'plank'); g.gable(1, 14, 21, ROOF.slate, 3);
  // furnace mouth
  g.r(7, 23, 8, 8, K); g.r(8, 24, 6, 7, '#c9301a'); g.r(8, 24, 6, 2, GLOW[0]); g.r(8, 26, 6, 2, GLOW[1]); g.r(8, 28, 6, 3, '#ff6a2a');
  g.r(10, 26, 2, 3, GOLD_L); g.p(7, 23, null); g.p(14, 23, null);
  // anvil on stump
  g.block(24, 27, 5, 4, WD, 'plank'); g.r(21, 24, 10, 1, K); g.r(21, 25, 10, 1, '#dfe2ee'); g.r(22, 26, 8, 1, '#9a9cb4'); g.r(31, 25, 1, 1, '#dfe2ee'); g.r(20, 25, 1, 1, '#dfe2ee');
  g.late(23, 22, GOLD); g.late(28, 21, '#ff9f30'); g.late(30, 23, GOLD_L); g.late(26, 20, '#ff6a2a');
  for (const x of [1, 20, 31]) g.tuft(x);
});

lm('spire', g => {
  const crystal = (cx, top, bot, mx) => {
    for (let y = top; y <= bot; y++) {
      const t = y - top, hw = Math.min(mx, 1 + (t >> 1));
      const w = hw * 2 + 1, x0 = cx - hw;
      g.r(x0 - 1, y, w + 2, 1, K);
      const half = Math.ceil(w / 2);
      g.r(x0, y, w, 1, '#6ab8ff'); g.r(x0, y, Math.max(1, half - 1), 1, '#c8fbff');
      g.r(x0 + half, y, w - half, 1, '#6a4fd0');
      if (t > 1 && t % 4 === 0) { g.p(cx, y, '#ffffff'); }
    }
    g.r(cx - 1, bot + 1, 3, 1, K); g.p(cx, top - 1, K);
  };
  crystal(8, 13, 26, 3); crystal(25, 16, 26, 2); crystal(16, 2, 26, 5);
  g.p(14, 6, '#ffffff'); g.p(13, 12, '#ffffff'); g.p(14, 13, '#e8feff');
  g.block(3, 26, 26, 5, SL, 'brick');
  for (const x of [7, 12, 17, 22]) g.p(x, 28, '#7ef0ff');
  for (const [x, y] of [[4, 6], [27, 9], [20, 4]]) { g.p(x, y, '#ffffff'); g.p(x - 1, y, '#8fe8ff'); g.p(x + 1, y, '#8fe8ff'); g.p(x, y - 1, '#8fe8ff'); g.p(x, y + 1, '#8fe8ff'); }
});

lm('codex', g => {
  g.gable(1, 3, 30, ROOF.teal, 4);
  g.r(13, 6, 6, 3, K); g.r(14, 6, 2, 2, PL.L); g.r(16, 6, 2, 2, PL.M); g.p(16, 6, K); g.p(16, 7, K); // open book emblem
  g.block(2, 12, 28, 3, ST); g.r(2, 12, 28, 1, '#ffffff');
  g.r(3, 15, 26, 12, '#2a2350'); g.r(14, 19, 4, 8, GLOW[1]); g.r(14, 19, 4, 1, GLOW[0]); g.r(15, 18, 2, 1, K); g.r(14, 20, 1, 7, GLOW[0]);
  for (const cx of [4, 10, 19, 25]) {
    g.block(cx, 16, 4, 11, WH); g.r(cx - 1, 15, 6, 1, ST.L); g.r(cx - 1, 15, 6, 1, K); g.r(cx - 1, 16, 6, 1, ST.M); g.p(cx + 1, 18, WH.D); g.r(cx + 1, 18, 1, 8, WH.X);
  }
  g.block(1, 27, 30, 2, ST); g.block(0, 29, 32, 3, ST);
});

lm('bastion', g => {
  g.block(1, 9, 8, 22, SL, 'brick'); g.merl(1, 9, 8, SL);
  g.block(23, 9, 8, 22, SL, 'brick'); g.merl(23, 9, 8, SL);
  g.block(9, 16, 14, 15, SL, 'brick'); g.merl(9, 16, 14, SL);
  for (const bx of [3, 25]) { g.r(bx - 1, 12, 6, 8, K); g.r(bx, 12, 4, 7, '#e0483e'); g.r(bx, 12, 1, 7, '#ff7a63'); g.r(bx + 3, 13, 1, 6, '#8f2430'); g.p(bx + 1, 19, K); g.p(bx + 2, 19, K); g.r(bx + 1, 14, 2, 2, GOLD); g.p(bx, 12, '#ff7a63'); }
  g.r(4, 22, 1, 4, K); g.r(27, 22, 1, 4, K);
  g.r(11, 20, 10, 11, K); g.r(12, 21, 8, 10, '#2a2350'); g.r(12, 20, 8, 1, SL.D);
  for (let x = 13; x < 20; x += 2) g.r(x, 21, 1, 10, '#6a6788'); for (let y = 23; y < 31; y += 3) g.r(12, y, 8, 1, '#6a6788');
  g.r(11, 21, 1, 1, K); g.r(20, 21, 1, 1, K);
  g.p(10, 22, '#ff9f30'); g.p(10, 21, GLOW[0]); g.p(21, 22, '#ff9f30'); g.p(21, 21, GLOW[0]);
});

lm('citadel', g => {
  g.block(3, 17, 6, 14, ST, 'brick'); g.gable(2, 12, 8, ROOF.blue); g.flag(6, 6, 4, '#3f6fe0', '#233b85');
  g.block(23, 17, 6, 14, ST, 'brick'); g.gable(22, 12, 8, ROOF.blue); g.flag(26, 6, 4, '#3f6fe0', '#233b85');
  g.block(9, 14, 14, 17, ST, 'brick'); g.gable(8, 6, 16, ROOF.blue); g.r(7, 14, 18, 1, K); g.r(8, 14, 16, 1, GOLD); g.r(8, 14, 3, 1, GOLD_L);
  // crown finial
  g.r(13, 0, 6, 5, K); g.r(14, 3, 4, 1, GOLD); g.r(14, 1, 1, 2, GOLD); g.r(17, 1, 1, 2, GOLD); g.r(16, 0, 1, 3, GOLD_L); g.r(14, 4, 4, 1, GOLD_D); g.p(16, 0, GOLD_L); g.p(15, 2, '#e0483e');
  g.door(14, 25, 4, 6); g.win(11, 18, true); g.win(19, 18, true); g.win(15, 19, true);
  g.r(9, 24, 14, 1, ST.D); g.win(4, 20, true); g.win(25, 20, true);
});

lm('tower', g => {
  g.block(11, 7, 10, 24, ST, 'brick'); g.gable(10, 0, 12, ROOF.rose); g.p(16, 0, GOLD_L);
  g.win(15, 10, true); g.win(15, 16, true); g.r(9, 21, 14, 2, ST); g.r(9, 21, 14, 1, K); g.r(9, 22, 14, 1, ST.L);
  for (let x = 10; x < 23; x += 3) g.r(x, 20, 1, 1, ST.D);
  g.door(14, 26, 4, 5);
  // hanging sign
  g.r(21, 11, 8, 1, K); g.r(22, 12, 1, 1, K); g.r(27, 12, 1, 1, K);
  g.r(21, 13, 8, 7, K); g.r(22, 14, 6, 5, PL.M); g.r(22, 14, 6, 1, PL.L); g.r(22, 18, 6, 1, PL.D);
  g.r(23, 15, 4, 1, K); g.r(23, 16, 3, 1, K); g.r(23, 17, 4, 1, K);
  // ivy
  for (const [x, y] of [[11, 27], [11, 28], [12, 29], [11, 30], [12, 24], [11, 25]]) g.p(x, y, GREEN[1]);
  g.p(11, 26, GREEN[0]); g.p(12, 28, GREEN[0]);
  for (const x of [8, 22, 25]) g.tuft(x);
});

// ---- hero: see scripts/hero_views.mjs (five views, three walk frames each)
import { HPAL, HERO_VIEWS } from './hero_views.mjs';

// ---- palette packing: one char per unique colour
const ALPHA = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!#$%&*+-/:;<=>?@[]^_{}~';
const pal = {}; const rev = {};
const ch = hex => { if (!rev[hex]) { rev[hex] = ALPHA[Object.keys(rev).length]; pal[rev[hex]] = hex; } return rev[hex]; };
const out = { landmarks: {}, palette: pal, hero: { palette: HPAL, views: HERO_VIEWS } };
// colour roles let the page re-tint a landmark at runtime (roof hue, wall tone) without storing more sprites
const roleOf = {};
for (const set of [ST, SL, PL, WH]) for (const hex of Object.values(set)) roleOf[hex] = 'wall';
for (const set of Object.values(ROOF)) for (const hex of Object.values(set)) roleOf[hex] = 'roof';
out.roles = {};
for (const [id, g] of Object.entries(L)) out.landmarks[id] = g.g.map(row => row.map(c => (c ? ch(c) : '.')).join(''));
for (const [c, hex] of Object.entries(pal)) if (roleOf[hex]) out.roles[c] = roleOf[hex];
if (Object.keys(pal).length > ALPHA.length) throw new Error('palette overflow');

const dst = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'sprites.json');
fs.writeFileSync(dst, JSON.stringify(out));
console.log('wrote', dst, Object.keys(pal).length, 'landmark colours');

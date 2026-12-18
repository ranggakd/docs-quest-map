const { chromium } = require('/opt/npm-tools/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const out = process.argv[2] || __dirname;
  const errs = [];
  for (const [name, vp, mobile] of [['mobile', { width: 390, height: 844 }, true], ['desktop', { width: 1366, height: 820 }, false]]) {
    const p = await b.newPage({ viewport: vp, isMobile: mobile, hasTouch: mobile, deviceScaleFactor: mobile ? 2 : 1 });
    p.on('pageerror', e => errs.push(name + ' pageerror: ' + e.message));
    p.on('console', m => { if (m.type() === 'error') errs.push(name + ' console: ' + m.text()) });
    const t0 = Date.now();
    await p.goto('http://localhost:8765/index.html');
    await p.waitForSelector('#load', { state: 'detached', timeout: 20000 }).catch(() => errs.push(name + ' load timeout'));
    await p.click('#tstart'); await p.waitForSelector('#title', { state: 'hidden' }); // leave the title screen
    errs.push(name + ' ready in ' + (Date.now() - t0) + 'ms');
    await p.waitForTimeout(600);
    await p.screenshot({ path: `${out}/${name}-world.png` });
    // walk forward a bit
    await p.keyboard.down('ArrowUp'); await p.waitForTimeout(900); await p.keyboard.up('ArrowUp');
    await p.keyboard.down('ArrowRight'); await p.waitForTimeout(500); await p.keyboard.up('ArrowRight');
    await p.waitForTimeout(200);
    await p.screenshot({ path: `${out}/${name}-walk.png` });
    // frame timing
    const ms = await p.evaluate(() => new Promise(r => { let n = 0, t0 = performance.now(); const f = () => { if (++n < 30) requestAnimationFrame(f); else r((performance.now() - t0) / 30) }; requestAnimationFrame(f) }));
    errs.push(name + ' raf avg ' + ms.toFixed(1) + 'ms');
    await p.evaluate(() => { location.hash = 'r-build' });
    await p.waitForTimeout(400);
    await p.screenshot({ path: `${out}/${name}-region.png` });
    await p.click('.nd >> nth=2');
    await p.waitForTimeout(400);
    await p.screenshot({ path: `${out}/${name}-sheet.png` });
    await p.click('#shs [data-c="l"]');
    await p.waitForTimeout(300);
    await p.screenshot({ path: `${out}/${name}-learned.png` });
    await p.close();
  }
  console.log(errs.join('\n'));
  await b.close();
})();

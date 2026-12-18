const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const T=__dirname;
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const log = [];
  const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 2 });
  const p = await ctx.newPage();
  p.on('pageerror', e => log.push('pageerror: ' + e.message));
  p.on('console', m => { if (m.type() === 'error' && !/404/.test(m.text())) log.push('console: ' + m.text()) });
  await p.goto('http://localhost:8765/index.html');
  await p.waitForSelector('#load', { state: 'detached', timeout: 20000 });
  await p.click('#tstart'); await p.waitForSelector('#title', { state: 'hidden' }); // leave the title screen
  await p.waitForTimeout(500);
  await p.screenshot({ path: T + '/m-world.png' });
  await p.keyboard.down('ArrowUp'); await p.waitForTimeout(700); await p.keyboard.up('ArrowUp');
  await p.keyboard.down('ArrowLeft'); await p.waitForTimeout(450); await p.keyboard.up('ArrowLeft');
  await p.keyboard.down('ArrowUp'); await p.waitForTimeout(900); await p.keyboard.up('ArrowUp');
  await p.waitForTimeout(200);
  await p.screenshot({ path: T + '/m-walk.png' });
  // learn a page, then whole region mark
  await p.evaluate(() => location.hash = 'r-village'); await p.waitForTimeout(300);
  await p.click('.nd >> nth=0'); await p.click('#shs [data-c="l"]'); await p.waitForTimeout(200);
  await p.click('#shn'); await p.click('#shs [data-c="s"]'); await p.keyboard.press('Escape');
  await p.click('#rall'); await p.click('#bma [data-a="r"]'); await p.waitForTimeout(2600);
  await p.screenshot({ path: T + '/m-region.png' });
  log.push('hud: ' + await p.textContent('#hud'));
  // worlds + import
  await p.click('#bworlds'); await p.waitForTimeout(200);
  await p.click('#wimp'); await p.waitForTimeout(200);
  await p.setInputFiles('#imf', T + '/samples/sample-index.xml'); await p.waitForTimeout(400);
  log.push('index preview: ' + await p.textContent('#imv'));
  await p.setInputFiles('#imf', T + '/samples/sample-sitemap.xml'); await p.waitForTimeout(400);
  log.push('preview: ' + await p.textContent('#imv') + ' | name=' + await p.inputValue('#imn'));
  await p.screenshot({ path: T + '/m-import.png' });
  await p.click('#imgo'); await p.waitForTimeout(3500);
  await p.screenshot({ path: T + '/m-newworld.png' });
  log.push('hud2: ' + await p.textContent('#hud'));
  log.push('regions: ' + await p.$$eval('.rgo b', e => e.map(x => x.textContent).join(' | ')));
  // open biggest region tree
  const ids = await p.evaluate(() => [...document.querySelectorAll('.rgo')].map(b => b.dataset.r));
  await p.waitForSelector('#v-world:not([hidden])');await p.click('.rgo >> nth=1'); await p.waitForTimeout(300);
  await p.screenshot({ path: T + '/m-newregion.png' });
  await p.click('.nd[data-i] >> nth=0'); await p.click('#shs [data-c="l"]'); await p.keyboard.press('Escape');
  // export
  await p.click('#bworlds'); await p.click('#wl [data-x]'); await p.waitForTimeout(400);
  const xml = await p.inputValue('#ext');
  require('fs').writeFileSync(T + '/exported.xml', xml);
  log.push('export bytes ' + xml.length + ' learned tags ' + (xml.match(/<q:status>learned/g) || []).length);
  await p.keyboard.press('Escape'); await p.keyboard.press('Escape');
  // update world with v2
  await p.click('#bworlds'); await p.click('#wl [data-u]'); await p.setInputFiles('#imf', T + '/samples/sample-sitemap-v2.xml'); await p.waitForTimeout(400);
  log.push('update preview: ' + await p.textContent('#imv'));
  await p.click('#imgo'); await p.waitForTimeout(800);
  log.push('banner: ' + await p.textContent('#banner'));
  await p.waitForTimeout(2500);
  // travel back to n8n
  await p.click('#bworlds'); await p.waitForTimeout(200);
  await p.screenshot({ path: T + '/m-worlds.png' });
  await p.click('#wl [data-g="n8n"]'); await p.waitForTimeout(2500);
  log.push('hud3: ' + await p.textContent('#hud'));
  // reload persists
  await p.reload(); await p.waitForSelector('#load', { state: 'detached', timeout: 20000 }); await p.click('#tstart'); await p.waitForSelector('#title', { state: 'hidden' }); await p.waitForTimeout(300);
  log.push('after reload: ' + await p.textContent('#hud'));
  // import exported xml as new world (round trip)
  await p.click('#bworlds'); await p.click('#wimp'); await p.setInputFiles('#imf', T + '/exported.xml'); await p.waitForTimeout(400);
  log.push('roundtrip preview: ' + await p.textContent('#imv') + ' | status box hidden=' + await p.$eval('#imsw', e => e.hidden));
  console.log(log.join('\n'));
  await b.close();
})();

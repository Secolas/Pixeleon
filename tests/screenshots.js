// Screenshots for the README (390x844): node tests/screenshots.js -> tests/shots/*.png
const path = require('path');
const fs = require('fs');
function loadPlaywright() {
  try { return require('playwright'); } catch (e) {}
  const root = require('child_process').execSync('npm root -g').toString().trim();
  return require(path.join(root, 'playwright'));
}
const { chromium } = loadPlaywright();
const URL = 'file://' + path.resolve(__dirname, '..', 'index.html');
const OUT = path.join(__dirname, 'shots');
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT, { recursive: true });
async function drop(p, sp, fx, fy) {
  const box = await p.locator('#cv').boundingBox(), s = await p.locator('#tray .slot').nth(sp).boundingBox();
  await p.mouse.move(s.x + s.width / 2, s.y + s.height / 2); await p.mouse.down();
  await p.mouse.move(box.x + fx * box.width, box.y + fy * box.height, { steps: 8 }); await p.mouse.up();
}
async function tap(p, c) {
  const S = (await p.evaluate(() => __blend.species))[c.sp], odd = c.rot % 2, w = (odd ? S.h : S.w) * c.s, h = (odd ? S.w : S.h) * c.s;
  const box = await p.locator('#cv').boundingBox(), W = await p.evaluate(() => __blend.image().w), sc = box.width / W;
  await p.mouse.click(box.x + (c.x + w / 2) * sc, box.y + (c.y + h / 2) * sc);
}
(async () => {
  const browser = await chromium.launch(), errors = [];
  const p = await browser.newPage({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
  p.on('pageerror', e => errors.push(e.message));
  await p.goto(URL); await p.evaluate(() => __blend.resetProgress());
  await p.screenshot({ path: path.join(OUT, '0-menu.png') });
  // win level 1 (the bot runs out of time) to show the unlock
  await p.click('#levelsBtn'); await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(OUT, '1-levels.png') });
  await p.click('.lv[data-lv="0"]'); await p.waitForSelector('#pass.on'); await p.click('#readyBtn');
  for (const c of await p.evaluate(() => __blend.critters())) { await tap(p, c); await p.waitForTimeout(250); }
  await p.waitForFunction(() => __blend.mode === 'result'); await p.click('#nextBtn'); await p.click('#readyBtn');
  for (const [sp, x, y] of [[0, 0.2, 0.3], [3, 0.6, 0.5], [5, 0.3, 0.8]]) { await drop(p, sp, x, y); await p.click('#paintDone'); }
  await p.waitForTimeout(100);
  await p.screenshot({ path: path.join(OUT, '2-tray-locked.png') });
  await p.click('#hiddenBtn'); await p.evaluate(() => __blend.skip(31000));
  await p.waitForFunction(() => __blend.mode === 'result', null, { timeout: 6000 }); await p.click('#nextBtn');
  await p.waitForSelector('#levelEnd.on'); await p.waitForTimeout(200);
  await p.screenshot({ path: path.join(OUT, '3-level-won.png') });
  await p.click('#leMap'); await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(OUT, '4-levels-after.png') });
  // party room picker
  await p.click('#menuBtn'); await p.click('#partyBtn'); await p.click('#startBtn'); await p.click('#readyBtn'); await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(OUT, '5-party-rooms.png') });
  // Find mode: levels, a wide scene, the hint
  await p.click('#menuBtn'); await p.click('#menuBtn').catch(() => {}); await p.waitForSelector('#setup.on');
  await p.click('#findBtn'); await p.waitForTimeout(400);
  await p.screenshot({ path: path.join(OUT, '6-find-levels.png') });
  await p.click('.lv[data-find="0"]'); await p.waitForSelector('#readyBtn:visible', { timeout: 20000 }); await p.click('#readyBtn'); await p.waitForTimeout(400);
  await p.screenshot({ path: path.join(OUT, '7-find-seek.png') });
  await p.evaluate(() => __blend.skip(21000)); await p.waitForTimeout(100); await p.click('#hintBtn'); await p.waitForTimeout(300);
  await p.screenshot({ path: path.join(OUT, '8-find-hint.png') });
  await p.evaluate(() => __blend.resetProgress());
  console.log('errors', errors.length ? errors : 'none');
  await browser.close();
})();

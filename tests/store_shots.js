// Google Play store kit: node tests/store_shots.js -> docs/store/ (6 phone screenshots 1080x1920, icon 512, feature graphic 1024x500)
// The screenshots come from the real game at 360x640 CSS px x 3, with a mid-game save (some maps open, some Pixeleons caught).
const path = require('path');
const fs = require('fs');
function loadPlaywright() {
  try { return require('playwright'); } catch (e) {}
  const root = require('child_process').execSync('npm root -g').toString().trim();
  return require(path.join(root, 'playwright'));
}
const { chromium } = loadPlaywright();
const ROOT = path.resolve(__dirname, '..');
const URL = 'file://' + path.join(ROOT, 'index.html');
const OUT = path.join(ROOT, 'docs', 'store');
fs.mkdirSync(OUT, { recursive: true });

// a save part-way through: Backyard, Beach and House cleared, Forest started, 14 Pixeleons caught (one Mecha)
const SAVE = {
  stars: [3, 2, 0, 0, 0, 0, 0, 0, 0],
  find: [3, 3, 2, 3, 2, 3, 2, 3, 3, 1, 3, 3, 2, 2, 1, 2, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
  caught: ['blob', 'lizard', 'bird', 'bug', 'cat', 'fish', 'snail', 'crab', 'starfish', 'seagull', 'turtle', 'mouse', 'hamster', 'owl'],
  mecha: ['crab'],
  count: { blob: 3, lizard: 2, bird: 4, bug: 1, cat: 1, fish: 2, snail: 1, crab: 2, starfish: 1, seagull: 1, turtle: 1, mouse: 2, hamster: 1, owl: 1 },
};

async function tapCritter(p, c) {
  const S = (await p.evaluate(() => __blend.species))[c.sp], odd = c.rot % 2, w = (odd ? S.h : S.w) * c.s, h = (odd ? S.w : S.h) * c.s;
  // jump there with the map strip, then tap its middle
  const mm = await p.locator('#minimap').boundingBox(), W = await p.evaluate(() => __blend.image().w);
  if (mm) { await p.mouse.click(mm.x + (c.x + w / 2) / W * mm.width, mm.y + mm.height / 2); await p.waitForTimeout(60); }
  const b = await p.locator('#cv').boundingBox(), sc = b.width / W;
  await p.mouse.click(b.x + (c.x + w / 2) * sc, b.y + (c.y + h / 2) * sc);
}

(async () => {
  const browser = await chromium.launch(), errors = [];
  const p = await browser.newPage({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true });
  p.on('pageerror', e => errors.push(e.message));
  await p.goto(URL);
  await p.evaluate(save => {
    localStorage.setItem('blendIn.progress', JSON.stringify(Object.assign({ daily: '' }, save)));
    const s = JSON.parse(localStorage.getItem('blendIn.v5') || '{}'); s.tutDone = true; localStorage.setItem('blendIn.v5', JSON.stringify(s));
  }, SAVE);
  await p.reload(); await p.waitForTimeout(500);
  const shot = async name => { await p.waitForTimeout(350); await p.screenshot({ path: path.join(OUT, name) }); console.log('wrote', name); };

  // 1 the title screen
  await shot('1-home.png');
  // 2 the world map
  await p.click('#findBtn'); await p.waitForTimeout(300);
  await p.evaluate(() => { const r = document.querySelector('.regions'), cards = r && r.querySelectorAll('.mapcard'); if (cards && cards[3]) r.scrollLeft = cards[3].offsetLeft - 16; });
  await shot('2-world-map.png');
  // 3 a level intro (Forest 1, with its fog)
  await p.click('.lv[data-find="15"]'); await p.waitForSelector('#readyBtn:visible', { timeout: 20000 });
  await shot('3-level-intro.png');
  // 4 seeking in the forest: one found (outlined), the rest still hiding
  await p.click('#readyBtn'); await p.waitForTimeout(300);
  const cs = await p.evaluate(() => __blend.critters());
  await tapCritter(p, cs[0]); await p.waitForTimeout(150);
  await p.evaluate(() => __blend.skip(1500));
  await shot('4-seek.png');
  // 5 the catch spin after a win, on the reveal
  for (const c of cs.slice(1)) { await tapCritter(p, c); await p.waitForTimeout(120); }
  await p.waitForFunction(() => __blend.mode === 'result', null, { timeout: 8000 }); await p.click('#nextBtn');
  await p.waitForSelector('#leSpin:visible'); await p.waitForTimeout(900); await p.click('#reel');
  await p.waitForSelector('#leBtns:visible', { timeout: 12000 }); await p.waitForTimeout(300);
  await p.evaluate(() => { const s = document.getElementById('leSpin'); s && s.scrollIntoView({ block: 'center' }); });
  await shot('5-catch.png');
  // 6 the collection
  await p.click('#menuBtn'); await p.waitForSelector('#setup.on'); await p.click('#dexBtn'); await p.waitForTimeout(300);
  await shot('6-collection.png');

  // the 512 app icon (the same art as the launcher icon)
  fs.copyFileSync(path.join(ROOT, 'icons', 'icon-512.png'), path.join(OUT, 'icon-512.png')); console.log('wrote icon-512.png');
  console.log('errors', errors.length ? errors : 'none');
  await browser.close();
  if (errors.length) process.exit(1);
})();

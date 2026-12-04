// Find-mode hiding benchmark: node tests/bench_find.js  ->  hiddenness per level and the mean per set (targets: Easy ~0.70, Medium ~0.88, Hard ~0.96)
// Try a config without editing the game: FIND_AI='{"easy":{"pick":[0.05,0.2]}}' node tests/bench_find.js
const path = require('path');
function loadPlaywright() {
  try { return require('playwright'); } catch (e) {}
  const root = require('child_process').execSync('npm root -g').toString().trim();
  return require(path.join(root, 'playwright'));
}
const { chromium } = loadPlaywright();
(async () => {
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 390, height: 844 } });
  const url = 'file://' + path.resolve(__dirname, '..', 'index.html');
  await page.addInitScript(() => { window.__fixedLayout = true; }); // pin the hiding spots so runs compare
  await page.goto(url);
  await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(40).fill(3) })));
  const find = await page.evaluate(() => __blend.find), sets = {};
  for (let i = 0; i < find.length; i++) {
    await page.goto(url);
    if (process.env.FIND_AI) await page.evaluate(o => { for (const k in o) Object.assign(__blend.findAI[k], o[k]); }, JSON.parse(process.env.FIND_AI));
    await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    await page.click(`.lv[data-find="${i}"]`); await page.waitForSelector('#readyBtn:visible', { timeout: 60000 });
    await page.click('#readyBtn'); await page.waitForTimeout(200);
    const h = await page.evaluate(() => __blend.hiddenness()), f = find[i];
    (sets[f.set] = sets[f.set] || []).push(...h);
    console.log(`${['Easy', 'Medium', 'Hard'][f.set]} ${f.scene}/${f.tint}: ${h.map(x => x.toFixed(2)).join(' ')}  min ${Math.min(...h).toFixed(2)}`);
  }
  for (const s in sets) console.log(['Easy', 'Medium', 'Hard'][s], 'mean', (sets[s].reduce((a, b) => a + b, 0) / sets[s].length).toFixed(3), 'min', Math.min(...sets[s]).toFixed(2));
  await browser.close();
})();

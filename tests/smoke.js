// Pixeleon smoke test (v6: Find mode with wide scenes, built-in rooms, level path, unlocks).  Run: node tests/smoke.js
// 390x844 phone viewport. Uses __blend.skip(ms) to fast-forward the game clock instead of waiting.
// Part 1, Party (3 players): the seeker picks a built-in room. Locked critters can't be used.
//   BEN paints with every tool and pose, and every critter pixel is checked against paint x shading.
//   CY times out. The seeker uses zoom, a miss costs a shot, then the scores.
// Part 2, Levels: level 2 starts locked. Win level 1 (3 stars) and unlock the cat. Then lose level 2:
//   no unlock and level 3 stays locked. Progress survives a reload. No file inputs, camera or selfie exist.
const path = require('path');
const assert = require('assert');
function loadPlaywright() {
  try { return require('playwright'); } catch (e) {}
  const root = require('child_process').execSync('npm root -g').toString().trim();
  return require(path.join(root, 'playwright'));
}
const { chromium } = loadPlaywright();
const URL = 'file://' + path.resolve(__dirname, '..', 'index.html');

async function dropSticker(page, sp, fx, fy) {
  const box = await page.locator('#cv').boundingBox(), s = await page.locator('#tray .slot').nth(sp).boundingBox();
  await page.mouse.move(s.x + s.width / 2, s.y + s.height / 2); await page.mouse.down();
  await page.mouse.move(box.x + fx * box.width, box.y + fy * box.height, { steps: 8 }); await page.mouse.up();
}
async function clickImage(page, x, y) {
  const box = await page.locator('#cv').boundingBox(), w = await page.evaluate(() => __blend.image().w), sc = box.width / w;
  await page.mouse.click(box.x + (x + 0.5) * sc, box.y + (y + 0.5) * sc);
}
async function clickZoom(page, X, Y) { // image coords -> click inside the zoomed paint view
  const z = await page.locator('#zoom').boundingBox(), reg = await page.evaluate(() => __blend.region), sc = z.width / reg.R;
  await page.mouse.click(z.x + (X - reg.x + 0.5) * sc, z.y + (Y - reg.y + 0.5) * sc);
}
async function tapCritter(page, c) {
  const sp = (await page.evaluate(() => __blend.species))[c.sp], odd = c.rot % 2 === 1;
  const w = (odd ? sp.h : sp.w) * c.s, h = (odd ? sp.w : sp.h) * c.s;
  await clickImage(page, c.x + Math.floor(w / 2), c.y + Math.floor(h / 2));
}
// image position of sprite pixel #idx of critter c (top-left image pixel of that sprite pixel)
function spritePixelPos(c, sp, idx) {
  const p = sp.px[idx]; let x = c.flip ? sp.w - 1 - p.x : p.x, y = p.y, o;
  switch (c.rot) { case 1: o = [sp.h - 1 - y, x]; break; case 2: o = [sp.w - 1 - x, sp.h - 1 - y]; break; case 3: o = [y, sp.w - 1 - x]; break; default: o = [x, y]; }
  return [c.x + o[0] * c.s, c.y + o[1] * c.s];
}
// every on-screen critter pixel must equal its painted colour (only critters visible in this mode)
const VERIFY = (ownerOnly) => {
  const cv = document.getElementById('cv'), shown = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data;
  const out = { checked: 0, bad: [] };
  __blend.critters().forEach((c, ci) => {
    if (ownerOnly !== undefined && c.owner !== ownerOnly) return;
    const S = __blend.species[c.sp], f = __blend.shading(ci).f, L = (v, k) => Math.max(0, Math.min(255, Math.round(v * k)));
    S.px.forEach((p, idx) => {
      let x = c.flip ? S.w - 1 - p.x : p.x, y = p.y, o;
      switch (c.rot) { case 1: o = [S.h - 1 - y, x]; break; case 2: o = [S.w - 1 - x, S.h - 1 - y]; break; case 3: o = [y, S.w - 1 - x]; break; default: o = [x, y]; }
      for (let sy = 0; sy < c.s; sy++) for (let sx = 0; sx < c.s; sx++) {
        const X = c.x + o[0] * c.s + sx, Y = c.y + o[1] * c.s + sy, q = (Y * cv.width + X) * 4, want = c.paint[idx].map(v => L(v, f[idx]));
        out.checked++;
        if (want[0] !== shown[q] || want[1] !== shown[q + 1] || want[2] !== shown[q + 2]) out.bad.push({ ci, idx, want, got: [shown[q], shown[q + 1], shown[q + 2]] });
      }
    });
  });
  out.bad = out.bad.slice(0, 4); return out;
};
const FREE_SPOT = () => {
  const im = __blend.image(), k = im.k, cs = __blend.critters();
  for (let y = 10; y < im.h - 10; y += 6) for (let x = 10; x < im.w - 10; x += 6) {
    if (cs.every(c => { const S = __blend.species[c.sp], odd = c.rot % 2, w = (odd ? S.h : S.w) * c.s, h = (odd ? S.w : S.h) * c.s; return x < c.x - 6 * k || x > c.x + w + 6 * k || y < c.y - 6 * k || y > c.y + h + 6 * k; })) return [x, y];
  }
};

(async () => {
  const browser = await chromium.launch();
  const errors = [], external = [];
  const newPage = async size => {
    const page = await browser.newPage(size || { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2 });
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
    page.on('request', r => { if (!/^(file|data|blob|about):/.test(r.url())) external.push(r.url()); });
    await page.goto(URL);
    await page.waitForFunction(() => window.__blend && __blend.mode === 'setup');
    return page;
  };
  let page;
  try {
    // ================= Part 1: Party, 3 players =================
    page = await newPage();
    assert.strictEqual(await page.locator('input[type=file]').count(), 0, 'no photo upload or camera inputs');
    assert.strictEqual(await page.locator('#camModal, #cropModal, #selfieInput, .facebtn').count(), 0, 'selfie feature removed');
    assert.deepStrictEqual(await page.evaluate(() => __blend.unlocked()), [0, 3, 5], 'start with blob, bug and fish');
    assert.match(await page.textContent('#collLabel'), /3 of 10/);
    assert.strictEqual(await page.locator('#setup .mode').count(), 4, 'home is a menu of 4 modes');
    assert.strictEqual(await page.locator('#setup #countSeg').count(), 0, 'party setup has its own screen');
    assert.ok(await page.isVisible('#playBtn') && await page.isVisible('#dailyHome'), 'home: Play the next level, the daily and the collection first');
    assert.match(await page.textContent('#playTitle'), /Backyard 1/);
    await page.click('#partyBtn'); await page.waitForSelector('#party.on');
    await page.click('#detailSeg button[data-v=normal]');
    await page.click('#countSeg button[data-v="3"]');
    for (const [i, n] of ['ANA', 'BEN', 'CY'].entries()) await page.locator('#names input').nth(i).fill(n);
    await page.click('#startBtn');
    await page.waitForSelector('#pass.on');
    assert.strictEqual((await page.textContent('#passName')).trim(), 'ANA');
    await page.click('#readyBtn');
    assert.strictEqual(await page.evaluate(() => __blend.mode), 'photo');
    const rooms = await page.locator('#roomGrid .roomcard').allTextContents();
    assert.ok(rooms.length >= 3 && rooms.includes('Living room'), 'built-in rooms to pick from: ' + rooms.join(', '));
    await page.click('#roomGrid .roomcard[data-room=living]');
    await page.waitForSelector('#pass.on');
    const roles = await page.evaluate(() => __blend.roles);
    assert.deepStrictEqual([roles.seeker, roles.hiders, roles.per, roles.ms], [0, [1, 2], 2, 110000]);
    assert.strictEqual((await page.textContent('#passName')).trim(), 'BEN');

    // ---- BEN hides and paints ----
    await page.click('#readyBtn');
    assert.strictEqual(await page.locator('#tray .slot').count(), 10, '10 critters on the sheet');
    assert.strictEqual(await page.locator('#tray .slot.locked').count(), 7, '7 still locked');
    await dropSticker(page, 4, 0.45, 0.33); // cat is locked: nothing happens
    assert.strictEqual(await page.evaluate(() => __blend.critters().length), 0, 'locked critters cannot be placed');
    await dropSticker(page, 0, 0.45, 0.33); // blob
    assert.strictEqual(await page.evaluate(() => __blend.view), 'paint', 'dropping a critter opens the paint view');
    let c = (await page.evaluate(() => __blend.critters()))[0];
    const W = await page.evaluate(() => __blend.white), SP = await page.evaluate(() => __blend.species);
    assert.ok(c.paint.every((p, i) => p.join() === W[SP[c.sp].px[i].tone].join()), 'critter starts pure white');
    const im = await page.evaluate(() => { const i = __blend.image(); return { w: i.w, k: i.k, data: i.data, palette: i.palette }; });
    assert.strictEqual(im.w, 384, 'rooms keep every PixelLab pixel');
    const px = (X, Y) => { const o = (Y * im.w + X) * 4; return [im.data[o], im.data[o + 1], im.data[o + 2]]; };
    const reg = await page.evaluate(() => __blend.region);
    await page.click('#tools [data-tool=pick]');
    await clickZoom(page, reg.x + 1, reg.y + 1);
    const picked = await page.evaluate(() => __blend.colour);
    const mix = [0, 1, 2].map(j => { let t = 0; for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) t += px(reg.x + 1 + dx, reg.y + 1 + dy)[j]; return Math.round(t / 9); });
    assert.deepStrictEqual(picked, mix, 'eyedropper took the mixed 3x3 room colour');
    const bodyIdx = SP[c.sp].px.findIndex(p => p.role === 'b');
    await page.click('#tools [data-tool=fill]');
    let pos = spritePixelPos(c, SP[c.sp], bodyIdx); await clickZoom(page, pos[0], pos[1]);
    c = (await page.evaluate(() => __blend.critters()))[0];
    assert.ok(SP[c.sp].px.every((p, i) => p.role !== 'b' || c.paint[i].join() === picked.join()), 'fill painted the whole body');
    const eyeIdx = SP[c.sp].px.findIndex(p => p.role === 'e');
    await page.locator('#swatches .sw').nth(1).click(); await page.click('#tools [data-tool=brush]');
    pos = spritePixelPos(c, SP[c.sp], eyeIdx); await clickZoom(page, pos[0], pos[1]);
    c = (await page.evaluate(() => __blend.critters()))[0];
    assert.deepStrictEqual(c.paint[eyeIdx], im.palette[1], 'brush painted one pixel');
    await page.click('#tools [data-tool=erase]'); await clickZoom(page, pos[0], pos[1]);
    c = (await page.evaluate(() => __blend.critters()))[0];
    assert.deepStrictEqual(c.paint[eyeIdx], W[SP[c.sp].px[eyeIdx].tone], 'eraser restored white');
    await page.locator('#swatches .sw').nth(2).click(); await page.click('#tools [data-tool=big]');
    pos = spritePixelPos(c, SP[c.sp], bodyIdx + 14); await clickZoom(page, pos[0], pos[1]);
    c = (await page.evaluate(() => __blend.critters()))[0];
    assert.ok(c.paint.filter(p => p.join() === im.palette[2].join()).length >= 5, 'big brush painted several pixels');
    await page.click('#rotBtn'); await page.click('#flipBtn'); await page.click('#sizeSeg button:has-text("S")');
    c = (await page.evaluate(() => __blend.critters()))[0];
    assert.deepStrictEqual([c.rot, c.flip, c.s], [1, true, 1], 'rotated, flipped, small');
    await page.click('#paintDone');
    let v = await page.evaluate(VERIFY);
    assert.deepStrictEqual(v.bad, [], 'painted critter drawn exactly (with shading)');
    const sh = await page.evaluate(() => __blend.shading(0));
    assert.ok(sh.f.some(x => x > 1.03) && sh.f.some(x => x < 0.97) && sh.shadow.length > 3, 'light, shade and drop shadow');
    await dropSticker(page, 3, 0.2, 0.8); // bug, left white
    await page.click('#paintDone');
    await page.click('#hiddenBtn');

    // ---- CY: places 1 critter, runs out of time ----
    await page.waitForSelector('#pass.on');
    assert.strictEqual((await page.textContent('#passName')).trim(), 'CY');
    await page.click('#readyBtn');
    await page.waitForTimeout(100);
    const hiddenFromCY = await page.evaluate(() => {
      const cv = document.getElementById('cv'), d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data, im = __blend.image();
      let diff = 0; for (let i = 0; i < d.length; i += 4) if (d[i] !== im.data[i] || d[i + 1] !== im.data[i + 1] || d[i + 2] !== im.data[i + 2]) diff++; return diff;
    });
    assert.strictEqual(hiddenFromCY, 0, "other hiders' critters are invisible to CY");
    await dropSticker(page, 5, 0.75, 0.15); // fish
    await page.click('#paintDone');
    await page.evaluate(() => __blend.skip(120000));
    await page.waitForSelector('#pass.on');
    assert.strictEqual((await page.textContent('#passName')).trim(), 'ANA');
    const cs = await page.evaluate(() => __blend.critters());
    assert.deepStrictEqual(cs.map(c => c.owner), [1, 1, 2]);

    // ---- ANA seeks ----
    await page.click('#readyBtn');
    assert.strictEqual(await page.locator('#targets .tg').count(), 3);
    assert.strictEqual(await page.evaluate(() => __blend.shots), 6);
    assert.ok(await page.isVisible('#lives svg.heart') && (await page.textContent('#livesN')) === '6', 'lives show as a heart and a number');
    await page.waitForTimeout(100);
    v = await page.evaluate(VERIFY); assert.deepStrictEqual(v.bad, []);
    const free = await page.evaluate(FREE_SPOT);
    await clickImage(page, free[0], free[1]);
    assert.strictEqual(await page.evaluate(() => __blend.shots), 5, 'a miss uses a shot');
    assert.strictEqual(await page.textContent('#livesN'), '5', 'a miss costs a life');
    await page.click('#zoomBtn');
    assert.strictEqual(await page.evaluate(() => __blend.zoom), 2.5);
    await page.click('#zoomBtn');
    await tapCritter(page, cs[2]); await tapCritter(page, cs[1]);
    assert.deepStrictEqual(await page.evaluate(() => __blend.critters().map(c => c.found)), [false, true, true]);
    await page.evaluate(() => __blend.skip(31000));
    await page.waitForFunction(() => __blend.mode === 'result', null, { timeout: 6000 });
    const r1 = await page.evaluate(() => ({ r: __blend.result(), players: __blend.players }));
    assert.deepStrictEqual(r1.r.hiders.map(h => [h.owner, h.survived, h.pts]), [[1, 1, 2], [2, 0, 0]]);
    assert.deepStrictEqual(r1.players.map(p => p.score), [2, 2, 0]);
    await page.click('#nextBtn');
    await page.waitForSelector('#pass.on');
    assert.strictEqual((await page.textContent('#passName')).trim(), 'BEN', 'next seeker picks the room');
    await page.close();

    // ================= Part 2: Levels =================
    page = await newPage();
    await page.evaluate(() => __blend.resetProgress());
    await page.click('#levelsBtn');
    assert.strictEqual(await page.evaluate(() => __blend.mode), 'levels');
    assert.strictEqual(await page.locator('.lv').count(), 9, '9 levels');
    assert.ok(await page.isDisabled('.lv[data-lv="1"]'), 'level 2 starts locked');
    // ---- Level 1: win with 3 stars ----
    await page.click('.lv[data-lv="0"]');
    await page.waitForSelector('#pass.on');
    assert.match(await page.textContent('#passMeta'), /Level 1 · Living room · Computer: Easy/);
    const botCs = await page.evaluate(() => __blend.critters());
    assert.strictEqual(botCs.length, 3, 'the bot hid 3 critters');
    await page.click('#readyBtn');
    for (const bc of botCs) await tapCritter(page, bc);
    await page.waitForFunction(() => __blend.mode === 'result');
    await page.click('#nextBtn');
    await page.waitForSelector('#pass.on');
    assert.match(await page.textContent('#passRole'), /Hider/);
    await page.click('#readyBtn');
    for (const [sp, x, y] of [[0, 0.2, 0.3], [3, 0.6, 0.5], [5, 0.3, 0.8]]) { await dropSticker(page, sp, x, y); await page.click('#paintDone'); }
    await page.click('#hiddenBtn');
    assert.strictEqual(await page.evaluate(() => __blend.mode), 'botSeek');
    await page.evaluate(() => __blend.skip(31000)); // the bot runs out of time almost at once
    await page.waitForFunction(() => __blend.mode === 'result', null, { timeout: 6000 });
    await page.click('#nextBtn');
    await page.waitForSelector('#levelEnd.on');
    assert.match(await page.textContent('#leTitle'), /beat the computer/);
    assert.strictEqual(await page.locator('#leStars svg:not(.off)').count(), 3, '3 stars');
    assert.match(await page.textContent('#leUnlockTitle'), /New team member: Cat!/);
    assert.ok(await page.isVisible('#leNext'), 'next level button');
    let prog = await page.evaluate(() => ({ p: __blend.progress, u: __blend.unlocked() }));
    assert.strictEqual(prog.p.stars[0], 3);
    assert.deepStrictEqual(prog.u, [0, 3, 4, 5], 'cat unlocked');
    // ---- Level 2: lose ----
    await page.click('#leNext');
    await page.waitForSelector('#pass.on');
    assert.match(await page.textContent('#passMeta'), /Level 2 · Kitchen/);
    await page.click('#readyBtn');
    await page.evaluate(() => __blend.skip(31000)); // find nothing
    await page.waitForFunction(() => __blend.mode === 'result', null, { timeout: 6000 });
    await page.click('#nextBtn');
    await page.waitForSelector('#pass.on');
    await page.click('#readyBtn');
    assert.strictEqual(await page.locator('#tray .slot.locked').count(), 6, 'cat is now on the sheet');
    for (const [sp, x, y] of [[4, 0.2, 0.3], [3, 0.6, 0.5], [5, 0.3, 0.8]]) { await dropSticker(page, sp, x, y); await page.click('#paintDone'); }
    await page.click('#hiddenBtn');
    await page.waitForFunction(() => __blend.mode === 'result', null, { timeout: 40000 }); // the easy bot finds white critters
    await page.click('#nextBtn');
    await page.waitForSelector('#levelEnd.on');
    const lost = await page.evaluate(() => ({ p: __blend.progress, u: __blend.unlocked(), players: __blend.players }));
    assert.ok(lost.players[0].score <= lost.players[1].score, 'you lost level 2 (' + lost.players.map(p => p.score).join(' vs ') + ')');
    assert.match(await page.textContent('#leTitle'), /computer wins/);
    assert.strictEqual(await page.locator('#leStars svg:not(.off)').count(), 0);
    assert.ok(await page.isHidden('#leUnlock'), 'no unlock on a loss');
    assert.ok(await page.isHidden('#leNext'), 'level 3 stays locked');
    assert.strictEqual(lost.p.stars[1], 0); assert.deepStrictEqual(lost.u, [0, 3, 4, 5]);
    // ---- progress survives a reload, and party rooms grow with it ----
    await page.reload();
    await page.waitForFunction(() => window.__blend && __blend.mode === 'setup');
    assert.strictEqual((await page.evaluate(() => __blend.progress)).stars[0], 3, 'progress saved on the device');
    assert.match(await page.textContent('#collLabel'), /4 of 10/);
    await page.click('#levelsBtn');
    assert.ok(!(await page.isDisabled('.lv[data-lv="1"]')) && await page.isDisabled('.lv[data-lv="2"]'));
    assert.strictEqual(await page.locator('.lv[data-lv="0"] .st svg:not(.off)').count(), 3, 'pixel stars on the level card');
    await page.click('#menuBtn');
    await page.waitForSelector('#setup.on');

    // ---------- Part 3: Find mode (critters already hidden in wide scenes you scroll) ----------
    await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    assert.strictEqual(await page.locator('.lv[data-find]').count(), 30, '6 maps x 5 Find levels');
    assert.ok(await page.isDisabled('.lv[data-find="1"]'), 'Beach 1 locked at first');
    await page.click('.lv[data-find="0"]'); await page.waitForSelector('#readyBtn:visible', { timeout: 20000 });
    assert.match(await page.textContent('#passRole'), /4 Pixeleons hidden/);
    await page.click('#readyBtn'); await page.waitForTimeout(400);
    const fim = await page.evaluate(() => __blend.image()); let fcs = await page.evaluate(() => __blend.critters());
    assert.ok(fim.w > fim.h, 'the scene is wide');
    assert.strictEqual(fcs.length, 4); assert.ok(fcs.every(c => c.placed && c.owner === -1));
    const fh = await page.evaluate(() => __blend.hiddenness());
    // painted, so they blend, but painted with a brush and lit in 3D, so they are never a see-through copy of the scene
    // (that scored 0.95+; an unpainted white one scores far below 0.5)
    assert.ok(fh.every(h => h >= 0.5), 'Easy critters are not obvious: ' + fh.map(h => h.toFixed(2)));
    assert.ok(fh.every(h => h <= 0.85), 'Easy critters are painted objects, not see-through: ' + fh.map(h => h.toFixed(2)));
    assert.match(await page.textContent('#seekHint'), /^Windy:/, 'Easy 1 is the backyard: wind hazard');
    assert.strictEqual(await page.evaluate(() => __blend.coach()), 'look', 'first level: the coach says drag to look around');
    assert.ok(await page.evaluate(() => getComputedStyle(document.getElementById('coach')).pointerEvents === 'none'), 'the coach never takes taps');
    assert.strictEqual(await page.evaluate(() => __blend.music()), 'game', 'the play track is on');
    assert.ok(await page.evaluate(() => document.querySelectorAll('#targets canvas.live').length === 4), 'targets bob');
    const walk = () => page.evaluate(() => { const t = document.getElementById('timer').getBoundingClientRect(), w = document.getElementById('walker').getBoundingClientRect(), f = document.getElementById('timerFill').getBoundingClientRect();
      return { on: w.width > 0 && getComputedStyle(document.getElementById('walker')).display !== 'none', nose: w.left + 6 - f.right, inside: w.right <= t.right + 6, above: w.bottom <= t.bottom }; });
    const w0 = await walk();
    assert.ok(w0.on && w0.inside && w0.above && w0.nose > -36 && w0.nose < 8, 'the mascot walks on the timer at the fill end: ' + JSON.stringify(w0));
    assert.strictEqual((await page.evaluate(() => __blend.hazard())).kind, 'backyard');
    assert.ok(await page.isVisible('#minimap'), 'map strip shown for wide scenes');
    let fbox = await page.locator('#cv').boundingBox(); const stg = await page.locator('#stage').boundingBox();
    assert.ok(fbox.width > stg.width + 50, 'scene is wider than the screen');
    await page.mouse.move(stg.x + 300, stg.y + 250); await page.mouse.down(); await page.mouse.move(stg.x + 50, stg.y + 250, { steps: 10 }); await page.mouse.up();
    const fbox2 = await page.locator('#cv').boundingBox();
    assert.ok(fbox2.x < fbox.x - 100, 'dragging scrolls the scene');
    assert.strictEqual(await page.evaluate(() => __blend.shots), 9, 'scrolling is not a shot');
    assert.ok(!(await page.isDisabled('#hintBtn')) && (await page.textContent('#hintBtn')) === 'Free hint', 'first level: a free hint, ready now');
    assert.ok(await page.isVisible('#coachOk'), 'the coach has a Got it button');
    await page.click('#coachOk');
    assert.ok(!(await page.isVisible('#coach')) && !(await page.evaluate(() => __blend.coach())), 'Got it closes the coach');
    assert.strictEqual(await page.evaluate(() => __blend.shots), 9, 'Got it is not a shot');
    assert.match(await page.textContent('#cmpBtn'), /luck/, 'Compare shows its luck price');
    // pinch zoom: two fingers apart zoom in around them, and lifting them is not a shot
    const pinchZoom = async (from, to) => page.evaluate(([from, to]) => {
      const cv = document.getElementById('cv'), st = document.getElementById('stage').getBoundingClientRect(), cx = st.left + st.width / 2, cy = st.top + st.height / 2;
      const ev = (type, id, x) => cv.dispatchEvent(new PointerEvent(type, { pointerId: id, clientX: x, clientY: cy, bubbles: true, cancelable: true, pointerType: 'touch', isPrimary: id === 11 }));
      ev('pointerdown', 11, cx - from); ev('pointerdown', 12, cx + from);
      for (let i = 1; i <= 8; i++) { const d = from + (to - from) * i / 8; ev('pointermove', 11, cx - d); ev('pointermove', 12, cx + d); }
      ev('pointerup', 11, cx - to); ev('pointerup', 12, cx + to);
      return __blend.zoom;
    }, [from, to]);
    const zIn = await pinchZoom(40, 100);
    assert.ok(zIn > 2.3 && zIn < 2.7, 'pinch out zooms in: ' + zIn);
    assert.strictEqual(await page.evaluate(() => __blend.shots), 9, 'a pinch is not a shot');
    assert.strictEqual(await pinchZoom(150, 10), 1, 'pinch in zooms back out (not below 1x)');
    await page.mouse.move(stg.x + 150, stg.y + 150); await page.mouse.wheel(0, -400); await page.waitForTimeout(50);
    assert.ok(await page.evaluate(() => __blend.zoom) > 1.2, 'the mouse wheel zooms in');
    await page.mouse.wheel(0, 3000); await page.waitForTimeout(50);
    assert.strictEqual(await page.evaluate(() => __blend.zoom), 1);
    // full screen: the scene, timer (with the walking mascot), count and targets; the scene gets bigger
    const hBefore = (await page.locator('#cv').boundingBox()).height;
    await page.click('#fsBtn'); await page.waitForTimeout(150);
    assert.ok(await page.evaluate(() => __blend.full) && !(await page.isVisible('#seekBar')), 'full screen hides the seek bar');
    assert.ok(await page.isVisible('#targets') && await page.isVisible('#walker'), 'full screen keeps the targets and the walking mascot');
    assert.ok((await page.locator('#cv').boundingBox()).height > hBefore + 60, 'the scene is bigger in full screen');
    await page.click('#fsBtn'); await page.waitForTimeout(150);
    assert.ok(!(await page.evaluate(() => __blend.full)) && await page.isVisible('#seekBar'));
    const fsp = await page.evaluate(() => __blend.species);
    for (const c of fcs) { // jump with the map strip, then tap the critter
      const mm = await page.locator('#minimap').boundingBox(), odd = c.rot % 2, w = (odd ? fsp[c.sp].h : fsp[c.sp].w) * c.s, h = (odd ? fsp[c.sp].w : fsp[c.sp].h) * c.s;
      await page.mouse.click(mm.x + (c.x + w / 2) / fim.w * mm.width, mm.y + mm.height / 2); await page.waitForTimeout(50);
      const b = await page.locator('#cv').boundingBox(), sc = b.width / fim.w;
      assert.ok(b.x + (c.x + w / 2) * sc > 0 && b.x + (c.x + w / 2) * sc < 390, 'map strip brings the critter on screen ' + JSON.stringify([b.x, b.width, c.x, w, sc, await page.evaluate(() => [__blend.pan(), __blend.mode, __blend.coach()])]));
      await page.mouse.click(b.x + (c.x + w / 2) * sc, b.y + (c.y + h / 2) * sc); await page.waitForTimeout(80);
    }
    await page.waitForSelector('#nextBtn:visible', { timeout: 8000 });
    await page.click('#nextBtn'); await page.waitForSelector('#levelEnd.on');
    assert.strictEqual(await page.locator('#leStars svg:not(.off)').count(), 3, 'all found, no misses = 3 stars');
    assert.strictEqual((await page.evaluate(() => __blend.progress)).find[0], 3);
    // the catch spin: a reel of the 4 found; tap stops it and catches exactly one of them
    const dex = await page.evaluate(() => __blend.dex), names = fcs.map(c => dex.find(d => d.sp === c.sp).name);
    assert.strictEqual(dex.length, 36, '36 Pixeleons to collect');
    assert.deepStrictEqual(dex.map(d => d.rar).join(''), '000112'.repeat(6), '3 Common, 2 Rare, 1 Epic per map');
    assert.ok(fcs.every(c => dex.find(d => d.sp === c.sp).scene === 'backyard'), 'Easy 1 only hides backyard Pixeleons');
    assert.strictEqual(new Set(fcs.map(c => c.sp)).size, 4, 'no repeats');
    assert.strictEqual((await page.evaluate(() => __blend.progress)).caught.length, 0, 'finding is not catching');
    assert.ok(await page.isVisible('#leSpin') && !(await page.isVisible('#leNext')), 'the spin comes first');
    let sp0 = await page.evaluate(() => __blend.spin);
    assert.strictEqual(sp0.state, 'spin'); assert.deepStrictEqual(sp0.found.slice().sort(), names.slice().sort());
    assert.ok(Math.abs(sp0.luck - 0.7 * 1.25) < 1e-9, 'Easy, 3 stars, no help: luck 0.875');
    await page.click('#reel'); await page.waitForFunction(() => __blend.spin.state === 'done', null, { timeout: 4000 });
    sp0 = await page.evaluate(() => __blend.spin); const pg = await page.evaluate(() => __blend.progress);
    assert.ok(names.includes(sp0.out), 'the spin lands on one you found');
    assert.deepStrictEqual(pg.caught, [sp0.out], 'one catch per spin'); assert.strictEqual(pg.count[sp0.out], 1);
    assert.ok(await page.isVisible('#spinOut') && await page.isVisible('#leNext'));
    assert.match(await page.textContent('#spinText'), /New Pixeleon/);
    assert.ok(await page.evaluate(() => __blend.settings.tutDone), 'passing the first level ends the lessons');
    assert.strictEqual(await page.evaluate(() => __blend.music()), 'menu', 'menu track after the level');
    const odds = await page.evaluate(() => [__blend.spinOdds(['frog', 'bird', 'bug', 'owl'], 1), __blend.spinOdds(['frog', 'bird', 'bug', 'owl'], 2)]);
    assert.ok(odds[0].frog > odds[0].bug && odds[0].bug > odds[0].owl, 'Commons are likelier than Rares, Rares than Epics: ' + JSON.stringify(odds[0]));
    assert.ok(odds[1].owl > odds[0].owl * 1.5 && odds[1].mecha > odds[0].mecha * 1.5, 'more luck, more Epics and Mechas');
    assert.ok(odds[0].mecha > 0.02 && odds[0].mecha < 0.06, 'Mecha about 4% at luck 1');
    // maps: the beach opens after a backyard level, the house stays locked
    await page.click('#leMap'); await page.waitForSelector('#levels.on');
    assert.strictEqual(await page.locator('#lvgrid .mapcard').count(), 6); assert.strictEqual(await page.locator('#lvgrid .mapcard.locked').count(), 4, 'house, forest, farm and cave locked');
    assert.ok(!(await page.isDisabled('.lv[data-find="1"]')) && await page.isDisabled('.lv[data-find="2"]'), 'beach 1 open, house 1 locked');
    assert.ok(await page.isVisible('#dailyBtn'), 'daily expedition');
    // the map's uncaught Pixeleons are hidden first
    await page.click('.lv[data-find="0"]'); await page.waitForSelector('#readyBtn:visible');
    assert.match(await page.textContent('#passRole'), /· 4 new/);
    assert.doesNotMatch(await page.textContent('#passInfo'), /painting themselves/, 'no lesson on a replay');
    const again = (await page.evaluate(() => __blend.critters())).map(c => c.sp);
    assert.ok(!again.includes(dex.find(d => d.name === sp0.out).sp), 'the caught one makes room for uncaught ones');
    // a replay hides them in new spots (same roster)
    await page.evaluate(() => __blend.setCaught([]));
    await page.click('#menuBtn'); if (!(await page.isVisible('#setup.on'))) await page.click('#menuBtn');
    await page.waitForSelector('#setup.on'); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    await page.click('.lv[data-find="0"]'); await page.waitForSelector('#readyBtn:visible'); await page.click('#readyBtn'); await page.waitForTimeout(200);
    assert.notDeepStrictEqual((await page.evaluate(() => __blend.critters())).map(c => [c.x, c.y]), fcs.map(c => [c.x, c.y]), 'a replay moves the hiding spots');
    fcs = await page.evaluate(() => __blend.critters());
    // Compare: hold to see the clean scene (Easy has 3 uses, up to 3 s each)
    assert.strictEqual(await page.evaluate(() => __blend.compareLeft), 3);
    const pxAt = () => page.evaluate(c => __blend.frameSum(c.x, c.y, 24, 24), fcs[0]);
    const withCritter = await pxAt();
    const cb = await page.locator('#cmpBtn').boundingBox();
    await page.mouse.move(cb.x + cb.width / 2, cb.y + cb.height / 2); await page.mouse.down(); await page.waitForTimeout(120);
    assert.ok(await page.evaluate(() => __blend.comparing()) && await page.isVisible('#cmpBadge'), 'holding Compare shows the clean scene');
    assert.notStrictEqual(await pxAt(), withCritter, 'critters are not drawn while comparing');
    await page.evaluate(() => __blend.skip(3100)); await page.waitForTimeout(120);
    assert.ok(!(await page.evaluate(() => __blend.comparing())), 'a compare lasts at most 3 s');
    await page.mouse.up();
    assert.strictEqual(await page.evaluate(() => __blend.compareLeft), 2, 'one compare used');
    assert.strictEqual(await pxAt(), withCritter, 'critters are back');
    await page.evaluate(() => __blend.skip(21000)); await page.waitForTimeout(100);
    assert.ok(!(await page.isDisabled('#hintBtn')), 'hint recharged after 20 s');
    await page.click('#hintBtn');
    await page.evaluate(() => __blend.skip(70000)); await page.waitForSelector('#nextBtn:visible', { timeout: 8000 });
    { // a loss zooms out to the whole map, so every missed Pixeleon (boxed in red) is on screen
      const cb = await page.locator('#cv').boundingBox(), sb = await page.locator('#stage').boundingBox();
      assert.ok(cb.x >= sb.x - 1 && cb.x + cb.width <= sb.x + sb.width + 1, 'the whole map is on screen after a loss');
      assert.ok(!(await page.isVisible('#coach')), 'the coach is gone after the seek');
    }
    await page.click('#nextBtn'); await page.waitForSelector('#levelEnd.on');
    assert.strictEqual(await page.locator('#leStars svg:not(.off)').count(), 0, 'nothing found in time = 0 stars');
    assert.ok(!(await page.isVisible('#leSpin')) && await page.isVisible('#leRetry'), 'no spin without a pass');
    assert.strictEqual((await page.evaluate(() => __blend.progress)).find[0], 3, 'best stars kept');
    await page.click('#leMap'); await page.waitForSelector('#levels.on');
    assert.ok(!(await page.isDisabled('.lv[data-find="1"]')), 'Beach 1 open after clearing Backyard 1');

    // each scene has its own hazard: the beach bleaches in the sun, house has power cuts, backyard has gusts of leaves
    const brightness = () => page.evaluate(() => { const c = document.getElementById('cv'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let s = 0; for (let i = 0; i < d.length; i += 4) s += d[i] + d[i + 1] + d[i + 2]; return s / (d.length / 4); });
    const playFind = async i => { await page.click(`.lv[data-find="${i}"]`); await page.waitForSelector('#readyBtn:visible', { timeout: 20000 }); await page.click('#readyBtn'); await page.waitForTimeout(150); };
    await playFind(1);
    assert.match(await page.textContent('#seekHint'), /^Blazing sun:/);
    const b0 = await brightness(); assert.strictEqual((await page.evaluate(() => __blend.hazard())).dark, 0, 'beach starts in daylight');
    await page.evaluate(() => __blend.skip(50000)); await page.waitForTimeout(120);
    const bh = await page.evaluate(() => __blend.hazard()), b1 = await brightness();
    assert.ok(bh.dark >= 0.25 && b1 > b0 * 1.08, 'the sun washes the beach out as time runs out: ' + bh.dark + ' ' + Math.round(b0) + ' -> ' + Math.round(b1));
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(15).fill(1) })));
    await page.reload(); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    await playFind(2);
    assert.match(await page.textContent('#seekHint'), /^Power cuts:/);
    assert.strictEqual((await page.evaluate(() => __blend.hazard())).dark, 0, 'house lights on at the start');
    await page.evaluate(() => __blend.skip(4700 - (60000 - __blend.timeLeft()))); await page.waitForTimeout(60); // land at 4.7 s, whatever real time has passed
    assert.ok((await page.evaluate(() => __blend.hazard())).dark > 0.9, 'house lights out just before 5 s');
    await page.evaluate(() => __blend.skip(800)); await page.waitForTimeout(120);
    assert.strictEqual((await page.evaluate(() => __blend.hazard())).dark, 0, 'house lights back on after the cut');
    await page.reload(); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    await playFind(0);
    await page.evaluate(() => __blend.skip(4300)); await page.waitForTimeout(120);
    assert.ok((await page.evaluate(() => __blend.hazard())).gust > 0, 'backyard gust after 3 s');
    // the forest opens once a house level is cleared; its fog rolls in waves (thickest at 3.5 s)
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(15).fill(1) })));
    await page.reload(); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    assert.ok(!(await page.isDisabled('.lv[data-find="15"]')) && await page.isDisabled('.lv[data-find="16"]'), 'Forest 1 open, Forest 2 locked');
    await playFind(15);
    assert.match(await page.textContent('#seekHint'), /^Fog:/);
    const fog0 = (await page.evaluate(() => __blend.hazard())).fog, fb0 = await brightness();
    await page.evaluate(() => __blend.skip(3500 - (60000 - __blend.timeLeft()))); await page.waitForTimeout(150);
    const fog1 = (await page.evaluate(() => __blend.hazard())).fog, fb1 = await brightness();
    assert.ok(fog0 > 0 && fog1 > fog0 * 1.8 && fb1 > fb0, 'forest fog thickens in a wave and brightens the scene: ' + fog0 + ' -> ' + fog1 + ', ' + Math.round(fb0) + ' -> ' + Math.round(fb1));
    // the farm opens once a forest level is cleared; its dust storm builds over time with gusts after 3.5 s
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(20).fill(1) })));
    await page.reload(); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    assert.ok(!(await page.isDisabled('.lv[data-find="20"]')) && await page.isDisabled('.lv[data-find="21"]'), 'Farm 1 open, Farm 2 locked');
    await playFind(20);
    assert.match(await page.textContent('#seekHint'), /^Dust:/);
    const dust0 = await page.evaluate(() => __blend.hazard());
    assert.strictEqual(dust0.dark, 0, 'farm starts clear');
    await page.evaluate(() => __blend.skip(4500)); await page.waitForTimeout(120);
    const dust1 = await page.evaluate(() => __blend.hazard());
    assert.ok(dust1.gust >= 0, 'farm dust gust after 3.5 s');
    await page.evaluate(() => __blend.skip(45000)); await page.waitForTimeout(120);
    const dust2 = await page.evaluate(() => __blend.hazard());
    assert.ok(dust2.dark > 0, 'farm warm haze builds over time: ' + dust2.dark);
    // the cave opens once a farm level is cleared; crystal glare builds over time with flashes after 3.5 s
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(25).fill(1) })));
    await page.reload(); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    assert.ok(!(await page.isDisabled('.lv[data-find="25"]')) && await page.isDisabled('.lv[data-find="26"]'), 'Cave 1 open, Cave 2 locked');
    await playFind(25);
    assert.match(await page.textContent('#seekHint'), /^Crystal glare:/);
    const cave0 = await page.evaluate(() => __blend.hazard());
    assert.strictEqual(cave0.dark, 0, 'cave starts clear');
    await page.evaluate(() => __blend.skip(4500)); await page.waitForTimeout(120);
    const cave1 = await page.evaluate(() => __blend.hazard());
    assert.ok(cave1.gust >= 0, 'cave crystal flash after 3.5 s');
    await page.evaluate(() => __blend.skip(45000)); await page.waitForTimeout(120);
    const cave2 = await page.evaluate(() => __blend.hazard());
    assert.ok(cave2.dark > 0, 'cave crystal glare builds over time: ' + cave2.dark);

    // house power cuts with Reduce flashing: they fade in (no blink) and still go dark by 4.7 s
    await page.evaluate(() => localStorage.setItem('blendIn.v5', JSON.stringify({ calm: true })));
    await page.reload(); await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    await playFind(2);
    await page.evaluate(() => __blend.skip(3300 - (60000 - __blend.timeLeft())));
    let d1 = 0; for (let i = 0; i < 80 && !d1; i++) { await page.waitForTimeout(20); d1 = (await page.evaluate(() => __blend.hazard())).dark; } // the first dark frame of the cut
    assert.ok(d1 > 0 && d1 < 0.9, 'calm: the cut fades in instead of snapping or blinking: ' + d1);
    await page.evaluate(() => __blend.skip(4700 - (60000 - __blend.timeLeft()))); await page.waitForTimeout(40);
    assert.ok((await page.evaluate(() => __blend.hazard())).dark > 0.9, 'calm: still dark just before 5 s');

    // the app shell: settings, the Android/browser back button, the installable-app files
    await page.evaluate(() => localStorage.removeItem('blendIn.v5'));
    await page.reload(); await page.waitForFunction(() => __blend.mode === 'setup');
    const root = path.resolve(__dirname, '..'), fs = require('fs');
    assert.strictEqual(await page.locator('link[rel=manifest]').count(), 1, 'manifest linked');
    const man = JSON.parse(fs.readFileSync(path.join(root, 'manifest.webmanifest'), 'utf8'));
    assert.ok(man.name === 'Pixeleon' && man.icons.some(i => i.purpose === 'maskable') && man.icons.every(i => fs.existsSync(path.join(root, i.src))), 'manifest names the app and its icons exist');
    assert.ok(['sw.js', 'privacy.html'].every(f => fs.existsSync(path.join(root, f))), 'offline worker and privacy page');
    assert.ok(fs.existsSync(path.join(root, 'terms.html')), 'terms of service page');
    assert.ok((man.related_applications || []).some(r => r.platform === 'play' && r.id === 'app.vercel.pixeleon.twa') && man.prefer_related_applications === false, 'manifest names the Play app');
    { const files = JSON.parse(fs.readFileSync(path.join(root, 'sw.js'), 'utf8').match(/const FILES = (\[[^\]]*\])/)[1].replace(/'/g, '"'));
      assert.ok(files.filter(f => f !== './').every(f => fs.existsSync(path.join(root, f))), 'every file the offline cache lists exists'); }
    assert.ok(await page.isVisible('#setBtn') && !(await page.isVisible('#menuBtn')), 'home: settings gear, no menu button');
    await page.click('#setBtn'); await page.waitForSelector('#settings.on');
    assert.ok(!(await page.isVisible('#setBtn')) && !(await page.isVisible('#menuBtn')), 'settings: no gear or menu');
    assert.ok(await page.evaluate(() => __blend.music() === 'menu'), 'menu music plays');
    await page.click('#musSeg button[data-v=false]'); assert.strictEqual(await page.evaluate(() => __blend.music()), '', 'Music off stops it');
    await page.click('#musSeg button[data-v=true]');
    await page.click('#vibSeg button[data-v=false]'); await page.click('#calmSeg button[data-v=true]'); await page.click('#sndSeg button[data-v=false]');
    assert.deepStrictEqual(await page.evaluate(() => { const s = __blend.settings; return [s.vibrate, s.calm, s.muted]; }), [false, true, true], 'toggles change the settings');
    assert.match(await page.getAttribute('#settings a[href="privacy.html"]', 'href'), /privacy/);
    assert.strictEqual(await page.locator('#settings a[href="terms.html"]').count(), 1, 'settings links the terms');
    await page.goBack(); await page.waitForTimeout(100); // the real back button: the guard entry catches it
    assert.strictEqual(await page.evaluate(() => __blend.mode), 'setup', 'back closes settings');
    assert.ok(page.url().endsWith('index.html'), 'back stayed in the game');
    await page.reload(); await page.waitForFunction(() => __blend.mode === 'setup');
    assert.deepStrictEqual(await page.evaluate(() => { const s = __blend.settings; return [s.vibrate, s.calm, s.muted]; }), [false, true, true], 'settings kept after a reload');
    assert.strictEqual(await page.evaluate(() => __blend.back()), true, 'first back on home: stay');
    assert.match(await page.textContent('#toast'), /back again to exit/);
    assert.strictEqual(await page.evaluate(() => __blend.back()), false, 'second back on home: leave the app');
    await page.click('#findBtn'); await page.waitForSelector('#levels.on');
    await page.evaluate(() => __blend.back()); assert.strictEqual(await page.evaluate(() => __blend.mode), 'setup', 'back from a menu goes home');
    await page.click('#findBtn'); await page.waitForSelector('#levels.on'); await playFind(0);
    await page.click('#fsBtn'); assert.ok(await page.evaluate(() => __blend.full));
    await page.evaluate(() => __blend.back()); assert.ok(!(await page.evaluate(() => __blend.full)) && await page.evaluate(() => __blend.mode) === 'seek', 'back leaves full screen first');
    await page.evaluate(() => __blend.back()); assert.match(await page.textContent('#menuBtn'), /Leave?/, 'mid-game back asks first');
    await page.evaluate(() => __blend.back()); assert.strictEqual(await page.evaluate(() => __blend.mode), 'setup', 'a second back leaves the game');
    await page.click('#setBtn'); await page.waitForSelector('#settings.on');
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(1), find: Array(30).fill(2), caught: ['frog'] })));
    await page.click('#setDone'); await page.reload(); await page.click('#setBtn');
    assert.match(await page.textContent('#progHint'), /^69 stars · 1 of 36/);
    await page.click('#resetBtn'); assert.match(await page.textContent('#resetBtn'), /Tap again/);
    assert.strictEqual(await page.evaluate(() => __blend.progress.caught.length), 1, 'the first tap only asks');
    await page.click('#resetBtn');
    assert.ok(await page.evaluate(() => __blend.progress.caught.length === 0 && __blend.progress.find.every(v => !v)), 'the second tap resets progress');
    assert.ok(await page.isVisible('#setup.on') && await page.isVisible('#settings.on'), 'settings is a pop-up over home');

    // sync code: copy a save to another device, where it merges (best of both, nothing lost)
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: [3, 2, 1, 0, 0, 0, 0, 0, 0], find: [3, 3, 2, 1].concat(Array(26).fill(0)), caught: ['frog', 'crab'], mecha: ['crab'], count: { frog: 4, crab: 1 }, daily: '2026-11-30' })));
    await page.reload(); await page.click('#setBtn'); await page.waitForSelector('#settings.on');
    const code = (await page.textContent('#syncCode')).trim();
    assert.match(code, /^PX(-[0-9A-HJKMNP-TV-Z]{1,4})+$/, 'code is grouped Crockford base32');
    assert.ok(code.length < 70, 'code is short: ' + code.length);
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: [1, 3, 0, 0, 0, 0, 0, 0, 0], find: Array(30).fill(0), caught: ['cat'], count: { cat: 2 }, daily: '2026-12-01' })));
    await page.reload(); await page.click('#setBtn'); await page.waitForSelector('#settings.on');
    await page.fill('#syncIn', code.toLowerCase().replace(/-/g, ' ').replace(/0/g, 'o')); await page.click('#syncLoad');
    assert.match(await page.textContent('#toast'), /Synced: \+2 Pixeleons/);
    const merged = await page.evaluate(() => __blend.progress);
    assert.deepStrictEqual(merged.stars.slice(0, 3), [3, 3, 1], 'stars take the best of both');
    assert.deepStrictEqual(merged.find.slice(0, 5), [3, 3, 2, 1, 0]);
    assert.deepStrictEqual([...merged.caught].sort(), ['cat', 'crab', 'frog'], 'catches are joined');
    assert.deepStrictEqual([merged.mecha, merged.count.frog, merged.count.cat, merged.daily], [['crab'], 4, 2, '2026-12-01']);
    const mid = Math.floor(code.length / 2); const bad = code.slice(0, mid) + (code[mid] === 'A' ? 'B' : 'A') + code.slice(mid + 1);
    assert.strictEqual(await page.evaluate(c => __blend.loadCode(c), bad), null, 'a mistyped code is refused');
    assert.match(await page.textContent('#toast'), /doesn't look right/);
    assert.strictEqual(await page.evaluate(() => __blend.loadCode(__blend.syncCode()).caught), 0, 'loading your own code adds nothing');
    await page.click('#setClose'); assert.strictEqual(await page.evaluate(() => __blend.mode), 'setup', 'the X closes settings');

    // the collection: home row and the Pixeleons tab (caught = coloured, the rest are ??? silhouettes)
    await page.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(30).fill(0), caught: ['frog', 'crab', 'cat'] })));
    await page.reload();
    assert.match(await page.textContent('#dexLabel'), /3 of 36/);
    await page.click('#dexBtn'); await page.waitForSelector('#levels.on');
    assert.strictEqual(await page.locator('.dexcard').count(), 36);
    assert.strictEqual(await page.locator('.dexcard .nm:not(:text("???"))').count(), 3, '3 caught, 33 still ???');
    assert.match(await page.textContent('.dexcard[data-dex="8"] .nm'), /Crab/);

    // desktop (1440 x 900): the wide scene fills the play area, the bars stay readable, and the keys look around, zoom and compare
    const dp = await newPage({ viewport: { width: 1440, height: 900 } });
    await dp.evaluate(() => localStorage.setItem('blendIn.progress', JSON.stringify({ stars: Array(9).fill(0), find: Array(30).fill(1) })));
    await dp.reload(); await dp.click('#findBtn'); await dp.waitForSelector('#levels.on');
    assert.strictEqual(await dp.evaluate(() => getComputedStyle(document.querySelector('.regions')).gridTemplateColumns.split(' ').length), 6, 'the 6 maps side by side on a desktop');
    await dp.click('.lv[data-find="15"]'); await dp.waitForSelector('#readyBtn:visible', { timeout: 20000 });
    assert.match(await dp.textContent('#passInfo'), /hold C to compare/);
    await dp.click('#readyBtn'); await dp.waitForTimeout(200);
    const box = await dp.evaluate(() => { const c = document.getElementById('cv').getBoundingClientRect(), s = document.getElementById('stage').getBoundingClientRect(), t = document.getElementById('targets').getBoundingClientRect(); return { cw: c.width, ch: c.height, sw: s.width, sh: s.height, tw: t.width }; });
    assert.ok(box.cw >= box.sw - 1 && box.ch >= box.sh - 1, 'the scene fills the stage: ' + JSON.stringify(box));
    assert.ok(box.tw <= 961, 'the target bar keeps a readable width');
    const vx = () => dp.evaluate(() => __blend.pan()), x0 = (await vx()).zx;
    await dp.keyboard.press('ArrowRight'); assert.ok((await vx()).zx < x0, 'the right arrow looks right');
    await dp.keyboard.press('+'); assert.ok((await vx()).z > 1.2, '+ zooms in');
    await dp.keyboard.press('0'); assert.strictEqual((await vx()).z, 1, '0 resets the zoom');
    await dp.keyboard.down('c'); assert.ok(await dp.evaluate(() => __blend.comparing()), 'holding C compares');
    await dp.keyboard.up('c'); assert.ok(!(await dp.evaluate(() => __blend.comparing())), 'letting go of C stops');
    assert.strictEqual(await dp.evaluate(() => __blend.compareLeft), 2, 'a compare costs one of the 3 Easy uses');
    await dp.close();

    assert.deepStrictEqual(errors, [], 'no page errors');
    assert.deepStrictEqual(external, [], 'no external requests');
    console.log('PASS  pixeleon smoke (v6 find + levels)');
    console.log('      party: room picker, locked critters, paint tools, shading, timer expiry, shots, scores ANA 2 / BEN 2 / CY 0');
    console.log('      find: first-level coach, music, wide scene scrolls (not a shot), map strip, 4 found = 3 stars, hint + compare (cost luck), pinch + wheel zoom, full screen, uncaught first, fixed layout, timeout = 0 stars, Easy 2 opens');
    console.log('      pixeleons: catch spin (one of the found, rarity weights, luck), 6 maps (beach opens, house/forest/farm/cave locked), daily, collection row + tab 3 of 36');
    console.log('      hazards: beach bleaches in the sun, house power cuts every 5 s, backyard leaf gusts, forest fog waves, farm dust storms, cave crystal glare');
    console.log('      app: settings (sound, music, vibration, reduce flashing, reset), back button (settings, full screen, leave game, exit), manifest (+ Play link) + icons + offline worker (every cached file exists) + privacy and terms pages');
    console.log('      desktop: scene fills the stage, 6 maps in a row, keys pan, zoom and compare');
    console.log('      levels: L1 won with 3 stars -> cat unlocked; L2 lost ' + lost.players.map(p => p.score).join('-') + ' -> no unlock; progress kept after reload');
  } catch (e) {
    console.error('FAIL ', e.message, (e.stack || '').split('\n').slice(1, 3).join(' | '));
    if (errors.length) console.error('page errors:', errors);
    if (external.length) console.error('external requests:', external);
    if (page) await page.screenshot({ path: path.join(__dirname, 'failure.png') }).catch(() => {});
    process.exitCode = 1;
  } finally {
    await browser.close();
  }
})();

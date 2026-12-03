# Pixeleon: notes for Claude

Formerly "Blend In". The storage keys (`blendIn.v5`, `blendIn.progress`) and the test hook `window.__blend` keep the old name on purpose, so saved progress isn't lost.

## Files
- `index.html`: the whole game. The first `<script>` holds `window.BLEND_ROOMS = [{id, name, src}]`: the 6 built-in rooms as base64 PNGs, plus 4 wide Find scenes (`scene_house`, `scene_backyard`, `scene_beach`, `scene_forest`) as base64 PNGs (one very long line, so don't edit it by hand; regenerate it instead). The second `<script>` is the game. There are no frameworks and no external requests.
- `tests/smoke.js`: Playwright smoke test at 390x844 (plus one desktop run at 1440x900). It uses `__blend.skip(ms)` to fast-forward timers. It covers:
  - **Removed features stay gone:** no file inputs, camera or selfie UI.
  - **Party (3 players):** room picker. Locked critters can't be dragged. BEN uses every paint tool and pose, and each result is asserted, including the mixed eyedropper. Every critter pixel is checked against paint × shading. CY can't see BEN's critters and times out.
  - **Seek:** shots, a miss costs a shot, zoom, finds, then the scores.
  - **Levels:**
    - Home shows Play (Backyard 1), the daily and 4 `.mode` buttons; party setup (with picture detail) is on its own screen.
    - Level 2 starts locked.
    - L1 is won with 3 stars, unlocking the cat and opening L2.
    - L2 is lost: no unlock, and L3 stays locked.
    - Progress survives a reload.
  - **Find:**
    - There are 20 levels on 4 map cards, and Beach 1 starts locked.
    - The scene is wider than the screen. A drag scrolls it and doesn't cost a shot.
    - The map strip brings each critter on screen. Finding all 4 gives 3 stars.
    - The hint starts charging and Compare shows its luck price. A pinch zooms in and out (1–4x) and isn't a shot, the mouse wheel zooms, and full screen hides the bars and makes the scene bigger.
    - Finding isn't catching: the catch spin shows the 4 found, luck 0.875 (Easy, 3 stars), and a tap catches exactly one of them. `spinOdds` checks Common > Rare > Epic, more luck = more Epics and Mechas, Mecha ≈ 4%.
    - After that, Beach 1 is open, the house and forest maps are locked, and the daily button shows. The replay hides "4 new" and not the caught one.
    - With the same collection, a level gives the same layout. Compare hides the critters for up to 3 s (3 uses on Easy) and the hint recharges after 20 s.
    - A timeout gives 0 stars and no spin, but the best stars are kept. Beach 1 stays open.
    - The Easy critters' hiddenness is ≥ 0.6.
    - The 4 finds are all from the backyard roster, with no repeats; rarities are 3/2/1 per map. The collection row and tab show 3 of 24 for a saved `caught`.
  - **Coach, music, motion:** Find 1 starts with the coach on `look` (never takes taps), the `game` track plays and the 4 targets bob; passing it sets `tutDone` and the replay has no lesson; the menu track plays in settings and Music off stops it.
  - **App shell:** settings is a pop-up over home (the X closes it). Sync code: a code from one save loaded into another merges (best stars, joined catches, max counts, the later daily), tolerates lowercase, spaces and O for 0; a mistyped code is refused; your own code adds nothing. With Reduce flashing the house cut fades in (first dark frame < 0.9) and is still > 0.9 at 4.7 s. The manifest is linked and its icons, `sw.js` and `privacy.html` exist. The gear shows only on home; the settings toggles save and survive a reload; the real back button (`goBack`) closes settings and stays in the game; back on home stays once (toast) then leaves; back from a menu goes home; mid-game it leaves full screen, then asks, then leaves. Reset progress needs two taps.
  - **Hazards:** the beach gets darker, the house lights go out just before 5 s (the test skips to 4.7 s measured from `timeLeft`) and come back, a backyard gust starts after 3 s, and with the house cleared Forest 1 opens and its fog is thicker (and the scene brighter) at 3.5 s than at the start.
  - **Desktop (1440x900):** the 4 maps are in one row (`.regions`); in Forest 1 the intro mentions the keys, the scene covers the stage, the target bar is at most 960 px wide, the right arrow pans, + zooms, 0 resets, holding C compares (one of 3 Easy uses) and letting go stops.
  - **Always:** no page errors and no external requests.
- `manifest.webmanifest`, `sw.js`, `icons/` (`tests/fixtures/make_icons.py` from `hero/mascot.png`: `icon-192`, `icon-512`, `maskable-512`), `privacy.html`: the installable app. `sw.js` is a stale-while-revalidate cache (`VERSION` `pixeleon-v1`; bump it on release) and is registered only over http(s), so `file://` and the tests make no requests. `privacy.html` has no personal contact details (it points to the Play listing).
- `tests/bench_find.js`: the Find hiding benchmark. It loads all 20 Find levels and prints the hiddenness per set. `FIND_AI='{"hard":{...}}'` in the environment overrides the config without editing the game.
- `tests/screenshots.js`: writes `tests/shots/`.
- `tests/fixtures/`: the rooms `living`, `kitchen`, `garden`, `bedroom`, `library`, `beach` (`.png`), the Find scenes `scene_*.png`, `room.jpg`, and the generators. `make_forest_scene.py` draws `scene_forest.png` in code and `make_forest_critters.py` draws the Forest's 6 Pixeleons (shapes on a 32×32 grid → the same 4-tone map, plus hand-placed eyes and markings; writes `rows.json` and 8× previews). Both are placeholders: see **PixelLab to-do**. `make_rooms_pixellab.py` makes the rooms with PixelLab: a 192×256 Pixen image each, saved 2× as 384×512; both details (`DETAIL`, 384 px, k 4, 32 or 64 colours) keep every pixel (1 generation per room). `make_rooms.py` / `make_living_room.py` are the old code-drawn JPEG rooms, kept as an offline fallback (`make_embed.py` uses a `.png` when there is one, else the `.jpg`). `make_scenes_pixellab.py` makes the Find scenes with the PixelLab API: a 768×288 Pro image at native pixel scale, centred on 1024×384, then the border outpainted in overlapping 200×200 `/inpaint` windows with the core's palette (about 37 generations per scene). `make_scenes.py` is the old code-drawn version, kept as an offline fallback. `make_embed.py` rebuilds the `BLEND_ROOMS` line.

To regenerate: run `python3 tests/fixtures/make_rooms_pixellab.py /tmp/rooms` and/or `python3 tests/fixtures/make_scenes_pixellab.py /tmp/sc [house|backyard|beach]`, copy the images into `tests/fixtures/`, then run `python3 tests/fixtures/make_embed.py`. Ids must match `ROOMS` and `SCENES[].img`.

## PixelLab to-do (when there are credits)
The Forest was made without PixelLab (the account ran out). Replace these, then delete this section:
- [ ] **Forest scene** (~37 generations): add a `forest` entry to `SCENES` in `make_scenes_pixellab.py` (core: a deep wood seen from the side, mossy trunks, ferns, logs, stumps, rocks, mushrooms, leaf litter; plus top/bottom/side prompts), run `python3 tests/fixtures/make_scenes_pixellab.py /tmp/sc forest`, copy `scene_forest.png` into `tests/fixtures/`, run `make_embed.py`, then `node tests/bench_find.js` and retune `FIND_AI` if the Forest drifts from the targets.
- [ ] **Forest Pixeleons** (~12 generations): add squirrel, toadstool, beetle, fox, badger, deer to `CRITTERS` in `make_critters_pixellab.py`, run it with size 32, and paste each `rows`/`tone` over the `hand: true` entries in `SPECIES_DEFS` (drop `hand: true`). Keep the names, so saves keep their catches.
- Check the balance first: `GET https://api.pixellab.ai/v2/balance`.

## Rules (keep in sync with README)
- **Critters (Pixeleons):** `SPECIES` = 24 sprites: 18 PixelLab 32×32 ones (`tests/fixtures/critters/*32.png`, `make_critters_pixellab.py`) converted to `SPECIES_DEFS` rows (`o` outline/shade, `b` body, `e` eyes and dark lines) plus a `tone` map (0 outline, 1 shadow, 2 body, 3 highlight). 0–9 = the team (`PLAY_SPECIES`: 0 blob, 1 lizard, 2 bird, 3 bug, 4 cat, 5 fish, 6 snail, 7 mouse, 8 frog, 9 owl), 10–17 = spider, hamster, hedgehog, crab, starfish, seagull, turtle, octopus (Find only), 18–23 = the Forest's squirrel, toadstool, beetle, fox, badger, deer, hand-drawn in code for now (`make_forest_critters.py`, marked `hand: true`; see **PixelLab to-do**). `HD_SPECIES` = all 24.
  - Cell size `sizeS(mult)`: Find draws them at s = 1 (one pixel per scene pixel). Rooms are 384 wide with k 4, so S/M/L = s 1/2/3, the same on-screen sizes as the old critters.
  - Paint: Fill on the still-white body paints all of it (not the outline); otherwise it floods the same colour. Big = a 5×5 round brush.
  - Find critters: The bot paints them with `paint: 'scene'` (`scenePaint`): colours from the spot under each pixel, styled by the tone map (outline pulled toward the darkest local colour). `ink` = how much of that styling shows, `flat` = flat fill vs the spot's texture. `hidOf` counts a critter as √(px/100) × s / k in size (~1 for M in a room, ~0.7 in Find).
  - Tray, team row and unlocks only use `PLAY_SPECIES`.
- **Pixeleons (the collection):** players call the critters Pixeleons in all UI text (code names keep "critter").
  - `DEX` = 24 entries `{no, scene, name, rar, sp}`: 6 per Find map (backyard #1–6, beach #7–12, house #13–18, forest #19–24), `rar` 0 Common ×3, 1 Rare ×2, 2 Epic ×1 per map (`RARITY`, `rarTag`). `rosterOf(scene)` is the bot's pool in `startFind` (`cfg.pool`), with no repeats until the roster runs out.
  - Finding is not catching. `seekTap` floats "X!" (or "X · new!"). A passed level (stars > 0) runs the **catch spin** in `#leSpin` (`startSpin` / `stopSpin` / `spinFrame` / `spinReveal`, real time via `performance.now`): a reel of the found species, tap `#reel` to stop (auto-stop after 6 s). `spinPick` chooses at the tap: weight `RARITY[rar].w` (60/28/12) × luck for Rare and Epic; Mecha with chance `min(0.3, MECHA_P 0.04 × luck)`. The chosen card is put 9 cards ahead and the reel eases onto it. `#leBtns` stay hidden until the reveal.
  - Luck (`findLuck`, `LUCK`): set 0.7/1/1.5 × stars 0.8/1/1.25 × 0.75^hints × 0.85^compares × 1.5 on the daily.
  - `progress.caught` (names), `progress.mecha` (names), `progress.count` ({name: n}), `progress.daily` (the date key last claimed). `loadProgress` fills `count` for old saves.
  - `dexSprite(d, caught, mecha)` draws the tone map in `DEX_PAL[scene]` (or `MECHA_PAL`), or a dark silhouette. Shown in the home row (`#dexBtn` → the Pixeleons tab) and in the levels screen's 'dex' tab (`.dexcard` with ×count and rarity tag, `???` for uncaught).
  - Uncaught first: `startFind` passes `prefer` (the roster's uncaught species) and `botHide` picks from those before the rest. The intro's `#passRole` adds "· N new".
  - They start as `WHITE[tone]` (shaded white porcelain, 4 greys) and are static in the scene (only the UI copies bob); the eraser restores that. `NEUTRAL[tone]` colours the stickers (tray, team, rewards).
  - Each is `{sp, owner, x, y, s, rot 0-3, flip, paint[rgb per sprite pixel]}`. Sizes S/M/L = k × 0.5/1/1.5.
- **Unlocks (the team):** `START_CRITTERS` = blob, bug, fish. `LEVELS[i].reward` is unlocked the first time level i is won (stars > 0). `unlockedCritters()` gives the tray in both modes. Locked slots show `LOCK_SVG` and can't be dragged. The bot may use any species.
- **Levels:** `LEVELS` = 9 entries `{room, tint, bot, reward?}`. `TINTS` (day/night/sunset) multiply and add RGB before the palette step in `pixelate`.
  - `levelOpen(i)` = i is 0 or the previous level has stars.
  - A level is a 2-round game, players [You, Bot]. Round 0: the bot hides and you seek. Round 1: you hide and the bot seeks.
  - `levelStars()`: 0 if you didn't score more than the bot. Otherwise 1, +1 if you found everything, +1 if the bot found at most 1 of yours.
  - `progress = {stars[9]}` is stored in `localStorage['blendIn.progress']`.
- **Party:**
  - The seeker picks from `partyRooms()`: `PARTY_ROOMS` (living, kitchen, garden, by day) plus the room and tint of every open level.
  - Hide rules (`hideRules`): 1 hider → 3 critters / 145 s; 2 → 2 / 110 s; 3 → 1 / 75 s.
- **Find mode:**
  - `FIND` = 20 entries `{set, scene, tint, n, sec, extra, seed}`, 5 per scene. New maps are appended at the end so old saves keep their stars (`loadProgress` pads `find`). `FIND_SETS` are Easy/Medium/Hard, and `FIND_AI[set]` is the hiding config.
  - Maps: `MAPS` (backyard, beach, house, forest), `mapLevels(sc)`, `mapOpen(sc)` (first map, or any level of the previous map cleared), `nextFind(i)`. `findCode(i)` = "Backyard 2 · Easy". The levels screen's Find tab (`.maps`) is `#dailyBtn` plus a `.mapcard` per map (thumbnail, hazard, roster sprites, 5 `.lv.node[data-find]`, `.mlock` when locked).
  - Daily: `startFind(-1)` plays `dailyDef()` (an open map picked by a hash of `todayKey()`, Medium, n 5, 60 s). `game.F` is the level def everywhere (`game.fi` is -1 for the daily); its spin is claimed once a day.
  - `startFind(i)` pixelates the scene with `SCENE_DETAIL` (1024×384, k 3, 64 colours, F 1, so the pixel art stays crisp; the detail key is 'scene'), then `botHide(-1, n, FIND_AI, seeded(seed))`. It's deterministic: the same level gives the same layout.
  - `findOpen(i)` = the map is open and i is its first level or the previous level of the map has stars. `progress.find[20]`.
  - `findStars()`: 1 for ≥ 60% found, 2 for all, 3 for all with no misses, no hints and no compares.
  - Hint and Compare cost luck (labels say "−25% luck" / "−15% luck"). Compare: `COMPARE_USES` [3, 2, 1] per set, `COMPARE_MS` 3 s per hold; while `comparing()`, `render` skips the critters (`#cmpBadge`). Hint: `HINT_MS` 20 s; a `fx` 'hint' ring sits around (not on) one unfound critter and the view pans there. Hooks: `comparing()`, `compareLeft`, `frameSum()`, `spin`, `spinOdds(names, luck)`, `daily()`.
  - Hazards (`HAZARDS`, `hazardState(now)`, `drawHazard(now)`), only while seeking, keyed by `F.scene`, strength `HAZARD_POWER[set]` (0.6/0.8/1). They're drawn over the frame, below the found outlines, and never block taps:
    - beach: a navy overlay that grows with elapsed time (up to 0.85 × power).
    - house: a near-black overlay every `HOUSE_CYCLE` 5 s, lasting (600 + 700 × power) ms × (1 + elapsed share), with a short flicker.
    - backyard: a leaf gust every `GUST_CYCLE` 6 s (first at 3 s) for `GUST_MS` 2.6 s, up to 1100 × power leaves over the whole scene.
    - forest: fog, `fog` = (0.35 + 0.65 × a `FOG_CYCLE` 7 s wave, peaks at 3.5 s) × (0.7 + 0.3 × elapsed share) × power. `fogImage` draws soft sine-noise clouds (2k-px cells, 8 alpha steps) into the small `fogCv`, redrawn every 80 ms and scaled up crisp.
    - `__blend.hazard()` returns `{kind, dark, gust, fog?}`.
- **Seek:** `SEEK_MS` 30 s (Find uses `round.seekMs`), shots = critters + `EXTRA_SHOTS` (3), and only misses cost a shot. Hit pad = 2 × k.
- **Score:** hiders get 2 per survivor. The seeker gets found + floor(msLeft/5000) when everything is found.

## Architecture
- **Game look (all sizes):** the menu screens are `.screen.dark` (white text, `.ttl` pixel titles with an ink text-shadow, primary buttons and selected `.seg` options in accent green) over `#bgArt`, a fixed dimmed `cover` of a `BLEND_ROOMS` image. `show(id)` sets `body.menu` (every screen but `play`) and `setBg(id)` → `bgSrc(id)`: home and settings use the next level's scene, party the kitchen, levels none (plain ink), the rest the game's scene or room. `show` also scrolls to the top. Design source: the Claude Design canvas "game" page (Title, WorldMap, Rooms, Lobby, Options). The play screen is `.dark` too: ink bars (`.top`, `.bottom`), paper buttons with a black ledge (`#play` redefines `--frame` / `--raise` with #000), selected tools in accent. `setStageBg()` fills the stage around a room with the same picture dimmed (`rgba(20,18,16,.88)`). The room picker (mode 'photo') keeps `body.menu` and shows the living room behind a big `PICK THE ROOM` title; `setView` drops `body.menu` for every other view. The level end's `#leMap` reads "World map" (Find) or "All rooms" (Vs Computer).
- **Modes:**
  - Home (`#setup`, the title screen): `.hud` pills (`#levelsHint` stars, `#hudCaught`), `.tmain` = the hero + `.next` (`#playCard`: `.kick` NEXT LEVEL, `#playTitle`, `#playSub`, `#playDex` on a paper strip, `#playBtn.huge` PLAY for `playNext()` — the next uncleared open level, else one without 3 stars — and `#findBtn` "World map"), then `.tiles` of 4 `.mode.tile` buttons (picture `.tp` + ink label `.tl`): `#dailyHome` (`#dailyArt`, `#dailyBadge` NEW TODAY until claimed), `#dexBtn` (`#dexMeet`, `#dexLabel`), `#levelsBtn` (`#botArt`, `#botHint`), `#partyBtn` (`#partyArt`), then How to play. Tiles are 2×2 on phones, 4 in a row from 700 px; from 960×600 the hero and `.next` sit side by side. Picture detail is on the Party screen (`#detailSeg`) and the Vs Computer tab (`#lvDetail` / `#detailSeg2`). Party setup has its own screen `#party` (mode 'partySetup'): `h2.ttl` PARTY, `#names` = `.pslot` cards (P1 "SEEKS FIRST", the rest "HIDES"; 2 columns, 4 from 700 px), then `.cards3` (players + laps, team `#collLabel`/`#meet`, detail) and `#startBtn.huge`.
  - Levels screen (`#levels`): `#lvTitle` follows the tab (World map / Pixeleons / Vs Computer). The Find tab is `#dailyBtn` + `.regions` of `.mapcard`s: a portrait `thumbCrop` (180×300) covers the card under a dim layer, `.mh` ink header, `.nodes` a vertical trail (dashed line; `.lv.node` = difficulty, a 60 px `.nn` square (green = next, grey = locked), stars), `.mdex` paper footer, `.mlock` overlay. `.regions` is a swipe row (scroll-snap, 84% cards) on phones, 2 columns from 700 px, 4 from 1100×700. The bot tab's `.lvgrid` is 5 columns there.
  - UI text says "computer" (Vs Computer, the opponent's name is Computer); code names keep "bot".
  - Party: `setup → party → passPhoto → photo (room picker) → (passHide → hide)×hiders → passSeek → seek|botSeek → reveal → result → … → final`.
  - Levels: `setup → levels → (round ×2) → levelEnd`.
  - Find: `setup → levels (Find tab: daily + map cards) → passSeek (intro) → seek → result → levelEnd (catch spin when passed)`.
  - `game.kind` is 'party', 'level' or 'find'. `game.results` collects each round's `res`.
- **Rooms:** `roomImage(id)` decodes the embedded JPEG once (cached promise). `thumb()` draws tinted previews. `loadRoom(room, tint)` pixelates and goes on to the hiders.
- **Geometry:** `orient` / `unorient` / `dims` / `eachPixel` / `idxAt`.
- **Paint view:** `#zoom` crops `round.reg` from `#cv`. `paintAt`: brush/big/erase while dragging, fill = a 4-way flood, pick = `mixAt` (a 3x3 average).
- **Fairness:** `shadeGrid` gives the light/shade factors and shadow cells, `SHADE[detail]` sets their strength, and `drawCritter` applies them. `outline()` draws the reveal outlines.
- **View:** `fit()` sets `view.base`. A wide scene (aspect > 1.6) covers the stage (phones: the height, wide screens: the width too, panning both ways via `pannable()`); a room fits the screen, snapped to a whole number of pixels when that costs ≤ 15%. `applyZoom()` sizes `#cv`, clamps `round.zx/zy` and translates it. `zoomTo(z)` keeps the centre where it is.
  - The map strip (`#minimap`, `buildMinimap` / `drawMinimap` / `miniJump`) shows only when the scene is wider than the screen.
- **Seeker tools:** taps fire on pointer up. A drag pans whenever `pannable()` (a wide scene or zoomed in). Two pointers on `#cv` (`ptrs`, `pinch`) zoom between 1 and `ZOOM_MAX` (4), keeping the scene point under the fingers; a pinch never fires a shot. The wheel on `#stage` zooms around the pointer, and `#zoomBtn` toggles 2.5x. A miss is a small X, a 20 ms buzz and no shake. There's no peek, on purpose.
- **Full screen:** `#fsBtn` (bottom right of the stage, seek only) calls `setFull(on)`, which toggles `#play.full` (hides targets, map strip, seek bar and title) and the browser Fullscreen API where there is one (not on iPhone). `endSeek`, `setView` and `goMenu` leave it. `__blend.full`, `__blend.setCaught(names)`.
- **Bot:**
  - `botHide(owner, count, cfgOrLevel, rng)` gives each critter its own zone across the width. It tries sizes × poses × spots, paints each idea (photo / smart), scores it with `hidOf`, and picks from the `pick` share.
  - It then hill-climbs `refine` times: it nudges position, rotation or flip and keeps any change that scores higher.
  - Measured hiddenness: Vs Bot Easy ~0.77, Normal ~0.96, Hard ~0.99 (new rooms and sprites). Find Easy 0.70, Medium 0.88, Hard 0.96, the Forest too (`node tests/bench_find.js`; retune `FIND_AI` whenever the scenes change).
  - `planBotSeek` turns hiddenness into find times and misses.
- **Game clock:** `clock` (ms). `__blend.skip(ms)` is for tests only.
- **Storage:** settings in `localStorage['blendIn.v5']` and progress in `blendIn.progress`, both inside try/catch.
- **Test hooks:** `window.__blend` (mode, view, players, roles, progress, unlocked(), levels, resetProgress(), image(), critters(), shading(), botTrial(), skip()…).

## App shell
- **Settings** (`#settings`, mode 'settings'): `#setBtn` (gear `PX_ICONS.gear`, fixed top right where `#menuBtn` sits, shown only on setup) → `openSettings` / `closeSettings` (`#setDone`). `buildSettings` fills `#sndSeg` (`settings.muted`, which silences music too), `#musSeg` (`settings.music`), `#vibSeg` (`settings.vibrate`, checked in `vibrate()`), `#calmSeg` (`settings.calm`), `#progHint`, `#aboutVer` (`APP_VERSION`). `#resetBtn` arms for 3 s, a second tap resets (`blankProgress`).
- **Reduce flashing** (`settings.calm`): the house cut fades in over 400 ms. Without it the cut has one short blink (90–180 ms in), never a strobe.
- **Back button:** a guard history entry is pushed after the first pointerdown/keydown (`guard`); `popstate` calls `handleBack()`: full screen off → settings closed → paint view done → on home the first press shows `toast('Press back again to exit')` and a second within 2 s really goes back → otherwise `#menuBtn` (home from menus, "Leave game?" mid-game). Hooks: `__blend.back()`, `__blend.settings`.
- `toast(text, ms)` is the global message (`#toast`).
- **Music** (`MUSIC`, `songOf`, `mus`, `musicSync` / `musicFor` / `musicPump` / `musicNote` / `musicHat`): two chiptune loops written as eighth-note tokens (`E4`, `-` hold, `.` rest; bass = one root per bar): `menu` (96 bpm, walking triangle bass) and `game` (132 bpm, pumping bass, off-beat noise hat). Oscillators through one `mus.out` gain, scheduled 0.3 s ahead every 60 ms. `show()` picks the track (`game` on the play screen except the room picker). It plays when `!settings.muted && settings.music` and the page is visible; the context starts on the first pointerdown (`audio()` calls `musicSync`). `#musSeg` in settings. Hook: `__blend.music()` = the playing track or ''.
- **Coach** (first Find level only, until it's passed: `tutorial()` = `!settings.tutDone && game.fi === 0`): `#coach` in `#stage` (`pointer-events:none`, never takes taps) with the pixel `hand` icon. Steps (`COACH`, `tutGo`, `tutTick` from the loop): `look` (drag; only when `pannable()`, moves on after a 30 px pan or 9 s) → `tap` (`.top`, points at the targets) → `nice` (after the first find, 3.5 s) → gone. `findIntro` shows a short lesson instead of the long text. `findEnd` sets `settings.tutDone` when level 0 is passed. Hook: `__blend.coach()`.
- **Motion:** caught Pixeleons (`dexSprite(…, true)`), the tray's unlocked team and the seek targets get `canvas.live` (a 3 px two-step bob, delays staggered). A found target pops (`.tg.got`), the caught one hops in the spin (`#spinCv.hop`), and `#spinTap` has a poking hand. All off under `prefers-reduced-motion`.
- **Settings is a pop-up:** `show('settings')` keeps `#setup.on` underneath; `#settings.on` is a fixed dim overlay with a paper panel (`.phead` + `#setClose` X, `.setrow` label/description/seg rows). A tap on the dim area closes it.
- **Sync code** (`syncBytes` / `syncCode` / `readCode` / `mergeProgress` / `loadCode`, in the settings card `#syncCode`, `#syncCopy` (clipboard, falls back to `execCommand`), `#syncShare` (`navigator.share`, hidden without it), `#syncIn` + `#syncLoad`): bytes = version 1, stars and find packed 2 bits each (length byte first), `DEX.length`, the caught and mecha bitsets in `DEX` order, one count byte per caught species, the daily as 2 bytes (days since 2024-01-01 + 1, 0 = none), then a checksum (`syncSum`). Crockford base32, `PX-` and groups of 4. `readCode` uppercases, drops spaces and dashes, maps O→0 and I/L→1, checks version, checksum and exact length, and pads to the current `LEVELS`/`FIND`/`DEX`. Merging keeps the max stars per level, joins caught and mecha, keeps the max count and the later daily. New fields go at the end with a new version byte. Hooks: `__blend.syncCode()`, `__blend.loadCode(code)` (null if refused).

## Main menu
`#menuBtn` is fixed top right on every screen except setup and settings; on levels, levelEnd, final and partySetup it's a `.back` "Home" button (back arrow, top left), mid-game it reads "Menu". One tap on final/levels/levelEnd/partySetup (and settings closes), and two taps (within 2.5 s) mid-game. `goMenu()` resets the game.

## Screen sizes
- Phones are the base layout. `@media (min-width:700px) and (min-height:560px)`: the `#pass`, `#levelEnd` and `#final` pads are drawn at `zoom:1.2`, and the play bars (`.timer`, `.targets`, `.minimap`, `.bottom > *`) are centred at most 960 px wide.
- The menus size themselves (see **Game look**): `#setup` / `#levels` `.pad` up to 1240 px, `#party` 1100 px; at 1100×700 `.regions` is 4 columns, `.lvgrid` (bot tab) 5 and `.lvgrid.dex` 6.
- Mouse: `#cv` has a crosshair cursor (`.grab` while dragging). Keys in seek (`keydown` on `document`, ignored in inputs or with Ctrl/Cmd/Alt): arrows/WASD `panBy` 15% of the stage, `+`/`=`/`-` zoom ×1.25, `0` resets, `Z` the zoom button, `F` `setFull`, `H` hint, hold `C` `startCompare` / `stopCompare`. The intro and seek hint mention them when `(pointer:fine)`. Hook: `__blend.pan()` = `{zx, zy, z}`.

## Style
Pixel-art theme with few colours: warm paper background (`--bg`, `--card`, `--soft`), dark ink (`--ink`) for text, frames and the main buttons, one chameleon-green accent (`--accent`), and gold stars (`--gold`).
- Font: Jersey 10 (SIL OFL 1.1), embedded as base64 woff2 in the `<style>`; `font-synthesis:none`, so there's no faux bold.
- Pixel frames: `--frame` is a 4-sided box-shadow with notched corners (no border-radius anywhere). `--raise` adds a bottom ledge for pressable things (`.btn`, `.lv`), which drop on `:active`.
- Icons are pixel art too: `PX_ICONS` grids drawn by `pxSvg()` as crisp SVG rects (`icon(name)`, `'#'` = currentColor). HTML uses `<i data-ico="name">`, filled in at startup. Stars are `STAR_ROWS` (ink outline, gold, light and dark sides) via `starSvg(on)` / `starsHTML(n)`; never use font ★ or smooth/rounded SVG strokes.
- The home banner `tests/fixtures/hero.png` (176×96) is the title key art, built by `make_hero.py` from layers: `hero/bg.png` (PixelLab jungle branch), `hero/mascot.png` (PixelLab chameleon), three Pixeleons camouflaged in the leaves, and the PIXELEON logo (5×7 pixel font, green ramp, ink outline). It's inlined as a data URI in `#hero` (there's no separate title text) and shown at about 2× with `image-rendering:pixelated`, below the mute button.

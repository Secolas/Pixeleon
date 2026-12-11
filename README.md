# Pixeleon

*(formerly "Blend In")*

Chameleon hide-and-seek with Pixeleons, little pixel-art critters. Catch all 36 hiding in the Find maps, or drop white porcelain ones into a room and **paint them by hand** until they disappear.

There are three ways to play: **Find critters** (solo hidden-object levels, a bit like Mystery Case Files: Ravenhearst, except the hidden things are painted to match the scene), **Vs Computer** (levels where you take turns hiding and seeking against the computer) and **Party** (pass the phone).

## Play

The menus look like a game's: each sits on a dimmed scene, with big pixel titles and buttons. The title screen shows your stars and catches at the top, the banner, your **next level** (its name, difficulty, hazard and 6 Pixeleons) with a big **PLAY** button and **World map**, then four picture tiles: **Daily expedition**, **Pixeleons**, **Vs Computer** and **Party**. The **World map** shows each map as a tall card with its scene behind a trail of its 5 levels (swipe between maps on a phone; all 4 side by side on a desktop). The **Party** lobby has a card per player (P1 seeks first), and picture detail lives there and on the Vs Computer tab. Menus have a **Home** button at the top left. The play screens match: dark bars around the picture, and in rooms the space around the picture is the same room, dimmed.

Open `index.html` in any modern browser on a phone or a computer. It works offline: there's no server, no build step and no network requests. All rooms are built in, drawn in code as original art. There's no camera or photo upload.

### As an app

- **Install:** served over https (e.g. https://pixeleon.vercel.app), the game is an installable web app: `manifest.webmanifest` (full screen, the chameleon icon in `icons/`, made by `tests/fixtures/make_icons.py`) and `sw.js`, an offline cache, so after one visit it starts with no network. Bump `VERSION` in `sw.js` when you ship, so old caches are dropped.
- **Settings** (the gear on the title screen, a pop-up over it): Sound, Vibration, Reduce flashing (House power cuts fade in instead of blinking), the **sync code**, Reset progress (tap twice), the version, credits and a privacy summary linking to `privacy.html`.
- **First level:** Backyard 1 teaches itself: a short intro, then a bubble with a pixel hand says to drag to look around, points at the Pixeleons to find, and cheers the first find. Tap Got it to close it, and the first hint there is free. It goes away once you pass the level.
- **Music and motion:** two chiptune loops made in code (a calm one for menus, a quicker one in play), with a Music switch in Settings (the Sound switch and the speaker button silence everything). The chameleon walks along the timer bar as it runs down, and breaks into a run when time is short. Caught Pixeleons bob in the collection, a find pops its card and a catch hops. Motion stops if your device asks for reduced motion.
- **Sync code** (no login, no server): Settings shows your whole save as a short code like `PX-044G-P000-…`. Copy or share it, then paste it into Settings on your other phone or computer and tap **Load code**. Codes **merge**: each level keeps its best stars and both sides' catches are joined, so loading an older code never loses anything. Do the same the other way to bring both devices level. A checksum refuses mistyped codes, and O/0 and I/L mix-ups are forgiven.
- **Back button** (Android or the browser): closes settings, leaves full screen, finishes painting, goes from a menu to home, and mid-game asks "Leave?" first. On the home screen, press back twice to exit.
- **Privacy:** no personal data, accounts, ads or tracking; everything is saved on the device. `privacy.html` and `terms.html` are the policy and terms to link from the Play Store listing (both linked in Settings).

## Find critters (solo)

The critters are already hidden and painted by the AI inside **one big, cluttered place you scroll through**: a single continuous scene, 1024 × 384 native pixel art. Drag left and right, or tap the **map strip** to jump. The strip also shows where you're looking and dots for what you've found.

| Set | Levels | Scenes | Critters | Time | Shots | How well hidden |
|---|---|---|---|---|---|---|
| Easy | 1–5 | day and sunset | 4–5 | 60 s | critters + 5 | painted all over with 1 colour picked from the scene (avg 0.64) |
| Medium | 1–5 | day and sunset | 5–7 | 60–70 s | critters + 4 | Fill plus Big-brush patches of up to 2 more picked colours, hides across two objects (avg 0.77) |
| Hard | 1–5 | night and sunset | 6–9 | 75–80 s | critters + 3 | Fill plus patches of up to 3 more picked colours, the AI's best spots across objects (avg 0.82) |

In Find the critters are 32 × 32 sprites drawn one pixel per pixel, like the scenes, so they look like part of the art. The computer paints them the way you do in Vs Computer: it picks a colour off the spot it hides on and fills the whole body with it, on Medium and Hard adds a few round Big-brush dabs of another picked colour, and paints over the outline and eyes too, so the whole animal is covered. The game then lights it in 3D like any painted critter. It never copies the picture, so a hidden Pixeleon is always a painted object, not a see-through hole.

### Pixeleons: catch them all

The hidden critters are **Pixeleons**. Each map has its own 6, so there are 36 to collect:

- **Backyard:** frog, snail, bird (Common), bug, hedgehog (Rare), owl (Epic) (#1–6)
- **Beach:** fish, crab, starfish (Common), seagull, turtle (Rare), octopus (Epic) (#7–12)
- **House:** mouse, blob, hamster (Common), cat, spider (Rare), lizard (Epic) (#13–18)
- **Forest:** squirrel, toadstool, beetle (Common), fox, otter (Rare), deer (Epic) (#19–24)
- **Farm:** chicken, pig, sheep (Common), cow, horse (Rare), goat (Epic) (#25–30).
- **Cave:** bat, salamander, crystalsnail (Common), mole, glowworm (Rare), cavespider (Epic) (#31–36).

Every Pixeleon also has a **Mecha** form (steel and gold), the rarest catch of all.

**The catch spin:** finding Pixeleons doesn't catch them. Pass a level (1 star or more) and a reel spins through the Pixeleons you found; tap it to stop (it stops by itself after 6 s). It lands on one of them: Commons are the likeliest (weights 60 / 28 / 12), and **luck** lifts the Rare and Epic weights and the Mecha chance (4% × luck). Luck = difficulty (Easy 0.7, Medium 1, Hard 1.5) × stars (0.8 / 1 / 1.25) × 0.75 per hint × 0.85 per compare, and ×1.5 on the daily expedition. You can always get the Commons; the rare ones are why you come back. Repeats count up (×3) in the collection. The home screen shows your collection (uncaught ones are silhouettes), and the **Pixeleons** tab lists each map's 6 with their numbers, rarity, count and Mecha. Vs Computer and Party use your **team**: the 10 paintable Pixeleons you unlock by beating the bot.

Scenes:
- **House:** one open-plan home: a living room with sofa, bookshelves and posters, a dining table, then the kitchen with stove, hood and fridge.
- **Backyard:** from the back door past the hose reel, gnome and shed, the veggie beds and wheelbarrow, to the sandbox, barbecue, patio and swing.
- **Beach:** from the palms and striped umbrellas past the deck chairs, sandcastles and pier to the lifeguard tower and the surfboards.
- **Forest:** a deep wood of mossy trunks with ferns, fallen logs, stumps, rocks and mushroom rings on a carpet of leaves.
- **Farm:** a red barn, hay bales and crates, corn rows and pumpkins, a tractor, a windmill and a scarecrow over straw-strewn dirt.
- **Cave:** stalactites and stalagmites, glowing crystal clusters, bioluminescent mushrooms, a mining cart, barrels and an underground pool.

Each scene has its own hazard while you seek (milder on Easy, strongest on Hard):
- **Beach, Blazing sun:** the sun climbs higher, and its glare washes the beach out more every second.
- **House, Power cuts:** the lights go out every 5 seconds, and the cuts get longer as time runs out.
- **Backyard, Windy:** every 6 seconds a gust blows leaves across the yard.
- **Forest, Fog:** banks of fog drift through the trees, thickening in waves every 7 seconds and more as time runs out.
- **Farm, Dust:** dust storms blow across the farm every 8 seconds, and a warm haze builds up over time.
- **Cave, Crystal glare:** the crystals flash every 7 seconds and their glow washes the cave out more as time runs out.

All six scenes come from Google Gemini (`tests/fixtures/make_scenes_gemini.py`). All are embedded in the page, and seen by day, at sunset or at night.

- **Maps:** the Find tab shows the 6 maps as an adventure, 5 levels each from Easy to Hard: Backyard, then Beach, House, Forest, Farm and Cave. A map opens when you clear any level of the one before it; inside a map, each level opens the next.
- **Daily expedition:** one Medium level a day on an open map, the same for everyone that day, with luck ×1.5. Its spin can be claimed once a day.
- **Uncaught first:** a level hides the map's Pixeleons you haven't caught yet before any you have (the intro says how many are new).
- **Every play is different:** each time you start a level the computer picks new hiding spots, so you cannot memorise them.
- **Help costs luck:** Hint (recharges every 20 s, circles the area around one critter) costs 25% luck; Compare (hold to see the scene without the critters, up to 3 s; Easy 3 uses, Medium 2, Hard 1) costs 15%.
- **Zoom:** pinch (or the mouse wheel) zooms up to 4x around your fingers, drag looks around, and the full-screen button shows only the scene, the timer (with the walking chameleon), the count and the Pixeleons to find.
- **Phones, tablets and desktops:** the scene always fills the play area. The menus are built for every size: on wide screens the title screen puts the banner and the next level side by side with the four tiles in a row, the World map shows all 6 maps side by side, and the Party lobby puts the players in a row. With a keyboard: arrows (or WASD) look around, + and − zoom, 0 resets, Z toggles zoom, F full screen, H hint, hold C to compare.
- **A miss** costs a life (the red heart and number at the top, which shakes and blinks on the last two) and shows a small X; there's no screen shake.
- **Out of time or lives:** the map zooms out to show all of it, with every Pixeleon you missed boxed in red.
- **Stars:** ★ for finding at least 60%, ★★ for finding them all, ★★★ for finding them all with no misses, hints or compares. Your best stars are kept.

## Levels (vs the bot)

This is a separate mode. There are 9 levels across 6 rooms (Living room, Kitchen, Garden, Bedroom, Library, Beach). Later levels revisit rooms **at night** or **at sunset**, and the bot gets harder: Easy for levels 1–3, Normal for 4–6, Hard for 7–9.

- **Each level is 2 rounds:** you seek the bot's 3 critters, then you hide 3 of yours and the bot seeks.
- **Win** by ending with more points than the bot.
- **Stars:** ★ for a win, ★ for finding all of the bot's critters, ★ if the bot finds at most one of yours.
- **A win opens the next level.** You start with 3 critters (blob, bug, fish). Levels 1–7 each unlock a new one: cat, bird, frog, lizard, snail, owl, mouse. That's 10 critters in total.
- Locked critters show on the sticker sheet with a lock. The bot already uses all of them, as a teaser.
- Progress (stars and unlocks) is saved on the device.

## Party (pass the phone)

2–4 players. Each round one player is the **seeker** and picks the room from the unlocked rooms: Living room, Kitchen and Garden from the start, plus every room you've reached in Levels. Everyone else hides in that room, passing the phone with a timer each:

| Hiders | Critters each | Time each |
|---|---|---|
| 1 | 3 | 2:25 |
| 2 | 2 | 1:50 |
| 3 | 1 | 1:15 |

Hiders can use any critter unlocked in Levels. Other hiders' critters are invisible while you hide. Each player seeks once or twice.

## Rules

- **Paint view:** dropping a critter opens a zoomed view of the room around it.
  - **Tools:** Brush, Big brush (3x3), Fill, Pick (an eyedropper that mixes a 3x3 patch, so an exact copy is impossible), Erase, and the room's colour swatches.
  - **Pose:** Rotate, Flip and size S/M/L.
- **Fair by design:** every critter has a faint light edge, a faint shade and a light drop shadow that paint can't remove.
- **Seek:**
  - You get 30 s and lives = number of critters + 3. A tap that misses costs a life, and hits are free.
  - Pinch or the mouse wheel zooms up to 4x, **Zoom in** jumps to 2.5x; drag to look around.
  - The strip at the top shows what's hidden.
  - At the end, every critter gets an outline.
- **Score:** hiders get +2 per critter that survives. The seeker gets +1 per find, plus +1 per 5 s left when everything is found.
- **Picture detail:** Normal (32 colours) or Detailed (all 64). The rooms are PixelLab pixel art, 384 px wide either way.

## Test

```bash
node tests/smoke.js        # ~50 s: party, painting, locked critters, Find mode and its hazards, level win/unlock, level loss, saved progress, settings and the back button
node tests/bench_find.js   # ~10 s: how well the Find AI hides critters in each set
node tests/screenshots.js  # optional: writes tests/shots/
```

The tests need Playwright with Chromium. The rooms are generated by `tests/fixtures/make_rooms.py`.

## To do

- **Play Store:** the store kit is in `docs/store/` (listing text, screenshots, feature graphic, icon, release notes) and `terms.html` is live beside `privacy.html`. Left: build the app in PWABuilder (package `app.vercel.pixeleon.twa`), create it in Play Console, then add `.well-known/assetlinks.json` with its two SHA-256 fingerprints, run the closed test (12 testers, 14 days), fill in Data safety (no data collected) and the content rating.

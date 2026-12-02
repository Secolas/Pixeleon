# Pixeleon

*(formerly "Blend In")*

Chameleon hide-and-seek with Pixeleons, little pixel-art critters drawn with PixelLab. Catch all 18 hiding in the Find maps, or drop white porcelain ones into a room and **paint them by hand** until they disappear.

There are three ways to play: **Find critters** (solo hidden-object levels, a bit like Mystery Case Files: Ravenhearst, except the hidden things are painted to match the scene), **Vs Bot** (levels where you take turns hiding and seeking against a bot) and **Party** (pass the phone).

## Play

Open `index.html` in any modern browser on a phone or a computer. It works offline: there's no server, no build step and no network requests. All rooms are built in, drawn in code as original art. There's no camera or photo upload.

## Find critters (solo)

The critters are already hidden and painted by the AI inside **one big, cluttered place you scroll through**: a single continuous scene, 1024 × 384 native pixel art. Drag left and right, or tap the **map strip** to jump. The strip also shows where you're looking and dots for what you've found.

| Set | Levels | Scenes | Critters | Time | Shots | How well hidden |
|---|---|---|---|---|---|---|
| Easy | 1–5 | day and sunset | 4–5 | 60 s | critters + 5 | drawn in the scene's pixel style, clear outlines (avg 0.70) |
| Medium | 1–5 | day and sunset | 5–7 | 60–70 s | critters + 4 | fainter outlines, better spots (avg 0.88) |
| Hard | 1–5 | night and sunset | 6–9 | 75–80 s | critters + 3 | almost no outline, the AI's best spots (avg 0.96) |

In Find the critters are 32 × 32 PixelLab sprites drawn one pixel per pixel, like the scenes, so they look like part of the art. The AI colours each one from the spot it hides on, with its own shading and outline in the scene's darkest local colour.

### Pixeleons: catch them all

The hidden critters are **Pixeleons**. Each map has its own 6, so there are 18 to collect:

- **Backyard:** frog, snail, bird, bug, owl, hedgehog (#1–6)
- **Beach:** fish, crab, starfish, seagull, turtle, octopus (#7–12)
- **House:** cat, mouse, lizard, blob, spider, hamster (#13–18)

Finding a Pixeleon in any Find level catches it for good, even if you don't pass the level. The home screen shows your collection (uncaught ones are silhouettes), and the **Pixeleons** tab lists each map's 6 with their numbers. Vs Bot and Party use your **team**: the 10 paintable Pixeleons you unlock by beating the bot.

Scenes:
- **House:** one open-plan home: a living room with sofa, bookshelves and posters, a dining table, then the kitchen with stove, hood and fridge.
- **Backyard:** from the back door past the hose reel, gnome and shed, the veggie beds and wheelbarrow, to the sandbox, barbecue, patio and swing.
- **Beach:** from the palms and striped umbrellas past the deck chairs, sandcastles and pier to the lifeguard tower and the surfboards.

Each scene has its own hazard while you seek (milder on Easy, strongest on Hard):
- **Beach, Sunset:** the sun goes down, so the beach gets darker every second.
- **House, Power cuts:** the lights go out every 5 seconds, and the cuts get longer as time runs out.
- **Backyard, Windy:** every 6 seconds a gust blows leaves across the yard.

All three are PixelLab pixel art (`tests/fixtures/make_scenes_pixellab.py`), embedded in the page, and seen by day, at sunset or at night.

- **Uncaught first:** a level hides the map's Pixeleons you haven't caught yet before any you have, so every map's 6 can be caught (the intro says how many are new).
- **Every level is fixed:** with the same collection, the same critters always sit in the same spots.
- **No hints, no compare:** just your eyes. Pinch (or the mouse wheel) zooms up to 4x around your fingers, drag looks around, and the full-screen button shows only the scene, the timer and the count.
- **A miss** uses a shot and shows a small X; there's no screen shake.
- **Stars:** ★ for finding at least 60%, ★★ for finding them all, ★★★ for finding them all with no misses.
- **Unlocks:** any star opens the next level. The last level of a set opens the next set. Your best stars are kept.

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
  - You get 30 s and shots = number of critters + 3. A tap that misses uses a shot, and hits are free.
  - Pinch or the mouse wheel zooms up to 4x, **Zoom in** jumps to 2.5x; drag to look around.
  - The strip at the top shows what's hidden.
  - At the end, every critter gets an outline.
- **Score:** hiders get +2 per critter that survives. The seeker gets +1 per find, plus +1 per 5 s left when everything is found.
- **Picture detail:** Normal (32 colours) or Detailed (all 64). The rooms are PixelLab pixel art, 384 px wide either way.

## Test

```bash
node tests/smoke.js        # ~40 s: party, painting, locked critters, Find mode and its hazards, level win/unlock, level loss, saved progress
node tests/bench_find.js   # ~10 s: how well the Find AI hides critters in each set
node tests/screenshots.js  # optional: writes tests/shots/
```

The tests need Playwright with Chromium. The rooms are generated by `tests/fixtures/make_rooms.py`.

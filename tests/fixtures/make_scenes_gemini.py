#!/usr/bin/env python3
"""Find-mode scenes from Google Gemini: python3 make_scenes_gemini.py OUTDIR [house|backyard|beach|forest|farm|cave ...]
Needs GEMINI_API_KEY in the environment. One generation per scene (PixelLab needs ~37 for the same thing).

Gemini returns a single ~1400x700 image, so there is no outpainting step: the image is cropped to 8:3,
scaled to 1024x384 and quantised to 64 colours, the same palette budget the game's 'scene' detail uses.
The prompts name every prop explicitly and forbid flat empty areas, because a hidden-object scene needs
busy, clearly-outlined objects everywhere for the Pixeleons to hide against.
"""
import sys, os, io, json, base64, urllib.request, urllib.error
from PIL import Image

API_KEY = os.environ.get('GEMINI_API_KEY')
if not API_KEY:
    raise SystemExit('set GEMINI_API_KEY')
OUT = sys.argv[1]
WHICH = sys.argv[2] if len(sys.argv) > 2 else 'forest'
W, H = 1024, 384

TAIL = (
    'Busy hidden-object scene, many small clearly-outlined props scattered everywhere across the full width, '
    'no people, no animals, no characters, no text. '
    'Every object has sharp crisp pixel outlines and is clearly recognizable and distinct from its neighbors. '
    'Native pixel art style with a consistent pixel grid, like a 16-bit SNES game background.'
)
PROMPTS = {
    'house': (
        "wide 2D side-scroller game background, STRICTLY FLAT SIDE-ON ELEVATION VIEW like a dollhouse "
        "cross-section seen perfectly straight from the side, NO perspective, NO vanishing point, "
        "NO receding floor, NO top-down angle. The floor is a flat horizontal band along the bottom edge "
        "and every object sits on that line facing the camera square-on. "
        "Interior of an open-plan house: living room on the left, dining table in the middle, kitchen on the right. "
        "Flat back wall fills the whole frame edge to edge, no roof, no exterior. "
        "Sofa with colorful cushions, coffee table with mugs, bookshelves full of books, "
        "table lamp, floor lamp, potted plants on shelves and floor, framed pictures on the wall, "
        "patterned rug, toys on the floor, teddy bear, cushions on the floor, "
        "dining chairs around a wooden table, fruit bowl, napkins, candle holder, "
        "kitchen counters with cutting board and knife, wooden cabinets, stove with pots, "
        "frying pan, jars on shelves, plates and dishes stacked, mugs hanging, "
        "toaster, kettle, sink with faucet, fridge with magnets, trash can, "
        "hanging plants from ceiling, wall clock, coat rack, umbrella stand, "
        "magazine rack, vinyl records, guitar leaning on wall, cat bed (empty), shoe rack. " + TAIL
    ),
    'backyard': (
        "wide 2D side-scroller game background, a sunny suburban backyard seen straight from the side, "
        "STRICTLY FLAT SIDE VIEW, no perspective, no receding lawn. "
        "NO large flat empty areas: the lawn is textured with grass tufts, clover, fallen leaves and small "
        "flowers edge to edge, and props are spread evenly across the whole width with no empty gaps. "
        "Wooden fence and house wall with a window and back door across the back, grass along the bottom, "
        "leafy tree canopy and branches fill the top edge. "
        "Vegetable garden beds with lettuce and tomatoes, flower pots with colorful flowers, "
        "watering can, garden gnome with red hat, green wheelbarrow, "
        "rake leaning on the fence, shovel stuck in the ground, garden hose reel on the wall, "
        "barbecue grill with red lid, patio table with striped umbrella and chairs, "
        "birdhouse on a pole, bird bath, wooden tool shed with door, "
        "kids bicycle, beach ball, wooden toy truck, sandbox with bucket and spade, "
        "laundry line with clothes, stacked firewood, hedges and bushes, "
        "stepping stones, compost bin, terracotta pots, wooden ladder against fence, "
        "metal trash can, wooden crate with vegetables, dog house (empty), tire swing. " + TAIL
    ),
    'beach': (
        "wide 2D side-scroller game background, a busy sunny beach seen straight from the side, "
        "STRICTLY FLAT SIDE VIEW, no perspective, no receding sand. "
        "NO large flat empty areas: the sand is textured all over with ripples, pebbles, shells, footprints "
        "and scattered small items, the sky has clouds and birds, and props fill the whole width with no empty gaps. "
        "Blue sky with fluffy white clouds and the sea horizon at the back, golden sand along the bottom. "
        "Tall palm trees with coconuts, beach umbrellas in red white and blue stripes, "
        "striped towels laid flat, wooden deck chairs, blue cooler box, "
        "sandcastles with flags, buckets and spades, colorful beach balls, "
        "surfboards standing in the sand, lifeguard tower with flag, wooden pier extending into the sea, "
        "dark rocks and boulders, seashells scattered on the sand, pink starfish, "
        "driftwood pieces, wicker picnic basket, flip-flops, sunscreen bottles, "
        "kite in the sky with string, orange life ring, small wooden rowboat, "
        "beach bag, sunglasses, volleyball net, fishing rod, anchor, "
        "crab trap, wooden sign post, lighthouse in the background. " + TAIL
    ),
    'forest': (
        "wide 2D side-scroller game background, a deep forest seen straight from the side, "
        "STRICTLY FLAT SIDE VIEW, no perspective. "
        "NO large flat empty areas anywhere, NO big smooth light shafts, NO hazy empty background, "
        "NO plain sky gaps: every part of the frame is packed with detailed textured foliage and props. "
        "Tall tree trunks with heavily textured rough bark, knots and moss patches breaking up every trunk, "
        "dense layered undergrowth of bushes and ferns filling the whole middle and bottom, "
        "forest floor thick with leaf litter, twigs and plants edge to edge. "
        "Ferns of different sizes, thick bushes, fallen logs with bark and moss, "
        "tree stumps with visible rings, rocks covered in bright green moss, "
        "wild red-cap mushrooms, brown mushrooms, tall thin mushrooms, mushroom clusters, "
        "hanging vines with leaves, ivy climbing trunks, small white and yellow wildflowers, "
        "a hollow log, bird nest on a branch, wooden sign post, old lantern, "
        "acorns on the ground, pinecones, a pile of sticks, cobwebs between branches, "
        "shelf fungus on tree trunks, twisted roots above ground, a tiny pond with lily pad, "
        "broken wooden fence post, old bucket, rope hanging from a branch. " + TAIL
    ),
    'cave': (
        "wide 2D side-scroller game background, an underground crystal cave seen straight from the side, "
        "STRICTLY FLAT SIDE VIEW, no perspective, no receding floor. "
        "NO large flat empty areas: the rock walls and floor are textured all over with cracks, pebbles, "
        "mineral speckles and moss, and props fill the whole width with no empty gaps. "
        "Rough rocky ceiling with stalactites hanging down, uneven stone floor with stalagmites rising up, "
        "rocky walls frame both sides, dim blue-purple ambient light. "
        "Glowing purple crystals embedded in the left wall, teal crystal cluster on the right, "
        "blue crystal shards sticking out of the ground, a small underground pool with ripples, "
        "bioluminescent blue mushrooms in a cluster, glowing green mushrooms on a rock, "
        "ancient cracked stone pillar, broken pillar stump, cobwebs in the upper corners, "
        "scattered gems and pebbles on the floor, mineral veins of gold in the rock walls, "
        "dripping water forming a small puddle, cave moss patches on rocks, "
        "old wooden mining cart, rusty pickaxe leaning on a rock, wooden barrel, "
        "a rope ladder hanging from above, old torch bracket on the wall (unlit), "
        "pile of small rocks, a cracked geode showing purple inside, "
        "chains hanging from the ceiling, old wooden crate, lantern on the ground, "
        "fossils visible in the rock face, iron ore chunks, a wooden sign. " + TAIL
    ),
    'farm': (
        "wide 2D side-scroller game background, a sunny farm seen straight from the side, "
        "STRICTLY FLAT SIDE VIEW, no perspective, no receding ground. "
        "NO large flat empty areas: the ground is textured all over with dirt clods, straw, pebbles, "
        "grass tufts and small scattered items, and props fill the whole width with no empty gaps. "
        "Clear blue sky with fluffy white clouds at the back, dirt and grass ground along the bottom, "
        "red wooden barn with white trim and open doors on the left side, wooden post fence across the back. "
        "Hay bales stacked in twos and threes, vegetable garden beds with carrots and lettuce, "
        "tall corn stalks in rows, big orange pumpkins, green watermelons, "
        "wooden windmill, metal water trough, stacked wooden crates, "
        "old wooden barrels, pitchfork stuck in the ground, rake leaning on fence, "
        "scarecrow with hat and plaid shirt, row of bright sunflowers, "
        "apple tree with red apples, red tractor with big wheels, wooden wheelbarrow, "
        "grain silo in the background, watering can, terracotta flower pots, "
        "garden hoe, bucket, coiled garden hose, basket of apples, "
        "milk jugs, wooden ladder against the barn, birdhouse on a pole, "
        "weather vane on the barn roof, tire swing on a tree, straw on the ground, "
        "wooden well with roof and bucket, feed bags, toolbox. "
        "No animals, no chickens, no people, no characters. " + TAIL
    ),
}

os.makedirs(OUT, exist_ok=True)
prompt = PROMPTS.get(WHICH, PROMPTS['forest'])

MODELS = [
    "gemini-3-pro-image",
    "gemini-3.1-flash-image",
    "gemini-2.5-flash-image",
]

def try_model(model):
    print(f"Trying {model} for '{WHICH}'...", flush=True)
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={API_KEY}"
    body = {
        "contents": [{"parts": [{"text": f"Generate this image with no text or words in it: {prompt}"}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            resp = json.loads(r.read())
        for part in resp.get("candidates", [{}])[0].get("content", {}).get("parts", []):
            if "inlineData" in part:
                b64 = part["inlineData"]["data"]
                return Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
        print("  No image in response", flush=True)
        print("  Response:", json.dumps(resp)[:300], flush=True)
        return None
    except urllib.error.HTTPError as e:
        err = e.read().decode()[:500]
        print(f"  {model} failed ({e.code}): {err}", flush=True)
        return None

im = None
for m in MODELS:
    im = try_model(m)
    if im:
        break
if im is None:
    print("All methods failed.", flush=True)
    sys.exit(1)

print(f"Got image: {im.size}", flush=True)

# Resize to 1024x384 (crop to 8:3 aspect then scale)
aw, ah = im.size
target_ratio = W / H  # 2.667
current_ratio = aw / ah
if current_ratio > target_ratio:
    new_w = int(ah * target_ratio)
    left = (aw - new_w) // 2
    im = im.crop((left, 0, left + new_w, ah))
else:
    new_h = int(aw / target_ratio)
    top = (ah - new_h) // 2
    im = im.crop((0, top, aw, top + new_h))

im = im.resize((W, H), Image.LANCZOS)

# Quantize to 64 colours like the PixelLab pipeline
im_q = im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)

out_path = os.path.join(OUT, f"scene_{WHICH}.png")
im_q.save(out_path, optimize=True)
print(f"Saved: {out_path} ({os.path.getsize(out_path)} bytes)", flush=True)

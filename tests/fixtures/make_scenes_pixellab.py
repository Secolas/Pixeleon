# Find-mode scenes from PixelLab (https://api.pixellab.ai/v2): python3 make_scenes_pixellab.py OUTDIR [house|backyard|beach ...]
# Needs PIXELLAB_TOKEN in the environment (or a proxy that adds the token). Each scene costs about 37 generations.
#
# PixelLab can't make 1024x384 in one image, so each scene is built in two steps:
#   1. One Pro image (/generate-image-v2) at 768x288, the widest 8:3 size it allows, at native pixel scale.
#      Pure-white side bars that the model sometimes adds are cropped off.
#   2. The core is centred on a 1024x384 canvas and the border is outpainted with /inpaint in overlapping
#      200x200 windows (corners first, then the top and bottom strips). Each window sees the real pixels next
#      to it and is limited to the core's palette, so the joins don't show. Known pixels are never changed.
# The game embeds the result as an indexed PNG (about 62 colours), then run make_embed.py.
import sys, os, io, json, time, base64, urllib.request
import numpy as np
from PIL import Image

API = 'https://api.pixellab.ai/v2'
W, H, S = 1024, 384, 200
TAIL = 'Busy hidden-object scene, many small props everywhere, no people, no animals, no characters'
SCENES = {
    'house': dict(seed=5,
        core='wide 2D side-scroller game background, interior of an open-plan house seen straight from the side: living room on the left, dining table in the middle, kitchen on the right. Flat back wall fills the whole frame edge to edge, wooden floor along the bottom, no roof, no exterior. Sofa, bookshelves full of books, lamps, potted plants, framed pictures, rug, toys, cushions, dining chairs, fruit bowl, kitchen counters, cabinets, stove, pots and pans, jars, dishes. ' + TAIL,
        top='cozy house interior side view, upper part of the cream wall near the ceiling with wooden crown molding, shelves with jars and books, framed pictures, hanging plants, pixel art',
        bottom='cozy house interior side view, wooden plank floor with rugs, toys, cushions, baskets and clutter, pixel art',
        side='open-plan living room and kitchen, plants and furniture', inpaint_seed=0),
    'backyard': dict(seed=5,
        core='wide 2D side-scroller game background, a sunny suburban backyard seen straight from the side: wooden fence and house wall with a window and back door across the back, green lawn along the bottom, no sky gaps at the top edge besides tree leaves. Vegetable garden beds, flower pots, watering can, garden gnome, wheelbarrow, rake and shovel, garden hose reel, barbecue grill, patio table with umbrella and chairs, birdhouse, bird bath, tool shed, kids toys, ball, bicycle, swing, sandbox, laundry line, stacked firewood, hedges and bushes. ' + TAIL,
        top='backyard side view, green tree leaves and branches and wooden fence top, pixel art',
        bottom='backyard side view, green lawn grass with flowers, toys, garden tools and small clutter, pixel art',
        side='backyard garden with bushes, fence, flower pots', inpaint_seed=0),
    'beach': dict(seed=5,
        core='wide 2D side-scroller game background, a busy sunny beach seen straight from the side: blue sky with clouds and the sea horizon at the back, sand along the bottom. Palm trees, beach umbrellas, striped towels, deck chairs, cooler box, sandcastles, buckets and spades, beach balls, surfboards, lifeguard tower, wooden pier, rocks, seashells, starfish, driftwood, picnic basket, flip-flops, sunscreen bottles, kites, life ring, small boat. ' + TAIL,
        top='beach side view, clear bright blue sky with a few fluffy white clouds and green palm tree fronds, pixel art',
        bottom='beach side view, golden sand with seashells, starfish, rocks, towels, buckets and toys, pixel art',
        side='sunny beach with palm trees, rocks and umbrellas, sea in the background', inpaint_seed=700),
}

def call(method, path, body=None):
    tok = os.environ.get('PIXELLAB_TOKEN', 'proxy')
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=600) as r: return json.loads(r.read())

def wait(r):
    jid = r.get('background_job_id')
    while jid:
        time.sleep(6); r = call('GET', '/background-jobs/' + jid)
        if r.get('status') == 'completed': break
        if r.get('status') in ('failed', 'cancelled'): raise SystemExit(json.dumps(r)[:1000])
    return r

def images(o, out):
    if isinstance(o, dict):
        if isinstance(o.get('base64'), str) and len(o['base64']) > 100: out.append(o['base64'])
        for v in o.values(): images(v, out)
    elif isinstance(o, list):
        for v in o: images(v, out)
    return out

def dec(s): return Image.open(io.BytesIO(base64.b64decode(s.split(',', 1)[-1]))).convert('RGBA')
def enc(im): b = io.BytesIO(); im.save(b, 'PNG'); return {'type': 'base64', 'base64': base64.b64encode(b.getvalue()).decode()}

def core_image(desc, seed):
    r = wait(call('POST', '/generate-image-v2', {'description': desc, 'image_size': {'width': 768, 'height': 288}, 'no_background': False, 'seed': seed}))
    im = np.asarray(dec(images(r, [])[0]).convert('RGB'))
    white = (im.astype(int).sum(2) >= 760).mean(0) > 0.99  # drop solid white side bars
    cols = np.where(~white)[0]
    return Image.fromarray(im[:, cols[0]:cols[-1] + 1])

def outpaint(core, sc):
    OX, OY = (W - core.width) // 2, (H - core.height) // 2
    c = Image.new('RGB', (W, H)); c.paste(core, (OX, OY))
    k = Image.new('L', (W, H), 0); k.paste(255, (OX, OY, OX + core.width, OY + core.height))
    order = [(0, 0), (0, H - S), (W - S, 0), (W - S, H - S)] + [(x, 0) for x in (160, 320, 480, 640)] + [(x, H - S) for x in (160, 320, 480, 640)]
    for i, (x0, y0) in enumerate(order):
        box = (x0, y0, x0 + S, y0 + S); kn = k.crop(box)
        if min(kn.getdata()) == 255: continue
        im = c.crop(box); mask = kn.point(lambda v: 0 if v else 255).convert('RGB')
        desc = (sc['side'] + ', ' if x0 in (0, W - S) else '') + (sc['top'] if y0 == 0 else sc['bottom'])
        r = wait(call('POST', '/inpaint', {'description': desc, 'image_size': {'width': S, 'height': S}, 'view': 'side', 'detail': 'highly detailed',
                                           'inpainting_image': enc(im), 'mask_image': enc(mask), 'color_image': enc(core), 'seed': sc['inpaint_seed'] + 100 + i}))
        c.paste(Image.composite(im, dec(images(r, [])[0]).convert('RGB'), kn), box); k.paste(255, box)
        print('  window', box, flush=True)
    return c

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or list(SCENES):
        sc = SCENES[name]; print(name, flush=True)
        full = outpaint(core_image(sc['core'], sc['seed']), sc)
        full.quantize(256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(os.path.join(out, 'scene_' + name + '.png'), optimize=True)

# Pixeleon sprites from PixelLab: python3 make_critters_pixellab.py OUTDIR [32|16]  ->  OUTDIR/<name><size>.png + rows.json
# 32 (default) = the game's sprites: rows + tone maps for SPECIES_DEFS (cat32 used the default seed). The 8 Find-only ones
# (spider, hamster, hedgehog, crab, starfish, seagull, turtle, octopus) were made the same way. 16 = the old small critters.
# Needs PIXELLAB_TOKEN in the environment (or a proxy that adds it). About 1 generation per critter.
# Each critter is a 16x16 Pixen sprite of a plain white figurine on a transparent background. to_rows() turns it into
# the game's grid: '.' empty, 'o' outline or shaded detail, 'b' body, 'e' eyes and dark lines. Paste rows.json into
# SPECIES_DEFS in index.html (same order, same names).
import sys, os, io, json, time, base64, urllib.request
import numpy as np
from PIL import Image

API = 'https://api.pixellab.ai/v2'
STYLE = 'plain white unpainted porcelain figurine, light grey shading, small black eyes, simple chunky silhouette, game sprite'
CRITTERS = [  # name, subject, camera view, seed (the ones that were kept)
    ('blob', 'cute round slime blob creature with two eyes', 'side', 1),
    ('lizard', 'cute chubby gecko lizard side view walking, four short legs, curled tail', 'side', 7),
    ('bird', 'cute small round bird standing', 'side', 1),
    ('bug', 'cute beetle bug, round shell, six little legs, two antennae', 'high top-down', 11),
    ('cat', 'cute chubby cat sitting', 'side', 1),
    ('fish', 'cute round fish swimming', 'side', 1),
    ('snail', 'cute snail with a spiral shell and eye stalks', 'side', 1),
    ('mouse', 'cute small mouse with big round ears and a thin tail', 'side', 1),
    ('frog', 'cute fat frog, side view, big eye, long back leg', 'side', 23),
    ('owl', 'cute round owl standing, big eyes, small ear tufts', 'side', 1),
]
FARM = [  # python3 make_critters_pixellab.py OUT 32 farm [seeds]  (#25-30)
    ('chicken', 'cute chubby chicken standing, small comb, short beak, round body', 'side', 1),
    ('pig', 'cute chubby round pig standing, snout, curly tail, short legs', 'side', 1),
    ('sheep', 'cute fluffy round sheep standing, woolly body, small face, short legs', 'side', 1),
    ('cow', 'cute chubby cow standing, small horns, round body, short legs', 'side', 1),
    ('horse', 'cute chubby pony standing, mane, short legs, round body', 'side', 1),
    ('goat', 'cute chubby goat standing, small curved horns, little beard', 'side', 1),
]
CAVE = [  # python3 make_critters_pixellab.py OUT 32 cave [seeds]  (#31-36)
    ('bat', 'cute round bat with wings spread, big ears', 'side', 1),
    ('salamander', 'cute chubby salamander side view, four short legs, thick tail', 'side', 1),
    ('crystalsnail', 'cute snail with a shell made of pointed crystals, eye stalks', 'side', 1),
    ('mole', 'cute round mole sitting, big digging paws, small pointed snout', 'side', 1),
    ('glowworm', 'cute chubby caterpillar glow worm, round segmented body, curled up', 'side', 1),
    ('cavespider', 'cute round cave spider, eight short legs, big eyes', 'side', 1),
]
SETS = {'team': CRITTERS, 'farm': FARM, 'cave': CAVE}

def call(method, path, body=None):
    tok = os.environ.get('PIXELLAB_TOKEN', 'proxy')
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=600) as r: return json.loads(r.read())

def sprite(desc, view, seed, size=16):
    r = call('POST', '/create-image-pixen', {'description': desc + ', ' + STYLE, 'image_size': {'width': size, 'height': size}, 'view': view,
                                              'detail': 'medium detail', 'outline': 'single color outline', 'no_background': True, 'seed': seed})
    jid = r.get('background_job_id')
    while jid:
        time.sleep(4); r = call('GET', '/background-jobs/' + jid)
        if r.get('status') == 'completed': break
        if r.get('status') in ('failed', 'cancelled'): raise SystemExit(json.dumps(r)[:500])
    b64 = json.dumps(r).split('"base64": "')[1].split('"')[0]
    return Image.open(io.BytesIO(base64.b64decode(b64.split(',', 1)[-1]))).convert('RGBA')

def to_rows(im, eye_thresh=0.32):
    a = np.asarray(im.convert('RGBA')).astype(float)
    lum = (a[..., :3] * [0.3, 0.59, 0.11]).sum(-1); m = a[..., 3] >= 128
    ys, xs = np.where(m); m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; lum = lum[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    h, w = m.shape; hi = np.percentile(lum[m], 90); rows = []
    for y in range(h):
        r = ''
        for x in range(w):
            if not m[y, x]: r += '.'; continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w and m[y + dy, x + dx]) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            r += 'o' if edge else 'e' if lum[y, x] < 255 * eye_thresh else 'o' if lum[y, x] < hi * 0.72 else 'b'
        rows.append(r)
    return rows

def to_tone(im):  # 0 outline / dark detail, 1 shadow, 2 body, 3 highlight; same mask as to_rows
    a = np.asarray(im.convert('RGBA')).astype(float); m = a[..., 3] >= 128
    ys, xs = np.where(m); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    lum = (a[..., :3] * [0.3, 0.59, 0.11]).sum(-1); h, w = m.shape
    dk = min(90, np.percentile(lum[m], 8) + 10); p1, p2 = np.percentile(lum[m & (lum > dk)], [25, 80]); rows, tone = [], []
    for y in range(h):
        r = t = ''
        for x in range(w):
            if not m[y, x]: r += '.'; t += '.'; continue
            edge = any(not (0 <= y + dy < h and 0 <= x + dx < w and m[y + dy, x + dx]) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            L = lum[y, x]; tt = 0 if edge or L <= dk else 1 if L < p1 else 2 if L < p2 else 3
            r += 'o' if edge or tt == 1 else 'e' if tt == 0 else 'b'; t += str(tt)
        rows.append(r); tone.append(t)
    return rows, tone

if __name__ == '__main__':
    # optional: a set name (team, farm, cave) and a comma list of seeds to try; with several seeds each try is saved
    # as <name>_s<seed> so you can keep the best (check_art.py sprite --json OUT/rows.json), then rename it to <name>
    out = sys.argv[1]; size = int(sys.argv[2]) if len(sys.argv) > 2 else 32; os.makedirs(out, exist_ok=True); rows = {}
    todo = SETS[sys.argv[3]] if len(sys.argv) > 3 else CRITTERS
    seeds = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else None
    for name, subj, view, seed in todo:
        for sd in seeds or [seed]:
            key = name + ('_s%d' % sd if seeds and len(seeds) > 1 else '')
            try: im = sprite(subj, view, sd, size)
            except Exception as e: print(key, 'failed', e, flush=True); continue
            im.save(os.path.join(out, key + str(size) + '.png'))
            rows[key] = dict(zip(('rows', 'tone'), to_tone(im))) if size > 16 else to_rows(im); print(key, flush=True)
    json.dump(rows, open(os.path.join(out, 'rows.json'), 'w'), indent=1)

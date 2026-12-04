#!/usr/bin/env python3
"""Pixeleon sprites from Google Gemini: python3 make_critters_gemini.py OUTDIR [name ...]
Needs GEMINI_API_KEY. Writes OUTDIR/<name>32.png, OUTDIR/<name>_8x.png and OUTDIR/rows.json.

Gemini has no transparent output, so each sprite is drawn on a solid chroma-key background
and keyed out. The sprite must be WHITE porcelain with grey shading: the game stores it as a
4-tone map (0 outline, 1 shadow, 2 body, 3 highlight) and paints the colours in at hide time.
to_tone() is the same conversion make_critters_pixellab.py uses, so the output drops straight
into SPECIES_DEFS.

Gemini ignores the chroma-key instruction maybe a third of the time and returns an illustrated
panel instead, so usable() rejects a draw with no magenta, a rectangular subject or an extreme
aspect, and each critter is retried up to 4 times. Expect to run it a few times per species and
pick the good ones by eye: unlike the scenes this is not a one-shot pipeline. Check the result
with `check_art.py sprite --json OUTDIR/rows.json <name>` before pasting it in.
"""
import sys, os, io, json, base64, urllib.request, urllib.error
import numpy as np
from PIL import Image

API_KEY = os.environ.get('GEMINI_API_KEY')
if not API_KEY:
    raise SystemExit('set GEMINI_API_KEY')
OUT = sys.argv[1]
WANT = sys.argv[2:]
MODEL = 'gemini-3-pro-image'
KEY_RGB = (255, 0, 255)  # chroma-key magenta

STYLE = (
    'THE ENTIRE BACKGROUND MUST BE SOLID FLAT PURE MAGENTA #FF00FF, filling every pixel '
    'that is not the creature itself. No scenery, no ground, no shadow, no border, no frame, '
    'no panel, no text, no second image. Just the one creature floating on flat magenta. '
    'Draw it as a single cute mascot character sprite: a plain unpainted white porcelain figurine, '
    'pixel art, 16-bit retro game style, chunky rounded silhouette, flat side view, no perspective, '
    'centred and filling most of the frame. '
    'It has a thick solid black outline around its whole silhouette, and two large round black eyes '
    'on its face, big and clearly visible like a Kirby or Pokemon sprite, not tiny dots. '
    'Its body is greyscale only, shaded in four clear steps: dark grey underneath, mid grey, '
    'light grey, and white highlights on top. No colour anywhere on the creature.'
)
CRITTERS = {
    # forest
    'squirrel':  'a cute chubby squirrel sitting upright with a big bushy curled tail',
    'toadstool': 'a cute toadstool mushroom character with a round domed cap and a short fat stalk',
    'beetle':    'a cute beetle with a round domed shell, six short legs and two antennae',
    'fox':       'a cute chubby fox SITTING UPRIGHT on its haunches, whole body upright and vertical, head at the top with two pointed ears, thick bushy tail curling up beside the body, the entire animal in one connected piece',
    'badger':    'a cute stocky badger standing on four short legs, striped face',
    'otter':     'a cute chubby otter SITTING UPRIGHT on its haunches, whole body upright and vertical, round head at the top with small ears, short arms held in front of its chest, thick tapering tail curving down beside it, the entire animal in one connected piece',
    'deer':      'a cute small deer fawn standing, slender legs and tiny antlers',
}

def gen(desc):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent?key={API_KEY}"
    body = {
        "contents": [{"parts": [{"text": f"Generate this image: {desc}, {STYLE}"}]}],
        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}
    }
    req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            resp = json.loads(r.read())
        for part in resp.get("candidates", [{}])[0].get("content", {}).get("parts", []):
            if "inlineData" in part:
                return Image.open(io.BytesIO(base64.b64decode(part["inlineData"]["data"]))).convert("RGB")
    except urllib.error.HTTPError as e:
        print(f"  HTTP {e.code}: {e.read().decode()[:300]}", flush=True)
    return None

def largest_blob(mask):
    """Keep only the biggest 4-connected region, so a leftover border frame is dropped."""
    h, w = mask.shape
    seen = np.zeros_like(mask, dtype=bool)
    best, best_n = None, 0
    for sy in range(h):
        for sx in range(w):
            if not mask[sy, sx] or seen[sy, sx]:
                continue
            stack, cur = [(sy, sx)], []
            seen[sy, sx] = True
            while stack:
                y, x = stack.pop()
                cur.append((y, x))
                for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    ny, nx = y + dy, x + dx
                    if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                        seen[ny, nx] = True
                        stack.append((ny, nx))
            if len(cur) > best_n:
                best_n, best = len(cur), cur
    out = np.zeros_like(mask)
    if best:
        ys, xs = zip(*best)
        out[np.array(ys), np.array(xs)] = True
    return out

def strip_frame(im, max_shave=0.18):
    """Gemini sometimes draws the sprite inside a panel. Shave the edges until the
    outer ring is mostly background, so the frame isn't mistaken for the subject."""
    a = np.asarray(im).astype(int)
    limit = int(min(a.shape[:2]) * max_shave)
    for _ in range(limit // 2):
        d = np.abs(a - np.array(KEY_RGB)).sum(-1)
        bg = d <= 180
        ring = np.concatenate([bg[0], bg[-1], bg[:, 0], bg[:, -1]])
        if ring.mean() > 0.85:
            break
        a = a[2:-2, 2:-2]
        if min(a.shape[:2]) < 32:
            break
    return Image.fromarray(a.astype(np.uint8))

def usable(im):
    """Reject a draw that ignored the chroma key or came back as a framed panel."""
    a = np.asarray(im).astype(int)
    d = np.abs(a - np.array(KEY_RGB)).sum(-1)
    bg = d <= 180
    if bg.mean() < 0.08:
        return 'no magenta background'
    fg = largest_blob((d > 180))
    ys, xs = np.where(fg)
    if len(ys) == 0:
        return 'nothing keyed'
    box = (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1)
    if fg.sum() / box > 0.88:
        return 'subject is a solid rectangle (panel/frame)'
    ar = (xs.max() - xs.min() + 1) / (ys.max() - ys.min() + 1)
    if ar > 2.6 or ar < 0.38:
        return f'extreme aspect {ar:.1f}'
    return None

def key_out(im, size=32):
    """Drop the magenta background, crop to the subject, fit inside size x size."""
    im = strip_frame(im)
    a = np.asarray(im).astype(int)
    d = np.abs(a - np.array(KEY_RGB)).sum(-1)
    fg = d > 180
    # drop specks: keep only pixels with enough solid neighbours
    pad = np.pad(fg, 1)
    votes = sum(pad[1 + dy:fg.shape[0] + 1 + dy, 1 + dx:fg.shape[1] + 1 + dx]
                for dy in (-1, 0, 1) for dx in (-1, 0, 1))
    fg &= votes >= 5
    fg = largest_blob(fg)  # drop border frames and stray specks
    ys, xs = np.where(fg)
    if len(ys) == 0:
        return None
    im = im.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    fg = fg[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    w, h = im.size
    sc = min(size / w, size / h)
    nw, nh = max(1, round(w * sc)), max(1, round(h * sc))
    rgb = im.resize((nw, nh), Image.LANCZOS)
    alpha = Image.fromarray((fg * 255).astype(np.uint8)).resize((nw, nh), Image.LANCZOS)
    out = Image.new('RGBA', (nw, nh))
    out.paste(rgb, (0, 0))
    out.putalpha(alpha.point(lambda v: 255 if v >= 128 else 0))
    return out

def to_tone(im):  # identical to make_critters_pixellab.py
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

WHITE = [(132, 138, 148), (204, 208, 214), (240, 242, 245), (255, 255, 255)]

def preview(rows, tone, z=8):
    """Draw the sprite the way the game shows an unpainted Pixeleon."""
    h, w = len(rows), max(len(r) for r in rows)
    im = Image.new('RGBA', (w * z, h * z), (0, 0, 0, 0))
    px = im.load()
    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch == '.':
                continue
            t = int(tone[y][x]) if tone[y][x].isdigit() else 2
            c = WHITE[t] + (255,)
            for dy in range(z):
                for dx in range(z):
                    px[x * z + dx, y * z + dy] = c
    return im

os.makedirs(OUT, exist_ok=True)
names = WANT or list(CRITTERS)
store = {}
for name in names:
    desc = CRITTERS.get(name)
    if not desc:
        print(f"{name}: unknown", flush=True); continue
    print(f"{name} ...", flush=True)
    raw = sp = None
    for attempt in range(4):
        raw = gen(desc)
        if raw is None:
            print(f"  attempt {attempt + 1}: no image", flush=True); continue
        why = usable(raw)
        if why:
            print(f"  attempt {attempt + 1} rejected: {why}", flush=True); continue
        sp = key_out(raw, 32)
        if sp is not None:
            break
        print(f"  attempt {attempt + 1}: nothing left after keying", flush=True)
    if sp is None:
        print(f"  {name}: FAILED after 4 attempts", flush=True); continue
    sp.save(os.path.join(OUT, f"{name}32.png"))
    rows, tone = to_tone(sp)
    store[name] = dict(rows=rows, tone=tone)
    preview(rows, tone).save(os.path.join(OUT, f"{name}_8x.png"))
    print(f"  {name}: {len(rows[0])}x{len(rows)} -> {name}32.png, {name}_8x.png", flush=True)

json.dump(store, open(os.path.join(OUT, 'rows.json'), 'w'), indent=1)
print(f"wrote {OUT}/rows.json ({len(store)} sprites)", flush=True)

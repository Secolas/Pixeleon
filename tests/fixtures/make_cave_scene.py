#!/usr/bin/env python3
"""Draw scene_cave.png (1024x384 underground cave) with PIL shapes.
Usage: python3 tests/fixtures/make_cave_scene.py [out_dir]
"""
import os, sys, random, math
from PIL import Image, ImageDraw

W, H = 1024, 384
rng = random.Random(99)

im = Image.new('RGB', (W, H))
dr = ImageDraw.Draw(im)

def mix(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))

def rect(x, y, w, h, c):
    dr.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), c)

def line(x0, y0, x1, y1):
    pts = []
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx - dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 > -dy:
            err -= dy; x0 += sx
        if e2 < dx:
            err += dx; y0 += sy
    return pts

def blob(cx, cy, r, c, jitter=0.3):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r * (1 + rng.uniform(-jitter, jitter)):
                px(cx + dx, cy + dy, c)

# === Background: dark cave walls ===
CAVE_DARK = (18, 16, 28)
CAVE_MID = (32, 30, 48)
CAVE_LIGHT = (48, 44, 65)

for y in range(H):
    for x in range(W):
        t = y / H
        base = mix(CAVE_DARK, CAVE_MID, t * 0.6)
        if rng.random() < 0.05:
            base = mix(base, CAVE_LIGHT, 0.2)
        px(x, y, base)

# === Ceiling stalactites ===
STALAC = (55, 50, 70)
STALAC_D = (35, 32, 50)
STALAC_H = (75, 70, 95)
for sx in range(0, W, rng.randint(18, 30)):
    sx += rng.randint(-5, 5)
    sh = rng.randint(25, 70)
    sw = rng.randint(6, 14)
    for dy in range(sh):
        t = dy / sh
        w = int(sw * (1 - t * 0.8))
        for dx in range(-w, w + 1):
            c = mix(STALAC_D, STALAC, t) if dx < 0 else mix(STALAC, STALAC_H, t * 0.3)
            px(sx + dx, dy, c)

# === Floor stalagmites ===
STALAG = (60, 55, 75)
STALAG_D = (40, 36, 55)
STALAG_H = (80, 75, 100)
floor_y = 280
for sx in range(0, W, rng.randint(20, 35)):
    sx += rng.randint(-8, 8)
    sh = rng.randint(20, 60)
    sw = rng.randint(5, 12)
    for dy in range(sh):
        t = dy / sh
        w = int(sw * (1 - t * 0.8))
        for dx in range(-w, w + 1):
            c = mix(STALAG_D, STALAG, t) if dx < 0 else mix(STALAG, STALAG_H, t * 0.3)
            px(sx + dx, H - 1 - dy, c)

# === Cave floor (rock ground) ===
ROCK_FLOOR = (50, 46, 65)
ROCK_DARK = (35, 32, 50)
ROCK_HI = (65, 60, 82)

for y in range(floor_y, H):
    for x in range(W):
        t = (y - floor_y) / (H - floor_y)
        base = mix(ROCK_FLOOR, ROCK_DARK, t * 0.4)
        if rng.random() < 0.06:
            base = mix(base, ROCK_HI, 0.25)
        px(x, y, base)

# === Cave walls (sides) ===
WALL = (45, 40, 62)
WALL_D = (28, 25, 42)
for x in range(40):
    t = x / 40
    for y in range(H):
        c = mix(WALL_D, WALL, t)
        if rng.random() < 0.08:
            c = mix(c, ROCK_HI, 0.2)
        px(x, y, c)
for x in range(W - 40, W):
    t = (W - 1 - x) / 40
    for y in range(H):
        c = mix(WALL_D, WALL, t)
        if rng.random() < 0.08:
            c = mix(c, ROCK_HI, 0.2)
        px(x, y, c)

# === Crystals ===
CRYSTAL_COLS = [
    ((60, 30, 120), (120, 80, 200), (180, 140, 240)),   # purple
    ((30, 80, 130), (60, 140, 200), (120, 190, 240)),    # blue
    ((30, 110, 110), (60, 180, 170), (120, 220, 210)),   # teal
    ((100, 40, 100), (170, 80, 160), (220, 140, 210)),   # magenta
]
for cx in [80, 200, 350, 520, 680, 820, 950]:
    cy = rng.choice([rng.randint(floor_y - 10, floor_y + 20),  # floor crystals
                      rng.randint(50, 90)])                      # ceiling crystals
    cols = rng.choice(CRYSTAL_COLS)
    for i in range(rng.randint(2, 4)):
        ch = rng.randint(15, 35)
        cw = rng.randint(4, 8)
        ox = rng.randint(-8, 8)
        growing_up = cy > 150  # floor crystals grow up, ceiling grow down
        for dy in range(ch):
            t = dy / ch
            w = int(cw * (1 - t * 0.7))
            for dx in range(-w, w + 1):
                ct = abs(dx) / max(w, 1)
                c = mix(cols[0], cols[1], t) if ct > 0.5 else mix(cols[1], cols[2], t * 0.6)
                if growing_up:
                    px(cx + ox + dx, cy - dy, c)
                else:
                    px(cx + ox + dx, cy + dy, c)

# === Underground pool ===
POOL_DEEP = (20, 35, 65)
POOL_MID = (30, 55, 90)
POOL_SHORE = (45, 65, 85)
POOL_HI = (70, 100, 130)

pool_x, pool_w = 380, 260
pool_y = floor_y + 10
for y in range(pool_y, pool_y + 50):
    t = (y - pool_y) / 50
    for x in range(pool_x, pool_x + pool_w):
        xt = abs(x - (pool_x + pool_w // 2)) / (pool_w // 2)
        if xt > 1:
            continue
        c = mix(POOL_DEEP, POOL_MID, t * 0.5)
        if xt > 0.85:
            c = mix(c, POOL_SHORE, (xt - 0.85) * 6)
        if rng.random() < 0.03:
            c = mix(c, POOL_HI, 0.4)
        px(x, y, c)

# pool surface highlights
for x in range(pool_x + 10, pool_x + pool_w - 10, 3):
    if rng.random() < 0.4:
        px(x, pool_y, POOL_HI)
        px(x + 1, pool_y, mix(POOL_HI, POOL_MID, 0.5))

# === Glowing mushrooms ===
MUSH_STEM = (60, 70, 55)
MUSH_GLOW = [(40, 160, 140), (60, 180, 160), (80, 200, 180)]
MUSH_HI = (140, 240, 220)
for mx in [120, 260, 460, 700, 870]:
    my = rng.randint(floor_y + 5, floor_y + 25)
    # stem
    rect(mx, my - 8, 3, 10, MUSH_STEM)
    # cap
    for dy in range(-6, 1):
        w = int(6 * math.sqrt(1 - (dy / 6) ** 2))
        for dx in range(-w, w + 1):
            t = (dy + 6) / 6
            gc = rng.choice(MUSH_GLOW)
            c = mix(gc, MUSH_HI, t * 0.3) if dx > 0 else gc
            px(mx + 1 + dx, my - 8 + dy, c)

# === Boulders ===
BOULDER = (55, 50, 72)
BOULDER_D = (38, 35, 55)
BOULDER_H = (72, 68, 92)
for bx in [50, 170, 330, 560, 740, 900, 990]:
    by = rng.randint(floor_y - 5, floor_y + 15)
    br = rng.randint(8, 16)
    for dy in range(-br, br + 1):
        for dx in range(-br, br + 1):
            if dx * dx + dy * dy <= br * br:
                t = (dy + br) / (2 * br)
                c = mix(BOULDER_D, BOULDER, t) if dx < 0 else mix(BOULDER, BOULDER_H, t * 0.4)
                px(bx + dx, by + dy, c)

# === Rock debris on floor ===
for _ in range(80):
    rx = rng.randint(0, W - 1)
    ry = rng.randint(floor_y - 5, H - 10)
    rr = rng.randint(2, 5)
    rc = mix(ROCK_DARK, ROCK_HI, rng.random() * 0.5)
    blob(rx, ry, rr, rc, 0.3)

# === Drip marks (water drops on floor) ===
DRIP = (50, 80, 120)
for _ in range(25):
    dx = rng.randint(40, W - 40)
    dy = rng.randint(floor_y, floor_y + 30)
    px(dx, dy, DRIP)
    px(dx + 1, dy, mix(DRIP, POOL_HI, 0.3))

# === Cobwebs in corners ===
WEB = (70, 65, 85)
for corner_x, corner_y in [(5, 5), (W - 5, 5)]:
    for i in range(5):
        ex = corner_x + rng.randint(10, 50) * (1 if corner_x < W // 2 else -1)
        ey = corner_y + rng.randint(10, 40)
        for pt in line(corner_x, corner_y, ex, ey):
            if rng.random() < 0.7:
                px(pt[0], pt[1], WEB)

# === Moss patches on walls ===
MOSS = (40, 70, 45)
MOSS_H = (55, 90, 55)
for _ in range(15):
    mx = rng.choice([rng.randint(10, 50), rng.randint(W - 50, W - 10)])
    my = rng.randint(100, floor_y)
    for i in range(rng.randint(3, 8)):
        blob(mx + rng.randint(-4, 4), my + rng.randint(-3, 3),
             rng.randint(2, 5), rng.choice([MOSS, MOSS_H]), 0.4)

# === Mineral veins in walls ===
VEIN = (90, 80, 60)
VEIN_H = (130, 110, 70)
for _ in range(8):
    vx = rng.randint(0, W - 1)
    vy = rng.randint(0, floor_y)
    for step in range(rng.randint(10, 30)):
        px(vx, vy, rng.choice([VEIN, VEIN_H]))
        vx += rng.randint(-2, 2)
        vy += rng.randint(-1, 2)

# === Light beams (from cracks above) ===
BEAM = (80, 75, 100)
for bx in [280, 600, 850]:
    bw = rng.randint(8, 14)
    for y in range(0, floor_y + 20):
        t = y / floor_y
        spread = int(bw * (1 + t * 0.5))
        for dx in range(-spread, spread + 1):
            xt = abs(dx) / max(spread, 1)
            alpha = max(0, 0.08 * (1 - xt) * (1 - t * 0.3))
            ox, oy = bx + dx, y
            if 0 <= ox < W and 0 <= oy < H:
                old = im.getpixel((ox, oy))
                c = mix(old, BEAM, alpha)
                px(ox, oy, c)

# === quantize to 64 colours ===
im = im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')

out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
im.save(os.path.join(out, 'scene_cave.png'))
print(f'Wrote {os.path.join(out, "scene_cave.png")} ({W}x{H})')

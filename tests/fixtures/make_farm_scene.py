#!/usr/bin/env python3
"""Draw scene_farm.png (1024×384 countryside farm) with PIL shapes.
Usage: python3 tests/fixtures/make_farm_scene.py [out_dir]
"""
import os, sys, random, math
from PIL import Image, ImageDraw

W, H = 1024, 384
rng = random.Random(42)

im = Image.new('RGB', (W, H))
dr = ImageDraw.Draw(im)

def mix(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))

def rect(x, y, w, h, c):
    dr.rectangle([x, y, x + w - 1, y + h - 1], fill=c)

def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        im.putpixel((x, y), c)

def blob(cx, cy, r, c, jitter=0.3):
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            if dx * dx + dy * dy <= r * r * (1 + rng.uniform(-jitter, jitter)):
                px(cx + dx, cy + dy, c)

SKY_TOP = (135, 185, 230)
SKY_BOT = (200, 220, 240)
for y in range(H):
    t = y / H
    c = mix(SKY_TOP, SKY_BOT, t)
    dr.line([(0, y), (W - 1, y)], fill=c)

# clouds
for _ in range(8):
    cx = rng.randint(0, W)
    cy = rng.randint(10, 80)
    for i in range(rng.randint(3, 6)):
        blob(cx + i * rng.randint(6, 14), cy + rng.randint(-4, 4), rng.randint(8, 16), (240, 245, 250), 0.2)

# sun
blob(900, 50, 20, (255, 240, 180), 0.1)
for i in range(14):
    blob(900 + rng.randint(-3, 3), 50 + rng.randint(-3, 3), 22, (255, 245, 200), 0.15)

# far hills
HILL_FAR = (120, 155, 90)
for x in range(W):
    h = int(170 + 20 * math.sin(x * 0.008) + 10 * math.sin(x * 0.023))
    for y in range(h, 200):
        px(x, y, mix(HILL_FAR, SKY_BOT, 0.3))

# mid hills
HILL_MID = (95, 140, 65)
for x in range(W):
    h = int(195 + 15 * math.sin(x * 0.012 + 1) + 8 * math.sin(x * 0.03))
    for y in range(h, 230):
        px(x, y, HILL_MID)

# ground
GRASS = (100, 150, 60)
GRASS_DARK = (75, 120, 45)
DIRT = (160, 130, 85)
DIRT_DARK = (130, 105, 70)

for y in range(220, H):
    for x in range(W):
        t = (y - 220) / (H - 220)
        base = mix(GRASS, GRASS_DARK, t * 0.5)
        if rng.random() < 0.08:
            base = mix(base, GRASS_DARK, 0.3)
        px(x, y, base)

# dirt path
for x in range(W):
    path_y = int(290 + 12 * math.sin(x * 0.01 + 0.5))
    pw = int(28 + 6 * math.sin(x * 0.015))
    for dy in range(-pw, pw + 1):
        y = path_y + dy
        if 220 <= y < H:
            t = abs(dy) / pw
            c = mix(DIRT, DIRT_DARK, t * 0.4) if t < 0.8 else mix(DIRT, GRASS, (t - 0.8) * 5)
            px(x, y, c)

# barn
BARN = (160, 50, 40)
BARN_DARK = (120, 35, 25)
BARN_TRIM = (220, 210, 190)
bx, by = 340, 180
bw, bh = 80, 90
rect(bx, by, bw, bh, BARN)
# roof
for ry in range(25):
    rw = int(bw + 10 - ry * (bw + 10) / 25)
    rx = bx + bw // 2 - rw // 2
    rect(rx, by - 25 + ry, rw, 1, BARN_DARK if ry < 3 else BARN)
# door
rect(bx + 30, by + 50, 20, 40, BARN_DARK)
# windows
rect(bx + 8, by + 20, 14, 12, BARN_TRIM)
rect(bx + 58, by + 20, 14, 12, BARN_TRIM)
# trim
rect(bx, by + bh - 2, bw, 2, BARN_TRIM)
rect(bx + bw // 2 - 1, by - 25, 2, 25, BARN_TRIM)
# silo
sx, sy = bx + bw + 5, by - 10
rect(sx, sy, 22, bh + 10, (140, 135, 125))
dr.ellipse([sx - 2, sy - 8, sx + 24, sy + 8], fill=(160, 155, 145))

# windmill
wmx, wmy = 750, 175
rect(wmx, wmy, 16, 95, (180, 170, 150))
rect(wmx - 2, wmy + 90, 20, 8, (160, 150, 130))
# blades
for angle in range(4):
    a = math.radians(angle * 90 + 20)
    ex = int(wmx + 8 + 35 * math.cos(a))
    ey = int(wmy + 35 * math.sin(a))
    dr.line([(wmx + 8, wmy), (ex, ey)], fill=(200, 190, 170), width=2)

# fences
FENCE = (170, 145, 100)
FENCE_DARK = (140, 115, 75)
for fx in [120, 480, 620]:
    for i in range(8):
        post_x = fx + i * 12
        rect(post_x, 255, 3, 18, FENCE_DARK)
    rect(fx, 260, 8 * 12, 2, FENCE)
    rect(fx, 268, 8 * 12, 2, FENCE)

# wheat patches
WHEAT = (210, 185, 90)
WHEAT_TIP = (230, 200, 80)
for wx in [80, 180, 550, 630, 850, 940]:
    wy = rng.randint(240, 260)
    for i in range(rng.randint(12, 20)):
        stx = wx + rng.randint(-15, 15)
        sty = wy + rng.randint(-3, 3)
        for dy in range(rng.randint(10, 18)):
            px(stx, sty - dy, WHEAT if dy < 12 else WHEAT_TIP)
            if dy > 10:
                px(stx - 1, sty - dy, WHEAT_TIP)
                px(stx + 1, sty - dy, WHEAT_TIP)

# haystacks
HAY = (200, 170, 90)
HAY_DARK = (170, 140, 70)
HAY_HI = (225, 195, 110)
for hx in [130, 290, 500, 720, 900]:
    hy = rng.randint(295, 310)
    hr = rng.randint(10, 14)
    for dy in range(-hr, 1):
        w = int(hr * math.sqrt(1 - (dy / hr) ** 2))
        for dx in range(-w, w + 1):
            t = (dy + hr) / hr
            c = mix(HAY_DARK, HAY, t) if dx < 0 else mix(HAY, HAY_HI, t * 0.5)
            px(hx + dx, hy + dy, c)
    rect(hx - hr, hy, hr * 2, 3, HAY_DARK)

# rocks
ROCK = (140, 135, 125)
ROCK_D = (110, 105, 95)
for rx in [60, 200, 440, 680, 830, 970]:
    ry = rng.randint(300, 340)
    rr = rng.randint(4, 8)
    blob(rx, ry, rr, ROCK, 0.25)
    blob(rx - 1, ry + 1, rr - 1, ROCK_D, 0.3)

# bushes at edges
BUSH = (70, 115, 45)
BUSH_H = (90, 140, 55)
for bux in [0, 15, 990, 1010]:
    buy = rng.randint(230, 260)
    for i in range(3):
        blob(bux + rng.randint(-6, 6), buy + rng.randint(-4, 4), rng.randint(8, 14), BUSH, 0.3)
        blob(bux + rng.randint(-3, 3), buy - rng.randint(2, 6), rng.randint(4, 8), BUSH_H, 0.25)

# trees at far edges
TRUNK = (100, 75, 50)
LEAF = (65, 110, 40)
LEAF_H = (85, 135, 55)
for tx in [25, 985]:
    ty = 210
    rect(tx, ty, 8, 40, TRUNK)
    for i in range(5):
        blob(tx + 4 + rng.randint(-8, 8), ty - rng.randint(5, 20), rng.randint(10, 18), LEAF, 0.3)
        blob(tx + 4 + rng.randint(-5, 5), ty - rng.randint(8, 22), rng.randint(6, 10), LEAF_H, 0.25)

# flowers
FLOWER_COLS = [(220, 80, 80), (240, 200, 60), (180, 100, 200), (240, 160, 80)]
for _ in range(40):
    fx = rng.randint(0, W - 1)
    fy = rng.randint(260, 370)
    fc = rng.choice(FLOWER_COLS)
    px(fx, fy, fc)
    px(fx, fy - 1, (80, 130, 50))

# grass tufts
for _ in range(120):
    gx = rng.randint(0, W - 1)
    gy = rng.randint(230, 375)
    gc = (60 + rng.randint(-10, 10), 110 + rng.randint(-10, 10), 35 + rng.randint(-10, 10))
    for dy in range(rng.randint(2, 5)):
        px(gx, gy - dy, gc)

# quantize to 64 colours
im = im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')

out = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
im.save(os.path.join(out, 'scene_farm.png'))
print(f'Wrote {os.path.join(out, "scene_farm.png")} ({W}×{H})')

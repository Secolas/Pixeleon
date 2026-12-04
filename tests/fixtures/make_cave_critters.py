#!/usr/bin/env python3
"""Draw the 6 Cave Pixeleons (32x32, hand-drawn with PIL shapes) and emit rows.json + 8x previews.
Usage: python3 tests/fixtures/make_cave_critters.py [out_dir]
"""
import json, os, sys
from PIL import Image, ImageDraw

ORDER = ['bat', 'salamander', 'crystalsnail', 'mole', 'glowworm', 'cavespider']
PAL = {'0': (20, 18, 40), '1': (60, 70, 110), '2': (100, 120, 160), '3': (170, 195, 225)}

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

def build(shapes, details):
    im = Image.new('RGBA', (32, 32), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for kind, *args in shapes:
        if kind == 'e':
            dr.ellipse(args[0], fill=(200, 200, 200))
        elif kind == 'r':
            dr.rectangle(args[0], fill=(200, 200, 200))
        elif kind == 'p':
            dr.polygon(args[0], fill=(200, 200, 200))
        elif kind == 'l':
            for x, y in line(*args[0]):
                im.putpixel((x, y), (200, 200, 200))
    mask = Image.new('L', (32, 32), 0)
    for y in range(32):
        for x in range(32):
            if im.getpixel((x, y))[3] > 0:
                mask.putpixel((x, y), 255)
    tone = [['.' for _ in range(32)] for _ in range(32)]
    for y in range(32):
        for x in range(32):
            if mask.getpixel((x, y)) == 0:
                continue
            nb = 0
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == 0 and dy == 0:
                        continue
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < 32 and 0 <= ny < 32 and mask.getpixel((nx, ny)) > 0:
                        nb += 1
            if nb < 5:
                tone[y][x] = '0'
            elif y > 20:
                tone[y][x] = '1'
            elif y < 10:
                tone[y][x] = '3'
            else:
                tone[y][x] = '2'
    for kind, *args in details:
        if kind == 'eye':
            ex, ey = args[0]
            if 0 <= ex < 32 and 0 <= ey < 32 and tone[ey][ex] != '.':
                tone[ey][ex] = '0'
        elif kind == 'hi':
            for px, py in args[0]:
                if 0 <= px < 32 and 0 <= py < 32 and tone[py][px] not in ('.', '0'):
                    tone[py][px] = '3'
        elif kind == 'sh':
            for px, py in args[0]:
                if 0 <= px < 32 and 0 <= py < 32 and tone[py][px] not in ('.', '0'):
                    tone[py][px] = '1'
        elif kind == 'dk':
            for px, py in args[0]:
                if 0 <= px < 32 and 0 <= py < 32 and tone[py][px] != '.':
                    tone[py][px] = '0'
    return tone

def to_rows(tone):
    rows, tmap = [], []
    for y in range(32):
        r, t = '', ''
        for x in range(32):
            v = tone[y][x]
            if v == '.':
                r += '.'; t += '.'
            elif v == '0':
                r += 'o'; t += '0'
            elif v == '1':
                r += 'b'; t += '1'
            elif v == '2':
                r += 'b'; t += '2'
            elif v == '3':
                r += 'b'; t += '3'
        rows.append(r)
        tmap.append(t)
    return rows, tmap

ANIMALS = {}

# Bat: wings spread, small round body, pointed ears
ANIMALS['bat'] = lambda: build([
    ('e', [12, 12, 20, 22]),
    ('e', [13, 7, 19, 14]),
    ('p', [(12, 14), (2, 8), (1, 12), (4, 18), (10, 20)]),
    ('p', [(4, 10), (1, 6), (2, 8)]),
    ('p', [(20, 14), (30, 8), (31, 12), (28, 18), (22, 20)]),
    ('p', [(28, 10), (31, 6), (30, 8)]),
    ('p', [(13, 7), (11, 2), (14, 7)]),
    ('p', [(19, 7), (21, 2), (18, 7)]),
    ('r', [13, 22, 15, 24]),
    ('r', [17, 22, 19, 24]),
], [
    ('eye', (14, 10)),
    ('eye', (18, 10)),
    ('dk', [(12, 3), (11, 2), (20, 3), (21, 2)]),
    ('hi', [(5, 12), (6, 13), (7, 14), (8, 15)]),
    ('hi', [(25, 12), (26, 13), (27, 14), (24, 15)]),
    ('sh', [(14, 18), (15, 19), (16, 18), (17, 19), (18, 20)]),
])

# Salamander: long horizontal body, four legs, tail
ANIMALS['salamander'] = lambda: build([
    ('e', [8, 12, 24, 22]),
    ('e', [22, 10, 30, 18]),
    ('p', [(8, 15), (3, 13), (1, 15), (4, 18), (8, 18)]),
    ('r', [10, 21, 13, 27]),
    ('r', [17, 21, 20, 27]),
    ('r', [22, 18, 25, 25]),
    ('r', [26, 17, 29, 24]),
    ('r', [9, 26, 14, 28]),
    ('r', [16, 26, 21, 28]),
    ('r', [21, 24, 26, 26]),
    ('r', [25, 23, 30, 25]),
], [
    ('eye', (27, 13)),
    ('dk', [(29, 15), (30, 15)]),
    ('hi', [(12, 14), (14, 13), (16, 14), (18, 13), (20, 14)]),
    ('hi', [(11, 16), (15, 17), (19, 16)]),
    ('sh', [(11, 20), (14, 20), (18, 20), (23, 19), (27, 18)]),
    ('sh', [(3, 14), (2, 15), (4, 17)]),
])

# Crystal Snail: spiral shell with crystal spikes, soft body
ANIMALS['crystalsnail'] = lambda: build([
    ('e', [4, 10, 20, 24]),
    ('e', [6, 12, 18, 22]),
    ('e', [14, 20, 28, 28]),
    ('p', [(8, 10), (6, 4), (10, 10)]),
    ('p', [(13, 9), (12, 3), (15, 9)]),
    ('p', [(18, 11), (19, 6), (20, 11)]),
    ('l', [24, 20, 26, 14]),
    ('l', [26, 20, 28, 15]),
    ('r', [25, 13, 27, 15]),
    ('r', [27, 14, 29, 16]),
    ('r', [14, 28, 28, 30]),
], [
    ('eye', (26, 14)),
    ('eye', (28, 15)),
    ('hi', [(7, 5), (6, 4), (12, 4), (13, 3), (19, 7), (18, 6)]),
    ('hi', [(9, 13), (10, 14), (8, 15)]),
    ('sh', [(12, 20), (14, 21), (16, 22), (18, 22)]),
    ('sh', [(18, 26), (20, 27), (22, 27), (24, 26)]),
    ('dk', [(15, 28), (17, 29), (19, 29), (21, 28), (23, 29), (25, 29)]),
])

# Mole: round stout body, big front claws, tiny eyes, pink nose
ANIMALS['mole'] = lambda: build([
    ('e', [5, 8, 23, 24]),
    ('e', [20, 6, 30, 16]),
    ('e', [27, 10, 31, 14]),
    ('p', [(23, 20), (27, 22), (30, 26), (28, 28), (24, 26), (22, 24)]),
    ('p', [(29, 26), (31, 28), (30, 30), (28, 28)]),
    ('r', [7, 23, 11, 29]),
    ('r', [13, 23, 17, 29]),
    ('r', [6, 28, 12, 30]),
    ('r', [12, 28, 18, 30]),
    ('e', [20, 4, 24, 8]),
    ('e', [26, 3, 30, 7]),
    ('p', [(5, 14), (2, 12), (1, 14), (3, 17)]),
], [
    ('eye', (25, 10)),
    ('dk', [(29, 11), (30, 11), (29, 12), (30, 12)]),
    ('dk', [(29, 27), (30, 28), (31, 28), (30, 29)]),
    ('hi', [(9, 11), (10, 12), (13, 10), (15, 11), (17, 12)]),
    ('sh', [(9, 22), (12, 22), (15, 22), (20, 20), (22, 21)]),
    ('sh', [(21, 5), (22, 5), (27, 4), (28, 4)]),
])

# Glowworm: segmented caterpillar body, glowing tail segments
ANIMALS['glowworm'] = lambda: build([
    ('e', [22, 12, 30, 20]),
    ('e', [17, 11, 25, 21]),
    ('e', [12, 10, 20, 22]),
    ('e', [7, 11, 15, 21]),
    ('e', [2, 12, 10, 20]),
    ('r', [24, 20, 26, 24]),
    ('r', [19, 21, 21, 25]),
    ('r', [14, 21, 16, 25]),
    ('r', [9, 20, 11, 24]),
    ('r', [4, 20, 6, 23]),
    ('l', [26, 12, 28, 7]),
    ('l', [28, 12, 31, 8]),
    ('r', [27, 6, 29, 8]),
    ('r', [30, 7, 31, 9]),
], [
    ('eye', (26, 15)),
    ('eye', (28, 15)),
    ('hi', [(4, 13), (5, 14), (6, 13), (7, 14), (3, 15), (8, 15)]),
    ('hi', [(5, 16), (6, 17), (4, 17), (7, 16)]),
    ('hi', [(28, 7), (29, 7), (30, 8), (31, 8)]),
    ('sh', [(20, 19), (15, 20), (10, 19), (5, 19)]),
    ('dk', [(22, 15), (17, 16), (12, 15)]),
])

# Cave Spider: large abdomen, smaller head, 8 legs, multiple eyes
ANIMALS['cavespider'] = lambda: build([
    ('e', [3, 10, 17, 24]),
    ('e', [17, 10, 27, 20]),
    ('e', [25, 8, 31, 16]),
    ('p', [(10, 24), (5, 28), (3, 31), (6, 29)]),
    ('p', [(8, 22), (2, 26), (0, 29), (3, 27)]),
    ('p', [(6, 18), (1, 20), (0, 23), (2, 21)]),
    ('p', [(5, 14), (1, 12), (0, 15), (2, 14)]),
    ('p', [(22, 20), (26, 24), (28, 28), (25, 25)]),
    ('p', [(24, 18), (29, 22), (31, 26), (28, 23)]),
    ('p', [(25, 15), (30, 17), (31, 20), (29, 18)]),
    ('p', [(26, 12), (30, 10), (31, 13), (29, 11)]),
    ('l', [27, 16, 29, 20]),
    ('l', [29, 16, 31, 19]),
    ('l', [27, 10, 29, 7]),
    ('l', [29, 9, 31, 7]),
], [
    ('eye', (27, 11)),
    ('eye', (29, 11)),
    ('eye', (28, 13)),
    ('eye', (30, 13)),
    ('dk', [(29, 19), (30, 19), (31, 19), (29, 20)]),
    ('hi', [(6, 13), (8, 12), (10, 13), (12, 14)]),
    ('hi', [(7, 17), (9, 16), (11, 17), (13, 16)]),
    ('sh', [(8, 22), (10, 23), (12, 22), (14, 23), (20, 18), (22, 17)]),
])

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cave')
os.makedirs(out, exist_ok=True)

results = {}
for name in ORDER:
    tone = ANIMALS[name]()
    rows, tmap = to_rows(tone)
    results[name] = {'rows': rows, 'tone': tmap}
    prev = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    for y in range(32):
        for x in range(32):
            v = tone[y][x]
            if v == '.':
                continue
            c = PAL[v]
            for py in range(8):
                for px in range(8):
                    prev.putpixel((x * 8 + px, y * 8 + py), c + (255,))
    prev.save(os.path.join(out, f'{name}_8x.png'))
    print(f'{name}: {sum(r.count("b") + r.count("o") for r in rows)} filled pixels')

with open(os.path.join(out, 'rows.json'), 'w') as f:
    json.dump(results, f, indent=1)
print(f'Wrote {out}/rows.json')

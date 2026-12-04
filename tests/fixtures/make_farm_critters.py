#!/usr/bin/env python3
"""Draw the 6 Farm Pixeleons (32×32, hand-drawn with PIL shapes) and emit rows.json + 8× previews.
Usage: python3 tests/fixtures/make_farm_critters.py [out_dir]
"""
import json, os, sys
from PIL import Image, ImageDraw

ORDER = ['chicken', 'pig', 'sheep', 'cow', 'horse', 'goat']
PAL = {'0': (52, 36, 24), '1': (128, 92, 52), '2': (192, 152, 88), '3': (236, 212, 160)}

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

ANIMALS['chicken'] = lambda: build([
    ('e', [10, 10, 24, 24]),       # round body
    ('e', [18, 2, 28, 13]),        # head
    ('r', [28, 6, 31, 9]),         # beak
    ('r', [20, 0, 23, 3]),         # comb top
    ('r', [23, 1, 26, 4]),         # comb side
    ('e', [7, 14, 15, 22]),        # wing
    ('p', [(8, 10), (5, 7), (3, 9)]),    # tail feather 1
    ('p', [(9, 9), (4, 5), (2, 7)]),     # tail feather 2
    ('l', [15, 24, 15, 29]),       # leg right
    ('l', [18, 24, 18, 29]),       # leg left
    ('r', [13, 29, 17, 30]),       # foot right
    ('r', [16, 29, 20, 30]),       # foot left
], [
    ('eye', (23, 6)),
    ('dk', [(29, 7), (30, 7), (29, 8)]),  # beak dark
    ('dk', [(21, 1), (22, 1), (22, 2), (24, 2), (24, 3)]),  # comb dark
    ('hi', [(13, 14), (14, 15), (12, 16)]),  # wing highlight
    ('sh', [(10, 20), (11, 21), (12, 21), (16, 22), (17, 23)]),  # belly shadow
])

ANIMALS['pig'] = lambda: build([
    ('e', [4, 10, 24, 26]),        # round body
    ('e', [18, 4, 29, 16]),        # head
    ('e', [25, 7, 31, 14]),        # snout
    ('p', [(18, 4), (15, 1), (19, 5)]),   # ear left
    ('p', [(24, 3), (27, 0), (27, 5)]),   # ear right
    ('p', [(3, 14), (1, 11), (1, 14), (2, 16)]),  # curly tail
    ('r', [7, 25, 10, 30]),        # leg back-left
    ('r', [12, 25, 15, 30]),       # leg back-right
    ('r', [18, 24, 21, 30]),       # leg front-left
    ('r', [23, 24, 26, 30]),       # leg front-right
    ('r', [6, 30, 11, 31]),        # hoof back
    ('r', [17, 30, 22, 31]),       # hoof front
    ('r', [22, 30, 27, 31]),       # hoof front-right
], [
    ('eye', (22, 8)),
    ('dk', [(27, 9), (28, 9), (27, 11), (28, 11)]),  # nostrils
    ('hi', [(10, 14), (11, 15), (12, 14), (14, 16)]),  # body highlight
    ('sh', [(9, 23), (10, 24), (13, 24), (20, 23), (24, 23)]),  # belly shadow
])

ANIMALS['sheep'] = lambda: build([
    ('e', [3, 8, 25, 24]),         # body core
    ('e', [1, 10, 10, 20]),        # wool left
    ('e', [6, 6, 18, 16]),         # wool top
    ('e', [18, 10, 28, 22]),       # wool right
    ('e', [22, 5, 31, 15]),        # head
    ('r', [8, 24, 11, 30]),        # leg back-left
    ('r', [13, 24, 16, 30]),       # leg back-right
    ('r', [19, 23, 22, 30]),       # leg front-left
    ('r', [24, 22, 27, 30]),       # leg front-right
    ('p', [(3, 18), (1, 20), (3, 22)]),   # tail
], [
    ('eye', (27, 9)),
    ('hi', [(5, 10), (7, 8), (10, 9), (14, 8), (8, 12), (12, 11), (16, 12), (20, 13), (4, 14), (15, 10)]),  # wool bumps
    ('sh', [(6, 20), (10, 22), (14, 22), (20, 21), (24, 20)]),  # belly shadow
    ('dk', [(23, 6), (24, 6), (29, 6), (30, 6)]),  # ears
])

ANIMALS['cow'] = lambda: build([
    ('e', [3, 10, 23, 24]),        # body
    ('p', [(23, 14), (25, 8), (28, 6), (29, 14)]),  # neck
    ('e', [24, 4, 31, 14]),        # head
    ('e', [27, 10, 31, 15]),       # muzzle
    ('p', [(24, 3), (22, 0), (25, 2)]),   # horn left
    ('p', [(29, 2), (31, 0), (31, 3)]),   # horn right
    ('p', [(23, 5), (21, 3), (23, 7)]),   # ear
    ('r', [7, 23, 10, 30]),        # leg back-left
    ('r', [12, 23, 15, 30]),       # leg back-right
    ('r', [18, 23, 21, 30]),       # leg front-left
    ('r', [23, 22, 26, 30]),       # leg front-right
    ('r', [6, 30, 11, 31]),        # hoof back
    ('r', [17, 30, 22, 31]),       # hoof front
    ('r', [22, 30, 27, 31]),       # hoof front-right
    ('e', [10, 20, 17, 25]),       # udder
], [
    ('eye', (27, 7)),
    ('dk', [(28, 12), (30, 12)]),  # nostrils
    ('dk', [(23, 1), (22, 0), (30, 1), (31, 0)]),  # horn tips
    ('hi', [(6, 12), (7, 13), (10, 11), (11, 12), (17, 14), (18, 13)]),  # spots (highlight)
    ('hi', [(8, 16), (9, 17), (14, 15), (15, 16), (19, 17)]),  # more spots
    ('sh', [(9, 22), (13, 22), (12, 21), (11, 22), (20, 22), (24, 21)]),  # belly shadow
])

ANIMALS['horse'] = lambda: build([
    ('e', [4, 11, 22, 24]),        # body
    ('p', [(22, 14), (24, 8), (27, 6), (27, 16)]),  # neck
    ('e', [24, 3, 31, 13]),        # head
    ('r', [29, 7, 31, 11]),        # muzzle
    ('p', [(25, 2), (24, 0), (27, 2)]),   # ear
    ('p', [(24, 3), (22, 1), (23, 5), (24, 6)]),  # mane tuft
    ('l', [23, 6, 23, 12]),        # mane line
    ('r', [7, 23, 10, 31]),        # leg back-left
    ('r', [12, 23, 15, 31]),       # leg back-right
    ('r', [18, 23, 21, 31]),       # leg front-left
    ('r', [23, 22, 26, 31]),       # leg front-right
    ('p', [(3, 16), (1, 18), (1, 24), (4, 20)]),  # tail
], [
    ('eye', (27, 7)),
    ('dk', [(30, 8), (30, 9)]),    # nostril
    ('dk', [(25, 1), (24, 0)]),    # ear tips
    ('hi', [(8, 14), (9, 15), (12, 13), (15, 14), (18, 15)]),  # body shine
    ('sh', [(8, 22), (13, 22), (19, 22), (24, 21)]),  # belly shadow
    ('sh', [(2, 18), (2, 19), (1, 20), (1, 21)]),  # tail shadow
])

ANIMALS['goat'] = lambda: build([
    ('e', [5, 11, 22, 24]),        # body
    ('p', [(22, 14), (24, 8), (27, 6), (27, 16)]),  # neck
    ('e', [24, 4, 31, 14]),        # head
    ('r', [29, 8, 31, 12]),        # muzzle
    ('p', [(25, 3), (23, 0), (26, 2)]),   # horn left
    ('p', [(28, 2), (30, 0), (30, 3)]),   # horn right
    ('p', [(24, 6), (22, 4), (24, 8)]),   # ear
    ('p', [(27, 14), (26, 16), (28, 18), (29, 15)]),  # beard
    ('r', [8, 23, 11, 31]),        # leg back-left
    ('r', [13, 23, 16, 31]),       # leg back-right
    ('r', [18, 23, 21, 31]),       # leg front-left
    ('r', [23, 22, 26, 31]),       # leg front-right
    ('p', [(4, 16), (2, 18), (4, 20)]),   # tail
], [
    ('eye', (27, 8)),
    ('dk', [(30, 9), (30, 10)]),   # nostril
    ('dk', [(24, 1), (23, 0), (29, 1), (30, 0)]),  # horn tips
    ('hi', [(8, 14), (9, 15), (12, 13), (15, 14), (18, 15)]),  # body shine
    ('sh', [(9, 22), (14, 22), (19, 22), (24, 21)]),  # belly shadow
    ('sh', [(27, 15), (27, 16), (28, 17)]),  # beard shadow
])

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'farm')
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

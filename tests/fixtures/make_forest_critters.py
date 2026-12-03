# The Forest's 6 Pixeleons, drawn in code (no PixelLab): python3 tests/fixtures/make_forest_critters.py [OUTDIR]
#   -> OUTDIR/<name>.png previews (8x, in the Forest card colours) + OUTDIR/rows.json {name: {rows, tone}}
# TODO(PixelLab): these are placeholders. When PixelLab has credits, add the 6 to CRITTERS in make_critters_pixellab.py
# (about 2 generations each), run it with size 32, and paste its rows.json over these in SPECIES_DEFS (index.html).
#
# Each sprite is a few shapes on a 32x32 grid (side view, facing right). The mask becomes a 4-tone map like the PixelLab
# sprites: 0 outline / dark detail, 1 shadow (bottom and right), 2 body, 3 highlight (top and left), lit from the top left.
# Then a few hand-placed pixels add eyes, noses, spots and stripes.
import sys, os, json
from PIL import Image, ImageDraw

S = 32

def build(shapes, details=()):
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    for kind, *a in shapes:
        if kind == 'e': d.ellipse(a[0], fill=255)
        elif kind == 'p': d.polygon(a[0], fill=255)
        elif kind == 'r': d.rectangle(a[0], fill=255)
        elif kind == 'l': d.line(a[0], fill=255, width=a[1] if len(a) > 1 else 1)
        elif kind == 'x': d.ellipse(a[0], fill=0)     # cut out
        elif kind == 'xr': d.rectangle(a[0], fill=0)
    px = m.load(); on = lambda x, y: 0 <= x < S and 0 <= y < S and px[x, y] > 0
    T = [['.'] * S for _ in range(S)]
    for y in range(S):
        for x in range(S):
            if not on(x, y): continue
            if not all(on(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))): t = 0
            elif not on(x, y + 2) or not on(x + 2, y + 1): t = 1
            elif not on(x - 2, y) or not on(x, y - 2) or not on(x - 1, y - 1): t = 3
            else: t = 2
            T[y][x] = str(t)
    for t, pts in details:
        for x, y in pts:
            if T[y][x] != '.': T[y][x] = str(t)
    rows = [''.join(r) for r in T]
    ys = [i for i, r in enumerate(rows) if r.strip('.')]; xs = [i for i in range(S) if any(r[i] != '.' for r in rows)]
    tone = [r[xs[0]:xs[-1] + 1] for r in rows[ys[0]:ys[-1] + 1]]
    return tone

def to_rows(tone):  # the game's o/b/e roles from the tone map, the same way make_critters_pixellab.to_tone does it
    h, w = len(tone), len(tone[0]); on = lambda x, y: 0 <= x < w and 0 <= y < h and tone[y][x] != '.'
    out = []
    for y in range(h):
        r = ''
        for x in range(w):
            t = tone[y][x]
            if t == '.': r += '.'; continue
            edge = not all(on(x + a, y + b) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            r += 'o' if edge or t == '1' else 'e' if t == '0' else 'b'
        out.append(r)
    return out

def line(x0, y0, x1, y1):
    n = max(abs(x1 - x0), abs(y1 - y0)) or 1
    return [(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)]

CRITTERS = {
    # Common
    'squirrel': build([
        ('e', [2, 1, 14, 15]), ('e', [3, 11, 14, 26]), ('p', [(8, 26), (14, 18), (16, 28)]),    # big curled tail behind
        ('e', [12, 12, 24, 28]),                                                                 # body, sitting up
        ('e', [16, 3, 27, 14]), ('p', [(24, 8), (29, 10), (25, 13)]),                            # head and snout
        ('p', [(17, 6), (18, 0), (21, 4)]),                                                      # ear
        ('r', [13, 26, 19, 29]), ('r', [20, 26, 24, 29]),                                        # feet
        ('e', [23, 16, 28, 21]),                                                                 # paws holding a nut
    ], [(0, [(23, 7), (23, 8), (22, 7), (29, 10)]), (3, [(19, 17), (20, 18), (19, 19), (20, 20), (19, 21), (20, 22)]),
        (1, [(4, 5), (5, 6), (6, 8), (7, 11), (8, 14), (8, 17), (8, 20), (9, 23)]), (0, line(24, 18, 27, 18))]),
    'toadstool': build([
        ('e', [1, 2, 31, 22]), ('xr', [0, 14, 32, 32]),                                          # domed cap
        ('r', [1, 12, 30, 14]),                                                                  # cap rim
        ('e', [9, 12, 23, 30]), ('r', [10, 14, 22, 27]),                                         # chubby stem
        ('r', [7, 27, 12, 29]), ('r', [20, 27, 25, 29]),                                         # little feet
    ], [(3, [(x, y) for cx, cy in ((7, 7), (15, 4), (23, 8), (12, 10), (27, 11)) for x, y in ((cx, cy), (cx + 1, cy), (cx, cy + 1), (cx + 1, cy + 1))]),
        (1, line(2, 14, 29, 14)), (0, [(13, 18), (13, 19), (19, 18), (19, 19)]), (0, line(15, 22, 17, 22)), (1, [(11, 16), (11, 17), (21, 16)])]),
    'beetle': build([
        ('e', [3, 7, 24, 25]), ('xr', [0, 21, 32, 32]),                                          # domed shell
        ('r', [4, 18, 24, 21]),
        ('e', [20, 12, 29, 21]),                                                                 # head
        ('l', [(27, 13), (31, 9)]), ('l', [(28, 18), (31, 21)]),                                 # mandibles
        ('l', [(24, 13), (27, 5), (30, 3)]),                                                     # antenna
        ('l', [(7, 21), (4, 27)], 2), ('l', [(13, 21), (12, 28)], 2), ('l', [(19, 21), (21, 28)], 2),   # legs
    ], [(0, line(14, 8, 12, 20)), (3, [(7, 11), (8, 10), (9, 10), (7, 12), (10, 9), (17, 10), (18, 11)]), (0, [(25, 15), (25, 16)])]),
    # Rare
    'fox': None,      # filled below (kept from the first sample)
    'badger': build([
        ('e', [2, 9, 26, 26]), ('xr', [0, 23, 32, 32]), ('r', [3, 18, 25, 23]),                  # low wide body
        ('p', [(20, 10), (30, 16), (31, 19), (21, 22)]), ('e', [18, 9, 28, 21]),                 # wedge head
        ('e', [19, 7, 23, 11]),                                                                  # ear
        ('r', [4, 22, 8, 27]), ('r', [11, 22, 14, 27]), ('r', [16, 22, 19, 27]), ('r', [21, 22, 24, 27]),  # short legs
        ('p', [(2, 15), (0, 13), (1, 18)]),                                                      # stubby tail
    ], [(3, line(19, 10, 30, 16) + line(19, 11, 29, 16)),                                        # white stripe down the face
        (1, line(20, 13, 28, 18) + line(20, 14, 27, 19) + line(20, 15, 26, 20)), (0, [(25, 15), (26, 15), (31, 18), (30, 18)]),
        (1, [(x, 24) for x in range(4, 25)]), (3, line(4, 13, 16, 10))]),
    # Epic
    'deer': build([
        ('e', [5, 12, 24, 22]),                                                                  # body
        ('p', [(18, 14), (21, 6), (25, 6), (24, 15)]), ('e', [20, 3, 28, 10]),                   # neck and head
        ('p', [(26, 5), (31, 7), (31, 9), (26, 10)]),                                            # muzzle
        ('p', [(20, 5), (17, 2), (21, 3)]),                                                      # ear
        ('l', [(23, 3), (22, 0)]), ('l', [(22, 1), (20, 0)]), ('l', [(25, 3), (27, 0)]), ('l', [(26, 1), (28, 1)]),   # small antlers
        ('r', [6, 20, 8, 31]), ('r', [10, 20, 12, 31]), ('r', [18, 20, 20, 31]), ('r', [21, 20, 23, 31]),  # long legs
        ('p', [(6, 13), (2, 11), (4, 15)]),                                                      # tail
    ], [(3, [(9, 14), (12, 13), (15, 14), (11, 16), (14, 16), (17, 15), (8, 17)]), (0, [(25, 6), (31, 8)]),
        (1, [(x, 31) for x in (6, 7, 8, 10, 11, 12, 18, 19, 20, 21, 22, 23)]), (1, [(11, y) for y in range(21, 30)] + [(22, y) for y in range(21, 30)])]),
}
CRITTERS['fox'] = build([
    ('e', [9, 13, 26, 25]), ('e', [0, 6, 9, 15]), ('e', [2, 11, 13, 22]),                       # body, bushy tail curling up
    ('e', [19, 6, 30, 17]), ('p', [(27, 11), (31, 13), (31, 15), (27, 16)]),                     # head, snout
    ('p', [(20, 9), (21, 1), (25, 7)]), ('p', [(24, 7), (27, 0), (29, 8)]),                     # ears
    ('r', [11, 22, 13, 28]), ('r', [15, 22, 17, 28]), ('r', [20, 22, 22, 28]), ('r', [24, 22, 26, 28]),  # legs
], [(3, [(1, 8), (2, 8), (3, 8), (1, 9), (2, 9), (3, 9), (2, 10), (4, 7)]),                      # tail tip
    (3, [(24, 16), (25, 16), (26, 16), (24, 17), (25, 17), (23, 18), (24, 18)]),                 # chest
    (0, [(26, 10), (26, 11), (30, 13)]), (1, [(21, 4), (21, 5), (22, 6), (26, 3), (26, 4), (27, 5)]),
    (1, [(x, y) for y in range(22, 28) for x in (12, 21)]), (0, [(x, 27) for x in (11, 12, 13, 15, 16, 17, 20, 21, 22, 24, 25, 26)])])

ORDER = ['squirrel', 'toadstool', 'beetle', 'fox', 'badger', 'deer']
PAL = {'0': (42, 29, 20), '1': (122, 69, 38), '2': (201, 121, 58), '3': (243, 201, 138)}   # DEX_PAL.forest

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'; os.makedirs(out, exist_ok=True); data = {}
    for n in ORDER:
        tone = CRITTERS[n]; data[n] = {'rows': to_rows(tone), 'tone': tone}
        im = Image.new('RGB', (len(tone[0]), len(tone)), (251, 246, 233))
        for y, r in enumerate(tone):
            for x, c in enumerate(r):
                if c != '.': im.putpixel((x, y), PAL[c])
        im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(os.path.join(out, n + '.png'))
    json.dump(data, open(os.path.join(out, 'rows.json'), 'w'))
    print(' '.join(f'{n} {len(data[n]["tone"][0])}x{len(data[n]["tone"])}' for n in ORDER))

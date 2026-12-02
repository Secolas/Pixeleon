# Home banner (title key art): python3 make_hero.py  ->  hero.png (176x96, shown 2x on the home screen)
# Layers: hero/bg.png (PixelLab Pixen 176x96, jungle branch, seed 7), hero/mascot.png (Pixen 64x64 chameleon, seed 5),
# three Pixeleons from critters/*32.png half-camouflaged in the leaves (coloured from the pixels under them, like Find),
# and the PIXELEON logo from a hand-made 5x7 pixel font with a green ramp, an ink outline and a drop shadow.
import os
import numpy as np
from PIL import Image
from make_critters_pixellab import to_tone

D = os.path.dirname(os.path.abspath(__file__)) + '/'
INK, SHADOW = (36, 33, 29), (36, 33, 29)
RAMP = [(214, 246, 140), (150, 222, 92), (88, 178, 74), (58, 143, 79), (37, 107, 55)]  # logo fill, top to bottom
FONT = {  # 5x7, '#' = on
    'P': ['####.', '#...#', '#...#', '####.', '#....', '#....', '#....'],
    'I': ['###', '.#.', '.#.', '.#.', '.#.', '.#.', '###'],
    'X': ['#...#', '#...#', '.#.#.', '..#..', '.#.#.', '#...#', '#...#'],
    'E': ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
    'L': ['#....', '#....', '#....', '#....', '#....', '#....', '#####'],
    'O': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
    'N': ['#...#', '##..#', '#.#.#', '#..##', '#...#', '#...#', '#...#'],
}

def logo(text, scale=2):
    glyphs = [FONT[ch] for ch in text]; w = sum(len(g[0]) * scale for g in glyphs) + (len(glyphs) - 1) * scale; h = 7 * scale
    m = np.zeros((h, w), bool); x = 0
    for g in glyphs:
        for y, row in enumerate(g):
            for gx, c in enumerate(row):
                if c == '#': m[y * scale:(y + 1) * scale, x + gx * scale:x + (gx + 1) * scale] = True
        x += (len(g[0]) + 1) * scale
    P = 2; im = Image.new('RGBA', (w + 2 * P + 2, h + 2 * P + 2), (0, 0, 0, 0)); a = np.zeros((im.height, im.width, 4), np.uint8)
    big = np.zeros((im.height, im.width), bool); big[P:P + h, P:P + w] = m
    out = np.zeros_like(big)  # 1 px ink outline around the letters
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): out |= np.roll(np.roll(big, dy, 0), dx, 1)
    sh = np.roll(np.roll(out, 2, 0), 2, 1) & ~out
    a[sh] = (*SHADOW, 150); a[out & ~big] = (*INK, 255)
    for y in range(im.height):
        for x in range(im.width):
            if big[y, x]:
                t = (y - P) / max(1, h - 1); col = RAMP[min(len(RAMP) - 1, int(t * len(RAMP)))]
                if not big[y - 1, x]: col = (240, 255, 200)  # light top edge
                a[y, x] = (*col, 255)
    return Image.fromarray(a, 'RGBA')

def camo(base, name, x, y, flip=False):
    rows, tone = to_tone(Image.open(D + 'critters/' + name + '32.png'))
    if flip: rows = [r[::-1] for r in rows]; tone = [t[::-1] for t in tone]
    px = base.load(); dark = min((px[i, j] for i in range(max(0, x - 4), min(base.width, x + 36)) for j in range(max(0, y - 4), min(base.height, y + 36))), key=lambda c: sum(c[:3]))
    for j, r in enumerate(tone):
        for i, t in enumerate(r):
            if t == '.' or not (0 <= x + i < base.width and 0 <= y + j < base.height): continue
            u = px[x + i, y + j][:3]; t = int(t)
            c = [v * 0.45 * 0.6 + d * 0.4 for v, d in zip(u, dark[:3])] if t == 0 else [v * 0.72 for v in u] if t == 1 else list(u) if t == 2 else [min(255, v * 1.18 + 20) for v in u]
            px[x + i, y + j] = tuple(int(max(0, min(255, v))) for v in c) + (255,)

if __name__ == '__main__':
    bg = Image.open(D + 'hero/bg.png').convert('RGBA')
    camo(bg, 'frog', 2, 66); camo(bg, 'snail', 146, 70, flip=True); camo(bg, 'owl', 148, 4)
    m = Image.open(D + 'hero/mascot.png').convert('RGBA'); m = m.crop(m.getbbox())
    bg.alpha_composite(m, (104, 60 - m.height + 4))
    L = logo("PIXELEON"); bg.alpha_composite(L, (6, 8))  # left of the mascot
    bg.convert('RGB').save(D + 'hero.png', optimize=True); print(bg.size)

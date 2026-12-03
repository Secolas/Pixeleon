# The Forest Find scene drawn in code (a placeholder until it's made with PixelLab like the others):
# python3 tests/fixtures/make_forest_scene.py [OUT.png]  ->  tests/fixtures/scene_forest.png (1024 x 384, native pixel art)
# A deep wood seen from the side: misty back trees, big mossy trunks, ferns, logs, stumps, rocks, mushrooms and leaf litter,
# busy enough everywhere for Pixeleons to hide in.
import sys, os, random, math
from PIL import Image, ImageDraw

W, H = 1024, 384
R = random.Random(19)
im = Image.new('RGB', (W, H)); d = ImageDraw.Draw(im)

def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def sh(c, f): return tuple(max(0, min(255, int(v * f))) for v in c)
def rect(x, y, w, h, c):
    if w > 0 and h > 0: d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)
def px(x, y, c):
    if 0 <= x < W and 0 <= y < H: im.putpixel((x, y), c)
def blob(cx, cy, rx, ry, c, rough=0.18, ol=None):  # a lumpy pixel blob (leaf clump, bush, rock)
    pts = []
    for i in range(18):
        a = i / 18 * math.tau; r = 1 + R.uniform(-rough, rough)
        pts.append((cx + math.cos(a) * rx * r, cy + math.sin(a) * ry * r))
    d.polygon(pts, fill=c, outline=ol)

SKY0, SKY1 = (196, 222, 206), (232, 238, 210)
FAR, MID = (120, 158, 140), (78, 116, 92)
BARK = [(92, 64, 44), (120, 84, 56), (64, 44, 32), (150, 110, 72)]
LEAF = [(38, 78, 44), (58, 104, 52), (84, 134, 62), (124, 166, 76), (170, 196, 98)]
MOSS = [(86, 122, 48), (118, 154, 60), (150, 180, 80)]
SOIL = [(84, 60, 40), (110, 80, 52), (140, 104, 64), (64, 46, 32)]
LITTER = [(168, 96, 44), (196, 128, 52), (128, 72, 36), (210, 160, 70), (150, 120, 60), (96, 110, 52)]
CAPS = [(196, 58, 48), (226, 150, 64), (214, 190, 140), (150, 90, 60)]

# sky glow through the canopy, in bands
for y in range(0, 240, 4): rect(0, y, W, 4, mix(SKY0, SKY1, y / 240))

# far misty trunks and canopy
for x in range(-20, W, 34):
    w = R.randint(10, 16); xx = x + R.randint(-8, 8); rect(xx, 30, w, 230, mix(FAR, SKY0, 0.35))
    rect(xx + w - 3, 30, 3, 230, mix(FAR, SKY0, 0.15))
for x in range(-30, W + 30, 26): blob(x, R.randint(10, 40), R.randint(24, 34), R.randint(18, 26), mix(FAR, SKY0, 0.2))
# middle trees
for x in range(-10, W, 58):
    w = R.randint(16, 24); xx = x + R.randint(-12, 12); rect(xx, 20, w, 250, MID)
    rect(xx + 2, 20, 3, 250, sh(MID, 1.15)); rect(xx + w - 4, 20, 4, 250, sh(MID, 0.8))
    for _ in range(20): rect(xx + R.randint(2, w - 4), R.randint(30, 260), 2, R.randint(3, 8), sh(MID, 0.85))
for x in range(-30, W + 30, 30): blob(x, R.randint(0, 50), R.randint(30, 44), R.randint(26, 36), mix(MID, LEAF[1], 0.4))
for _ in range(900): px(R.randrange(W), R.randrange(0, 80), R.choice([LEAF[1], LEAF[2], mix(MID, LEAF[1], 0.6)]))

# ground: soil bands, then leaf litter
GY = 212
for y in range(GY, H, 3): rect(0, y, W, 3, mix(SOIL[1], SOIL[3], (y - GY) / (H - GY)))
rect(0, GY - 2, W, 3, MOSS[0])
for _ in range(16000):
    x, y = R.randrange(W), R.randrange(GY - 4, H); c = R.choice(LITTER)
    if R.random() < 0.5: px(x, y, c); px(x + 1, y, c)
    else: px(x, y, c); px(x, y + 1, sh(c, 0.8))

def trunk(x, w, top=0):  # a big foreground trunk with bark lines, moss and roots
    rect(x, top, w, GY + 6 - top, BARK[0]); rect(x + 2, top, 3, GY - top, BARK[3]); rect(x + 5, top, w // 3, GY - top, BARK[1])
    rect(x + w - 5, top, 5, GY + 6 - top, BARK[2])
    for _ in range(w * 5):
        bx, by = x + R.randint(3, w - 4), R.randint(top, GY - 10); rect(bx, by, 1, R.randint(5, 16), R.choice([BARK[2], sh(BARK[0], 0.8)]))
    for _ in range(w * 3): px(x + R.randint(0, w // 2), R.randint(top, GY), R.choice(MOSS))
    for s in (-1, 1):  # roots
        rx = x if s < 0 else x + w
        d.polygon([(rx - s * 6, GY - 14), (rx + s * 14, GY + 8), (rx - s * 2, GY + 8)], fill=BARK[0], outline=BARK[2])
    ky = R.randint(80, 190)  # a knot hole
    blob(x + w // 2, ky, 5, 7, BARK[2], 0.1, (40, 28, 20))
for x in (40, 250, 470, 700, 930): trunk(x + R.randint(-15, 15), R.randint(38, 52))
for x in (150, 380, 610, 820): trunk(x + R.randint(-10, 10), R.randint(20, 28), top=R.randint(0, 10))

# canopy over the top edge
for x in range(-30, W + 40, 22):
    blob(x, R.randint(-6, 20), R.randint(22, 32), R.randint(16, 26), R.choice(LEAF[:3]), 0.25)
for _ in range(5000):
    x, y = R.randrange(W), R.randrange(0, 46); px(x, y, R.choice(LEAF)); px(x + 1, y, R.choice(LEAF[1:]))
# hanging vines
for x in range(20, W, R.randint(60, 90)):
    L = R.randint(40, 120)
    for y in range(20, 20 + L): px(x + int(math.sin(y / 9) * 2), y, LEAF[1])
    for y in range(24, 20 + L, 6): rect(x + int(math.sin(y / 9) * 2) - 2, y, 3, 2, LEAF[3])

def fern(cx, by, s):
    for i in range(9):
        a = math.pi + (i + 0.5) / 9 * math.pi; L = s * (0.7 + 0.4 * R.random())
        for t in range(int(L)):
            fx = cx + math.cos(a) * t; fy = by + math.sin(a) * t * 0.75 + (t / L) ** 2 * s * 0.35
            px(int(fx), int(fy), LEAF[1 + (t // 3) % 3])
            if t % 3 == 0: px(int(fx), int(fy) - 1, LEAF[3]); px(int(fx), int(fy) + 1, LEAF[0])
def bush(cx, by, s):
    for _ in range(7): blob(cx + R.randint(-s, s), by - R.randint(s // 3, s), R.randint(s // 2, s), R.randint(s // 3, s * 2 // 3), R.choice(LEAF[:4]), 0.3)
    for _ in range(s * 14): px(cx + R.randint(-s - 8, s + 8), by - R.randint(0, s + 10), R.choice(LEAF))
    for _ in range(R.randint(0, 6)): rect(cx + R.randint(-s, s), by - R.randint(4, s), 2, 2, R.choice([(196, 58, 48), (90, 60, 140)]))  # berries
def mushroom(x, by, s, c):
    rect(x - s // 4, by - s, max(2, s // 2), s, (226, 214, 184)); rect(x - s // 4, by - s, 1, s, (240, 232, 210))
    d.pieslice([x - s, by - s - s // 2 - 2, x + s, by - s + s // 2], 180, 360, fill=c, outline=sh(c, 0.55))
    for _ in range(max(1, s // 3)): rect(x + R.randint(-s // 2, s // 2), by - s - R.randint(1, s // 3), 2, 1, (244, 236, 220))
def log(x, by, w, h):
    rect(x, by - h, w, h, BARK[1]); rect(x, by - h, w, 2, BARK[3]); rect(x, by - 3, w, 3, BARK[2])
    for _ in range(w // 3): rect(x + R.randint(0, w - 4), by - h + R.randint(3, h - 4), R.randint(3, 9), 1, BARK[2])
    d.ellipse([x + w - h // 2, by - h, x + w + h // 2, by - 1], fill=(196, 150, 96), outline=BARK[2])
    d.ellipse([x + w - h // 4, by - h * 3 // 4, x + w + h // 4, by - h // 4], outline=(150, 110, 70))
    for _ in range(w): px(x + R.randint(0, w), by - h + R.randint(0, 3), R.choice(MOSS))
def rock(cx, by, s):
    c = R.choice([(118, 120, 112), (138, 136, 124), (98, 104, 100)])
    blob(cx, by - s // 2, s, s // 2 + 2, c, 0.15, sh(c, 0.55)); blob(cx - s // 4, by - s * 2 // 3, s // 2, s // 4, sh(c, 1.18), 0.2)
    for _ in range(s * 4): px(cx + R.randint(-s, s), by - s + R.randint(-2, s // 3), R.choice(MOSS))
def stump(cx, by, w, h):
    rect(cx - w // 2, by - h, w, h, BARK[0]); rect(cx - w // 2 + 2, by - h, 3, h, BARK[3]); rect(cx + w // 2 - 4, by - h, 4, h, BARK[2])
    d.ellipse([cx - w // 2, by - h - 5, cx + w // 2 - 1, by - h + 5], fill=(198, 156, 100), outline=BARK[2])
    for r in range(3, w // 2, 4): d.ellipse([cx - r, by - h - r // 3, cx + r - 1, by - h + r // 3], outline=(160, 120, 76))

# props along the forest floor, back to front
for x in range(0, W, 56): bush(x + R.randint(0, 30), GY + 6, R.randint(22, 34))
for x in range(60, W, 210): bush(x + R.randint(0, 80), GY + R.randint(90, 150), R.randint(26, 38))
for x in range(20, W, 170): log(x + R.randint(0, 60), GY + R.randint(40, 80), R.randint(90, 150), R.randint(24, 34))
for x in range(90, W, 190): stump(x + R.randint(0, 70), GY + R.randint(30, 70), R.randint(34, 48), R.randint(26, 40))
for x in range(10, W, 110): rock(x + R.randint(0, 70), GY + R.randint(70, 165), R.randint(18, 32))
for x in range(0, W, 38): fern(x + R.randint(0, 30), GY + R.randint(40, 170), R.randint(24, 40))
for _ in range(30):  # mushroom clusters
    cx, cy, c = R.randrange(10, W - 10), GY + R.randint(20, 170), R.choice(CAPS)
    for j in range(R.randint(1, 4)): mushroom(cx + R.randint(-14, 14), cy + R.randint(-3, 3), R.randint(5, 12), c)
for _ in range(400):  # small flowers and sprouts
    x, y = R.randrange(W), R.randrange(GY + 6, H - 2); c = R.choice([(236, 228, 200), (230, 196, 70), (170, 120, 200), (226, 120, 120)])
    px(x, y + 1, LEAF[2]); px(x, y + 2, LEAF[1]); px(x - 1, y, c); px(x + 1, y, c); px(x, y - 1, c); px(x, y, (250, 230, 120))
for _ in range(1400):  # grass tufts
    x, y = R.randrange(W), R.randrange(GY, H)
    for t in range(R.randint(2, 6)): px(x + (t % 3) - 1, y - t // 2, R.choice(LEAF[1:4]))
# light shafts through the canopy
for x0 in (180, 520, 860):
    for y in range(40, GY + 40):
        for xx in range(x0 + (y - 40) // 3, x0 + (y - 40) // 3 + 18, 1):
            if 0 <= xx < W and (xx + y) % 2 == 0: im.putpixel((xx, y), mix(im.getpixel((xx, y)), (250, 244, 200), 0.22))

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scene_forest.png')
im.quantize(64, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).save(out, optimize=True)
print(out, os.path.getsize(out))

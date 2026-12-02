# Wide Find-mode scenes as native pixel art: one continuous place each, 1024 x 384, drawn pixel by pixel.
# python3 make_scenes.py OUTDIR  ->  scene_house.png, scene_backyard.png, scene_beach.png
import sys, os, random, math
from PIL import Image, ImageDraw

W, H = 1024, 384

def sh(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c)

class Pix:
    def __init__(self, bg, seed):
        self.im = Image.new('RGB', (W, H), bg); self.d = ImageDraw.Draw(self.im); self.r = random.Random(seed)
    def rect(self, x, y, w, h, c):
        if w > 0 and h > 0: self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=c)
    def box(self, x, y, w, h, c, ol=0.55):  # pixel-art block: light top edge, dark bottom edge, dark outline
        self.rect(x, y, w, h, c)
        if w > 4 and h > 4:
            self.rect(x + 1, y + 1, w - 2, 1, sh(c, 1.18)); self.rect(x + 1, y + h - 2, w - 2, 1, sh(c, 0.8)); self.rect(x + w - 2, y + 1, 1, h - 2, sh(c, 0.85))
        if ol: self.d.rectangle([x, y, x + w - 1, y + h - 1], outline=sh(c, ol))
    def oval(self, x, y, w, h, c, ol=0.55):
        self.d.ellipse([x, y, x + w - 1, y + h - 1], fill=c, outline=sh(c, ol) if ol else None)
        if w > 8 and h > 8: self.d.arc([x + 2, y + 2, x + w - 3, y + h - 3], 200, 300, fill=sh(c, 1.2))
    def poly(self, pts, c, ol=0.55):
        self.d.polygon(pts, fill=c, outline=sh(c, ol) if ol else None)
    def speckle(self, x0, y0, x1, y1, cols, n):
        for _ in range(n):
            self.im.putpixel((self.r.randrange(x0, x1), self.r.randrange(y0, y1)), self.r.choice(cols))
    def bands(self, y0, y1, c0, c1, step=6):  # banded gradient, pixel-art style
        n = max(1, (y1 - y0) // step)
        for i in range(n + 1):
            t = i / n; c = tuple(int(c0[j] + (c1[j] - c0[j]) * t) for j in range(3)); self.rect(0, y0 + i * step, W, step, c)

PAL = [(214, 72, 64), (238, 188, 66), (74, 128, 190), (110, 168, 92), (156, 102, 170), (236, 236, 226), (150, 98, 62), (232, 128, 72), (70, 160, 160)]

# ---------- small props shared by scenes ----------
def books(p, x, y, w, hmax):  # a row of books standing on y (bottom)
    cx = x
    while cx < x + w - 4:
        bw = p.r.randint(4, 7); bh = p.r.randint(hmax - 8, hmax); c = p.r.choice(PAL)
        if cx + bw > x + w: break
        p.box(cx, y - bh, bw, bh, c); p.rect(cx + 1, y - bh + 3, bw - 2, 1, sh(c, 1.3)); cx += bw
        if p.r.random() < 0.12 and cx + 10 < x + w: p.poly([(cx, y - 1), (cx + 8, y - hmax + 6), (cx + 13, y - hmax + 8), (cx + 5, y - 1)], p.r.choice(PAL)); cx += 14
def plant(p, x, y, size, pot=(196, 104, 70)):
    p.box(x - size // 3, y - size // 2, size * 2 // 3, size // 2, pot)
    for i in range(7):
        a = -math.pi / 2 + (i - 3) * 0.42; L = size * (0.7 + 0.3 * p.r.random())
        lx, ly = x + math.cos(a) * L * 0.8, y - size // 2 + math.sin(a) * L
        p.oval(int(lx - size // 6), int(ly - size // 8), size // 3, size // 4 + 2, (64 + i * 6, 140 + i * 4, 70))
def toy(p, x, y):  # random floor clutter object, standing on y
    k = p.r.randrange(9); c = p.r.choice(PAL)
    if k == 0: s = p.r.randint(10, 16); p.box(x, y - s, s, s, c); p.rect(x + 3, y - s + 3, s - 6, 2, sh(c, 1.3))      # block / box
    elif k == 1: s = p.r.randint(12, 18); p.oval(x, y - s, s, s, c); p.rect(x + s // 2 - 1, y - s, 2, s, sh(c, 0.75))  # ball
    elif k == 2: [p.box(x + p.r.randint(-2, 2), y - 5 * (j + 1), 20, 5, p.r.choice(PAL)) for j in range(p.r.randint(2, 4))]  # book stack
    elif k == 3: p.box(x, y - 16, 10, 16, c); p.rect(x + 2, y - 20, 6, 4, sh(c, 0.6))                                  # jar / bottle
    elif k == 4: p.box(x, y - 8, 18, 8, c); p.box(x + 12, y - 14, 8, 8, c)                                              # shoe
    elif k == 5: p.box(x, y - 18, 24, 18, (186, 150, 100)); p.rect(x, y - 12, 24, 3, (150, 116, 72))                   # cardboard box
    elif k == 6: p.poly([(x, y), (x + 9, y - 16), (x + 18, y)], c)                                                       # cone / tent toy
    elif k == 7: p.oval(x, y - 10, 22, 10, c); p.oval(x + 4, y - 14, 14, 6, sh(c, 1.15))                                 # bowl / hat
    else:
        for j in range(5): p.oval(x + p.r.randint(0, 16), y - p.r.randint(3, 10), 5, 5, p.r.choice(PAL), ol=0)          # marbles / bits

# ---------- 1. House: one open-plan living room + kitchen + dining ----------
def house():
    p = Pix((226, 210, 180), 101); FL = 290
    for x in range(0, W, 18): p.rect(x, 0, 6, 210, (218, 200, 168))           # striped wallpaper
    p.rect(0, 0, W, 6, (246, 240, 228)); p.rect(0, 6, W, 2, (190, 170, 140))   # crown moulding
    p.rect(0, 210, W, 80, (178, 146, 106))                                      # wainscot
    for x in range(8, W, 64): p.d.rectangle([x, 220, x + 52, 278], outline=(150, 118, 80))
    p.rect(0, 280, W, 10, (240, 234, 222)); p.rect(0, 289, W, 1, (160, 150, 130))
    for row, y in enumerate(range(FL, H, 12)):                                  # wood floor planks
        p.rect(0, y, W, 12, (176, 122, 72) if row % 2 else (166, 114, 66)); p.rect(0, y, W, 1, (122, 82, 46))
        off = (row * 37) % 90
        for x in range(off, W, 90): p.rect(x, y, 1, 12, (122, 82, 46))
    p.speckle(0, FL, W, H, [(150, 102, 58), (190, 136, 84)], 900)
    # bookshelf
    p.box(14, 70, 120, FL - 70, (122, 80, 48))
    for sy in range(104, FL, 42): p.rect(20, sy, 108, 4, (96, 60, 34)); books(p, 22, sy, 104, 30)
    plant(p, 74, 70, 30)
    # window with curtains
    p.box(160, 40, 110, 120, (246, 246, 240)); p.rect(168, 48, 94, 104, (150, 200, 236)); p.rect(214, 48, 3, 104, (246, 246, 240)); p.rect(168, 98, 94, 3, (246, 246, 240))
    p.oval(180, 60, 30, 12, (236, 244, 250), ol=0); p.rect(150, 34, 130, 5, (120, 80, 50))
    for cx in (148, 250): p.box(cx, 36, 32, 136, (200, 70, 66))
    # sofa, cushions, pictures
    p.box(300, 210, 200, 60, (78, 120, 170)); p.box(290, 236, 24, 46, (70, 108, 156)); p.box(486, 236, 24, 46, (70, 108, 156))
    p.box(312, 246, 176, 26, (90, 134, 184)); [p.box(x, 270, 6, 18, (90, 60, 40)) for x in (300, 494)]
    for x, c in ((320, (238, 188, 66)), (372, (214, 72, 64)), (430, (110, 168, 92))): p.box(x, 222, 34, 28, c)
    for x, y, w, h in ((320, 70, 50, 40), (384, 60, 40, 56), (436, 80, 44, 32)):
        p.box(x, y, w, h, (96, 64, 40)); p.rect(x + 4, y + 4, w - 8, h - 8, p.r.choice([(150, 200, 230), (240, 220, 160), (180, 220, 170)])); p.poly([(x + 6, y + h - 6), (x + w // 2, y + 10), (x + w - 6, y + h - 6)], (110, 150, 100), ol=0)
    # rug, coffee table
    p.oval(290, 318, 240, 50, (196, 84, 70)); p.oval(310, 324, 200, 38, (230, 200, 140), ol=0); p.oval(340, 331, 140, 24, (196, 84, 70), ol=0)
    p.box(350, 300, 120, 10, (130, 86, 52)); [p.box(x, 310, 6, 20, (110, 72, 42)) for x in (356, 458)]
    p.box(364, 290, 12, 10, (236, 236, 226)); p.box(386, 293, 26, 7, (74, 128, 190)); p.box(430, 290, 10, 10, (214, 72, 64))
    # floor lamp
    p.rect(540, 120, 4, FL - 120, (70, 70, 74)); p.box(530, 282, 24, 8, (70, 70, 74)); p.poly([(522, 124), (530, 92), (556, 92), (564, 124)], (240, 220, 160))
    # TV and cabinet, wall clock
    p.box(578, 232, 120, 58, (120, 80, 50)); [p.box(x, 240, 54, 40, (140, 96, 60)) for x in (584, 638)]
    p.box(596, 166, 86, 62, (40, 44, 52)); p.rect(602, 172, 74, 50, (60, 90, 120)); p.rect(634, 228, 12, 4, (40, 44, 52))
    p.oval(616, 60, 40, 40, (246, 246, 240)); p.d.line([(636, 80), (636, 66)], fill=(40, 40, 40), width=2); p.d.line([(636, 80), (646, 84)], fill=(40, 40, 40), width=2)
    plant(p, 716, FL, 50)
    # kitchen: upper cabinets, tiles, counter, lower cabinets
    KX, KW = 748, 186
    p.rect(KX, 122, KW, 84, (240, 240, 236))
    for x in range(KX, KX + KW, 14): p.rect(x, 122, 1, 84, (200, 206, 210))
    for y in range(122, 206, 14): p.rect(KX, y, KW, 1, (200, 206, 210))
    for i in range(4): p.box(KX + i * 46, 30, 46, 80, (190, 140, 90)); p.rect(KX + i * 46 + 36, 64, 3, 12, (90, 90, 90))
    p.box(KX - 4, 200, KW + 8, 10, (80, 84, 92))
    for i in range(4): p.box(KX + i * 46, 210, 46, 80, (190, 140, 90)); p.rect(KX + i * 46 + 6, 220, 20, 3, (90, 90, 90))
    p.rect(KX + 10, 116, KW - 20, 3, (100, 100, 110))
    for x, c in ((KX + 24, (70, 70, 74)), (KX + 64, (214, 72, 64)), (KX + 110, (70, 70, 74))): p.rect(x + 8, 119, 2, 10, (100, 100, 110)); p.oval(x, 128, 20, 20, c)
    p.box(KX + 8, 178, 22, 22, (214, 72, 64)); p.rect(KX + 30, 184, 6, 3, (214, 72, 64))        # kettle
    p.oval(KX + 50, 186, 40, 14, (74, 128, 190)); [p.oval(KX + 54 + i * 8, 178 + (i % 2) * 3, 10, 10, c, ol=0.6) for i, c in enumerate([(238, 188, 66), (214, 72, 64), (110, 168, 92), (232, 128, 72)])]
    for i in range(4): p.box(KX + 104 + i * 14, 182, 10, 18, [(236, 236, 226), (238, 188, 66), (150, 98, 62), (236, 236, 226)][i]); p.rect(KX + 104 + i * 14, 180, 10, 3, (90, 90, 90))
    p.box(KX + 162, 186, 20, 14, (200, 200, 205))
    # fridge
    p.box(940, 70, 70, FL - 70, (226, 230, 234)); p.rect(940, 150, 70, 2, (170, 176, 182)); p.rect(1000, 100, 3, 30, (150, 150, 150)); p.rect(1000, 170, 3, 40, (150, 150, 150))
    for x, y, c in ((954, 96, (214, 72, 64)), (968, 112, (238, 188, 66)), (950, 180, (74, 128, 190)), (976, 196, (110, 168, 92))): p.box(x, y, 10, 10, c)
    # floor clutter all along
    xs = list(range(20, W - 40, 34)); p.r.shuffle(xs)
    for x in xs[:26]: toy(p, x + p.r.randint(-8, 8), p.r.randint(FL + 22, H - 4))
    p.box(140, 254, 34, 36, (214, 190, 140)); p.rect(140, 262, 34, 2, (180, 150, 100))         # laundry basket
    p.oval(860, 336, 60, 26, (156, 102, 170)); p.oval(868, 340, 44, 14, (236, 220, 200), ol=0)   # pet bed
    return p.im

# ---------- 2. Backyard: one garden from the back door to the shed ----------
def backyard():
    p = Pix((150, 200, 236), 202); GR = 196
    p.bands(0, 150, (120, 180, 232), (196, 226, 244), 10)
    for cx, cy, s in ((160, 34, 1), (520, 22, 1.3), (860, 46, 0.9)):
        for dx, dy, r in ((0, 8, 14), (16, 0, 18), (36, 6, 15), (52, 10, 11)): p.oval(int(cx + dx * s), int(cy + dy * s), int(r * 2 * s), int(r * 1.4 * s), (250, 252, 252), ol=0)
    for x in range(-10, W, 28): p.oval(x, 112 + (x * 7) % 18, 46, 54, (70 + (x // 28) % 3 * 8, 120, 72), ol=0)   # far trees
    p.rect(0, 150, W, 50, (90, 150, 80))
    for x in range(0, W, 16):                                                                                  # fence
        p.box(x + 2, 132, 12, 70, (240, 236, 224)); p.poly([(x + 2, 132), (x + 8, 124), (x + 13, 132)], (240, 236, 224), ol=0)
    p.rect(0, 150, W, 5, (214, 208, 192)); p.rect(0, 182, W, 5, (214, 208, 192))
    p.rect(0, GR, W, H - GR, (100, 168, 84))                                                                   # lawn
    for y in range(GR, H, 14): p.rect(0, y + (y // 14) % 2 * 3, W, 1, (92, 156, 76))
    p.speckle(0, GR, W, H, [(84, 146, 70), (124, 188, 100), (112, 178, 92)], 4000)
    for _ in range(140): x, y = p.r.randrange(W), p.r.randrange(GR + 6, H); p.rect(x, y - 3, 1, 3, (72, 134, 62)); p.rect(x + 2, y - 4, 1, 4, (72, 134, 62))
    # back of the house with door, window and patio
    p.rect(0, 40, 130, GR + 20 - 40, (186, 96, 76))
    for y in range(40, GR + 20, 8):
        for x in range((y // 8) % 2 * 10, 130, 20): p.d.rectangle([x, y, x + 19, y + 7], outline=(150, 76, 60))
    p.box(22, 110, 46, 106, (110, 74, 48)); p.rect(60, 160, 3, 8, (220, 200, 100)); p.box(80, 70, 40, 40, (246, 246, 240)); p.rect(84, 74, 32, 32, (150, 200, 236))
    for x in range(0, 170, 20):
        for y in range(216, 270, 14): p.box(x + (y // 14) % 2 * 8, y, 18, 12, (190, 186, 176), ol=0.75)
    p.box(140, 222, 16, 22, (214, 72, 64)); p.oval(130, 242, 36, 10, (70, 70, 74))                             # bbq
    p.box(132, 204, 32, 22, (40, 40, 44))
    # flower bed
    p.box(190, 246, 140, 30, (150, 98, 62)); p.rect(194, 240, 132, 8, (104, 70, 44))
    for i in range(26): x = 196 + (i * 37) % 128; y = 222 + (i * 13) % 20; p.rect(x + 2, y + 4, 1, 16, (70, 130, 60)); p.oval(x, y, 7, 7, PAL[i % 5], ol=0.6)
    # big tree
    p.box(372, 120, 26, 150, (122, 80, 48)); p.poly([(372, 268), (360, 280), (410, 280), (398, 268)], (110, 72, 42))
    for dx, dy, r in ((-60, -10, 40), (-20, -50, 46), (30, -30, 44), (60, 10, 36), (-40, 30, 34), (10, 20, 40)):
        p.oval(385 + dx - r, 110 + dy - r, r * 2, int(r * 1.7), (60 + (dx & 15), 132 + (dy & 15), 66))
    p.box(330, 210, 4, 46, (90, 90, 90)); p.box(444, 210, 4, 46, (90, 90, 90)); p.rect(330, 206, 118, 4, (122, 80, 48))  # swing frame
    p.box(372, 250, 36, 6, (214, 72, 64)); p.rect(378, 210, 1, 40, (60, 60, 60)); p.rect(402, 210, 1, 40, (60, 60, 60))
    # pond with lily pads and rocks
    p.oval(480, 300, 170, 56, (100, 100, 96)); p.oval(486, 304, 158, 46, (70, 140, 180), ol=0)
    for i in range(16): p.rect(500 + (i * 29) % 130, 312 + (i * 7) % 30, 10, 1, (120, 180, 210))
    for x, y in ((520, 318), (570, 330), (610, 312)): p.oval(x, y, 16, 9, (90, 160, 80)); p.oval(x + 4, y - 3, 5, 5, (240, 150, 180), ol=0)
    for x in range(470, 660, 22): p.oval(x, 296 + (x * 3) % 10, 18, 12, (150, 150, 144))
    # stepping stones path
    for i in range(14): p.oval(160 + i * 50, 340 + int(math.sin(i * 0.8) * 14), 30, 14, (196, 192, 182))
    # picnic table
    p.box(680, 236, 120, 10, (176, 122, 72)); p.poly([(690, 246), (700, 246), (688, 290), (678, 290)], (150, 100, 58)); p.poly([(780, 246), (790, 246), (802, 290), (792, 290)], (150, 100, 58))
    p.box(670, 270, 140, 8, (176, 122, 72)); p.box(700, 226, 16, 10, (236, 236, 226)); p.oval(740, 226, 30, 12, (214, 72, 64)); p.box(780, 222, 8, 14, (238, 188, 66))
    # shed
    p.box(850, 90, 150, 130, (110, 150, 170))
    for x in range(850, 1000, 10): p.rect(x, 92, 1, 126, (90, 128, 148))
    p.poly([(838, 94), (925, 50), (1012, 94)], (150, 70, 60)); p.box(900, 136, 50, 84, (90, 120, 140)); p.rect(940, 176, 4, 4, (238, 188, 66)); p.box(860, 110, 28, 22, (236, 236, 226))
    # vegetable patch
    p.box(840, 280, 170, 70, (130, 86, 56))
    for r in range(3):
        for c in range(9): x, y = 850 + c * 18, 290 + r * 20; p.oval(x, y, 12, 10, (90, 160, 76)); p.rect(x + 5, y + 8, 2, 4, (232, 128, 72))
    # garden stuff
    p.box(250, 300, 34, 18, (74, 128, 190)); p.rect(282, 302, 14, 3, (74, 128, 190)); p.rect(256, 294, 3, 6, (74, 128, 190))   # watering can
    p.box(640, 340, 40, 20, (214, 72, 64)); p.oval(632, 352, 14, 14, (40, 40, 44)); p.rect(680, 336, 20, 3, (90, 90, 90))       # wheelbarrow
    p.poly([(812, 330), (820, 306), (828, 330)], (214, 72, 64)); p.box(813, 330, 14, 14, (74, 128, 190)); p.oval(815, 318, 10, 8, (240, 210, 180))  # gnome
    p.oval(452, 344, 40, 40, (90, 140, 70)); p.d.arc([458, 350, 486, 378], 0, 360, fill=(70, 120, 60))                          # hose reel
    xs = list(range(30, W - 30, 40)); p.r.shuffle(xs)
    for x in xs[:16]: toy(p, x, p.r.randint(300, H - 4))
    return p.im

# ---------- 3. Beach: one long stretch from the pier to the palms ----------
def beach():
    p = Pix((150, 200, 236), 303); SEA, SAND = 128, 220
    p.bands(0, SEA, (110, 176, 230), (200, 228, 244), 8)
    p.oval(820, 20, 50, 50, (252, 230, 140), ol=0)
    for cx, cy in ((120, 30), (420, 50), (640, 24)): [p.oval(cx + dx, cy + dy, 34, 16, (252, 252, 252), ol=0) for dx, dy in ((0, 6), (18, 0), (38, 6))]
    p.bands(SEA, SAND - 10, (60, 120, 180), (70, 150, 190), 10)
    for i in range(60): x, y = p.r.randrange(W), p.r.randrange(SEA + 6, SAND - 16); p.rect(x, y, p.r.randint(6, 16), 1, (150, 200, 226))
    for x in range(0, W, 24): p.oval(x, SAND - 16, 30, 10, (236, 244, 246), ol=0)                               # foam
    p.rect(0, SAND - 8, W, H - SAND + 8, (232, 208, 150))
    p.speckle(0, SAND - 8, W, H, [(214, 188, 130), (244, 224, 176), (200, 172, 118)], 5000)
    for i in range(14): x = 120 + i * 60; p.oval(x, 300 + (i % 3) * 18, 6, 4, (206, 180, 124), ol=0); p.oval(x + 16, 306 + (i % 3) * 18, 6, 4, (206, 180, 124), ol=0)  # footprints
    # pier / boardwalk
    p.rect(0, 150, 150, 10, (150, 104, 64))
    for x in range(6, 150, 24): p.box(x, 160, 8, 100, (122, 84, 50))
    p.box(0, 240, 170, 14, (176, 122, 72))
    for x in range(0, 170, 12): p.rect(x, 240, 1, 14, (130, 88, 52))
    for x in (40, 110): p.box(x, 196, 6, 44, (122, 84, 50))
    p.rect(30, 198, 100, 4, (176, 122, 72))
    # umbrellas, towels, chairs
    for ux, c in ((300, (214, 72, 64)), (610, (74, 128, 190))):
        p.rect(ux - 2, 200, 4, 100, (236, 236, 226)); p.d.pieslice([ux - 70, 170, ux + 70, 250], 180, 360, fill=c, outline=sh(c, 0.6))
        for i in range(-3, 4, 2): p.d.pieslice([ux - 70, 170, ux + 70, 250], 180 + (i + 3) * 25.7, 180 + (i + 4) * 25.7, fill=(240, 240, 232))
    p.box(220, 306, 120, 36, (238, 188, 66)); [p.rect(220, y, 120, 4, (74, 128, 190)) for y in (314, 330)]
    p.box(560, 300, 100, 30, (110, 168, 92)); p.rect(560, 312, 100, 4, (236, 236, 226))
    p.poly([(380, 290), (420, 260), (430, 266), (394, 296)], (74, 128, 190)); p.rect(386, 294, 3, 16, (90, 90, 90)); p.rect(420, 280, 3, 22, (90, 90, 90))  # deck chair
    # surfboards stuck in the sand
    for x, c in ((470, (238, 188, 66)), (492, (214, 72, 64)), (514, (70, 160, 160))): p.oval(x, 196, 16, 96, c); p.rect(x + 7, 200, 2, 88, sh(c, 0.8))
    # sandcastle, buckets, cooler
    p.box(700, 300, 60, 30, (214, 188, 130)); p.box(708, 280, 16, 22, (214, 188, 130)); p.box(736, 280, 16, 22, (214, 188, 130)); p.box(720, 270, 20, 32, (214, 188, 130))
    for x in (708, 720, 736): p.rect(x, 268 if x == 720 else 278, 4, 2, (200, 172, 118))
    p.rect(728, 254, 1, 16, (90, 90, 90)); p.poly([(729, 254), (740, 258), (729, 262)], (214, 72, 64), ol=0)
    p.poly([(780, 318), (784, 300), (800, 300), (804, 318)], (214, 72, 64)); p.poly([(670, 330), (674, 314), (688, 314), (692, 330)], (74, 128, 190))
    p.box(160, 290, 44, 30, (74, 128, 190)); p.box(160, 284, 44, 8, (236, 236, 226))
    # lifeguard tower
    for x in (832, 892): p.poly([(x, 290), (x + 6, 290), (x + 16, 170), (x + 10, 170)], (236, 236, 226))
    p.box(836, 120, 76, 52, (214, 72, 64)); p.rect(844, 130, 60, 18, (150, 200, 236)); p.poly([(826, 122), (874, 96), (922, 122)], (236, 236, 226)); p.rect(836, 180, 76, 5, (236, 236, 226))
    # rocks with a tide pool, shells
    for x, y, w, h in ((930, 270, 60, 34), (970, 290, 46, 26), (900, 300, 40, 22)): p.oval(x, y, w, h, (130, 126, 120))
    p.oval(940, 316, 50, 16, (90, 160, 190))
    # palm tree
    p.poly([(980, 300), (990, 300), (1000, 110), (994, 108)], (150, 100, 58))
    for a in range(0, 360, 50):
        q = math.radians(a); p.poly([(997, 110), (int(997 + math.cos(q) * 60), int(110 + math.sin(q) * 26)), (int(997 + math.cos(q + 0.3) * 50), int(116 + math.sin(q + 0.3) * 24))], (70, 140, 70))
    for i in range(30):
        x, y = p.r.randrange(170, W - 60), p.r.randrange(250, H - 6); c = p.r.choice([(240, 220, 210), (230, 170, 150), (236, 236, 226), (200, 150, 170)])
        p.poly([(x, y), (x + 4, y - 6), (x + 8, y)], c, ol=0.7) if i % 2 else p.oval(x, y - 5, 7, 5, c, ol=0.7)
    xs = list(range(180, W - 80, 46)); p.r.shuffle(xs)
    for x in xs[:12]: toy(p, x, p.r.randint(330, H - 4))
    return p.im

if __name__ == '__main__':
    out = sys.argv[1] if len(sys.argv) > 1 else '.'
    os.makedirs(out, exist_ok=True)
    for name, fn in (('house', house), ('backyard', backyard), ('beach', beach)):
        fn().save(os.path.join(out, 'scene_' + name + '.png'), optimize=True)

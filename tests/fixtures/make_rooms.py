# Generates the 3 built-in sample rooms (original, synthetic art) as small JPEGs.
# python3 make_rooms.py OUTDIR
import random
import sys, math, random, subprocess, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
W, H = 900, 1200

def finish(img, seed, path):
    np.random.seed(seed)
    img = img.filter(ImageFilter.GaussianBlur(2.0))
    a = np.asarray(img).astype(np.float32) + np.random.normal(0, 6, (H, W, 3))
    yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.5 * (((xx - W/2)/W)**2 + ((yy - H/2)/H)**2)
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(path.replace('.jpg', '_big.png'))  # no vignette, for wide scenes
    a *= v[..., None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((480, 640), Image.LANCZOS)
    im.save(path, quality=72, optimize=True)

def kitchen():
    random.seed(3); img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    for y in range(H): d.line([(0, y), (W, y)], fill=(236 - y//60, 228 - y//60, 214 - y//50))
    # tiles backsplash
    for y in range(380, 620, 40):
        for x in range(0, W, 60):
            o = 30 if (y//40) % 2 else 0
            d.rectangle([x + o, y, x + o + 56, y + 36], fill=(196, 214, 210), outline=(160, 178, 176))
    # upper cabinets
    for x in range(20, W, 220):
        d.rectangle([x, 60, x + 200, 340], fill=(180, 130, 88)); d.rectangle([x + 14, 74, x + 186, 326], outline=(140, 96, 62), width=6)
        d.rectangle([x + 160, 190, x + 172, 230], fill=(220, 210, 190))
    # counter + lower cabinets
    d.rectangle([0, 620, W, 660], fill=(70, 72, 78))
    for x in range(0, W, 225):
        d.rectangle([x + 6, 660, x + 219, 1000], fill=(180, 130, 88)); d.rectangle([x + 22, 676, x + 203, 984], outline=(140, 96, 62), width=6)
        d.rectangle([x + 100, 700, x + 124, 712], fill=(220, 210, 190))
    # floor checker
    for y in range(1000, H, 50):
        for x in range(0, W, 50):
            d.rectangle([x, y, x + 50, y + 50], fill=(230, 226, 216) if ((x + y)//50) % 2 else (120, 118, 122))
    # fruit bowl, kettle, plant, jars
    d.ellipse([120, 560, 330, 640], fill=(60, 110, 160))
    for cx, cy, c in [(160, 560, (220, 60, 50)), (205, 545, (240, 180, 40)), (250, 560, (90, 160, 60)), (290, 552, (230, 120, 40)), (225, 575, (200, 40, 70))]:
        d.ellipse([cx - 28, cy - 28, cx + 28, cy + 28], fill=c)
    d.rounded_rectangle([430, 500, 560, 620], radius=30, fill=(200, 60, 50)); d.rectangle([470, 480, 520, 500], fill=(40, 40, 40)); d.arc([520, 520, 600, 600], -90, 90, fill=(40, 40, 40), width=10)
    for i, x in enumerate(range(620, 860, 60)):
        d.rectangle([x, 520 + (i % 2) * 20, x + 44, 620], fill=(220, 220, 200)); d.rectangle([x, 510 + (i % 2) * 20, x + 44, 530 + (i % 2) * 20], fill=[(90, 60, 40), (180, 40, 40), (40, 90, 140), (60, 120, 60)][i])
    d.polygon([(660, 300), (720, 300), (710, 340), (670, 340)], fill=(190, 100, 60))
    for i in range(12):
        a = random.uniform(-1.4, 1.4); L = random.randint(40, 110); x1 = 690 + math.sin(a) * L; y1 = 300 - math.cos(a) * L * 0.8
        d.line([(690, 300), (x1, y1)], fill=(50, 110, 50), width=4); d.ellipse([x1 - 14, y1 - 8, x1 + 14, y1 + 8], fill=(70, 140, 60))
    finish(img, 11, os.path.join(out, 'kitchen.jpg'))

def garden():
    random.seed(5); img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    for y in range(420): d.line([(0, y), (W, y)], fill=(140 + y//6, 190 + y//10, 235))
    for cx, cy, r in [(150, 120, 60), (220, 110, 70), (290, 125, 55), (640, 80, 50), (700, 70, 60)]: d.ellipse([cx - r, cy - r//2, cx + r, cy + r//2], fill=(248, 248, 250))
    d.rectangle([0, 420, W, H], fill=(96, 150, 70))
    for i in range(2500):
        x = random.randint(0, W); y = random.randint(420, H); g = random.randint(-30, 30)
        d.line([(x, y), (x + random.randint(-4, 4), y - random.randint(6, 18))], fill=(80 + g, 140 + g, 60 + g // 2), width=2)
    # fence
    for x in range(0, W, 70):
        d.polygon([(x + 8, 320), (x + 38, 290), (x + 68, 320), (x + 68, 520), (x + 8, 520)], fill=(232, 228, 216), outline=(190, 186, 176))
    d.rectangle([0, 360, W, 380], fill=(214, 210, 198)); d.rectangle([0, 470, W, 490], fill=(214, 210, 198))
    # tree
    d.rectangle([660, 260, 720, 720], fill=(110, 76, 50))
    for i in range(40):
        cx = 690 + random.randint(-200, 200); cy = 230 + random.randint(-150, 120); r = random.randint(40, 90)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=random.choice([(50, 110, 50), (70, 130, 60), (40, 96, 46)]))
    # flower bed + path
    d.polygon([(320, H), (580, H), (520, 560), (440, 560)], fill=(196, 170, 130))
    for i in range(0, 12):
        y = 580 + i * 52; w = 40 + i * 12
        d.ellipse([480 - w // 2 + random.randint(-10, 10), y, 480 + w // 2, y + 30], fill=(170, 150, 120))
    d.rectangle([20, 700, 300, 820], fill=(120, 80, 54))
    for i in range(60):
        x = random.randint(30, 290); y = random.randint(620, 700); c = random.choice([(230, 70, 80), (250, 200, 60), (240, 240, 240), (170, 90, 200), (250, 140, 60)])
        d.line([(x, y + 20), (x, 700)], fill=(50, 110, 50), width=3); d.ellipse([x - 12, y - 12, x + 12, y + 12], fill=c); d.ellipse([x - 4, y - 4, x + 4, y + 4], fill=(250, 220, 80))
    # watering can, ball, bench
    d.rounded_rectangle([620, 880, 760, 980], radius=16, fill=(60, 130, 170)); d.line([(760, 900), (830, 850)], fill=(60, 130, 170), width=14)
    d.ellipse([200, 980, 290, 1070], fill=(230, 60, 50)); d.arc([200, 980, 290, 1070], 200, 340, fill=(250, 250, 250), width=8)
    d.rectangle([40, 560, 300, 590], fill=(140, 96, 62)); d.rectangle([40, 610, 300, 630], fill=(140, 96, 62)); d.rectangle([60, 630, 76, 690], fill=(90, 60, 40)); d.rectangle([264, 630, 280, 690], fill=(90, 60, 40))
    finish(img, 13, os.path.join(out, 'garden.jpg'))

def bedroom():
    random.seed(21); img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    for y in range(760): d.line([(0, y), (W, y)], fill=(176 - y // 40, 196 - y // 40, 214 - y // 50))
    for x in range(0, W, 46): d.line([(x, 0), (x, 760)], fill=(166, 186, 204), width=3)  # striped wallpaper
    d.rectangle([0, 760, W, H], fill=(150, 122, 96))
    for i in range(400): x = random.randint(0, W); y = random.randint(770, H); d.line([(x, y), (x + 30, y)], fill=(138, 110, 86), width=2)
    d.rectangle([60, 120, 300, 330], fill=(240, 236, 220)); d.rectangle([76, 136, 284, 314], fill=(120, 170, 210))  # window
    d.line([(180, 136), (180, 314)], fill=(240, 236, 220), width=10); d.ellipse([200, 160, 260, 220], fill=(250, 240, 180))
    d.rounded_rectangle([140, 560, 760, 900], radius=20, fill=(230, 226, 240))  # bed
    d.rectangle([140, 460, 180, 920], fill=(120, 84, 60)); d.rectangle([720, 520, 760, 920], fill=(120, 84, 60))
    d.rounded_rectangle([200, 580, 380, 660], radius=30, fill=(250, 250, 250)); d.rounded_rectangle([420, 580, 600, 660], radius=30, fill=(250, 250, 250))
    d.rectangle([140, 680, 760, 900], fill=(214, 96, 110))
    for y in range(700, 900, 40):
        for x in range(160, 740, 40): d.ellipse([x, y, x + 14, y + 14], fill=(240, 200, 120))  # polka dot blanket
    d.rectangle([780, 640, 880, 900], fill=(170, 120, 80)); d.rectangle([800, 560, 860, 640], fill=(250, 230, 150))  # nightstand + lamp
    d.polygon([(785, 500), (875, 500), (860, 560), (800, 560)], fill=(240, 160, 90))
    for i, c in enumerate([(220, 60, 60), (60, 120, 200), (240, 190, 60), (90, 170, 90)]): d.rectangle([420 + i * 70, 160, 470 + i * 70, 300], fill=c)  # posters
    d.ellipse([40, 980, 200, 1100], fill=(90, 140, 190)); d.rectangle([600, 1000, 720, 1090], fill=(240, 200, 60))  # rug + toy box
    finish(img, 17, os.path.join(out, 'bedroom.jpg'))

def library():
    random.seed(33); img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, H], fill=(96, 64, 44))
    cols = [(150, 40, 40), (40, 80, 130), (200, 160, 60), (50, 110, 70), (110, 60, 120), (30, 30, 36), (190, 110, 50), (70, 140, 150), (220, 210, 190)]
    for sy in range(60, 1000, 190):
        d.rectangle([20, sy + 160, W - 20, sy + 180], fill=(70, 46, 30))
        x = 30
        while x < W - 50:
            w = random.randint(16, 34); h = random.randint(110, 158); c = random.choice(cols)
            if random.random() < 0.08: d.polygon([(x, sy + 160), (x + 18, sy + 160 - h), (x + 18 + w, sy + 160 - h), (x + w, sy + 160)], fill=c); x += w + 22; continue
            d.rectangle([x, sy + 160 - h, x + w, sy + 160], fill=c); d.line([(x + 3, sy + 160 - h + 14), (x + w - 3, sy + 160 - h + 14)], fill=(230, 210, 150), width=2)
            x += w + 2
    d.rectangle([0, 1040, W, H], fill=(120, 40, 40))
    d.rounded_rectangle([300, 900, 620, 1120], radius=40, fill=(60, 90, 70)); d.rounded_rectangle([320, 860, 600, 960], radius=30, fill=(70, 104, 80))  # armchair
    d.ellipse([680, 980, 800, 1060], fill=(190, 150, 90)); d.rectangle([730, 1060, 750, 1150], fill=(70, 46, 30))  # side table
    d.rectangle([700, 940, 780, 980], fill=(240, 230, 200))  # open book
    finish(img, 19, os.path.join(out, 'library.jpg'))

def beach():
    random.seed(41); img = Image.new('RGB', (W, H)); d = ImageDraw.Draw(img)
    for y in range(460): d.line([(0, y), (W, y)], fill=(120 + y // 5, 180 + y // 9, 235))
    d.ellipse([640, 80, 780, 220], fill=(255, 230, 140))
    for y in range(460, 720): t = (y - 460) / 260; d.line([(0, y), (W, y)], fill=(int(40 + 60 * t), int(130 + 50 * t), int(180 + 20 * t)))
    for i in range(60): x = random.randint(0, W); y = random.randint(470, 700); d.line([(x, y), (x + random.randint(20, 60), y)], fill=(220, 240, 250), width=3)
    for y in range(720, H): t = (y - 720) / (H - 720); d.line([(0, y), (W, y)], fill=(int(236 - 20 * t), int(214 - 24 * t), int(160 - 30 * t)))
    for i in range(1500): x = random.randint(0, W); y = random.randint(730, H); g = random.randint(-25, 15); d.point((x, y), fill=(220 + g, 196 + g, 140 + g))
    d.rectangle([442, 760, 458, 1010], fill=(120, 90, 60))  # umbrella pole + umbrella
    d.pieslice([200, 560, 700, 960], 180, 360, fill=(230, 70, 70)); d.pieslice([330, 560, 570, 960], 180, 360, fill=(250, 250, 250))
    d.rectangle([520, 960, 820, 1000], fill=(70, 140, 200)); d.rectangle([520, 1000, 820, 1040], fill=(250, 210, 70))  # towel
    d.ellipse([120, 1060, 230, 1160], fill=(250, 250, 250)); d.pieslice([120, 1060, 230, 1160], 0, 120, fill=(60, 120, 200)); d.pieslice([120, 1060, 230, 1160], 120, 240, fill=(240, 80, 60))  # ball
    d.polygon([(680, 1080), (760, 1060), (800, 1140), (700, 1150)], fill=(220, 120, 60))  # bucket
    for x, y in [(60, 820), (300, 1100), (850, 880)]: d.polygon([(x, y), (x + 30, y - 10), (x + 50, y + 15), (x + 10, y + 25)], fill=(250, 240, 230))  # shells
    finish(img, 23, os.path.join(out, 'beach.jpg'))

kitchen(); garden(); bedroom(); library(); beach()
# living room from make_living_room.py, re-encoded small
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(here, 'make_living_room.py'), os.path.join(out, '_living_big.jpg')], check=True)
Image.open(os.path.join(out, '_living_big.jpg')).resize((480, 640), Image.LANCZOS).save(os.path.join(out, 'living.jpg'), quality=72, optimize=True)
Image.open(os.path.join(out, '_living_big.jpg')).save(os.path.join(out, 'living_big.png'))
os.remove(os.path.join(out, '_living_big.jpg'))

# (The wide Find scenes are drawn by make_scenes.py as native pixel art.)
for f in os.listdir(out):
    if f.endswith('_big.png'): os.remove(os.path.join(out, f))

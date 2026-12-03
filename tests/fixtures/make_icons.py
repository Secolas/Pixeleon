# App icons for the installable app (manifest.webmanifest): python3 -B tests/fixtures/make_icons.py
#   -> icons/icon-192.png, icons/icon-512.png (the mascot on the paper colour, small notched frame)
#      icons/maskable-512.png (the mascot inside the 80% safe zone, full-bleed background, for Android's shaped icons)
# The mascot is tests/fixtures/hero/mascot.png (the PixelLab chameleon from the home banner), scaled with nearest neighbour.
import os
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
BG = (239, 233, 220, 255)      # --bg
INK = (36, 33, 29, 255)        # --ink

def icon(size, fill, frame):
    m = Image.open(os.path.join(HERE, 'hero', 'mascot.png')).convert('RGBA'); m = m.crop(m.getbbox())
    k = max(1, int(size * fill / max(m.size)))
    m = m.resize((m.width * k, m.height * k), Image.NEAREST)
    im = Image.new('RGBA', (size, size), BG)
    if frame:  # a pixel frame with notched corners, like --frame
        p = max(2, size // 48); n = size
        for x0, y0, x1, y1 in ((p, 0, n - p, p), (p, n - p, n - p, n), (0, p, p, n - p), (n - p, p, n, n - p)):
            im.paste(INK, (x0, y0, x1, y1))
        for x, y in ((0, 0), (n - p, 0), (0, n - p), (n - p, n - p)): im.paste((0, 0, 0, 0), (x, y, x + p, y + p))
    im.alpha_composite(m, ((size - m.width) // 2, (size - m.height) // 2 + size // 40))
    return im

os.makedirs(os.path.join(ROOT, 'icons'), exist_ok=True)
icon(192, 0.8, True).save(os.path.join(ROOT, 'icons', 'icon-192.png'))
icon(512, 0.8, True).save(os.path.join(ROOT, 'icons', 'icon-512.png'))
icon(512, 0.62, False).save(os.path.join(ROOT, 'icons', 'maskable-512.png'))
print('icons/: icon-192.png icon-512.png maskable-512.png')

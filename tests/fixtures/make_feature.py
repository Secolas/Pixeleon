# Google Play feature graphic: python3 tests/fixtures/make_feature.py -> docs/store/feature-1024x500.png
# The forest Find scene (nearest-neighbour, a little dimmed) behind the title art (hero.png) at 4x in an ink frame.
import os
from PIL import Image, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.normpath(os.path.join(HERE, '..', '..'))
bg = Image.open(os.path.join(HERE, 'scene_forest.png')).convert('RGB')
s = 500 / bg.height; bg = bg.resize((round(bg.width * s), 500), Image.NEAREST)
x0 = (bg.width - 1024) // 2; bg = bg.crop((x0, 0, x0 + 1024, 500))
bg = ImageEnhance.Brightness(bg).enhance(0.55)
hero = Image.open(os.path.join(HERE, 'hero.png')).convert('RGB'); hero = hero.resize((hero.width * 4, hero.height * 4), Image.NEAREST)
X, Y, F = (1024 - hero.width) // 2, (500 - hero.height) // 2, 8
ink = Image.new('RGB', (hero.width + 2 * F, hero.height + 2 * F), (36, 33, 29))
bg.paste(ink, (X - F, Y - F)); bg.paste(hero, (X, Y))
out = os.path.join(ROOT, 'docs', 'store'); os.makedirs(out, exist_ok=True)
bg.save(os.path.join(out, 'feature-1024x500.png')); print('wrote docs/store/feature-1024x500.png', bg.size)

#!/usr/bin/env python3
"""Check new art against the house style before it goes in the game.

  python3 tests/fixtures/check_art.py scene  <scene.png> ...
  python3 tests/fixtures/check_art.py sprite [--json rows.json] <name> ...   [--sheet OUT.png]

scene  prints the pixel grain of each 1024x384 Find scene: 'edge density' is the share of
       horizontal neighbours that differ and 'avg run' the mean length of one colour.
       A good hidden-object scene is busy: aim for edge >= 0.40 and run <= 2.6 px.
       A flat scene (the old code-drawn farm was 0.058 / 17.11) gives the Pixeleons nowhere to hide.

sprite prints the 4-tone balance and the eye width of each SPECIES_DEFS entry (or of a
       rows.json from a generator), and with --sheet draws them as the game shows an
       unpainted Pixeleon. The pass band is measured from the 18 PixelLab sprites at run
       time (REFERENCE below), so the reference art defines the house style rather than
       a number someone typed once.
"""
import sys, os, re, json, math

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.normpath(os.path.join(HERE, '..', '..', 'index.html'))
WHITE = [(132, 138, 148), (204, 208, 214), (240, 242, 245), (255, 255, 255)]
# the 18 PixelLab sprites: they define the house style, so the pass band is measured from them
REFERENCE = ('blob lizard bird bug cat fish snail mouse frog owl spider hamster '
             'hedgehog crab starfish seagull turtle octopus').split()


def scene_grain(path):
    from PIL import Image
    im = Image.open(path).convert('RGB')
    if im.size != (1024, 384):
        im = im.resize((1024, 384), Image.LANCZOS)
    p = im.load()
    W, H = im.size
    diff = same = runs = total = 0
    for y in range(0, H, 3):
        run = 1
        for x in range(1, W):
            if p[x, y] == p[x - 1, y]:
                same += 1; run += 1
            else:
                diff += 1; runs += 1; total += run; run = 1
        runs += 1; total += run
    return diff / (diff + same), total / runs


def load_defs():
    src = open(INDEX, encoding='utf-8').read()
    start = src.index('const SPECIES_DEFS')
    block = src[start:src.index('\n];', start)]
    out = {}
    for m in re.finditer(r"\{\s*name:\s*'([a-z]+)'.*?rows:\s*\[(.*?)\]\s*,\s*tone:\s*\[(.*?)\]\s*\}", block, re.S):
        rows = re.findall(r"'([^']*)'", m.group(2))
        tone = re.findall(r"'([^']*)'", m.group(3))
        if rows and tone:
            out[m.group(1)] = (rows, tone)
    return out


def sprite_stats(rows, tone):
    counts = [0, 0, 0, 0]
    solid = eyes = widest = 0
    for y, row in enumerate(rows):
        run = 0
        for x, ch in enumerate(row):
            if ch == '.':
                run = 0
                continue
            solid += 1
            t = int(tone[y][x]) if y < len(tone) and x < len(tone[y]) and tone[y][x].isdigit() else 2
            counts[t] += 1
            if ch == 'e':
                eyes += 1; run += 1; widest = max(widest, run)
            else:
                run = 0
    return counts, solid, eyes, widest


def draw_sheet(items, out, z=7, per_row=6):
    from PIL import Image, ImageDraw
    CW = max(max(len(r) for r in rows) for _, rows, _ in items) * z + 16
    CH = max(len(rows) for _, rows, _ in items) * z + 16
    nrow = (len(items) + per_row - 1) // per_row
    sheet = Image.new('RGB', (CW * min(per_row, len(items)), (CH + 22) * nrow), (30, 28, 26))
    sd = ImageDraw.Draw(sheet)
    for i, (label, rows, tone) in enumerate(items):
        ox, oy = (i % per_row) * CW + 8, (i // per_row) * (CH + 22)
        for y, row in enumerate(rows):
            for x, ch in enumerate(row):
                if ch == '.':
                    continue
                t = int(tone[y][x]) if y < len(tone) and x < len(tone[y]) and tone[y][x].isdigit() else 2
                sd.rectangle([ox + x * z, oy + 8 + y * z, ox + x * z + z - 1, oy + 8 + y * z + z - 1], fill=WHITE[t])
        sd.text((ox, oy + CH + 6), label, fill=(200, 196, 188))
    sheet.save(out)
    print('wrote', out)


def main():
    args = sys.argv[1:]
    if not args:
        raise SystemExit(__doc__)
    mode = args.pop(0)

    if mode == 'scene':
        if not args:
            raise SystemExit('give one or more scene PNGs')
        print(f"{'scene':<30} {'edge density':>13} {'avg run':>9}  verdict")
        for path in args:
            e, r = scene_grain(path)
            ok = 'busy enough' if e >= 0.40 and r <= 2.6 else 'TOO FLAT - Pixeleons will stand out'
            print(f"{os.path.basename(path):<30} {e:>13.3f} {r:>9.2f}  {ok}")
        return

    if mode == 'sprite':
        sheet = None
        if '--sheet' in args:
            i = args.index('--sheet'); sheet = args[i + 1]; del args[i:i + 2]
        extra = {}
        if '--json' in args:
            i = args.index('--json'); extra = json.load(open(args[i + 1])); del args[i:i + 2]
        defs = load_defs()
        # measure the house style from the PixelLab 18, then allow a little slack
        ref = [sprite_stats(*defs[n]) for n in REFERENCE if n in defs]
        band = []
        for j in range(4):
            vals = [c[j] / s for c, s, _, _ in ref]
            lo, hi = min(vals), max(vals)
            pad = (hi - lo) * 0.1
            band.append((lo - pad, hi + pad))
        eyew = [w for _, _, _, w in ref]
        eye_band = (min(eyew), max(eyew))
        print(f"house style from {len(ref)} PixelLab sprites: "
              f"outline {band[0][0]:.0%}-{band[0][1]:.0%}  shadow {band[1][0]:.0%}-{band[1][1]:.0%}  "
              f"body {band[2][0]:.0%}-{band[2][1]:.0%}  highlight {band[3][0]:.0%}-{band[3][1]:.0%}  "
              f"eye width {eye_band[0]}-{eye_band[1]} px\n")
        names = args or sorted(set(list(defs) + list(extra)))
        items = []
        print(f"{'sprite':<24} {'outline':>8} {'shadow':>7} {'body':>6} {'high':>6} {'eye w':>6}  verdict")
        for n in names:
            if n in extra:
                rows, tone, tag = extra[n]['rows'], extra[n]['tone'], 'new'
            elif n in defs:
                rows, tone, tag = defs[n][0], defs[n][1], 'in game'
            else:
                print(f"{n:<24} unknown"); continue
            counts, solid, eyes, widest = sprite_stats(rows, tone)
            f = [c / solid for c in counts] if solid else [0] * 4
            bad = []
            for j, lbl in enumerate(('outline', 'shadow', 'body', 'highlight')):
                if not band[j][0] <= f[j] <= band[j][1]:
                    bad.append(lbl)
            # eye width is advisory: a narrow muzzle reads better with small eyes than the
            # band suggests, so it is reported separately and never counted as a failure
            eye_note = '' if eye_band[0] <= widest <= eye_band[1] else f' [eyes {widest}px, ref {eye_band[0]}-{eye_band[1]} - judge by eye]'
            print(f"{n + ' (' + tag + ')':<24} {f[0]:>7.1%} {f[1]:>7.1%} {f[2]:>6.1%} {f[3]:>6.1%} {widest:>6}  "
                  f"{'ok' if not bad else 'off: ' + ', '.join(bad)}{eye_note}")
            items.append((f"{n} ({tag})", rows, tone))
        if sheet and items:
            draw_sheet(items, sheet)
        return

    raise SystemExit(__doc__)


if __name__ == '__main__':
    main()

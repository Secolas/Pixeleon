"""The mascot's walk cycle for the timer bar: PixelLab animate-with-text-v3 from hero/mascot.png.

64x64 x 8 frames = 1 generation. The first and last frame are both the mascot, so the cycle loops.
Writes hero/walk.png: the 8 frames side by side (512x64). The game inlines it (see make_walk_embed below).

  python3 -B tests/fixtures/make_walk_pixellab.py            # generate (needs PixelLab; the proxy adds the key)
  python3 -B tests/fixtures/make_walk_pixellab.py job.json   # rebuild the sheet from a saved job
"""
import base64, io, json, os, sys, time, urllib.request
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ACTION = ('looping walk cycle in place: the four legs step one after another, the curled tail sways gently, '
          'eyes stay wide open, the head and body stay the same')


def call(method, path, body=None):
    r = urllib.request.Request('https://api.pixellab.ai/v2' + path, method=method,
                               data=json.dumps(body).encode() if body else None,
                               headers={'Content-Type': 'application/json', 'Authorization': 'Bearer x'})
    with urllib.request.urlopen(r, timeout=120) as f:
        return json.loads(f.read())


def generate():
    img = {'type': 'base64', 'format': 'png', 'base64': base64.b64encode(open(os.path.join(HERE, 'hero', 'mascot.png'), 'rb').read()).decode()}
    job = call('POST', '/animate-with-text-v3', {'first_frame': img, 'last_frame': img, 'action': ACTION, 'frame_count': 8,
                                                  'no_background': True, 'seed': 11, 'drift_threshold': 0})
    for _ in range(90):
        time.sleep(5)
        s = call('GET', '/background-jobs/' + job['background_job_id'])
        if s.get('status') in ('completed', 'failed'):
            return s
    raise SystemExit('timed out')


def main():
    s = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else generate()
    frames = [Image.open(io.BytesIO(base64.b64decode(i['base64']))).convert('RGBA') for i in s['last_response']['images']]
    frames = frames[:8]  # the 9th is the first pose again
    sheet = Image.new('RGBA', (64 * len(frames), 64))
    for i, f in enumerate(frames):
        sheet.paste(f, (64 * i, 0))
    out = os.path.join(HERE, 'hero', 'walk.png')
    sheet.save(out, optimize=True)
    print(out, sheet.size, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    main()

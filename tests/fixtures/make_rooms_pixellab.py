# Vs Bot / Party rooms from PixelLab: python3 make_rooms_pixellab.py OUTDIR [living kitchen ...]  ->  OUTDIR/<room>.png
# Needs PIXELLAB_TOKEN in the environment (or a proxy that adds it). 1 generation per room.
# Each room is a 192x256 Pixen image: exactly the Normal detail size (DETAIL.normal.w = 192, 3:4), so one generated pixel is one
# game pixel. It's saved 2x (384x512, nearest neighbour) so Photo detail gets the same art. Then run make_embed.py.
import sys, os, io, json, time, base64, urllib.request
from PIL import Image

API = 'https://api.pixellab.ai/v2'
TAIL = ', many small props, bright sunny daylight, warm cheerful colours, no people, no animals, detailed pixel art game background'
ROOMS = {  # seed 3 for all
    'living': 'cozy living room interior seen straight from the front, back wall with framed pictures and a big sunny window, sofa with cushions, bookshelf full of books, floor lamp, potted plants, rug on a wooden floor, coffee table with a mug',
    'kitchen': 'cozy kitchen interior seen straight from the front, tiled back wall, window, wooden cabinets, shelves with jars and plates, stove with pots and pans, counter with fruit bowl and utensils, hanging plants, checkered floor',
    'garden': 'sunny flower garden seen from the front, wooden fence, flower beds, bushes, watering can, clay pots, garden tools, stepping stones on the lawn, small tree, birdhouse',
    'bedroom': 'cozy bedroom interior seen straight from the front, bed with a patterned quilt and pillows, nightstand with lamp and books, wardrobe, window with curtains, posters, rug, toys and clothes on the floor',
    'library': 'cozy home library interior seen straight from the front, tall wooden bookshelves full of colourful books, reading armchair, desk with globe and papers, ladder, potted plants, rug, wooden floor',
    'beach': 'sunny beach seen from the front, blue sky with clouds, sea, sand, palm tree, beach umbrella, towels, sandcastle, bucket and spade, seashells, rocks, deck chair, beach ball',
}

def call(method, path, body=None):
    tok = os.environ.get('PIXELLAB_TOKEN', 'proxy')
    req = urllib.request.Request(API + path, method=method, data=json.dumps(body).encode() if body is not None else None,
                                 headers={'Authorization': 'Bearer ' + tok, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=600) as r: return json.loads(r.read())

def room(desc, seed=3):
    r = call('POST', '/create-image-pixen', {'description': desc + TAIL, 'image_size': {'width': 192, 'height': 256}, 'view': 'side',
                                              'detail': 'highly detailed', 'no_background': False, 'seed': seed})
    jid = r.get('background_job_id')
    while jid:
        time.sleep(5); r = call('GET', '/background-jobs/' + jid)
        if r.get('status') == 'completed': break
        if r.get('status') in ('failed', 'cancelled'): raise SystemExit(json.dumps(r)[:500])
    b64 = json.dumps(r).split('"base64": "')[1].split('"')[0]
    return Image.open(io.BytesIO(base64.b64decode(b64.split(',', 1)[-1]))).convert('RGB')

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for name in sys.argv[2:] or list(ROOMS):
        room(ROOMS[name]).resize((384, 512), Image.NEAREST).save(os.path.join(out, name + '.png'), optimize=True); print(name, flush=True)

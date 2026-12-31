# Downloads CC0 assets from Poly Haven into the folder given as the argument.
import hashlib, json, os, sys, urllib.request

OUT = sys.argv[1]

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'asset-fetch/1.0'})
    return urllib.request.urlopen(req, timeout=120).read()

def save(info, name):
    assert info['url'].startswith('https://dl.polyhaven.org/'), info['url']
    data = get(info['url'])
    assert hashlib.md5(data).hexdigest() == info['md5'], name
    open(os.path.join(OUT, name), 'wb').write(data)
    print(name, round(len(data) / 1e6, 1), 'MB')

def files(asset):
    return json.loads(get(f'https://api.polyhaven.com/files/{asset}'))

save(files('qwantani_sunset_puresky')['hdri']['4k']['hdr'], 'sky.hdr')
for asset, short in [('coast_sand_01', 'sand'), ('wood_floor_deck', 'deck'), ('aerial_grass_rock', 'grass'), ('asphalt_02', 'road')]:
    f = files(asset)
    for key, tag in [('Diffuse', 'color'), ('nor_gl', 'normal'), ('Rough', 'rough')]:
        save(f[key]['2k']['jpg'], f'{short}_{tag}.jpg')

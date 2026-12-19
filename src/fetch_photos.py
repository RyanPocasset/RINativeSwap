"""Download the source photos from Wikimedia Commons (thumb.wikimedia.org).

usage: python3 src/fetch_photos.py src/photos.tsv OUTDIR [WIDTH] [id ...]
photos.tsv rows: id <TAB> Commons file name (underscores) ...
Writes OUTDIR/<id>.<ext> at WIDTH (default 960) or, when the original is
narrower, the next standard size down (500, 330). Skips files already present
unless ids are given. Then run src/make_photos.py to crop them into img/.
"""
import hashlib, os, sys, time, urllib.parse, urllib.request

UA = 'PPLT-AGIKS-NativeSwap/1.0 (https://github.com/RyanPocasset; ryan@pocassetlandtrust.org)'


def thumb_url(name, width):
    name = name.replace(' ', '_')
    h = hashlib.md5(name.encode('utf-8')).hexdigest()
    q = urllib.parse.quote(name)
    suffix = q
    low = name.lower()
    if low.endswith(('.tif', '.tiff')):
        suffix = 'lossy-page1-' + q + '.jpg'
    elif low.endswith('.svg'):
        suffix = q + '.png'
    return f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{suffix}'


def fetch(url, tries=5):
    delay = 4
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read(), r.headers.get('Content-Type', '')
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and i < tries - 1:
                time.sleep(delay); delay *= 2; continue
            raise
    raise RuntimeError('unreachable')


def main():
    lst, out = sys.argv[1], sys.argv[2]
    rest = sys.argv[3:]
    width = int(rest.pop(0)) if rest and rest[0].isdigit() else 960
    only = set(rest)
    os.makedirs(out, exist_ok=True)
    rows = [l.rstrip('\n').split('\t') for l in open(lst, encoding='utf-8') if l.strip() and not l.startswith('#')]
    bad = []
    for row in rows:
        sid, name = row[0], row[1]
        if only and sid not in only:
            continue
        ext = '.png' if name.lower().endswith(('.png', '.svg')) else '.jpg'
        dest = os.path.join(out, sid + ext)
        if not only and os.path.exists(dest):
            continue
        try:
            for w in [x for x in (width, 500, 330) if x <= width]:
                try:
                    data, ctype = fetch(thumb_url(name, w))
                    break
                except urllib.error.HTTPError as e:
                    if e.code in (429, 503) or w == 330:
                        raise
            if not ctype.startswith('image/'):
                raise RuntimeError('not an image: ' + ctype)
            with open(dest, 'wb') as f:
                f.write(data)
            print(f'ok   {sid:24s} {len(data)//1024:5d} KB')
        except Exception as e:
            bad.append(sid)
            print(f'FAIL {sid:24s} {e}')
        time.sleep(0.7)
    print('failed:', ' '.join(bad) if bad else 'none')


if __name__ == '__main__':
    main()

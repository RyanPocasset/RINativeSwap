"""Crop and resize the species photos.

usage: python3 src/make_photos.py SRC_DIR img src/photo_focus.json
  OUT_DIR/<id>.jpg     3:2 crop, up to 800 px wide (the main photo)
  OUT_DIR/t/<id>.jpg   square crop, 160 px (list thumbnails)
focus.json: {id: [fx, fy, zoom]} - focal point as fractions of width/height,
zoom < 1 crops tighter. Missing ids use the image centre (a bit high for portraits).
"""
import io, json, os, sys
from PIL import Image, ImageCms, ImageOps

src, out, focus_path = sys.argv[1], sys.argv[2], sys.argv[3]
focus = json.load(open(focus_path)) if os.path.exists(focus_path) else {}
os.makedirs(os.path.join(out, 't'), exist_ok=True)
SRGB = ImageCms.createProfile('sRGB')


def load(path):
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)
    icc = im.info.get('icc_profile')
    if icc:
        try:
            prof = ImageCms.ImageCmsProfile(io.BytesIO(icc))
            desc = ImageCms.getProfileDescription(prof) or ''
            if 'sRGB' not in desc:
                im = ImageCms.profileToProfile(im.convert('RGB'), prof, SRGB, outputMode='RGB')
        except Exception:
            pass
    if im.mode in ('RGBA', 'LA', 'P'):
        im = im.convert('RGBA')
        bg = Image.new('RGB', im.size, 'white')
        bg.paste(im, mask=im.split()[-1])
        im = bg
    return im.convert('RGB')


def crop(im, ratio, fx, fy, zoom):
    W, H = im.size
    if W / H > ratio:
        h = H * zoom; w = h * ratio
    else:
        w = W * zoom; h = w / ratio
    cx = min(max(fx * W, w / 2), W - w / 2)
    cy = min(max(fy * H, h / 2), H - h / 2)
    box = (round(cx - w / 2), round(cy - h / 2), round(cx + w / 2), round(cy + h / 2))
    return im.crop(box)


def save(im, path, q):
    im.save(path, 'JPEG', quality=q, optimize=True, progressive=True, subsampling='4:2:0')


total = 0
for f in sorted(os.listdir(src)):
    sid, ext = os.path.splitext(f)
    if ext.lower() not in ('.jpg', '.jpeg', '.png'):
        continue
    im = load(os.path.join(src, f))
    W, H = im.size
    fz = focus.get(sid)
    if fz:
        fx, fy = fz[0], fz[1]
        zoom = fz[2] if len(fz) > 2 else 1.0
    else:
        fx, fy, zoom = 0.5, (0.5 if W >= H else 0.45), 1.0
    main = crop(im, 1.5, fx, fy, zoom)
    mw = min(800, main.width)
    main = main.resize((mw, round(mw / 1.5)), Image.LANCZOS)
    save(main, os.path.join(out, sid + '.jpg'), 80)
    sq = crop(im, 1.0, fx, fy, min(1.0, zoom * 0.95))
    sq = sq.resize((160, 160), Image.LANCZOS)
    save(sq, os.path.join(out, 't', sid + '.jpg'), 78)
    total += os.path.getsize(os.path.join(out, sid + '.jpg')) + os.path.getsize(os.path.join(out, 't', sid + '.jpg'))
print('done', len(os.listdir(os.path.join(out, 't'))), 'species,', round(total / 1024 / 1024, 2), 'MB')

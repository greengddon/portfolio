from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from io import BytesIO
from PIL import Image, ImageOps, ImageCms
import json
root = Path(__file__).resolve().parent
(root / 'img').mkdir(exist_ok=True)
items = json.loads((root / 'images.json').read_text(encoding='utf-8'))
srgb = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB'))

def prepare(im):
    im = ImageOps.exif_transpose(im)
    icc = im.info.get('icc_profile')
    alpha = im.convert('RGBA').getchannel('A') if 'A' in im.getbands() or 'transparency' in im.info else None
    if icc:
        profile = ImageCms.ImageCmsProfile(BytesIO(icc))
        mode = profile.profile.xcolor_space.strip()
        source = im.convert({'RGB':'RGB','CMYK':'CMYK','GRAY':'L','Lab':'LAB'}.get(mode, im.mode))
        im = ImageCms.profileToProfile(source, profile, srgb, outputMode='RGB')
    else:
        if im.mode == 'CMYK':
            print('WARNING: untagged CMYK; exact color cannot be guaranteed', flush=True)
        im = im.convert('RGB')
    if alpha is not None:
        im.putalpha(alpha)
    im.thumbnail((1200,1200), Image.Resampling.LANCZOS)
    return im

def make(item):
    for url in dict.fromkeys((item['src'], item['fallback'])):
        try:
            with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0'}), timeout=60) as r:
                im = prepare(Image.open(BytesIO(r.read())))
            dest = root / 'img' / (item['key'] + '.webp')
            temp = dest.with_suffix('.tmp')
            im.save(temp, 'WEBP', lossless=True, quality=90, method=6, icc_profile=srgb.tobytes(), exact=True)
            temp.replace(dest)
            print(item['key'], round(dest.stat().st_size/1024), 'KB', 'fallback' if url != item['src'] else 'original', flush=True)
            return True
        except Exception as e:
            print(item['key'], str(e), flush=True)
    return False

if __name__ == '__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        results = list(pool.map(make, items))
    print('Completed:', sum(results), '/', len(items))
    raise SystemExit(0 if all(results) else 1)

from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.request import Request, urlopen
from io import BytesIO
from PIL import Image, ImageOps
import json
root = Path(__file__).resolve().parent
(root / 'img').mkdir(exist_ok=True)
items = json.loads((root / 'images.json').read_text(encoding='utf-8'))
def make(item):
    for url in (item['src'], item['fallback']):
        try:
            with urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0'}), timeout=60) as r:
                im = ImageOps.exif_transpose(Image.open(BytesIO(r.read()))).convert('RGB')
            im.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
            dest = root / 'img' / (item['key'] + '.webp')
            for quality in (85, 78, 70, 60):
                im.save(dest, 'WEBP', quality=quality, method=4)
                if dest.stat().st_size <= 200*1024: break
            print(item['key'], round(dest.stat().st_size/1024), 'KB', flush=True)
            return True
        except Exception as e:
            print(item['key'], str(e), flush=True)
    return False
with ThreadPoolExecutor(max_workers=4) as pool:
    results = list(pool.map(make, items))
print('Completed:', sum(results), '/', len(items))
raise SystemExit(0 if all(results) else 1)

"""
Make web versions of a source image: AVIF + WebP + JPEG, several widths.
Usage: python3 tools/optimize_images.py SOURCE OUT_DIR NAME WIDTH [WIDTH ...]
Example: python3 tools/optimize_images.py _originals/wine-concept-store-hero.jpg site/images/wine-concept-store hero 1280 1920 2576
Converts to sRGB once on load, never upscales, and strips metadata.
"""
import sys, io, pathlib
from PIL import Image, ImageCms, ImageOps

Image.MAX_IMAGE_PIXELS = None
src, out, name, *widths = sys.argv[1:]
widths = sorted(int(w) for w in widths)
out = pathlib.Path(out); out.mkdir(parents=True, exist_ok=True)

im = Image.open(src)
im = ImageOps.exif_transpose(im)
icc = im.info.get('icc_profile')
if icc:
    prof = ImageCms.ImageCmsProfile(io.BytesIO(icc))
    im = ImageCms.profileToProfile(im.convert('RGB'), prof, ImageCms.createProfile('sRGB'), outputMode='RGB')
im = im.convert('RGB')
print(f'source {im.size}, icc={"yes" if icc else "no"}')

for w in widths:
    if w > im.width:
        print(f'skip {w}: larger than the source'); continue
    r = im if w == im.width else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    r.save(out / f'{name}-{w}.avif', 'AVIF', quality=58, speed=5)
    r.save(out / f'{name}-{w}.webp', 'WEBP', quality=80, method=5)
    r.save(out / f'{name}-{w}.jpg', 'JPEG', quality=82, optimize=True, progressive=True)
for f in sorted(out.glob(f'{name}-*')):
    print(f'{f.name:28s} {f.stat().st_size/1024:7.0f} KB')

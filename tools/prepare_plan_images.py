"""Prepares the floor and ceiling plans for the web.
They arrive as JPGs with a white margin (the transparent PNG was flattened on upload). Everything INSIDE the drawing stays exactly as
it is (white floors, white gear halos, grey ceiling); only the white that is connected to the image border, i.e. the paper outside the
drawing, becomes transparent, plus the anti-aliasing of the lines that touch it. Both plans go through the same code and keep their
full size, so they still overlap exactly.
Usage: python3 tools/prepare_plan_images.py SOURCE.jpg OUT.png"""
import sys, io
import numpy as np, cv2
from PIL import Image, ImageCms, ImageOps
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]
im = ImageOps.exif_transpose(Image.open(src)); icc = im.info.get('icc_profile')
if icc: im = ImageCms.profileToProfile(im.convert('RGB'), ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'), outputMode='RGB')
rgb = np.array(im.convert('RGB')); h, w = rgb.shape[:2]
white = (rgb.min(axis=2) >= 238).astype(np.uint8)
# The walls have openings (doors, glass), so the white inside would leak out. A thin barrier along the outer face of the building
# envelope closes them (measured on the drawing, in source px: top wall y=272, left wall x=136, right wall x=7885, notch 4598 / 6230, facade 6345).
ENVELOPE = np.array([(136, 272), (7885, 272), (7885, 4598), (6230, 4598), (6230, 6345), (136, 6345)], np.int32)
assert (w, h) == (8000, 6666), 'the envelope is measured for the 8000 x 6666 plans'
cv2.polylines(white, [ENVELOPE], True, 0, thickness=5)
n, lab = cv2.connectedComponents(white, connectivity=4)
border = np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])); border = border[border != 0]
outside = np.isin(lab, border)
band = cv2.dilate(outside.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool) & ~outside
m = rgb.min(axis=2).astype(np.float32)
a = np.full((h, w), 255, np.float32); a[outside] = 0
a[band] = 255 - m[band]                                      # un-flatten the line anti-aliasing from white
res = rgb.astype(np.float32)
ab = np.maximum(a[band], 1)[:, None] / 255
res[band] = np.clip((res[band] - 255 * (1 - ab)) / ab, 0, 255)
Image.fromarray(np.dstack([np.round(res).astype(np.uint8), np.round(a).astype(np.uint8)]), 'RGBA').save(out)
print(src, 'transparent share %.3f, band px %d' % (outside.mean(), band.sum()))

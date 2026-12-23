"""Prepares the floor and ceiling plans for the web, so they look the way they do in the section reference.
In the original PNGs only specific areas are painted white (walls, columns); the rest is transparent, and the ceiling grey is a 10% black.
They arrive as JPGs flattened on white, so that information is lost. It is read back from the reference screenshot: every closed white
area of the drawing is looked up in the reference; if it shows the section color it becomes transparent, if it shows white it stays white.
The edges come from the full-size drawing, not from the screenshot. Both plans keep their full size, so they overlap exactly.
Usage: python3 tools/prepare_plan_images.py SOURCE.jpg REFERENCE_SCREENSHOT.png OUT.png [--terrazzo]   (screenshot at 4px per Figma px)"""
import sys, io
import numpy as np, cv2
from PIL import Image, ImageCms
Image.MAX_IMAGE_PIXELS = None
src, ref, out = sys.argv[1:4]
BG = np.array([244, 241, 235]); GREY = BG * 229 / 255
im = Image.open(src); icc = im.info.get('icc_profile')
if icc: im = ImageCms.profileToProfile(im.convert('RGB'), ImageCms.ImageCmsProfile(io.BytesIO(icc)), ImageCms.createProfile('sRGB'), outputMode='RGB')
rgb = np.array(im.convert('RGB')); h, w = rgb.shape[:2]
shot = np.array(Image.open(ref).convert('RGB'))
F = 1 / 3; X0, Y0, X1, Y1 = [v * 4 for v in (60, 170, 790, 760)]
g1 = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), None, fx=F, fy=F, interpolation=cv2.INTER_AREA)
g2 = cv2.cvtColor(np.ascontiguousarray(shot[Y0:Y1, X0:X1]), cv2.COLOR_RGB2GRAY)
s = cv2.SIFT_create(nfeatures=15000); k1, d1 = s.detectAndCompute(g1, None); k2, d2 = s.detectAndCompute(g2, None)
good = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < .75 * b.distance]
M, _ = cv2.estimateAffinePartial2D(np.float32([k1[g.queryIdx].pt for g in good]), np.float32([k2[g.trainIdx].pt for g in good]), method=cv2.RANSAC, ransacReprojThreshold=2)
T = np.hstack([M[:, :2] * F, (M[:, 2] + [X0, Y0]).reshape(2, 1)])
seen = cv2.warpAffine(shot, T, (w, h), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR, borderValue=tuple(int(v) for v in BG)).astype(np.int16)

lo, hi = rgb.min(axis=2), rgb.max(axis=2); neutral = (hi - lo) <= 12
# Four wall ends are open at the edge of the drawing, so the white inside them would run into the paper: close them where their lines end.
walls = lo >= 244
for x0, x1, y in ((7881, 7995, 136), (7881, 7995, 4734), (6113, 6227, 6476)): walls[y:y + 2, x0:x1] = False
def areas(mask, a, b, tol):
    """closed areas of mask -> (label image, True where the reference looks like colour a rather than b)"""
    n, lab = cv2.connectedComponents(mask.astype(np.uint8), connectivity=4)
    ca = np.bincount(lab.ravel(), (np.abs(seen - a).max(axis=2) <= tol).ravel(), n)
    cb = np.bincount(lab.ravel(), (np.abs(seen - b).max(axis=2) <= tol).ravel(), n)
    size = np.bincount(lab.ravel(), minlength=n); clear = ca > cb; clear[0] = False
    print('  areas %d, matched %d, undecided %d (largest %d px)' % (n - 1, clear.sum(), ((ca + cb) == 0)[1:].sum(), size[1:][((ca + cb) == 0)[1:]].max(initial=0)))
    return lab, clear
lab, clear = areas(walls, BG, np.array([255] * 3), 4); paper = clear[lab]; big = np.bincount(lab.ravel())[lab] > 3000
# Terrazzo (floor plan only) is half see-through in the reference: keep it opaque and give it the tint it gets from the section color.
terrazzo = np.zeros((h, w), np.uint8)
if '--terrazzo' in sys.argv:
    for x, y, r in ((1137, 1162, 260), (728, 542, 95), (441, 826, 71), (1603, 858, 73), (1803, 906, 123)):
        cv2.circle(terrazzo, tuple(round(v * w / 2100) for v in (x, y)), round(r * w / 2100), 1, -1)
    terrazzo &= (cv2.blur(lo, (31, 31)) > 170) & ~((lo >= 244) & big)
terrazzo = terrazzo.astype(bool); paper &= ~terrazzo
lab, clear = areas(neutral & (lo >= 222) & (hi <= 236), GREY, np.array([229] * 3), 4); grey = clear[lab] & ~terrazzo
zone = paper | grey
near = cv2.dilate(zone.astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9))).astype(bool)
solid = (lo >= 244) & ~paper
far = cv2.distanceTransform((~zone).astype(np.uint8), cv2.DIST_L2, 5) <= cv2.distanceTransform((~solid).astype(np.uint8), cv2.DIST_L2, 5)
edge = near & ~zone & ~solid & neutral & far & ~terrazzo               # line pixels touching a see-through area: black with matching opacity
a = np.full((h, w), 255, np.uint8); res = rgb.copy()
a[paper] = 0; res[paper] = 0
u = edge | grey; a[u] = 255 - rgb.mean(axis=2)[u].round().astype(np.uint8); res[u] = 0
res[terrazzo] = np.clip(res[terrazzo] - .55 * (255 - BG), 0, 255).round().astype(np.uint8)
Image.fromarray(np.dstack([res, a]), 'RGBA').save(out, compress_level=1)
c = res * (a[..., None] / 255.) + BG * (1 - a[..., None] / 255.)
d = np.abs(cv2.GaussianBlur(c.astype(np.float32), (0, 0), 8) - cv2.GaussianBlur(seen.astype(np.float32), (0, 0), 8)).max(axis=2)
print(src, 'difference from the reference: mean %.2f, p99 %.2f, share over 8: %.4f' % (d.mean(), np.percentile(d, 99), (d > 8).mean()))
cv2.imwrite(out.replace('.png', '-diff.jpg'), cv2.resize(np.clip(d * 8, 0, 255).astype(np.uint8), None, fx=.17, fy=.17))

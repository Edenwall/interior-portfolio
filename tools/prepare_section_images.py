"""Prepares section A for the web.
It arrived as a JPG with a white margin (the transparent PNG was flattened on upload), and white also means "slab" inside the drawing,
so the transparency cannot be guessed from the image alone. The Figma screenshot shows which white is margin: this script aligns the
drawing to the screenshot (SIFT) and makes a pixel transparent only where the drawing is white AND the screenshot shows the section color.
Usage: python3 tools/prepare_section_images.py SOURCE.jpg FIGMA_SCREENSHOT.png OUT.png  (screenshot is 4px per Figma px; the drawing is searched in x 25..730, y 135..390)"""
import sys
import numpy as np, cv2
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, shot_path, out = sys.argv[1:4]
BG = np.array([232, 227, 215]); S = 4; F = 0.34
rgb = np.array(Image.open(src).convert('RGB')); h, w = rgb.shape[:2]
shot = cv2.imread(shot_path, cv2.IMREAD_COLOR)[:, :, ::-1]
X0, Y0, X1, Y1 = [int(v * S) for v in (25, 135, 730, 390)]
g1 = cv2.resize(cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY), None, fx=F, fy=F, interpolation=cv2.INTER_AREA)
g2 = cv2.cvtColor(np.ascontiguousarray(shot[Y0:Y1, X0:X1]), cv2.COLOR_RGB2GRAY)
sift = cv2.SIFT_create(nfeatures=15000); k1, d1 = sift.detectAndCompute(g1, None); k2, d2 = sift.detectAndCompute(g2, None)
good = [a for a, b in cv2.BFMatcher().knnMatch(d1, d2, k=2) if a.distance < 0.75 * b.distance]
M, inl = cv2.estimateAffinePartial2D(np.float32([k1[g.queryIdx].pt for g in good]), np.float32([k2[g.trainIdx].pt for g in good]), method=cv2.RANSAC, ransacReprojThreshold=3)
T = np.hstack([M[:, :2] * F, (M[:, 2] + [X0, Y0]).reshape(2, 1)])             # source px -> screenshot px
print('alignment inliers', int(inl.sum()), 'of', len(good), 'size in Figma px: %.2f x %.2f' % (w * np.hypot(*T[:, 0]) / S, h * np.hypot(*T[:, 0]) / S), 'left %.2f top %.2f' % (T[0, 2] / S, T[1, 2] / S))
seen = cv2.warpAffine(np.ascontiguousarray(shot), T, (w, h), flags=cv2.WARP_INVERSE_MAP | cv2.INTER_LINEAR, borderValue=tuple(int(v) for v in BG))
margin = (np.abs(seen.astype(int) - BG).max(axis=2) <= 8) & (rgb.min(axis=2) >= 244)
margin = cv2.morphologyEx(margin.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)).astype(bool)
ring = cv2.dilate(margin.astype(np.uint8), np.ones((5, 5), np.uint8)).astype(bool) & ~margin    # 2 px of anti-aliasing next to the margin
gray = rgb.mean(axis=2); neutral = (rgb.max(axis=2) - rgb.min(axis=2)) <= 10
alpha = np.full((h, w), 255, np.uint8); alpha[margin] = 0
fringe = ring & neutral & (gray < 244)
alpha[fringe] = np.clip(255 - gray[fringe], 0, 255).astype(np.uint8)
res = rgb.copy(); res[fringe] = 0
Image.fromarray(np.dstack([res, alpha]), 'RGBA').save(out)
print('transparent share %.3f, fringe px %d' % ((alpha == 0).mean(), fringe.sum()))

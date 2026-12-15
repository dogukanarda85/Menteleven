"""Fotoğraf + maske -> hologram / low-poly mesh render."""
import sys
import cv2
import numpy as np

src, mask_path, out = sys.argv[1], sys.argv[2], sys.argv[3]
density = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
img = cv2.imread(src)
mask = cv2.imread(mask_path, 0)
h, w = mask.shape
rng = np.random.default_rng(7)
fg = (mask > 127).astype(np.uint8)
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

# ---------- arka plan: koyu lacivert + soluk kenar çizgileri + perspektif ızgara
bg = np.zeros((h, w, 3), np.float32)
yy = np.linspace(0, 1, h)[:, None]
bg[:] = (np.array([31, 18, 6]) * (1 - yy) + np.array([44, 26, 10]) * yy)[:, None, :].reshape(h, 1, 3)
edges = cv2.Canny(cv2.GaussianBlur(gray, (7, 7), 0), 90, 200)
edges[fg.astype(bool)] = 0
edges = cv2.dilate(edges, None, iterations=0)
bg += (edges[..., None] / 255.0) * np.array([150, 120, 40]) * 0.32
# zemin ızgarası
grid = np.zeros((h, w), np.uint8)
horizon = int(h * 0.36)
for i in range(1, 22):
    t = (i / 22) ** 2.1
    y = int(horizon + (h - horizon) * t)
    cv2.line(grid, (0, y), (w, y), 255, 1, cv2.LINE_AA)
for i in range(-30, 31):
    x0 = w / 2 + i * 26
    x1 = w / 2 + i * 260
    cv2.line(grid, (int(x0), horizon), (int(x1), h), 255, 1, cv2.LINE_AA)
gfade = np.clip((np.arange(h) - horizon) / (h - horizon), 0, 1)[:, None] ** 1.2
bg += (grid[..., None] / 255.0) * (gfade[..., None]) * np.array([255, 200, 60]) * 0.22

# ---------- mesh noktaları
pts = []
corners = cv2.goodFeaturesToTrack(gray, maxCorners=int(1400 * density), qualityLevel=0.01, minDistance=7 / density ** .5, mask=fg * 255)
if corners is not None:
    pts += [tuple(c.ravel()) for c in corners]
contours, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
for cnt in contours:
    if cv2.contourArea(cnt) < 400:
        continue
    for p in cnt[::max(3, int(7 / density))]:
        pts.append(tuple(p[0].astype(float)))
step = int(18 / density ** .5)
for y in range(0, h, step):
    for x in range(0, w, step):
        jx, jy = x + rng.uniform(-5, 5), y + rng.uniform(-5, 5)
        if 0 <= jx < w and 0 <= jy < h and fg[int(jy), int(jx)]:
            pts.append((jx, jy))
subdiv = cv2.Subdiv2D((0, 0, w, h))
for p in pts:
    subdiv.insert((float(min(max(p[0], 0), w - 1)), float(min(max(p[1], 0), h - 1))))
tris = subdiv.getTriangleList()

fill = np.zeros((h, w, 3), np.uint8)
lines = np.zeros((h, w), np.uint8)
dots = np.zeros((h, w), np.uint8)
lum = cv2.createCLAHE(clipLimit=3.0, tileGridSize=(8, 8)).apply(cv2.GaussianBlur(gray, (7, 7), 0))
dark = np.array([48, 26, 4], np.float32)      # BGR koyu petrol
light = np.array([255, 238, 150], np.float32)  # BGR açık camgöbeği
kept = 0
for t in tris:
    p = t.reshape(3, 2)
    if (p < 0).any() or (p[:, 0] >= w).any() or (p[:, 1] >= h).any():
        continue
    c = p.mean(0).astype(int)
    if not fg[c[1], c[0]]:
        continue
    # çok uzun kenarlı üçgenleri at
    if max(np.linalg.norm(p[0] - p[1]), np.linalg.norm(p[1] - p[2]), np.linalg.norm(p[0] - p[2])) > 60 / density ** .5:
        continue
    kept += 1
    v = np.clip((lum[c[1], c[0]] / 255.0 - 0.08) * 1.25, 0, 1) ** 1.25
    # basit yön ışığı: üçgen normaline benzer etki için kenar eğimi
    shade = 0.82 + 0.18 * rng.random()
    col = (dark * (1 - v) + light * v) * shade
    poly = p.astype(np.int32)
    cv2.fillConvexPoly(fill, poly, tuple(int(x) for x in col), cv2.LINE_AA)
    cv2.polylines(lines, [poly], True, 255, 1, cv2.LINE_AA)
    for q in poly:
        cv2.circle(dots, tuple(int(x) for x in q), 1, 255, -1, cv2.LINE_AA)

soft = cv2.GaussianBlur(fg.astype(np.float32), (5, 5), 0)[..., None]
out_img = bg.copy()
out_img = out_img * (1 - soft * 0.94) + fill.astype(np.float32) * soft * 0.94
cyan = np.array([255, 236, 94], np.float32)  # BGR #5EECFF
out_img += (lines[..., None] / 255.0) * cyan * 0.38
glow = cv2.GaussianBlur(lines, (0, 0), 2.5).astype(np.float32)
out_img += (glow[..., None] / 255.0) * cyan * 0.32
out_img += (dots[..., None] / 255.0) * np.array([255, 255, 220]) * 0.6
# dış hat parlaması
rim = cv2.morphologyEx(fg * 255, cv2.MORPH_GRADIENT, np.ones((3, 3), np.uint8))
rim_glow = cv2.GaussianBlur(rim, (0, 0), 6).astype(np.float32)
out_img += (rim.astype(np.float32)[..., None] / 255.0) * cyan * 0.9 + (rim_glow[..., None] / 255.0) * cyan * 0.9
# tarama çizgileri
out_img[::3] *= 0.84
out_img = np.clip(out_img, 0, 255).astype(np.uint8)
cv2.imwrite(out, out_img, [cv2.IMWRITE_JPEG_QUALITY, 86])
print(out, "triangles:", kept, "points:", len(pts))

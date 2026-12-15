"""Ön + arka render -> body-map-mesh.jpg ve bölge yüzdeleri."""
import json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H, HW, Y0, Y1 = 1800, 2940, 6.0, -9.8, 9.8  # render parametreleri (render_test.py ile aynı)
S = 2  # küçültme oranı
front = Image.open("./work/raw_front.png").convert("RGB")
back = Image.open("./work/raw_back.png").convert("RGB")
cw, ch = W * 2, H
canvas = Image.new("RGB", (cw, ch), (4, 11, 18))
canvas.paste(front, (0, 0))
canvas.paste(back, (W, 0))

# Zemin halkaları (her figürün ayağının altında)
feet_y = (Y1 - (-8.19)) / (Y1 - Y0) * H
glow = Image.new("RGB", (cw, ch), (0, 0, 0))
g = ImageDraw.Draw(glow)
for cx in (W / 2, W * 1.5):
    for rx, ry, wd, col in [(560, 70, 6, (40, 170, 200)), (420, 52, 4, (60, 200, 230)), (280, 34, 3, (70, 220, 245))]:
        g.ellipse([cx - rx, feet_y - ry + 20, cx + rx, feet_y + ry + 20], outline=col, width=wd)
    g.ellipse([cx - 300, feet_y - 40, cx + 300, feet_y + 70], fill=(10, 60, 80))
glow = glow.filter(ImageFilter.GaussianBlur(6))
arr = np.asarray(canvas).astype(np.int32) + np.asarray(glow).astype(np.int32) * 0.8
# yumuşak arka plan ışığı
yy, xx = np.mgrid[0:ch, 0:cw]
for cx in (W / 2, W * 1.5):
    r = np.sqrt(((xx - cx) / (W * .55)) ** 2 + ((yy - ch * .45) / (ch * .55)) ** 2)
    arr += (np.clip(1 - r, 0, 1) ** 2)[..., None] * np.array([6, 30, 42])
out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
# figürler render tarafından zaten bloklanmamış; ışık figürün üstüne de biraz biner, bu hologram hissi verir
out = out.resize((cw // S, ch // S), Image.LANCZOS)
out.save("../../assets/body-map-mesh.jpg", quality=90, optimize=False)

Z = json.load(open("./work/zones3d.json"))
pos = {}
for k, z in Z.items():
    x, y, _ = z["p"]
    if z["side"] == "back":
        px = 50 + (-x + HW) / (2 * HW) * 50
    else:
        px = (x + HW) / (2 * HW) * 50
    py = (Y1 - y) / (Y1 - Y0) * 100
    pos[k] = (round(px, 1), round(py, 1))
json.dump(pos, open("./work/zone_pct.json", "w"), ensure_ascii=False)
print(out.size, len(pos))

"""Dönen model sprite'ı + sakatlık ikonlarının kare kare konumları (CSS keyframes)."""
import base64, io, json, math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from playwright.sync_api import sync_playwright

N = 72                    # kare sayısı (5°)
FW, FH = 320, 400         # çıktı kare boyutu
RS = 2                    # render ölçeği
HW = 7.5
VH = HW * 2 * FH / FW     # dikey birim
Y0 = -9.3; Y1 = Y0 + VH
args = ["--no-sandbox", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]

frames = []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=args)
    pg = b.new_page()
    pg.goto("http://127.0.0.1:8765/web/render.html")
    pg.wait_for_function("window.ready === true", timeout=60000)
    for i in range(N):
        rot = 2 * math.pi * i / N
        url = pg.evaluate(f"renderView({{rotY:{rot}, w:{FW*RS}, h:{FH*RS}, hw:{HW}, y0:{Y0}, y1:{Y1}, lineOpacity:0.34}})")
        im = Image.open(io.BytesIO(base64.b64decode(url.split(",")[1]))).convert("RGB")
        frames.append(im)
    b.close()

# zemin halkası (tüm karelerde aynı)
feet_y = (Y1 - (-8.19)) / VH * FH * RS
ring = Image.new("RGB", (FW * RS, FH * RS), (0, 0, 0))
g = ImageDraw.Draw(ring)
cx = FW * RS / 2
for rx, ry, wd, col in [(250, 34, 4, (40, 170, 200)), (180, 24, 3, (70, 215, 240))]:
    g.ellipse([cx - rx, feet_y - ry + 14, cx + rx, feet_y + ry + 14], outline=col, width=wd)
g.ellipse([cx - 150, feet_y - 20, cx + 150, feet_y + 40], fill=(10, 60, 80))
ring = np.asarray(ring.filter(ImageFilter.GaussianBlur(4))).astype(np.int32)

sprite = Image.new("RGB", (FW * N, FH))
for i, im in enumerate(frames):
    a = np.clip(np.asarray(im).astype(np.int32) + ring * 0.8, 0, 255).astype(np.uint8)
    sprite.paste(Image.fromarray(a).resize((FW, FH), Image.LANCZOS), (i * FW, 0))
sprite.save("../../assets/body-turntable.jpg", quality=82)

# ikon yörüngeleri
Z = json.load(open("./work/zones3d.json"))
track = {}
for name in ["Sağ diz", "Sol hamstring", "Sağ omuz", "Bel"]:
    pnt = np.array(Z[name]["p"]); nrm = np.array(Z[name]["n"])
    stops = []
    for i in range(N):
        t = 2 * math.pi * i / N
        c, s = math.cos(t), math.sin(t)
        x = pnt[0] * c + pnt[2] * s
        nz = -nrm[0] * s + nrm[2] * c
        left = (x + HW) / (2 * HW) * 100
        top = (Y1 - pnt[1]) / VH * 100
        stops.append((round(left, 2), round(top, 2), 1 if nz > 0.12 else 0))
    track[name] = stops
json.dump(track, open("./work/track.json", "w"), ensure_ascii=False)
print("sprite", sprite.size)

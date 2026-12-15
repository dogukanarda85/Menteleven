import base64, sys
from playwright.sync_api import sync_playwright
args=["--no-sandbox","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"]
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=args)
    pg = b.new_page(); pg.on("console", lambda m: print("console:", m.text))
    pg.goto("http://127.0.0.1:8765/web/render.html"); pg.wait_for_function("window.ready === true", timeout=60000)
    for name, rot in [("front", 0), ("back", 3.14159265)]:
        url = pg.evaluate(f"renderView({{rotY:{rot}, w:1800, h:2940, hw:6.0, y0:-9.8, y1:9.8}})")
        open(f"./work/raw_{name}.png","wb").write(base64.b64decode(url.split(",")[1]))
    b.close()

"""Görsel analiz testleri: python3 tests/test_vision.py"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import cv2  # noqa: E402
import numpy as np  # noqa: E402

from core.vision import analyze as va  # noqa: E402
from core.vision.face import compare_with_self_report, expression_signal  # noqa: E402
from core.vision.pose import angle_at, interpret, lean_from_vertical, line_tilt  # noqa: E402

checks = 0


def ok(cond, msg):
    global checks
    assert cond, msg
    checks += 1


# Geometri
ok(abs(angle_at((0, 0), (1, 0), (2, 0)) - 180) < 1e-6, "düz çizgi 180°")
ok(abs(angle_at((0, 1), (0, 0), (1, 0)) - 90) < 1e-6, "dik açı 90°")
ok(lean_from_vertical((0, 10), (0, 0)) < 1e-6, "dik gövde 0°")
ok(abs(lean_from_vertical((0, 10), (10, 0)) - 45) < 1e-6, "45° eğim")
ok(line_tilt((0, 0), (10, 0)) == 0 and abs(line_tilt((0, 0), (10, 10)) - 45) < 1e-6, "çizgi eğimi")
ok(abs(line_tilt((10, 0), (0, 0))) < 1e-6, "ters yönde yatay çizgi 0°")

# Yorum kuralları
ok(any("tek bacağa" in n for n in interpret({"knee_asymmetry": 30})), "asimetri yorumu")
ok(any("belirgin" in n for n in interpret({"trunk_lean": 40})), "eğim yorumu")
ok(any("ölçüm yapılamadı" in n for n in interpret({})), "boş ölçüm")

# İfade sinyali
probs, top = expression_signal({k: 0.0 for k in ("brow_down", "eye_squint", "smile", "jaw_open")})
ok(top == "neutral", "hareketsiz yüz nötr")
ok(abs(sum(probs.values()) - 1) < 1e-6, "olasılık toplamı 1")
_, top = expression_signal({"smile": 0.8})
ok(top == "positive", "gülümseme olumlu")
_, top = expression_signal({"brow_down": 0.7, "lip_press": 0.5, "nose_sneer": 0.4})
ok(top == "tension", "kaş çatma + dudak sıkma gerginlik")
_, top = expression_signal({"jaw_open": 0.8, "eye_squint": 0.6})
ok(top == "effort", "çene açık + göz kısma efor")
surveyed = {"stress": 80, "status": "Takip Edilmeli", "history": [{"scores": {}}]}
ok(compare_with_self_report({"found": True, "top": "tension"}, surveyed)[0] == "uyumlu", "uyumlu karşılaştırma")
ok(compare_with_self_report({"found": True, "top": "positive"}, surveyed)[0] == "çelişkili", "çelişki")
ok(compare_with_self_report({"found": True, "top": "tension"}, {"stress": 0, "status": "Anket Bekleniyor"}) is None,
   "anketsiz oyuncuda karşılaştırma yok")
ok(compare_with_self_report({"found": False}, {"stress": 80}) is None, "yüz yoksa karşılaştırma yok")

# Bölge politikası
ok(va.emotion_allowed("TR") and not va.emotion_allowed("EU"), "bölge kilidi")

if va.available():
    def load(name):
        return (ROOT / "assets" / name).read_bytes()

    r = va.run(load("hero-footballer.jpg"), region=(0.27, 0.55, 0, 1), face_consent=True, player={"stress": 50})
    ok(r["pose"]["found"] and r["pose"]["metrics"].get("knee_asymmetry", 0) >= 20, "düello: kişi ve diz asimetrisi")
    ok(r["face_status"] == "tamam" and r["face"]["top"] == "effort", "düello: büyütülmüş yüzde efor sinyali")
    ok(r["face"]["regions"]["mouth"]["value"] > r["face"]["regions"]["nose"]["value"], "düello: ağız bölgesi aktif")
    ok(r["face"]["overlay"].startswith("data:image/jpeg"), "yüz kesiti üretildi")

    r = va.run(load("emotional-heatmap-base.jpg"), face_consent=True)
    ok(r["face"]["head"]["yaw"] > 20, "yana dönük baş algılandı")

    r = va.run(load("emotional-heatmap-base.jpg"), face_consent=False)
    ok(r["pose"]["found"] and r["face"] is None and r["face_status"] == "rıza yok", "rıza yoksa yüz analizi yok")

    for i in range(5):
        r = va.run(load(f"portraits/p{i}.jpg"), face_consent=True)
        ok(r["face"]["found"] and r["face"]["top"] == "neutral", f"portre {i}: sakin yüz nötr")
        ok(abs(r["face"]["head"]["yaw"]) < 10, f"portre {i}: baş düz")

    blank = cv2.imencode(".jpg", np.full((400, 600, 3), 200, np.uint8))[1].tobytes()
    r = va.run(blank, face_consent=True)
    ok(not r["pose"]["found"] and r["face_status"] == "yüz yok", "boş görsel güvenli")

    try:
        va.run(b"not an image")
        ok(False, "bozuk dosya hata vermeli")
    except ValueError:
        ok(True, "bozuk dosya")
else:
    print("Uyarı: mediapipe yok, model testleri atlandı")

print(f"Tamam: {checks} kontrol geçti")

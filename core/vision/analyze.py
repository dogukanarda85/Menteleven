"""Görsel analiz akışı: görüntüyü çöz → duruş → (rıza varsa) yüz ifadesi → kayıt.

Bölge politikası
----------------
Şu an Türkiye odaklıdır (KVKK). Yüz ifadesi analizi biyometrik veri işler ve yalnızca
oyuncunun açık rızasıyla çalışır. AB'deki kulüpler için AI Act md. 5(1)(f) iş yerinde
duygu çıkarımını yasakladığından (rıza istisna değildir) bu modül kapatılır:
CLUB_REGION değerini "EU" yapmak yeterlidir.
"""
import base64
from datetime import datetime

import numpy as np

from core.vision import models

CLUB_REGION = "TR"                       # "TR" | "EU"
MAX_SIDE = 1600                          # analiz için en uzun kenar (px)


def emotion_allowed(region=None):
    return (region or CLUB_REGION) != "EU"


def available():
    return models.available()


def decode_image(data: bytes):
    """Yüklenen bayt → RGB uint8 (EXIF yönü düzeltilmiş, en fazla MAX_SIDE px)."""
    import cv2
    arr = np.frombuffer(data, np.uint8)
    bgr = cv2.imdecode(arr, cv2.IMREAD_COLOR)            # OpenCV EXIF yönünü uygular
    if bgr is None:
        raise ValueError("Görsel okunamadı")
    h, w = bgr.shape[:2]
    scale = MAX_SIDE / max(h, w)
    if scale < 1:
        bgr = cv2.resize(bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)


def to_data_uri(rgb, quality=86, max_side=1100):
    import cv2
    h, w = rgb.shape[:2]
    scale = max_side / max(h, w)
    if scale < 1:
        rgb = cv2.resize(rgb, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    ok, buf = cv2.imencode(".jpg", cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, quality])
    return "data:image/jpeg;base64," + base64.b64encode(buf.tobytes()).decode("ascii")


def run(data: bytes, region=None, face_consent=False, player=None):
    """Tüm analiz. region: (x0, x1, y0, y1) oranları ya da None."""
    from core.vision.face import analyze_face, compare_with_self_report
    from core.vision.pose import analyze_pose, crop_region, draw_overlay, head_box

    rgb = crop_region(decode_image(data), region)
    pose = analyze_pose(rgb)
    result = {
        "analyzed_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "aspect": f"{rgb.shape[1]} / {rgb.shape[0]}",
        "image": to_data_uri(rgb), "overlay": to_data_uri(draw_overlay(rgb, pose)),
        "pose": {k: pose.get(k) for k in ("found", "people", "metrics", "notes", "coverage")},
        "face": None, "face_status": "kapalı",
    }
    if not emotion_allowed():
        result["face_status"] = "bölge"
    elif not face_consent:
        result["face_status"] = "rıza yok"
    else:
        face = analyze_face(rgb, head_box(pose, rgb.shape[1], rgb.shape[0]))
        if face.get("found"):
            face["overlay"] = to_data_uri(face.pop("_overlay"), quality=90, max_side=640)
        result["face"] = face
        result["face_status"] = "tamam" if face.get("found") else "yüz yok"
        result["self_report"] = compare_with_self_report(face, player)
    return result

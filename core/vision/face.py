"""Yüz ifadesi analizi (oyuncunun açık rızasıyla, ülke kilidiyle).

Yöntem
------
1. MediaPipe Face Landmarker yüzdeki 52 kas hareketini (blendshape, 0–1) ölçer.
   Yüz küçükse baş bölgesi poz modelinden bulunup büyütülerek yeniden denenir.
2. Önce ölçülen HAREKETLER raporlanır (kaş çatma, göz kısma, gülümseme, çene açıklığı...).
3. Bu hareketlerden kural tabanlı bir İFADE SİNYALİ çıkarılır (gerginlik, efor, rahat/olumlu,
   tetikte, nötr) ve bir güven düzeyi verilir.

Sınırlamalar
------------
Yüz hareketleri ile duygular arasında birebir bir eşleşme yoktur (Barrett ve ark., 2019).
Maç anında yüz efor, temas veya acıdan dolayı gergin görünebilir. Bu çıktı oyuncunun ne
hissettiğini göstermez; yalnızca öz bildirimle birlikte, sohbet başlatmak için kullanılır.
AB'de iş yeri bağlamında duygu çıkarımı yasaktır (AI Act md. 5(1)(f)); bu modül AB'deki
kulüpler için kapalıdır.
"""
import math

import cv2
import numpy as np

from core.vision.models import face_landmarker, to_mp_image

# Ölçülen hareketler: (etiket, [blendshape adları])
MOVEMENTS = [
    ("brow_down", "Kaş çatma", ["browDownLeft", "browDownRight"]),
    ("brow_up", "Kaş kaldırma", ["browInnerUp", "browOuterUpLeft", "browOuterUpRight"]),
    ("eye_squint", "Göz kısma", ["eyeSquintLeft", "eyeSquintRight"]),
    ("eye_wide", "Gözler açık", ["eyeWideLeft", "eyeWideRight"]),
    ("smile", "Gülümseme", ["mouthSmileLeft", "mouthSmileRight"]),
    ("jaw_open", "Çene / ağız açık", ["jawOpen"]),
    ("lip_press", "Dudak sıkma", ["mouthPressLeft", "mouthPressRight", "mouthRollLower"]),
    ("nose_sneer", "Burun kırıştırma", ["noseSneerLeft", "noseSneerRight"]),
    ("mouth_stretch", "Ağız gerilmesi", ["mouthStretchLeft", "mouthStretchRight"]),
]
MOVEMENT_LABELS = {key: label for key, label, _ in MOVEMENTS}

# İfade sinyalleri: hareket ağırlıkları (kural tabanlı, açıklanabilir)
EXPRESSIONS = {
    "tension": ("Gerginlik / zorlanma", {"brow_down": 1.0, "eye_squint": 0.7, "lip_press": 0.8, "nose_sneer": 0.8, "mouth_stretch": 0.5, "smile": -0.6}),
    "effort": ("Fiziksel efor", {"jaw_open": 1.0, "eye_squint": 0.5, "brow_down": 0.3, "mouth_stretch": 0.6, "smile": -0.3}),
    "positive": ("Rahat / olumlu", {"smile": 1.2, "brow_down": -0.6, "nose_sneer": -0.4, "lip_press": -0.3}),
    "alert": ("Tetikte / şaşkınlık", {"brow_up": 1.0, "eye_wide": 1.0, "jaw_open": 0.2, "brow_down": -0.4}),
}
NEUTRAL_LABEL = "Nötr"

# Dinlenme (nötr yüz) seviyeleri: model sakin yüzlerde de bu kadar değer üretir.
# Yalnızca bu seviyenin üstündeki hareket "ifade" sayılır (portre örnekleriyle kalibre edildi).
RESTING = {"brow_down": 0.20, "brow_up": 0.15, "eye_squint": 0.40, "eye_wide": 0.15, "smile": 0.10,
           "jaw_open": 0.06, "lip_press": 0.08, "nose_sneer": 0.06, "mouth_stretch": 0.08}
NEUTRAL_BAND = 0.12   # aktivasyon bunun altındaysa ifade "nötr" sayılır
MIN_FACE_PX = 80   # bundan küçük yüzlerde güven düşer


def _movements(blendshapes):
    scores = {c.category_name: c.score for c in blendshapes}
    return {key: round(float(np.mean([scores.get(n, 0.0) for n in names])), 3) for key, _, names in MOVEMENTS}


def excess(mov):
    """Dinlenme seviyesinin üstündeki hareket (0–1)."""
    return {m: max(0.0, (v - RESTING.get(m, 0.0)) / (1 - RESTING.get(m, 0.0))) for m, v in mov.items()}


def expression_signal(mov):
    """Hareketlerden ifade sinyali olasılıkları (toplam 1) ve en olası etiket."""
    ex = excess(mov)
    raw = {k: max(0.0, sum(w * ex.get(m, 0.0) for m, w in weights.items())) for k, (_, weights) in EXPRESSIONS.items()}
    activation = max(raw.values()) if raw else 0.0
    raw["neutral"] = max(0.0, NEUTRAL_BAND - activation) * 3   # düşük aktivasyon → nötr
    total = sum(raw.values()) or 1.0
    probs = {k: v / total for k, v in raw.items()}
    top = max(probs, key=probs.get)
    return probs, top


def label_of(key):
    return NEUTRAL_LABEL if key == "neutral" else EXPRESSIONS[key][0]


def _detect(rgb):
    res = face_landmarker().detect(to_mp_image(rgb))
    if not res.face_landmarks:
        return None
    lms = res.face_landmarks[0]
    h, w = rgb.shape[:2]
    xs, ys = [p.x * w for p in lms], [p.y * h for p in lms]
    matrix = res.facial_transformation_matrixes[0] if res.facial_transformation_matrixes else None
    return {"blendshapes": res.face_blendshapes[0], "box": (min(xs), min(ys), max(xs), max(ys)),
            "points": list(zip(xs, ys)), "source": rgb, "matrix": matrix}


def head_pose(matrix):
    """Yüz dönüşüm matrisinden baş açıları (derece). yaw>0: görüntünün sağına dönük; roll>0: saat yönü tersine yatık."""
    if matrix is None:
        return None
    r = np.asarray(matrix)[:3, :3]
    return {
        "pitch": round(math.degrees(math.atan2(r[2, 1], r[2, 2]))),
        "yaw": round(math.degrees(math.asin(float(np.clip(-r[2, 0], -1, 1))))),
        "roll": round(math.degrees(math.atan2(r[1, 0], r[0, 0]))),
    }


# Yüz bölgeleri: (anahtar, etiket, ilgili hareketler)
REGIONS = [
    ("brows", "Kaş ve alın", ["brow_down", "brow_up"]),
    ("eyes", "Gözler", ["eye_squint", "eye_wide"]),
    ("nose", "Burun", ["nose_sneer"]),
    ("mouth", "Ağız ve çene", ["smile", "jaw_open", "lip_press", "mouth_stretch"]),
]


def region_activity(mov):
    """Bölge başına dinlenme üstü aktivasyon (0–1) ve baskın hareket."""
    ex = excess(mov)
    out = {}
    for key, label, moves in REGIONS:
        top = max(moves, key=lambda m: ex.get(m, 0))
        out[key] = {"label": label, "value": round(min(1.0, ex.get(top, 0) * 1.6), 3), "driver": top}
    return out


def _heat(v):
    """0→turkuaz, 0.5→amber, 1→kırmızı (RGB)."""
    stops = [(0.0, (94, 236, 255)), (0.5, (255, 181, 71)), (1.0, (255, 92, 108))]
    for (a, ca), (b, cb) in zip(stops, stops[1:]):
        if v <= b:
            t = (v - a) / (b - a)
            return tuple(int(ca[i] + (cb[i] - ca[i]) * t) for i in range(3))
    return stops[-1][1]


def face_overlay(found, regions, size=560):
    """Yüzün büyütülmüş kesiti + mesh + bölge aktivasyon konturları (RGB)."""
    from mediapipe.tasks.python.vision import FaceLandmarksConnections as C
    src, pts = found["source"], found["points"]
    h, w = src.shape[:2]
    x0, y0, x1, y1 = found["box"]
    side = max(x1 - x0, y1 - y0) * 1.45
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    bx0, by0 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2))
    bx1, by1 = int(min(w, cx + side / 2)), int(min(h, cy + side / 2))
    crop = src[by0:by1, bx0:bx1]
    scale = size / max(crop.shape[:2])
    img = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC if scale > 1 else cv2.INTER_AREA)
    P = [(int((x - bx0) * scale), int((y - by0) * scale)) for x, y in pts]

    dark = (img * 0.45).astype(np.uint8)
    img = cv2.addWeighted(img, 0.55, dark, 0.45, 0)
    mesh = img.copy()
    for c in C.FACE_LANDMARKS_TESSELATION:
        cv2.line(mesh, P[c.start], P[c.end], (94, 236, 255), 1, cv2.LINE_AA)
    img = cv2.addWeighted(img, 0.78, mesh, 0.22, 0)

    groups = {
        "brows": C.FACE_LANDMARKS_LEFT_EYEBROW + C.FACE_LANDMARKS_RIGHT_EYEBROW,
        "eyes": C.FACE_LANDMARKS_LEFT_EYE + C.FACE_LANDMARKS_RIGHT_EYE,
        "nose": C.FACE_LANDMARKS_NOSE,
        "mouth": C.FACE_LANDMARKS_LIPS,
    }
    glow = np.zeros_like(img)
    for key, conns in groups.items():
        v = regions[key]["value"]
        col = _heat(v)
        th = 2 + int(round(v * 3))
        for c in conns:
            cv2.line(glow, P[c.start], P[c.end], col, th + 6, cv2.LINE_AA)
            cv2.line(img, P[c.start], P[c.end], col, th, cv2.LINE_AA)
    glow = cv2.GaussianBlur(glow, (0, 0), 6)
    img = cv2.add(img, (glow * 0.7).astype(np.uint8))
    for c in C.FACE_LANDMARKS_FACE_OVAL:
        cv2.line(img, P[c.start], P[c.end], (220, 245, 255), 1, cv2.LINE_AA)
    return img


def analyze_face(rgb, head_box=None):
    """rgb: tüm görüntü; head_box: poz modelinden baş bölgesi (x0, y0, x1, y1)."""
    found, crop_used, face_px = _detect(rgb), None, 0
    if found:
        x0, y0, x1, y1 = found["box"]
        face_px = int(max(x1 - x0, y1 - y0))
    if (not found or face_px < MIN_FACE_PX) and head_box:
        x0, y0, x1, y1 = head_box
        crop = rgb[y0:y1, x0:x1]
        if crop.size:
            scale = 384 / max(crop.shape[:2])
            big = cv2.resize(crop, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
            again = _detect(np.ascontiguousarray(big))
            if again:
                fx0, fy0, fx1, fy1 = again["box"]
                found, crop_used = again, head_box
                face_px = int(max(fx1 - fx0, fy1 - fy0) / scale)   # orijinal görüntüdeki boyut
    if not found:
        return {"found": False}

    mov = _movements(found["blendshapes"])
    probs, top = expression_signal(mov)
    ordered = sorted(probs.items(), key=lambda kv: -kv[1])
    margin = ordered[0][1] - ordered[1][1]
    if face_px < 40 or margin < 0.08:
        confidence = "düşük"
    elif face_px < MIN_FACE_PX or margin < 0.2:
        confidence = "orta"
    else:
        confidence = "yüksek"
    regions = region_activity(mov)
    pose = head_pose(found["matrix"])
    if pose and abs(pose["yaw"]) > 45:          # profilden yüz: ifade okuması zayıflar
        confidence = "düşük"
    return {
        "found": True, "movements": mov, "probabilities": probs, "top": top,
        "confidence": confidence, "face_px": face_px, "upscaled": crop_used is not None,
        "regions": regions, "head": pose, "head_notes": head_notes(pose),
        "_overlay": face_overlay(found, regions),
    }


def head_notes(p):
    if not p:
        return []
    notes = []
    if abs(p["yaw"]) >= 20:
        side = "sağına" if p["yaw"] > 0 else "soluna"
        notes.append(f"Baş görüntünün {side} {abs(p['yaw'])}° dönük; yüzün bir yarısı daha az görünür, ifade okuması bu yönde zayıflar.")
    if abs(p["roll"]) >= 12:
        notes.append(f"Baş yana {abs(p['roll'])}° yatık.")
    if abs(p["pitch"]) >= 15:
        notes.append(f"Baş belirgin şekilde yukarı veya aşağı eğik ({abs(p['pitch'])}°).")
    if not notes:
        notes.append("Baş kameraya yakın, düz pozisyonda; ifade okuması için uygun açı.")
    return notes


def compare_with_self_report(face_result, player):
    """İfade sinyalini oyuncunun son öz bildirimiyle karşılaştırır (yorum, tanı değil)."""
    if not face_result.get("found") or not player or "stress" not in player:
        return None
    if player.get("status") == "Anket Bekleniyor" or not player.get("history"):
        return None   # öz bildirim yok: karşılaştırma yapılmaz
    top, stress = face_result["top"], player["stress"]
    if top == "tension" and stress >= 61:
        return ("uyumlu", f"Yüzdeki gerginlik sinyali, oyuncunun bildirdiği yüksek stresle (stres {stress}) uyumlu. Kısa bir görüşme önerilir.")
    if top == "tension" and stress <= 40:
        return ("çelişkili", f"Yüzde gerginlik sinyali var ama oyuncu düşük stres bildirmiş (stres {stress}). Bu fark çoğu zaman anın kendisinden (temas, efor) kaynaklanır; bağlamı kontrol edin.")
    if top == "positive" and stress >= 61:
        return ("çelişkili", f"İfade rahat görünüyor ama oyuncu yüksek stres bildirmiş (stres {stress}). Öz bildirime öncelik verin; tek bir kare iç durumu yansıtmaz.")
    if top == "effort":
        return ("bağlam", "Baskın sinyal fiziksel efor; bu genellikle duygusal durumdan çok hareketin yoğunluğunu yansıtır.")
    return ("nötr", f"İfade sinyali ile öz bildirim (stres {stress}) arasında belirgin bir çelişki yok.")

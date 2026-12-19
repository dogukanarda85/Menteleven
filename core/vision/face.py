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
    return {"blendshapes": res.face_blendshapes[0], "box": (min(xs), min(ys), max(xs), max(ys)), "landmarks": lms}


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
    return {
        "found": True, "movements": mov, "probabilities": probs, "top": top,
        "confidence": confidence, "face_px": face_px, "upscaled": crop_used is not None,
    }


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

"""Hareket ve duruş analizi (tek fotoğraf, 2D).

Ölçülenler (görüntü düzleminde, derece):
- Gövde eğimi: kalça ortası → omuz ortası çizgisinin dikeyle açısı
- Diz bükülmesi (sol/sağ): 180° − (kalça–diz–ayak bileği açısı); 0° = düz bacak
- Kalça bükülmesi (sol/sağ): 180° − (omuz–kalça–diz açısı)
- Omuz ve kalça hattı eğimi: yataya göre
- Diz asimetrisi: |sol − sağ| diz bükülmesi

Sınırlamalar: Tek kare ve 2D'dir; kamera açısı ve perspektif açıları etkiler.
Sonuçlar tanı değildir, tekrarlayan görüntülerde eğilim olarak okunmalıdır.
"""
import math

import numpy as np

from core.vision.models import pose_landmarker, to_mp_image

# MediaPipe Pose indeksleri
NOSE, L_EAR, R_EAR = 0, 7, 8
L_SH, R_SH, L_EL, R_EL, L_WR, R_WR = 11, 12, 13, 14, 15, 16
L_HIP, R_HIP, L_KNEE, R_KNEE, L_ANK, R_ANK = 23, 24, 25, 26, 27, 28
SKELETON = [(L_SH, R_SH), (L_SH, L_EL), (L_EL, L_WR), (R_SH, R_EL), (R_EL, R_WR), (L_SH, L_HIP), (R_SH, R_HIP),
            (L_HIP, R_HIP), (L_HIP, L_KNEE), (L_KNEE, L_ANK), (R_HIP, R_KNEE), (R_KNEE, R_ANK)]
MIN_VIS = 0.5

# Yorum eşikleri (derece)
LEAN_MARKED, KNEE_ASYM, TILT_MARKED, DEEP_FLEX = 30, 25, 10, 60


def angle_at(a, b, c):
    """b noktasındaki açı (derece), a–b–c."""
    ba, bc = np.subtract(a, b), np.subtract(c, b)
    cos = np.dot(ba, bc) / max(float(np.linalg.norm(ba) * np.linalg.norm(bc)), 1e-9)
    return math.degrees(math.acos(float(np.clip(cos, -1.0, 1.0))))


def line_tilt(p, q):
    """p→q doğrusunun yataya göre eğimi, 0–90°."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    a = abs(math.degrees(math.atan2(dy, dx))) % 180
    return min(a, 180 - a)


def lean_from_vertical(bottom, top):
    """bottom→top doğrusunun dikeyle açısı (0 = dik)."""
    dx, dy = top[0] - bottom[0], bottom[1] - top[1]   # görüntüde y aşağı doğru artar
    return abs(math.degrees(math.atan2(dx, dy)))


def _main_person(result, w, h):
    """En büyük (kadraja en yakın) kişiyi seçer."""
    best, best_area = None, 0
    for lms in result.pose_landmarks:
        xs = [lm.x * w for lm in lms if lm.visibility > MIN_VIS]
        ys = [lm.y * h for lm in lms if lm.visibility > MIN_VIS]
        if len(xs) < 6:
            continue
        area = (max(xs) - min(xs)) * (max(ys) - min(ys))
        if area > best_area:
            best, best_area = lms, area
    return best


def crop_region(rgb, region):
    """region: (x0, x1, y0, y1) oranları 0–1; analiz edilecek oyuncu bölgesi."""
    if not region:
        return rgb
    h, w = rgb.shape[:2]
    x0, x1, y0, y1 = region
    return np.ascontiguousarray(rgb[int(y0 * h):max(int(y1 * h), int(y0 * h) + 2), int(x0 * w):max(int(x1 * w), int(x0 * w) + 2)])


def analyze_pose(rgb):
    """rgb: HxWx3 uint8 → sonuç sözlüğü; kişi bulunamazsa {"found": False}.

    Not: Temas/üst üste binme anlarında iskelet başka oyuncuyla karışabilir; sonuç
    uzman tarafından çizim üzerinden onaylanmalıdır (arayüzde zorunlu onay adımı var).
    """
    h, w = rgb.shape[:2]
    result = pose_landmarker().detect(to_mp_image(rgb))
    lms = _main_person(result, w, h)
    if lms is None:
        return {"found": False, "people": len(result.pose_landmarks)}

    pts = [(lm.x * w, lm.y * h) for lm in lms]
    vis = [lm.visibility for lm in lms]
    ok = lambda *ids: all(vis[i] > MIN_VIS for i in ids)  # noqa: E731
    mid = lambda a, b: ((pts[a][0] + pts[b][0]) / 2, (pts[a][1] + pts[b][1]) / 2)  # noqa: E731

    m = {}
    if ok(L_SH, R_SH, L_HIP, R_HIP):
        m["trunk_lean"] = lean_from_vertical(mid(L_HIP, R_HIP), mid(L_SH, R_SH))
        m["shoulder_tilt"] = line_tilt(pts[L_SH], pts[R_SH])
        m["hip_tilt"] = line_tilt(pts[L_HIP], pts[R_HIP])
    for side, (hip, knee, ank, sh) in {"left": (L_HIP, L_KNEE, L_ANK, L_SH), "right": (R_HIP, R_KNEE, R_ANK, R_SH)}.items():
        if ok(hip, knee, ank):
            m[f"knee_flex_{side}"] = 180 - angle_at(pts[hip], pts[knee], pts[ank])
        if ok(sh, hip, knee):
            m[f"hip_flex_{side}"] = 180 - angle_at(pts[sh], pts[hip], pts[knee])
    if "knee_flex_left" in m and "knee_flex_right" in m:
        m["knee_asymmetry"] = abs(m["knee_flex_left"] - m["knee_flex_right"])
    m = {k: round(v) for k, v in m.items()}

    return {
        "found": True, "people": len(result.pose_landmarks), "metrics": m,
        "points": pts, "visibility": vis, "notes": interpret(m),
        "coverage": round(sum(v > MIN_VIS for v in vis[11:29]) / 18 * 100),
    }


def interpret(m):
    """Betimleyici yorumlar (tanı değil)."""
    notes = []
    lean = m.get("trunk_lean")
    if lean is not None:
        if lean >= LEAN_MARKED:
            notes.append(f"Gövde belirgin öne/yana eğik ({lean}°): sprint, ikili mücadele, şut ya da yorgunluk duruşu olabilir.")
        elif lean <= 10:
            notes.append(f"Görüntü düzleminde gövde dik ({lean}°). Kameraya doğru/uzaklaşan eğim tek fotoğrafta ölçülemez.")
    asym = m.get("knee_asymmetry")
    if asym is not None and asym >= KNEE_ASYM:
        notes.append(f"Dizler arasında {asym}° bükülme farkı: yük tek bacağa aktarılmış (koşu fazı, şut, iniş). Tekrarlayan görüntülerde izlenmeli.")
    if m.get("knee_flex_left", 0) >= DEEP_FLEX and m.get("knee_flex_right", 0) >= DEEP_FLEX:
        notes.append("İki dizde de derin bükülme: iniş, çömelme veya ani yön değiştirme anı.")
    for key, label in (("shoulder_tilt", "Omuz"), ("hip_tilt", "Kalça")):
        if m.get(key, 0) >= TILT_MARKED:
            notes.append(f"{label} hattı {m[key]}° eğik: denge kaybı, temas veya tek taraflı yüklenme olabilir.")
    if not notes and m:
        notes.append("Belirgin bir duruş sapması görülmedi; dengeli, nötr duruş.")
    if not m:
        notes.append("Eklemler yeterince net görünmüyor; ölçüm yapılamadı.")
    return notes


def head_box(pose_result, w, h):
    """Yüz analizi için baş bölgesinin kare kesiti (x0, y0, x1, y1) ya da None."""
    if not pose_result.get("found"):
        return None
    pts, vis = pose_result["points"], pose_result["visibility"]
    head_ids = [i for i in (NOSE, 1, 2, 3, 4, 5, 6, L_EAR, R_EAR) if vis[i] > 0.3]
    if not head_ids:
        return None
    cx = sum(pts[i][0] for i in head_ids) / len(head_ids)
    cy = sum(pts[i][1] for i in head_ids) / len(head_ids)
    ear = math.dist(pts[L_EAR], pts[R_EAR])
    shoulder = math.dist(pts[L_SH], pts[R_SH])
    size = max(ear * 2.6, shoulder * 0.75, 48)
    x0, y0 = int(max(0, cx - size / 2)), int(max(0, cy - size * 0.55))
    x1, y1 = int(min(w, cx + size / 2)), int(min(h, cy + size * 0.45))
    return (x0, y0, x1, y1) if x1 - x0 > 16 and y1 - y0 > 16 else None


def draw_overlay(rgb, pose_result):
    """İskelet ve açı etiketleriyle çizilmiş kopya (RGB)."""
    import cv2
    out = rgb.copy()
    if not pose_result.get("found"):
        return out
    pts, vis = pose_result["points"], pose_result["visibility"]
    h, w = out.shape[:2]
    scale = max(1.0, max(w, h) / 520)
    thick = max(2, int(3 * scale))
    dim = (out * 0.55).astype(np.uint8)
    out = cv2.addWeighted(out, 0.6, dim, 0.4, 0)
    p = lambda i: (int(pts[i][0]), int(pts[i][1]))  # noqa: E731
    for a, b in SKELETON:
        if vis[a] > MIN_VIS and vis[b] > MIN_VIS:
            cv2.line(out, p(a), p(b), (94, 236, 255), thick + 2, cv2.LINE_AA)
            cv2.line(out, p(a), p(b), (255, 255, 255), max(1, thick // 2), cv2.LINE_AA)
    for i in range(11, 29):
        if vis[i] > MIN_VIS:
            cv2.circle(out, p(i), thick + 2, (14, 159, 126), -1, cv2.LINE_AA)
            cv2.circle(out, p(i), thick + 2, (255, 255, 255), 1, cv2.LINE_AA)
    m = pose_result["metrics"]
    labels = [(L_KNEE, m.get("knee_flex_left")), (R_KNEE, m.get("knee_flex_right"))]
    if "trunk_lean" in m:
        labels.append((L_SH if pts[L_SH][0] > pts[R_SH][0] else R_SH, m["trunk_lean"]))
    for idx, val in labels:
        if val is None:
            continue
        x, y = p(idx)
        text = f"{val}"
        fs = 0.62 * scale
        (tw, th), _ = cv2.getTextSize(text, cv2.FONT_HERSHEY_SIMPLEX, fs, 1)
        x0, y0 = x + int(8 * scale), y - th - int(6 * scale)
        cv2.rectangle(out, (x0 - 4, y0 - 4), (x0 + tw + 12, y0 + th + 6), (6, 18, 31), -1, cv2.LINE_AA)
        cv2.putText(out, text, (x0, y0 + th), cv2.FONT_HERSHEY_SIMPLEX, fs, (94, 236, 255), max(1, round(scale * 1.2)), cv2.LINE_AA)
        cv2.circle(out, (x0 + tw + 6, y0 + 2), max(2, int(2 * scale)), (94, 236, 255), 1, cv2.LINE_AA)  # derece işareti
    return out

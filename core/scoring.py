"""Anket puanlama modeli.

Tek kaynak: skorlar, metrik bantları, durum ve yanıt güvenilirliği burada hesaplanır.
Tüm ekranlar (profil, panel, öneriler) bu modülü kullanır.

Ölçek
-----
Her ifade 1–5 Likert. Kategori skoru = (ortalama − 1) / 4 × 100, yani 0–100:
    hepsi "1" → 0, hepsi "3" (nötr) → 50, hepsi "5" → 100.
Olumsuz kurulmuş maddeler (KEYING = -1) önce ters çevrilir (6 − yanıt).

Metrik yönü
-----------
Motivasyon, enerji, uyku, hazırlık: yüksek = iyi.
Stres, yorgunluk: yüksek = yük (kötü).

Bantlar (0–100, 50 = nötr)
--------------------------
                     iyi      nötr      dikkat     yüksek risk
olumlu metrikler    ≥ 60     40–59     25–39      < 25
yük metrikleri      ≤ 40     41–60     61–75      > 75

Durum
-----
- Yanıt güvenilirliği "düşük" → "Doğrulama Gerekli"
- En az bir "yüksek risk" veya en az iki "dikkat" → "Takip Edilmeli"
- Aksi halde → "Dengeli"

Bu bir tarama ve sohbet başlatma aracıdır; klinik tanı değildir.
"""
from collections import Counter

from core.data import SURVEY

CATEGORY_TO_METRIC = {
    "Stres": "stress", "Motivasyon": "motivation", "Enerji": "energy",
    "Yorgunluk": "fatigue", "Uyku": "sleep", "Hazırlık": "readiness",
}
METRIC_ORDER = ["stress", "motivation", "energy", "fatigue", "sleep", "readiness"]
LOAD_METRICS = {"stress", "fatigue"}          # yüksek = kötü
POSITIVE_METRICS = {"motivation", "energy", "sleep", "readiness"}

# Madde yönü: +1 = kategorinin ölçtüğü yönde, -1 = ters (olumlu kurulmuş stres maddesi gibi)
KEYING = {category: [1] * 10 for category in SURVEY}
KEYING["Stres"][9] = -1   # "Şu anda stresimi kontrol edebildiğimi hissediyorum."

# Bant eşikleri
POS_GOOD, POS_LOW, POS_VERY_LOW = 60, 40, 25
LOAD_GOOD, LOAD_ELEVATED, LOAD_HIGH = 40, 60, 75

STATUS_BALANCED = "Dengeli"
STATUS_WATCH = "Takip Edilmeli"
STATUS_VERIFY = "Doğrulama Gerekli"
STATUS_PENDING = "Anket Bekleniyor"


def to_score(mean):
    """1–5 ortalamasını 0–100 skora çevirir."""
    return round((mean - 1) / 4 * 100)


def score_survey(answers):
    """answers: {"Stres_1": 1..5, ...} → {"stress": 0..100, ...}"""
    scores = {}
    for category, keying in KEYING.items():
        values = [answers[f"{category}_{i}"] for i in range(1, 11)]
        adjusted = [v if k > 0 else 6 - v for v, k in zip(values, keying)]
        scores[CATEGORY_TO_METRIC[category]] = to_score(sum(adjusted) / len(adjusted))
    return scores


def band(metric, score):
    """0 = iyi, 1 = nötr, 2 = dikkat, 3 = yüksek risk"""
    if metric in LOAD_METRICS:
        if score <= LOAD_GOOD:
            return 0
        if score <= LOAD_ELEVATED:
            return 1
        return 2 if score <= LOAD_HIGH else 3
    if score >= POS_GOOD:
        return 0
    if score >= POS_LOW:
        return 1
    return 2 if score >= POS_VERY_LOW else 3


BAND_LABELS = {0: "İyi", 1: "Nötr", 2: "Dikkat", 3: "Yüksek risk"}


def concerns(scores):
    """[(metric, band)] — yalnızca dikkat ve yüksek risk, en ciddiden başlayarak."""
    items = [(m, band(m, scores[m])) for m in METRIC_ORDER]
    flagged = [(m, b) for m, b in items if b >= 2]
    return sorted(flagged, key=lambda mb: (-mb[1], METRIC_ORDER.index(mb[0])))


def reliability(answers):
    """Yanıt kalitesi kontrolü.

    Dönen: (seviye, [uyarılar]); seviye "iyi" | "dikkat" | "düşük"
    - Tek tip yanıtlama: 60 yanıtın %90'ı aynı şık → düşük
    - Ters madde çelişkisi: stres maddeleri yüksekken "stresimi kontrol edebiliyorum" da yüksek
      (veya ikisi birden düşük) → dikkat
    - Uyumsuz örüntü: yük ve olumlu metriklerin hepsi aynı anda çok yüksek → dikkat
    """
    if not answers:
        return "iyi", []
    flags = []
    values = list(answers.values())
    most_common = Counter(values).most_common(1)[0][1]
    if len(values) >= 50 and most_common / len(values) >= 0.9:
        flags.append("Yanıtların %90'ından fazlası aynı şık; tek tip yanıtlama olabilir.")
        return "düşük", flags

    stress_items = [answers[f"Stres_{i}"] for i in range(1, 10)]
    control_item = answers["Stres_10"]
    stress_mean = sum(stress_items) / len(stress_items)
    if (stress_mean >= 4 and control_item >= 4) or (stress_mean <= 2 and control_item <= 2):
        flags.append("Stres ifadeleri ile 'stresimi kontrol edebiliyorum' ifadesi çelişiyor.")

    scores = score_survey(answers)
    if all(scores[m] >= 80 for m in METRIC_ORDER):
        flags.append("Hem yük hem olumlu metrikler aynı anda çok yüksek; örüntü tutarsız.")

    return ("dikkat" if flags else "iyi"), flags


def classify(scores, answers=None):
    """Durum etiketi: Dengeli / Takip Edilmeli / Doğrulama Gerekli"""
    if answers is not None and reliability(answers)[0] == "düşük":
        return STATUS_VERIFY
    bands = [band(m, scores[m]) for m in METRIC_ORDER]
    if any(b == 3 for b in bands) or sum(b == 2 for b in bands) >= 2:
        return STATUS_WATCH
    return STATUS_BALANCED


def deltas(history):
    """Son iki ölçüm arasındaki fark {metric: int} ; tek ölçüm varsa None."""
    if not history or len(history) < 2:
        return None
    prev, last = history[-2]["scores"], history[-1]["scores"]
    return {m: last[m] - prev[m] for m in METRIC_ORDER}


def notable_changes(history, threshold=10):
    """Önceki ölçüme göre kötüleşen metrikler, en büyük değişimden başlayarak: [(metric, delta)]"""
    d = deltas(history)
    if not d:
        return []
    worse = []
    for m, change in d.items():
        bad = change >= threshold if m in LOAD_METRICS else change <= -threshold
        if bad:
            worse.append((m, change))
    return sorted(worse, key=lambda mc: -abs(mc[1]))

"""Kural tabanlı öneri motoru (deterministik, açıklanabilir).

Girdi: oyuncunun skorları, ölçüm geçmişi ve yanıt güvenilirliği (core/scoring.py).
Çıktı: kısa bir özet + en fazla 3 öneri, önceliğe göre sıralı:
  1. Yanıt güvenilirliği düşükse → önce doğrulama
  2. Yüksek risk / dikkat bandındaki metrikler (en ciddiden başlayarak)
  3. Önceki ölçüme göre belirgin kötüleşme (≥10 puan)
  4. Boş kalırsa koruyucu öneriler
Öneriler tanı değildir; yetkili uzmanın değerlendirmesini destekler.
"""
from core.data import METRIC_LABELS
from core.scoring import (  # noqa: F401  (score_survey geriye dönük uyumluluk için dışa açık)
    BAND_LABELS, STATUS_VERIFY, band, concerns, notable_changes, score_survey,
)

# metrik → (başlık, açıklama şablonu, ikon)
TEMPLATES = {
    "stress": ("Birebir görüşme planlayın",
               "{name} ile antrenman öncesi 10 dakikalık, yargısız bir görüşme yapın; stres kaynağını açık uçlu sorularla netleştirin. Stres skoru {v} ({band}).",
               "message"),
    "fatigue": ("Yükü kademeli azaltın",
                "Yorgunluk skoru {v} ({band}). Sonraki saha çalışmasında toplam yükü %10–15 azaltıp aktif toparlanma ekleyin; 24–48 saat sonra yeniden ölçün.",
                "trending_down"),
    "sleep": ("Uyku rutinini destekleyin",
              "Uyku skoru {v} ({band}). Üç gün boyunca uyku süresi ve kalitesini takip edin; geç saatli yüklenmeleri gözden geçirin.",
              "moon"),
    "readiness": ("Seans öncesi hazırlık kontrolü",
                  "Hazırlık skoru {v} ({band}). Isınma sonrası kısa bir his/RPE kontrolü yapın; düşük kalırsa bireysel programa geçin.",
                  "target"),
    "energy": ("Enerji ve toparlanma kontrolü",
               "Enerji skoru {v} ({band}). Beslenme, sıvı alımı ve toparlanma süresini sağlık ekibiyle birlikte gözden geçirin.",
               "zap"),
    "motivation": ("Rol ve hedef görüşmesi",
                   "Motivasyon skoru {v} ({band}). Oyuncuyla kısa vadeli, ulaşılabilir hedefleri ve takımdaki rolünü konuşun.",
                   "heart"),
}

PREVENTIVE = [
    ("Olumlu ritmi koruyun",
     "{name} için tüm metrikler iyi veya nötr bantta. Mevcut rutin korunarak kısa, düzenli check-in'ler yeterli görünüyor.",
     "Koruyucu", "check", False),
    ("Trendi düzenli izleyin",
     "Anketi haftada 2–3 kez aynı saatte tekrarlayın. Önceki ölçüme göre 10 puanı aşan kötüleşmeler otomatik olarak işaretlenir.",
     "İzleme", "eye", False),
    ("Yük planını sürdürün",
     "Yük ve toparlanma göstergeleri dengede; planlanan antrenman yükü sürdürülebilir. Seans sonrası kısa bir yeniden ölçüm alın.",
     "Yük planı", "activity", False),
]


def build_ai_recommendations(player):
    """Dönen: (özet, [(başlık, açıklama, öncelik etiketi, ikon, yüksek öncelik mi)])"""
    name = player["name"].split()[0]
    scores = {m: player[m] for m in TEMPLATES}
    flagged = concerns(scores)
    changes = notable_changes(player.get("history"))
    rel_level = player.get("reliability", "iyi")
    rel_flags = player.get("reliability_flags", [])

    recs = []
    if player.get("status") == STATUS_VERIFY or rel_level == "düşük":
        recs.append(("Sonuçları oyuncuyla doğrulayın",
                     "Yanıt örüntüsü tutarsız görünüyor (" + "; ".join(rel_flags or ["tek tip yanıtlama"]) +
                     ") Skorları yorumlamadan önce anketi oyuncuyla birlikte gözden geçirin.",
                     "Önce doğrula", "alert", True))

    for metric, b in flagged:
        title, text, icon_name = TEMPLATES[metric]
        detail = text.format(name=name, v=scores[metric], band=BAND_LABELS[b].lower())
        recs.append((title, detail, "Yüksek öncelik" if b == 3 else "Öncelikli", icon_name, b == 3))

    flagged_metrics = {m for m, _ in flagged}
    history = player.get("history") or []
    for metric, change in changes:
        if metric in flagged_metrics:
            continue
        prev, now = history[-2]["scores"][metric], history[-1]["scores"][metric]
        label = METRIC_LABELS[metric]
        recs.append((f"{label} değişimini izleyin",
                     f"{label} önceki ölçüme göre {change:+d} puan değişti ({prev} → {now}). Nedenini oyuncuyla konuşun ve 3 gün içinde yeniden ölçün.",
                     "Değişim", "trending_down", False))

    for title, text, prio, icon_name, high in PREVENTIVE:
        if len(recs) >= 3:
            break
        recs.append((title, text.format(name=name), prio, icon_name, high))
    recs = recs[:3]

    # Özet
    high = [m for m, b in flagged if b == 3]
    watch = [m for m, b in flagged if b == 2]
    labels = lambda ms: ", ".join(METRIC_LABELS[m].lower() for m in ms)  # noqa: E731
    if rel_level == "düşük":
        overview = f"{name} için yanıt örüntüsü güvenilir görünmüyor; skorlar oyuncuyla doğrulanmadan karar dayanağı yapılmamalı."
    elif high:
        overview = f"{name} için {labels(high)} yüksek risk bandında" + (f", {labels(watch)} dikkat bandında" if watch else "") + ". Öncelik, oyuncuyla kısa bir görüşme ve yükün düzenlenmesi."
    elif len(watch) >= 2:
        overview = f"{name} için {labels(watch)} eş zamanlı olarak dikkat bandında. Erken müdahale amacıyla aşağıdaki aksiyonlar önerildi."
    elif watch:
        overview = f"{name} için genel tablo dengeli; yalnızca {labels(watch)} dikkat bandında ve yakından izlenmeli."
    else:
        overview = f"{name} için tüm metrikler iyi veya nötr bantta. Öneriler mevcut ritmi korumaya ve olası düşüşleri erken yakalamaya odaklanıyor."
    if changes and rel_level != "düşük":
        overview += f" Önceki ölçüme göre belirgin kötüleşme: {labels([m for m, _ in changes])}."
    if rel_level == "dikkat":
        overview += " Not: Yanıtlarda bazı tutarsızlıklar var; sonuçları oyuncuyla birlikte gözden geçirin."
    return overview, recs

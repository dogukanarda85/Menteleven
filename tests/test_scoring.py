"""Puanlama ve öneri modeli testleri: python tests/test_scoring.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.data import SURVEY  # noqa: E402
from core.insights import build_ai_recommendations  # noqa: E402
from core.scoring import (  # noqa: E402
    STATUS_BALANCED, STATUS_VERIFY, STATUS_WATCH, band, classify, notable_changes, reliability, score_survey,
)

CATS = list(SURVEY)


def answers(per_cat, stress_control=None):
    """per_cat: {kategori: 1..5}; stress_control: Stres_10 için ayrı yanıt (ters madde)."""
    a = {f"{c}_{i}": per_cat[c] for c in CATS for i in range(1, 11)}
    if stress_control is not None:
        a["Stres_10"] = stress_control
    return a


def player(scores, ans=None, history=None):
    level, flags = reliability(ans) if ans else ("iyi", [])
    return {"name": "Test Oyuncu", **scores, "status": classify(scores, ans),
            "reliability": level, "reliability_flags": flags, "history": history}


passed = 0


def check(cond, msg):
    global passed
    assert cond, msg
    passed += 1


# 1) Ölçek: hepsi 1 → 0, hepsi 3 → 50, hepsi 5 → 100 (ters madde tutarlı yanıtlanınca)
s = score_survey(answers({c: 3 for c in CATS}))
check(all(v == 50 for v in s.values()), f"nötr yanıt 50 olmalı: {s}")
s = score_survey(answers({c: 1 for c in CATS}, stress_control=5))
check(all(v == 0 for v in s.values()), f"en düşük 0 olmalı: {s}")
s = score_survey(answers({c: 5 for c in CATS}, stress_control=1))
check(all(v == 100 for v in s.values()), f"en yüksek 100 olmalı: {s}")

# 2) Ters madde: "stresimi kontrol edebiliyorum" yüksekse stres skoru düşer
low = score_survey(answers({c: 3 for c in CATS}, stress_control=5))["stress"]
high = score_survey(answers({c: 3 for c in CATS}, stress_control=1))["stress"]
check(low < 50 < high, f"ters madde yönü hatalı: {low} {high}")

# 3) Nötr oyuncu (yanıtları çeşitli, ortalaması 3) alarm üretmemeli
a = {f"{c}_{i}": (2 if i % 2 else 4) for c in CATS for i in range(1, 11)}
a["Stres_10"] = 3
s = score_survey(a)
check(all(45 <= v <= 55 for v in s.values()), f"nötr profil ~50 olmalı: {s}")
check(reliability(a)[0] == "iyi", "çeşitli nötr yanıtlar güvenilir sayılmalı")
check(classify(s, a) == STATUS_BALANCED, "nötr yanıtlar 'Dengeli' olmalı")
_, recs = build_ai_recommendations(player(s, a))
check(not any(r[4] for r in recs), "nötr yanıtlar yüksek öncelikli öneri üretmemeli")

# 4) Olumlu metrikleri çok düşük oyuncu "Dengeli" OLMAMALI (eski hata)
a = answers({"Stres": 2, "Motivasyon": 1, "Enerji": 1, "Yorgunluk": 2, "Uyku": 1, "Hazırlık": 1}, stress_control=4)
s = score_survey(a)
check(classify(s, a) == STATUS_WATCH, f"düşük motivasyon/enerji/uyku/hazırlık takip gerektirmeli: {s}")

# 5) Tek tip yanıtlama (hepsi 1, hepsi 3 veya hepsi 5) → doğrulama gerekli
for v in (1, 3, 5):
    a = answers({c: v for c in CATS})
    check(reliability(a)[0] == "düşük", f"hepsi {v}: güvenilirlik düşük olmalı")
    check(classify(score_survey(a), a) == STATUS_VERIFY, f"hepsi {v}: 'Doğrulama Gerekli' olmalı")
    _, recs = build_ai_recommendations(player(score_survey(a), a))
    check(recs[0][0] == "Sonuçları oyuncuyla doğrulayın", "ilk öneri doğrulama olmalı")

# 6) Sağlıklı oyuncu: dengeli, koruyucu öneriler
a = answers({"Stres": 2, "Motivasyon": 4, "Enerji": 4, "Yorgunluk": 2, "Uyku": 4, "Hazırlık": 4}, stress_control=4)
s = score_survey(a)
check(classify(s, a) == STATUS_BALANCED and reliability(a)[0] == "iyi", f"sağlıklı oyuncu dengeli olmalı: {s}")
_, recs = build_ai_recommendations(player(s, a))
check(recs[0][0] == "Olumlu ritmi koruyun", f"sağlıklı oyuncu koruyucu öneri almalı: {recs[0][0]}")

# 7) Zorlanan oyuncu: takip, en ciddi sorun ilk sırada
a = answers({"Stres": 4, "Motivasyon": 3, "Enerji": 2, "Yorgunluk": 5, "Uyku": 2, "Hazırlık": 2}, stress_control=2)
s = score_survey(a)
check(classify(s, a) == STATUS_WATCH, "zorlanan oyuncu takip edilmeli")
_, recs = build_ai_recommendations(player(s, a))
check(recs[0][0] == "Yükü kademeli azaltın" and recs[0][4], f"en ciddi (yorgunluk=100) ilk sırada olmalı: {[r[0] for r in recs]}")
check(len(recs) == 3, "en fazla 3 öneri")

# 8) Bant sınırları
check(band("stress", 40) == 0 and band("stress", 41) == 1 and band("stress", 61) == 2 and band("stress", 76) == 3, "yük bantları")
check(band("sleep", 60) == 0 and band("sleep", 59) == 1 and band("sleep", 39) == 2 and band("sleep", 24) == 3, "olumlu bantları")

# 9) Kişisel değişim: dengeli bantta ama uyku 15 puan düşmüş → değişim önerisi
prev = {"stress": 30, "motivation": 80, "energy": 80, "fatigue": 30, "sleep": 80, "readiness": 80}
now = dict(prev, sleep=65)
hist = [{"scores": prev}, {"scores": now}]
check(notable_changes(hist) == [("sleep", -15)], f"uyku düşüşü yakalanmalı: {notable_changes(hist)}")
_, recs = build_ai_recommendations(player(now, history=hist))
check(any("Uyku değişimini izleyin" == r[0] for r in recs), f"değişim önerisi olmalı: {[r[0] for r in recs]}")

print(f"Tamam: {passed} kontrol geçti")

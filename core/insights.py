"""Demo AI önerileri ve anket puanlaması (deterministik, kural tabanlı)."""
from core.data import SURVEY


def build_ai_recommendations(player):
    """Oyuncunun metriklerine göre özet ve 3 öneri üretir.

    Dönen öneriler: (başlık, açıklama, öncelik etiketi, ikon adı, yüksek öncelik mi)
    """
    name = player["name"].split()[0]
    sleep, energy, readiness = player["sleep"], player["energy"], player["readiness"]
    stress, fatigue, motivation = player["stress"], player["fatigue"], player["motivation"]

    if stress >= 60:
        first = ("Birebir görüşme planlayın", f"{name} ile antrenman öncesi 10 dakikalık, yargısız bir check-in yapın; stres kaynağını açık uçlu sorularla netleştirin.", "Yüksek öncelik", "message", True)
    elif sleep < 65:
        first = ("Uyku rutinini güçlendirin", f"{name} için önümüzdeki 3 gün uyku süresi ve kalitesi takibi açın; geç saat antrenman yükünü yeniden değerlendirin.", "Öncelikli", "moon", True)
    else:
        first = ("Olumlu ritmi koruyun", f"{name}'in motivasyon ({motivation}) ve uyku ({sleep}) dengesi olumlu. Mevcut rutin korunarak kısa günlük check-in yeterli görünüyor.", "Koruyucu", "check", False)

    if fatigue >= 65 or energy < 65:
        second = ("Yükü kademeli azaltın", f"Yorgunluk {fatigue}, enerji {energy}. Bir sonraki saha çalışmasında toplam yükü %10–15 azaltıp aktif toparlanma ekleyin.", "24–48 saat", "trending_down", True)
    else:
        second = ("Antrenman yükünü sürdürün", f"Enerji ({energy}) ve yorgunluk ({fatigue}) birlikte değerlendirildiğinde planlı yük sürdürülebilir; seans sonrası yeniden ölçüm alın.", "Yük planı", "activity", False)

    if readiness < 70:
        third = ("Hazırlık kontrolü yapın", f"Hazırlık skoru {readiness}. İlk ısınma bloğundan sonra RPE geri bildirimi alın; düşük kalırsa bireysel programa geçin.", "Seans öncesi", "target", True)
    else:
        third = ("3 günlük trendi izleyin", f"Hazırlık skoru {readiness}. Anketi üç gün aynı saatte tekrarlayın; sapma 10 puanı aşarsa uzman uyarısı oluşturun.", "İzleme", "eye", False)

    risk_count = sum([stress >= 60, fatigue >= 65, sleep < 65, energy < 65, readiness < 70])
    if risk_count >= 2:
        overview = f"{name} için {risk_count} eş zamanlı takip sinyali görüldü. Öncelik, toparlanma yükünü düzenlemek ve oyuncuyla kısa bir görüşme yapmak."
    elif risk_count == 1:
        overview = f"{name} için genel profil dengeli; ancak tek bir metrik yakından izlenmeli. Aşağıdaki aksiyonlar erken müdahale amacıyla önerildi."
    else:
        overview = f"{name} dengeli ve yüksek hazırlık gösteriyor. Öneriler mevcut performans ritmini korumaya ve olası düşüşleri erken yakalamaya odaklanıyor."
    return overview, [first, second, third]


def score_survey(answers):
    """1–5 yanıtları kategori başına 0–100 skora çevirir."""
    scores = {}
    for category in SURVEY:
        values = [answers[f"{category}_{i}"] for i in range(1, 11)]
        # Stres kategorisindeki son ifade olumlu kurulduğu için ters puanlanır.
        if category == "Stres":
            values[-1] = 6 - values[-1]
        scores[category] = round(sum(values) / len(values) * 20)
    return {
        "stress": scores["Stres"], "motivation": scores["Motivasyon"],
        "energy": scores["Enerji"], "fatigue": scores["Yorgunluk"],
        "sleep": scores["Uyku"], "readiness": scores["Hazırlık"],
    }


def status_for(player):
    if player.get("status") == "Anket Bekleniyor":
        return "wait"
    return "watch" if player.get("status") == "Takip Edilmeli" else "good"

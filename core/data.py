"""Menteleven demo verileri: anket, oyuncular, metrikler ve anatomik bölgeler."""

SURVEY = {
    "Stres": [
        "Bugünkü antrenman veya maç öncesinde kendimi baskı altında hissediyorum.",
        "Son günlerde saha içindeki hatalarımı gereğinden fazla düşünüyorum.",
        "Teknik ekibin beklentileri bende gerginlik yaratıyor.",
        "Takım içindeki rolüm konusunda endişe hissediyorum.",
        "Maç sırasında sakin kalmakta zorlanıyorum.",
        "Son günlerde zihnimi futboldan uzaklaştırmakta zorlanıyorum.",
        "Rekabet ve kadro seçimi üzerimde baskı oluşturuyor.",
        "Antrenman sonrasında zihinsel olarak rahatlayamıyorum.",
        "Performansımla ilgili düşünceler uykumu etkiliyor.",
        "Şu anda stresimi kontrol edebildiğimi hissediyorum.",
    ],
    "Motivasyon": [
        "Bugünkü antrenmana yüksek istekle katılıyorum.",
        "Takım hedefleri için ekstra çaba göstermeye hazırım.",
        "Kendimi geliştirme isteğim yüksek.",
        "Sahaya çıktığımda mücadele etme arzum güçlü.",
        "Teknik ekibin geri bildirimleri beni motive ediyor.",
        "Takımdaki rolüm bana anlamlı geliyor.",
        "Zorlu antrenmanlarda odağımı koruyabiliyorum.",
        "Yaklaşan maç için heyecan ve istek duyuyorum.",
        "Bireysel hedeflerime ulaşabileceğime inanıyorum.",
        "Bugün elimden gelenin en iyisini vermek istiyorum.",
    ],
    "Enerji": [
        "Sabah uyandığımda kendimi enerjik hissettim.",
        "Isınma sırasında vücudum hızlı şekilde hazırlandı.",
        "Antrenmanın tamamında enerji seviyemi koruyabiliyorum.",
        "Koşu ve sprintlerde kendimi canlı hissediyorum.",
        "Gün içinde ani enerji düşüşleri yaşamıyorum.",
        "Kaslarım hareketlere güçlü tepki veriyor.",
        "Zihinsel olarak uyanık ve odaklanmış hissediyorum.",
        "Antrenman sonuna kadar tempomu koruyabilirim.",
        "Beslenme ve sıvı tüketimim enerji seviyemi destekliyor.",
        "Bugün fiziksel olarak aktif olmaya hazırım.",
    ],
    "Yorgunluk": [
        "Kaslarımda belirgin bir ağırlık hissediyorum.",
        "Önceki antrenmanın yorgunluğunu hâlâ taşıyorum.",
        "Sprint ve yön değiştirmelerde normalden çabuk yoruluyorum.",
        "Antrenman sonrasında toparlanmam uzun sürüyor.",
        "Bacaklarımda güç kaybı hissediyorum.",
        "Zihinsel olarak tükenmiş hissediyorum.",
        "Günlük aktivitelerde normalden fazla yoruluyorum.",
        "Dinlenmeme rağmen yorgunluğum devam ediyor.",
        "Konsantrasyonumu sürdürmekte zorlanıyorum.",
        "Bugünkü yüklenmenin benim için fazla olabileceğini düşünüyorum.",
    ],
    "Uyku": [
        "Geçen gece yeterli süre uyudum.",
        "Uykuya kolayca geçebildim.",
        "Gece boyunca sık sık uyanmadım.",
        "Sabah dinlenmiş şekilde uyandım.",
        "Uyku düzenim son bir haftadır istikrarlı.",
        "Uyku öncesinde zihnimi rahatlatabildim.",
        "Kas ağrıları uykumu bozmadı.",
        "Uyandığımda tekrar uyuma ihtiyacı hissetmedim.",
        "Uyku kalitem antrenmana hazır olmamı destekliyor.",
        "Bugünkü uyku seviyemden memnunum.",
    ],
    "Hazırlık": [
        "Bugünkü antrenman veya maç için fiziksel olarak hazırım.",
        "Taktik görevlerimi net şekilde biliyorum.",
        "Zihinsel odağım saha içi görevlerime hazır.",
        "Vücudumda performansımı sınırlayacak bir ağrı hissetmiyorum.",
        "Takım arkadaşlarımla iletişim kurmaya hazırım.",
        "Maç temposuna uyum sağlayabileceğime inanıyorum.",
        "Karar verme hızımın iyi olduğunu hissediyorum.",
        "Isınma sonrasında kendimi tamamen hazır hissediyorum.",
        "Teknik ve fiziksel hedeflerimi biliyorum.",
        "Bugün yüksek performans gösterebileceğime inanıyorum.",
    ],
}

ANSWER_OPTIONS = [
    "1 · Kesinlikle katılmıyorum",
    "2 · Katılmıyorum",
    "3 · Kararsızım",
    "4 · Katılıyorum",
    "5 · Kesinlikle katılıyorum",
]


# Metrik meta verisi: anahtar, etiket, renk, "yüksek değer iyi mi?"
METRICS = [
    ("motivation", "Motivasyon", "#0E9F7E", True),
    ("energy", "Enerji", "#3B82F6", True),
    ("sleep", "Uyku", "#7C6CF2", True),
    ("readiness", "Hazırlık", "#0EA5B7", True),
    ("stress", "Stres", "#D98A0B", False),
    ("fatigue", "Yorgunluk", "#E5484D", False),
]
METRIC_LABELS = {key: label for key, label, _, _ in METRICS}
METRIC_COLORS = {key: color for key, _, color, _ in METRICS}

PLAYERS = [
    {"portrait_index": 0, "number": "10", "name": "Emre Demir", "position": "10 Numara", "motivation": 86, "energy": 76, "sleep": 71, "readiness": 80, "stress": 32, "fatigue": 44, "status": "Dengeli"},
    {"portrait_index": 1, "number": "8", "name": "Arda Kaya", "position": "Merkez Orta Saha", "motivation": 78, "energy": 73, "sleep": 75, "readiness": 77, "stress": 42, "fatigue": 51, "status": "Dengeli"},
    {"portrait_index": 2, "number": "1", "name": "Kerem Yılmaz", "position": "Kaleci", "motivation": 91, "energy": 88, "sleep": 84, "readiness": 89, "stress": 18, "fatigue": 29, "status": "Dengeli"},
    {"portrait_index": 3, "number": "9", "name": "Mert Akın", "position": "Santrafor", "motivation": 64, "energy": 58, "sleep": 55, "readiness": 61, "stress": 72, "fatigue": 76, "status": "Takip Edilmeli"},
    {"portrait_index": 4, "number": "5", "name": "Can Eren", "position": "Stoper", "motivation": 72, "energy": 68, "sleep": 63, "readiness": 69, "stress": 63, "fatigue": 66, "status": "Takip Edilmeli"},
]

POSITIONS = ["Kaleci", "Stoper", "Bek", "Defansif Orta Saha", "Merkez Orta Saha", "Kanat", "10 Numara", "Santrafor"]
INJURY_TYPES = ["Kas zorlanması", "Bağ yaralanması", "Eklem yaralanması", "Kırık / çatlak", "Tendon problemi", "Darbe / kontüzyon", "Ameliyat geçmişi", "Diğer"]

# Takım trendi (son 7 gün) — demo verisi
TEAM_TREND = {
    "days": ["Pzt", "Sal", "Çar", "Per", "Cum", "Cts", "Paz"],
    "motivation": [72, 74, 73, 77, 79, 80, 82],
    "energy": [80, 78, 79, 77, 75, 74, 76],
    "sleep": [74, 72, 73, 71, 70, 72, 71],
}

# x: sağ(+)/sol(-), y: ön(+)/arka(-), z: yükseklik — vücut haritası koordinatları
INJURY_ZONES = {
    "Baş / Yüz": (0.0, 0.0, 3.78), "Boyun": (0.0, 0.0, 3.25),
    "Sağ omuz": (0.72, 0.0, 2.86), "Sol omuz": (-0.72, 0.0, 2.86),
    "Sağ üst kol": (1.05, 0.0, 2.25), "Sol üst kol": (-1.05, 0.0, 2.25),
    "Sağ dirsek": (1.22, 0.0, 1.65), "Sol dirsek": (-1.22, 0.0, 1.65),
    "Sağ ön kol / bilek": (1.35, 0.0, 1.05), "Sol ön kol / bilek": (-1.35, 0.0, 1.05),
    "Göğüs / Kaburga": (0.0, 0.35, 2.45), "Sırt": (0.0, -0.35, 2.35),
    "Bel": (0.0, -0.25, 1.55), "Karın": (0.0, 0.33, 1.72),
    "Sağ kalça / kasık": (0.45, 0.2, 1.08), "Sol kalça / kasık": (-0.45, 0.2, 1.08),
    "Sağ uyluk / adduktor": (0.48, 0.12, 0.25), "Sol uyluk / adduktor": (-0.48, 0.12, 0.25),
    "Sağ hamstring": (0.5, -0.24, 0.15), "Sol hamstring": (-0.5, -0.24, 0.15),
    "Sağ diz": (0.48, 0.2, -0.68), "Sol diz": (-0.48, 0.2, -0.68),
    "Sağ baldır": (0.48, -0.05, -1.35), "Sol baldır": (-0.48, -0.05, -1.35),
    "Sağ aşil": (0.48, -0.22, -2.03), "Sol aşil": (-0.48, -0.22, -2.03),
    "Sağ ayak bileği": (0.48, 0.0, -2.18), "Sol ayak bileği": (-0.48, 0.0, -2.18),
    "Sağ ayak / parmak": (0.48, 0.36, -2.42), "Sol ayak / parmak": (-0.48, 0.36, -2.42),
}

BACK_ZONE_TERMS = ("sırt", "hamstring", "aşil", "bel")

# Menteleven · Player Wellbeing Intelligence

Futbol kulüpleri için oyuncu wellbeing (psikolojik iyi oluş) takip platformunun Streamlit demosu.
Kurgusal verilerle çalışır; psikolojik veya tıbbi teşhis üretmez.

## v2 · Yenilikler
- Açık, klinik tema (`.streamlit/config.toml` + `ui/theme.css`)
- Tek dosya yerine modüler yapı
- Gerçek verilerle çizilen Plotly radar ve trend grafikleri
- Takım ortalamasıyla oyuncu karşılaştırması, çalışan durum filtresi
- Klinik konvansiyonlu (ön/arka) yeni vücut haritası
- Görseller önbellekte; sayfa yükü yaklaşık 6 MB'tan 400 KB'a indi

## v2.1 · Yenilikler
- Ana sayfada **Menteleven Vision** animasyonu: tarama çizgisi → hologram mesh render → duygusal yorum etiketleri
- Oyuncu profilinde oyuncuya özel Vision sahnesi; görsel analiz sonucunda tarama ve ısı haritası
- Bento düzeninde özellik kartları, koyu CTA bandı, giriş animasyonları
- Takım panelinde wellbeing endeksi halkaları, mini trend grafikli KPI'lar, "Bugünün öncelikleri", kart/liste görünümü
- `tools/make_hologram.py`: yeni fotoğraflardan hologram görseli üretir

## Klasör yapısı
```
app.py                 # Giriş noktası ve sayfa yönlendirme
.streamlit/config.toml # Streamlit tema ayarları
core/                  # Veri, durum, öneri mantığı, görsel yükleme
ui/                    # Tema CSS, ikonlar, ortak bileşenler, grafikler
views/                 # Her ekran için ayrı dosya
assets/                # Logo, fotoğraflar, oyuncu portreleri
```

## Yerelde çalıştırma
```bash
pip install -r requirements.txt
streamlit run app.py
```

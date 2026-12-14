"""Herkese açık sayfalar: ana sayfa, ürün, nasıl çalışır, analizler, güvenlik, iletişim."""
import streamlit as st

from core.assets import asset_uri
from core.data import PLAYERS
from core.state import set_page
from ui.components import body_map_svg, footer, html, metric_bars, notice, public_header, section_head, vision_stage
from ui.icons import icon


def _check(text):
    return f'<span>{icon("check", 16, 2.5)}{text}</span>'


def _feature(icon_name, tone, title, copy, tag=""):
    tag_html = f'<span class="tag">{tag}</span>' if tag else ""
    return f'''<div class="feature">{tag_html}<span class="icon-chip lg {tone}">{icon(icon_name, 20, tone=tone)}</span>
    <h3>{title}</h3><p>{copy}</p></div>'''


def _subhero(eyebrow, title, accent, copy):
    html(f'''<div class="subhero"><span class="pill"><span class="dot"></span>{eyebrow}</span>
    <h1>{title} <span class="accent">{accent}</span></h1><p>{copy}</p></div>''')


# ------------------------------------------------------------------ ana sayfa
HERO_HOTSPOTS = [
    (48.9, 17.0, "left", "Oyuncu A · Odak <em>84</em>", "Bakış topta · kararlı ifade", "#5EECFF"),
    (52.6, 20.5, "right", "Oyuncu B · Stres <em>71 ↑</em>", "Kaş ve çene gerginliği", "#FFB547"),
    (47.4, 34.5, "left", "Efor yükü · <em>Yüksek</em>", "Gövde öne eğik, omuzlar kilitli", "#FF6B7A"),
    (57.4, 49.0, "right", "Denge · <em>Kontrollü</em>", "Ağırlık merkezi stabil", "#7CF5C4"),
    (45.6, 79.5, "left", "Temas anı · <em>78:12</em>", "İkili mücadele başlangıcı", "#5EECFF"),
]
HERO_SUMMARY = (
    "Rekabetçi gerilim, kontrollü agresyon",
    [("Rekabet gerilimi", 72, "#FFB547"), ("Odak", 84, "#5EECFF"), ("Duygusal kontrol", 66, "#7CF5C4")],
    "Maç sonrası toparlanma ve stres takibi önerilir.",
)


def _bento():
    holo = asset_uri("holo-player-crop.jpg")
    return f'''<div class="bento">
        <div class="b-card b-wide dark" style="--img:url('{holo}')">
            <div class="b-copy"><span class="pill dark"><span class="dot"></span>Menteleven Vision</span>
            <h3>Görselden duygusal bağlama</h3>
            <p>Maç ve antrenman görselleri mesh tabanlı analizle işlenir; beden dili sinyalleri oyuncunun kendi bildirimiyle birlikte yorumlanır.</p>
            <div class="b-tags"><span>Beden dili</span><span>Efor yükü</span><span>Gerilim</span></div></div>
        </div>
        <div class="b-card">
            <span class="icon-chip lg violet">{icon("sparkle", 20, tone="violet")}</span>
            <h3>AI destekli öneriler</h3><p>Metriklere göre önceliklendirilmiş üç somut takip aksiyonu. Karar her zaman uzmanda.</p>
            <div class="b-rec"><b>Birebir görüşme planlayın</b><span class="prio">YÜKSEK ÖNCELİK</span></div>
        </div>
        <div class="b-card">
            <span class="icon-chip lg">{icon("activity", 20)}</span>
            <h3>Takım paneli</h3><p>Altı wellbeing metriği; trend, filtre ve takip listesiyle tek ekranda.</p>
            <div class="b-kpis"><div><b>82</b><span>Motivasyon</span></div><div><b>76</b><span>Enerji</span></div><div><b>2</b><span>Takip</span></div></div>
        </div>
        <div class="b-card">
            <span class="icon-chip lg red">{icon("user", 20, tone="red")}</span>
            <h3>Sakatlık haritası</h3><p>Ön ve arka görünümde birden fazla bölge işaretlenir.</p>
            <div class="b-mini-map">{body_map_svg(["Sağ diz", "Sol hamstring", "Sağ omuz"], compact=True)}</div>
        </div>
        <div class="b-card">
            <span class="icon-chip lg amber">{icon("shield", 20, tone="amber")}</span>
            <h3>Etik ve güvenli</h3><p>Oyuncu verisi için sorumlu yaklaşım.</p>
            <ul class="b-list"><li>{icon("check", 15, 2.5)}KVKK odaklı izin yönetimi</li><li>{icon("check", 15, 2.5)}Rol bazlı erişim</li>
            <li>{icon("check", 15, 2.5)}Yüz tanıma ve teşhis yok</li></ul>
        </div>
    </div>'''


def show_landing_page():
    public_header("landing")

    html('''<div class="hero center">
        <span class="pill fade-up"><span class="dot"></span>Futbolcu wellbeing platformu · Demo</span>
        <h1 class="fade-up d1">Oyuncuyu performansın <span class="accent">ötesinde</span> anlayın.</h1>
        <p class="lead fade-up d2">Oyuncu bildirimleri, görsel analiz ve uzman gözlemleri tek bir platformda birleşir;
        teknik ekibiniz için erken wellbeing sinyalleri üretir.</p>
    </div>''')
    with st.container(horizontal=True, horizontal_alignment="center", gap="small", key="hero_ctas"):
        st.button("Canlı demoyu incele  →", key="hero_demo", type="primary", on_click=set_page, args=("demo_login",))
        st.button("Nasıl çalışır?", key="hero_how", on_click=set_page, args=("how_it_works",))
    html(f'<div class="checks center fade-up d3">{_check("Kurgusal demo verisi")}{_check("Uzman denetimli")}{_check("Teşhis koymaz")}</div>')

    html('<div class="stage-wrap fade-up d3">' + vision_stage(
        asset_uri("hero-footballer.jpg"), asset_uri("holo-duel.jpg"), HERO_HOTSPOTS, HERO_SUMMARY,
        hud_right="MAÇ · 78:12 · KAMERA 2",
    ) + '<div class="stage-caption">Canlı demo görselidir · Duygusal yorumlar temsilidir ve teşhis değildir</div></div>')

    html('''<div class="stat-strip">
        <div><b>6</b><span>wellbeing metriği</span></div>
        <div><b>60</b><span>soruluk oyuncu anketi</span></div>
        <div><b>3</b><span>kişiye özel aksiyon önerisi</span></div>
        <div><b>KVKK</b><span>odaklı veri yaklaşımı</span></div>
    </div>''')

    section_head("Tek kontrol merkezi", "Futbolun içinden gelen, insan odaklı analiz.",
                 "Oyuncu kartları, takım trendleri, görsel analiz ve uzman notları tek bir sade arayüzde.", center=True)
    html(_bento())

    section_head("Nasıl çalışır", "Dört adımda veriden aksiyona.", center=True)
    steps = [
        ("Veriyi topla", "Oyuncu kısa anketi mobil veya masaüstünden yanıtlar."),
        ("Bağlamı ekle", "Teknik ekip görsel ve gözlem notlarıyla tamamlar."),
        ("Analiz et", "Sinyaller trend ve takım ortalamasıyla birlikte okunur."),
        ("Aksiyon al", "Önceliklendirilmiş öneriler profilde görünür."),
    ]
    html('<div class="grid-4 steps-line">' + "".join(
        f'<div class="step"><div class="num">{i}</div><h3>{t}</h3><p>{c}</p></div>' for i, (t, c) in enumerate(steps, 1)
    ) + '</div>')

    section_head("Fiyatlandırma", "Kulübünüze uygun plan.",
                 "Amatör ve gelişmekte olan kulüplerin bütçesine uygun, aylık ve kulüp bazlı fiyatlandırma.", center=True)
    plans = [
        ("Standart", "Temel wellbeing takibine başlamak isteyen amatör kulüpler için.", "990", False,
         ["30 oyuncuya kadar", "Günlük kısa oyuncu anketleri", "Temel takım paneli", "Oyuncu wellbeing skorları", "2 ekip kullanıcısı"]),
        ("Profesyonel", "Daha ayrıntılı analiz ve uzman iş birliği isteyen kulüpler için.", "1.990", True,
         ["60 oyuncuya kadar", "AI destekli değerlendirme özeti", "Menteleven Vision görsel analiz", "Radar grafikli oyuncu profilleri", "7 ekip kullanıcısı", "PDF raporlar"]),
        ("Premium", "Akademi ve birden fazla takım yöneten kulüp yapıları için.", "3.490", False,
         ["150 oyuncuya kadar", "A takım ve akademi yönetimi", "Gelişmiş takım karşılaştırmaları", "Özel rol ve erişim yetkileri", "20 ekip kullanıcısı", "Öncelikli destek"]),
    ]
    cards = []
    for name, desc, amount, featured, items in plans:
        badge = '<span class="badge">EN ÇOK TERCİH EDİLEN</span>' if featured else ""
        lis = "".join(f"<li>{icon('check', 16, 2.5)}{item}</li>" for item in items)
        cards.append(f'''<div class="price {"featured" if featured else ""}">{badge}<h3>{name}</h3><div class="desc">{desc}</div>
        <div class="amount">{amount} TL <small>/ ay</small></div><div class="note">Kulüp başına · KDV hariç</div><ul>{lis}</ul></div>''')
    html(f'<div class="grid-3">{"".join(cards)}</div>')

    st.write("")
    with st.container(key="cta_band"):
        text_col, btn_col = st.columns([3, 1.1], vertical_alignment="center")
        with text_col:
            html('''<div class="cta-copy"><h3>Kulübünüz için bir demo görüşmesi planlayalım.</h3>
            <p>Ürün akışını ve örnek oyuncu analizlerini takım yapınıza göre birlikte inceleyelim.</p></div>''')
        with btn_col:
            st.button("Demo talep edin  →", key="cta_contact", type="primary", width="stretch", on_click=set_page, args=("contact",))
            st.button("Canlı demoyu aç", key="cta_demo", width="stretch", on_click=set_page, args=("demo_login",))

    html(f'''<div class="band"><span class="icon-chip lg">{icon("shield", 22)}</span><div>
        <h3>Oyuncuyu etiketlemez, uzman ekibi destekler.</h3>
        <p>Menteleven duygusal analiz verilerini oyuncunun kendi bildirimleri ve uzman gözlemleriyle birlikte değerlendirir;
        psikolojik veya tıbbi teşhis üretmez.</p></div></div>''')
    footer()


# ------------------------------------------------------------------ alt sayfalar
def show_product_page():
    public_header("product")
    _subhero("Menteleven platformu", "Oyuncu wellbeing'ini tek merkezde", "anlamlandırın.",
             "Anketler, uzman gözlemleri, aktivite sinyalleri ve görsel kayıtlar; teknik ekibin hızlı karar verebildiği ortak bir oyuncu profilinde buluşur.")
    st.write("")
    html(f'''<div class="grid-3">
        {_feature("users", "", "Tek bakışta takım görünümü", "Motivasyon, enerji, uyku, hazırlık, stres ve yorgunluk değerlerini takım ve oyuncu seviyesinde takip edin.", "01")}
        {_feature("trending_up", "blue", "Zaman içinde değişim", "Radar grafik, skor kartları, uzman notları ve geçmiş değerlendirmelerle güncel bağlamı okuyun.", "02")}
        {_feature("sparkle", "violet", "Sinyali aksiyona dönüştürün", "Demo AI önerileri; öncelik, koruyucu aksiyon ve izleme planı olarak sade biçimde sunulur.", "03")}
        {_feature("image", "cyan", "Maç ve antrenman bağlamı", "Fotoğrafları tarih, seans ve uzman notuyla kaydedin; oyuncunun zaman çizelgesine ekleyin.", "04")}
        {_feature("user", "red", "Vücut haritası", "Birden fazla sakatlık bölgesini ön ve arka görünümlü, cinsiyetsiz bir haritada işaretleyin.", "05")}
        {_feature("heart", "amber", "İnsan kararını güçlendirin", "Menteleven teşhis koymaz; psikolog, sağlık ekibi ve teknik kadronun değerlendirmesini destekler.", "06")}
    </div>''')
    footer()


def show_how_it_works_page():
    public_header("how_it_works")
    _subhero("4 adımda mental hazırlık", "Veriden içgörüye,", "sade bir akış.",
             "Oyuncuyu yormayan kısa girdiler, takımın günlük operasyonuna uyum sağlayan anlaşılır wellbeing çıktıları üretir.")
    st.write("")
    steps = [
        ("Kısa oyuncu anketi", "Oyuncu; stres, motivasyon, enerji, yorgunluk, uyku ve hazırlık sorularını mobil veya masaüstünden yanıtlar."),
        ("Uzman notu ve görsel", "Teknik ekip maç, antrenman veya rehabilitasyon bağlamını görsel ve gözlem notlarıyla tamamlar."),
        ("Sinyalleri birlikte değerlendir", "Sistem tek bir skora dayanmaz; değişimi, eş zamanlı sinyalleri ve oyuncunun kendi bildirimini birlikte ele alır."),
        ("Açık öneriler", "Öncelik seviyesi, takip süresi ve koruyucu aksiyonlar profilde görünür. Karar her zaman yetkili uzmandadır."),
    ]
    html('<div class="grid-4">' + "".join(
        f'<div class="step"><div class="num">{i}</div><h3>{t}</h3><p>{c}</p></div>' for i, (t, c) in enumerate(steps, 1)
    ) + '</div>')
    st.write("")
    html('''<div class="grid-2">
        <div class="panel"><div class="eyebrow">Sürekli takip</div><h2>Tek ölçüm değil, trend</h2>
            <ul><li>Günlük veya haftalık tekrar</li><li>Oyuncu bazlı zaman çizelgesi</li><li>Takım ortalamasıyla karşılaştırma</li><li>Belirgin sapmalarda takip sinyali</li></ul></div>
        <div class="panel"><div class="eyebrow">Oyuncu deneyimi</div><h2>Birkaç dakikada tamamlanır</h2>
            <p>Anket altı kısa bölümden oluşur; her bölümde 10 ifade 1–5 ölçeğinde yanıtlanır. İlerleme çubuğu oyuncuya nerede olduğunu gösterir.</p></div>
    </div>''')
    footer()


def show_analyses_page():
    public_header("analyses")
    _subhero("Çok katmanlı analiz", "Rakamları değil, oyuncunun", "bağlamını görün.",
             "Her analiz türü tek başına hüküm vermek yerine diğer sinyallerle birlikte okunur; böylece teknik ekip daha dengeli bir değerlendirme yapar.")
    st.write("")
    left, right = st.columns([1, 1], gap="medium")
    with left:
        html(f'<div class="panel"><div class="eyebrow">Örnek wellbeing profili</div><h2>{PLAYERS[0]["name"]}</h2>{metric_bars(PLAYERS[0])}</div>')
    with right:
        html('''<div class="panel" style="height:100%"><div class="eyebrow">Birlikte okunan sinyaller</div><h2>Altı temel metrik</h2>
            <p>Motivasyon, enerji, uyku ve hazırlık olumlu kapasiteyi; stres ve yorgunluk ise takip edilmesi gereken yük sinyallerini gösterir.
            Trendler, tek günlük skorlardan daha değerlidir.</p></div>''')
    st.write("")
    html(f'''<div class="grid-3">
        {_feature("clipboard", "", "Anket analizi", "60 soruluk yapı, altı kategoride tutarlı ve karşılaştırılabilir skorlar oluşturur.")}
        {_feature("image", "cyan", "Görsel analiz", "Isı haritası katmanı, görsel kaydı uzman notu ve seans bağlamıyla zaman çizelgesine taşır.")}
        {_feature("sparkle", "violet", "AI değerlendirme", "Her oyuncu için öncelik, yük yönetimi ve izleme planı başlıklarında öneriler.")}
    </div>''')
    footer()


def show_security_page():
    public_header("security")
    _subhero("Güvenlik ve etik", "Oyuncu verisinde", "sorumlu yaklaşım.",
             "Menteleven, hassas wellbeing verilerini minimum veri, açık izin, rol bazlı erişim ve uzman denetimi ilkeleriyle ele alacak şekilde tasarlanır.")
    st.write("")
    items = [
        ("file", "", "KVKK odaklı izin yönetimi", "Açık aydınlatma, amaç sınırlaması ve gerekli onay akışları esas alınır."),
        ("users", "blue", "Rol bazlı erişim", "Teknik direktör, psikolog, sağlık ekibi ve yöneticiler yalnızca ihtiyaç duyduğu verilere erişir."),
        ("eye", "violet", "Minimum veri", "Amaç için gerekli olmayan veri toplanmaz; yüz tanıma veya kimlik tespiti yapılmaz."),
        ("sparkle", "cyan", "Uzman denetimli AI", "AI çıktıları karar veya teşhis değildir. Son değerlendirme yetkili uzmana aittir."),
        ("database", "amber", "Kayıt ve izlenebilirlik", "Değerlendirme geçmişi ve kullanıcı aksiyonları denetlenebilir şekilde kaydedilir."),
        ("lock", "red", "Güvenli mimari", "Şifreleme, güvenli oturum, yedekleme ve erişim kayıtları mimarinin temel parçalarıdır."),
    ]
    html('<div class="grid-3">' + "".join(_feature(*item) for item in items) + '</div>')
    st.write("")
    html(notice("<b>Önemli sınır:</b> Platform psikolojik veya tıbbi teşhis üretmez. Acil risk veya sağlık şüphesinde kulübün yetkili sağlık ve psikoloji profesyonellerinin süreçleri uygulanmalıdır.", "", "alert"))
    footer()


def show_contact_page():
    public_header("contact")
    _subhero("İletişim", "Kulübünüz için Menteleven'ı", "birlikte değerlendirelim.",
             "Demo, iş birliği veya ürün hakkında bilgi almak için formu doldurun.")
    st.write("")
    intro_col, form_col = st.columns([.85, 1.3], gap="large")
    with intro_col:
        html(f'''<div class="panel"><div class="eyebrow">Kulüpler ve kuruluşlar için</div><h2>Doğru başlangıç noktasını birlikte belirleyelim.</h2>
            <p>Takım yapınız, oyuncu sayınız ve mevcut değerlendirme sürecinize göre en uygun kullanım senaryosunu konuşabiliriz.</p>
            <div style="display:flex;gap:12px;margin-top:20px"><span class="icon-chip">{icon("calendar", 17)}</span><div><b>Demo görüşmesi</b><p>Ürün akışı ve örnek oyuncu analizleri</p></div></div>
            <div style="display:flex;gap:12px;margin-top:14px"><span class="icon-chip blue">{icon("users", 17, tone="blue")}</span><div><b>Kurumsal iş birliği</b><p>Kulüp, akademi ve spor organizasyonları</p></div></div>
        </div>''')
    with form_col:
        with st.form("contact_form", clear_on_submit=True, border=False):
            a, b = st.columns(2)
            name = a.text_input("Ad Soyad *", placeholder="Adınız ve soyadınız")
            organisation = b.text_input("Kulüp / kuruluş *", placeholder="Kurum adı")
            c, d = st.columns(2)
            title = c.text_input("Ünvan *", placeholder="Örn. Teknik Direktör")
            phone = d.text_input("Telefon *", placeholder="+90 5xx xxx xx xx")
            email = st.text_input("Kurumsal e-posta *", placeholder="ad.soyad@kulup.com")
            message = st.text_area("Mesaj *", placeholder="Menteleven ile ilgili ihtiyacınızı kısaca paylaşın.", height=130)
            consent = st.checkbox("KVKK Aydınlatma Metni'ni okudum; iletişim talebim kapsamında kişisel verilerimin işlenmesini kabul ediyorum. *")
            submitted = st.form_submit_button("Mesajı gönder  →", type="primary", width="stretch")
        if submitted:
            missing = not all(v.strip() for v in [name, organisation, title, phone, email, message])
            valid_email = "@" in email and "." in email.split("@")[-1]
            if missing:
                st.error("Lütfen yıldızlı alanların tamamını doldurun.")
            elif not valid_email:
                st.error("Lütfen geçerli bir kurumsal e-posta adresi girin.")
            elif not consent:
                st.error("Formu göndermek için KVKK izin kutucuğunu işaretleyin.")
            else:
                st.success("Mesajınız alındı. Demo sürümünde form gerçek bir e-posta göndermez.")
    footer()

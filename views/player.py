"""Oyuncu profili."""
import streamlit as st

from core.i18n import upper

from core.assets import asset_uri, player_photo
from core.data import METRIC_LABELS, METRICS
from core.insights import build_ai_recommendations
from core.roster import active_roster, get_roster
from core.scoring import BAND_LABELS, STATUS_PENDING, band, concerns, deltas
from core.state import navigate, start_survey
from ui.components import app_header, body_map_svg, delta_badge, html, notice, radar_chart, ring, status_pill, vision_stage, wellbeing_index
from ui.icons import icon
from views.dashboard import team_average

def _fmt_date(iso):
    y, m, d = iso.split("-")
    return f"{d}.{m}.{y}"


def _metric_tiles(player):
    """Değer, bant ve önceki ölçüme göre gerçek değişim."""
    change = deltas(player.get("history"))
    tiles = []
    for key, label, color, higher_is_better in METRICS:
        value = player[key]
        b = band(key, value)
        badge = delta_badge(change[key], higher_is_better) if change else '<span class="delta neutral">İlk ölçüm</span>'
        tiles.append(f'''<div class="metric-tile"><div class="row"><span>{label}</span>{badge}</div>
        <div class="v">{value}</div><div class="track"><i style="width:{value}%;background:{color}"></i></div>
        <span class="band-chip b{b}">{BAND_LABELS[b]}</span></div>''')
    return f'<div class="metric-grid">{"".join(tiles)}</div>'


def _result_summary(player):
    """Anket tamamlandıktan hemen sonra gösterilen özet."""
    status = player["status"]
    tone = {"Dengeli": "good", "Takip Edilmeli": "", "Doğrulama Gerekli": "info"}.get(status, "info")
    flagged = concerns({m: player[m] for m in METRIC_LABELS})
    parts = [f"<b>Anket sonucu kaydedildi · Durum: {status}</b>"]
    if flagged:
        parts.append("Dikkat gerektiren metrikler: " + ", ".join(
            f"{METRIC_LABELS[m]} {player[m]} ({BAND_LABELS[b].lower()})" for m, b in flagged) + ".")
    else:
        parts.append("Tüm metrikler iyi veya nötr bantta.")
    change = deltas(player.get("history"))
    if change:
        moved = sorted(change.items(), key=lambda kv: -abs(kv[1]))[:3]
        parts.append("Önceki ölçüme göre en büyük değişimler: " + ", ".join(f"{METRIC_LABELS[m]} {d:+d}" for m, d in moved) + ".")
    if player.get("reliability") != "iyi":
        parts.append("Yanıt kontrolü: " + " ".join(player.get("reliability_flags", [])))
    return notice("<br>".join(parts), tone, "check" if tone == "good" else "info")


METHOD_TEXT = """
**Ölçek.** Her ifade 1–5 arasında yanıtlanır. Kategori skoru = (ortalama − 1) ÷ 4 × 100, yani 0–100:
hepsi "1" → 0, hepsi "3" (nötr) → 50, hepsi "5" → 100. Olumlu kurulmuş stres ifadesi ("stresimi kontrol edebiliyorum") ters puanlanır.

**Bantlar.** Motivasyon, enerji, uyku, hazırlık: ≥60 iyi · 40–59 nötr · 25–39 dikkat · <25 yüksek risk.
Stres, yorgunluk: ≤40 iyi · 41–60 nötr · 61–75 dikkat · >75 yüksek risk.

**Durum.** En az bir "yüksek risk" veya en az iki "dikkat" → *Takip Edilmeli*. Yanıtların %90'ından fazlası aynı şıksa → *Doğrulama Gerekli*.

**Değişim.** Her metrik oyuncunun bir önceki ölçümüyle karşılaştırılır; 10 puanı aşan kötüleşmeler öneri olarak işaretlenir.

Bu bir tarama ve görüşme başlatma aracıdır; klinik tanı değildir. Sorular henüz bilimsel olarak doğrulanmış bir ölçek değildir.
"""


def _ai_card(player):
    overview, items = build_ai_recommendations(player)
    recs = "".join(
        f'''<div class="rec"><span class="icon-chip {"red" if high else ""}">{icon(icon_name, 17, tone="red" if high else "")}</span>
        <b>{title}<span class="prio {"high" if high else ""}">{upper(prio, "tr")}</span></b><p>{detail}</p></div>'''
        for title, detail, prio, icon_name, high in items
    )
    return f'''<div class="ai-head"><div style="display:flex;gap:12px;align-items:center">
        <span class="icon-chip violet lg">{icon("sparkle", 20, tone="violet")}</span>
        <div><h3>Değerlendirme ve öneriler</h3><p>Skorlar, bantlar ve önceki ölçüme göre değişimden üretilir</p></div></div>
        <span class="ai-badge">KURAL TABANLI</span></div>
        <div class="ai-overview">{overview}</div>
        <div class="rec-stack">{recs}</div>
        <div class="disclaimer">{icon("info", 14, tone="muted")}Öneriler açıklanabilir kurallarla skorlardan üretilir; tanı değildir. Nihai karar uzman ekibindir.</div>'''


def _vision(player):
    load_avg = (player["stress"] + player["fatigue"]) / 2
    level = "Düşük" if load_avg < 45 else "Orta" if load_avg < 65 else "Yüksek"
    spots = [
        (47.5, 25.0, "right", f"Yüz ifadesi · Stres <em>{player['stress']}</em>", "Kaş ve göz çevresi gerginliği", "#FFB547"),
        (48.8, 37.5, "left", "Çene · <em>Orta gerginlik</em>", "Dudaklar gergin, nefes ağızdan", "#FF6B7A"),
        (53.6, 44.0, "right", f"Duruş · Yorgunluk <em>{player['fatigue']}</em>", "Omuzlar öne düşük", "#FF6B7A"),
        (43.0, 57.0, "left", f"Efor · Enerji <em>{player['energy']}</em>", "Toparlanma molası anı", "#5EECFF"),
    ]
    summary = (
        f"Duygusal yük: {level}",
        [("Stres", player["stress"], "#FFB547"), ("Yorgunluk", player["fatigue"], "#FF6B7A"), ("Motivasyon", player["motivation"], "#7CF5C4")],
        "Öz-bildirim ve görsel sinyaller birlikte okunmalıdır.",
    )
    return vision_stage(asset_uri("emotional-heatmap-base.jpg"), asset_uri("holo-player.jpg"), spots, summary,
                        hud_right="ANTRENMAN · BUGÜN 09:30", aspect="1200 / 600", duration=12)


def show_player_profile():
    player = st.session_state.get("selected_player") or get_roster()[0]
    st.session_state.selected_player = player
    app_header("player_profile", back=None)

    head, actions = st.columns([2.2, 1.3], vertical_alignment="center")
    with head:
        age = f'<span>{player["age"]} yaş</span>' if player.get("age") else ""
        history = player.get("history") or []
        last_eval = (f'<span>Son değerlendirme: {_fmt_date(history[-1]["date"])}{" (demo)" if history[-1].get("demo") else ""}</span>'
                     if history else "")
        html(f'''<div class="profile-head" style="margin:18px 0 6px">
            <div class="photo" style="background-image:url('{player_photo(player)}')"></div>
            <div><div class="eyebrow">Oyuncu profili · #{player["number"]}</div><h1>{player["name"]}</h1>
            <div class="meta"><span>{player["position"]}</span><span>Demo FC</span>{age}{last_eval}{status_pill(player)}</div></div>
        </div>''')
    with actions:
        if player.get("status") != STATUS_PENDING:
            html(f'''<div class="profile-head" style="justify-content:flex-end;margin:10px 0 10px"><div class="ringbig">{ring(wellbeing_index(player), size=58, stroke=6)}
                <div><b>Wellbeing endeksi</b><span>6 metriğin bileşik skoru</span></div></div></div>''')
        with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
            pending = player.get("status") == STATUS_PENDING
            if st.button("Görsel analiz", key="upload_match_photo", icon=":material/add_photo_alternate:", type="primary" if pending else "secondary"):
                navigate("visual_upload")
            if st.button("Anket (isteğe bağlı)" if pending else "Yeni değerlendirme", key="new_assessment",
                         type="secondary" if pending else "primary", icon=":material/assignment:"):
                start_survey()
                navigate("survey")

    if player.get("status") == STATUS_PENDING:
        html(notice("Bu oyuncu için henüz anket yok. Hareket ve duruş analizi anketsiz yapılabilir; anket isteğe bağlıdır ve "
                    "doldurulursa wellbeing skorları ile yüz ifadesi karşılaştırması eklenir.", "info", "info"))
        _injury_and_timeline(player)
        return

    if st.session_state.get("survey_result_for") == player["name"]:
        html(_result_summary(player))
        st.session_state.survey_result_for = None
    elif player.get("reliability", "iyi") != "iyi":
        html(notice("<b>Yanıt kontrolü:</b> " + " ".join(player.get("reliability_flags", [])) +
                    " Skorları oyuncuyla birlikte doğrulayın.", "info", "info"))
    st.write("")
    html(_metric_tiles(player))
    with st.expander("Skorlar nasıl hesaplanıyor?", icon=":material/info:"):
        st.markdown(METHOD_TEXT)
    st.write("")

    with st.container(key="card_vision"):
        html('<div class="card-head"><b>Görsel duygusal analiz</b><span>Menteleven Vision</span></div>'
             '<p class="card-sub">Son antrenman görseli · tarama, mesh render ve duygusal yorum (demo)</p>' + _vision(player))
    st.write("")

    radar_col, ai_col = st.columns([1, 1.15], gap="medium")
    with radar_col:
        with st.container(key="card_player_radar"):
            html('<div class="card-head"><b>Wellbeing profili</b><span>Son 7 gün</span></div><p class="card-sub">Oyuncu ve takım ortalaması karşılaştırması</p>')
            radar_chart(player, compare=team_average(active_roster()), height=440, key="player_radar")
    with ai_col:
        with st.container(key="card_ai"):
            html(_ai_card(player))

    _injury_and_timeline(player)


def _injury_and_timeline(player):
    records = player.get("injury_records") or []
    zones = player.get("injury_zones") or []
    if records or zones:
        st.write("")
        with st.container(key="card_injury"):
            m, l = st.columns([1, 1.2], gap="large")
            all_zones = sorted({z for r in records for z in r["regions"]} | set(zones))
            with m:
                html('<div class="card-head"><b>Sakatlık geçmişi</b><span>Vücut haritası</span></div>' + body_map_svg(all_zones))
            with l:
                items = "".join(
                    f'''<div class="injury-item"><span class="icon-chip red">{icon("activity", 16, tone="red")}</span><div><b>{r["type"]}</b> · {r["date"]}<br>
                    {"".join(f'<span class="zone-chip">{z}</span>' for z in r["regions"])}<div class="muted" style="margin-top:6px">{r["note"] or r["summary"] or "Açıklama eklenmedi."}</div></div></div>'''
                    for r in records
                ) or '<div class="empty">Ayrıntılı kayıt eklenmedi.</div>'
                html(f'<div style="height:30px"></div>{items}')

    html('<div class="section-head" style="margin:34px 0 14px"><div class="eyebrow">Hareket ve duruş analizi geçmişi</div><h2 style="font-size:22px;margin:8px 0 4px">Maç ve antrenman zaman çizelgesi</h2></div>')
    visual_records = [r for r in st.session_state.get("visual_records", []) if r.get("player") == player["name"]]
    if visual_records:
        cards = "".join(
            f'''<div class="tl-card"><div class="thumb" style="background-image:url('{r.get("overlay") or r["image"]}')"><span class="tag">{upper(r["type"], "tr")}</span></div>
            <div class="body"><b>{r["date"]} · {r["context"]}</b><span>{r.get("summary", "")}{" · ✓ onaylı" if r.get("verified") else " · onay bekliyor"}<br>{r["note"] or "Uzman notu eklenmedi."}</span></div></div>'''
            for r in reversed(visual_records[-6:])
        )
        html(f'<div class="timeline">{cards}</div>')
    else:
        html(f'''<div class="empty"><span class="icon-chip lg" style="margin:0 auto">{icon("image", 20)}</span>
            <b>Henüz görsel analiz yok</b>Bir maç veya antrenman fotoğrafı yükleyerek hemen analiz başlatın; anket gerekmez.</div>''')

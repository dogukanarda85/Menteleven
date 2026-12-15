"""Oyuncu profili."""
import streamlit as st

from core.assets import asset_uri, player_photo
from core.data import METRICS, PLAYERS
from core.insights import build_ai_recommendations
from core.state import navigate, start_survey
from ui.components import app_header, body_map_svg, delta_badge, html, radar_chart, ring, status_pill, vision_stage, wellbeing_index
from ui.icons import icon
from views.dashboard import team_average

DEMO_DELTAS = {"motivation": 4, "energy": -2, "sleep": -5, "readiness": 1, "stress": -3, "fatigue": 2}


def _metric_tiles(player):
    tiles = []
    for key, label, color, higher_is_better in METRICS:
        value = player[key]
        tiles.append(f'''<div class="metric-tile"><div class="row"><span>{label}</span>{delta_badge(DEMO_DELTAS[key], higher_is_better)}</div>
        <div class="v">{value}</div><div class="track"><i style="width:{value}%;background:{color}"></i></div></div>''')
    return f'<div style="display:grid;grid-template-columns:repeat(6,1fr);gap:12px">{"".join(tiles)}</div>'


def _ai_card(player):
    overview, items = build_ai_recommendations(player)
    recs = "".join(
        f'''<div class="rec"><span class="icon-chip {"red" if high else ""}">{icon(icon_name, 17, tone="red" if high else "")}</span>
        <b>{title}<span class="prio {"high" if high else ""}">{prio.upper()}</span></b><p>{detail}</p></div>'''
        for title, detail, prio, icon_name, high in items
    )
    return f'''<div class="ai-head"><div style="display:flex;gap:12px;align-items:center">
        <span class="icon-chip violet lg">{icon("sparkle", 20, tone="violet")}</span>
        <div><h3>AI destekli değerlendirme</h3><p>Güncel wellbeing verilerine göre aksiyon önerileri</p></div></div>
        <span class="ai-badge">DEMO</span></div>
        <div class="ai-overview">{overview}</div>
        <div class="rec-stack">{recs}</div>
        <div class="disclaimer">{icon("info", 14, tone="muted")}Temsili demo çıktısıdır; teşhis değildir. Nihai karar uzman ekibindir.</div>'''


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
    player = st.session_state.get("selected_player") or dict(PLAYERS[0])
    st.session_state.selected_player = player
    app_header("player_profile", back=None)

    head, actions = st.columns([2.2, 1.3], vertical_alignment="center")
    with head:
        age = f'<span>{player["age"]} yaş</span>' if player.get("age") else ""
        html(f'''<div class="profile-head" style="margin:18px 0 6px">
            <div class="photo" style="background-image:url('{player_photo(player)}')"></div>
            <div><div class="eyebrow">Oyuncu profili · #{player["number"]}</div><h1>{player["name"]}</h1>
            <div class="meta"><span>{player["position"]}</span><span>Demo FC</span>{age}<span>Son değerlendirme: bugün 09:30</span>{status_pill(player)}</div></div>
        </div>''')
    with actions:
        if player.get("status") != "Anket Bekleniyor":
            html(f'''<div class="profile-head" style="justify-content:flex-end;margin:10px 0 10px"><div class="ringbig">{ring(wellbeing_index(player), size=58, stroke=6)}
                <div><b>Wellbeing endeksi</b><span>6 metriğin bileşik skoru</span></div></div></div>''')
        with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
            if st.button("Görsel yükle", key="upload_match_photo", icon=":material/add_photo_alternate:"):
                navigate("visual_upload")
            if st.button("Yeni değerlendirme", key="new_assessment", type="primary", icon=":material/assignment:"):
                start_survey()
                navigate("survey")

    if player.get("status") == "Anket Bekleniyor":
        st.info("Bu oyuncu için henüz anket tamamlanmadı. Profili doldurmak için “Yeni değerlendirme” ile başlayın.")
        return

    st.write("")
    html(_metric_tiles(player))
    st.write("")

    with st.container(key="card_vision"):
        html('<div class="card-head"><b>Görsel duygusal analiz</b><span>Menteleven Vision</span></div>'
             '<p class="card-sub">Son antrenman görseli · tarama, mesh render ve duygusal yorum (demo)</p>' + _vision(player))
    st.write("")

    radar_col, ai_col = st.columns([1, 1.15], gap="medium")
    with radar_col:
        with st.container(key="card_player_radar"):
            html('<div class="card-head"><b>Wellbeing profili</b><span>Son 7 gün</span></div><p class="card-sub">Oyuncu ve takım ortalaması karşılaştırması</p>')
            radar_chart(player, compare=team_average(PLAYERS), height=440, key="player_radar")
    with ai_col:
        with st.container(key="card_ai"):
            html(_ai_card(player))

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

    html('<div class="section-head" style="margin:34px 0 14px"><div class="eyebrow">Görsel analiz geçmişi</div><h2 style="font-size:22px;margin:8px 0 4px">Maç ve antrenman zaman çizelgesi</h2></div>')
    visual_records = [r for r in st.session_state.get("visual_records", []) if r.get("player") == player["name"]]
    if visual_records:
        cards = "".join(
            f'''<div class="tl-card"><div class="thumb" style="background-image:url('{r["image"]}')"><span class="tag">{r["type"].upper()}</span></div>
            <div class="body"><b>{r["date"]} · {r["context"]}</b><span>Duygusal yük {r["load"]} · Hazırlık {r["readiness"]}<br>{r["note"] or "Uzman notu eklenmedi."}</span></div></div>'''
            for r in reversed(visual_records[-6:])
        )
        html(f'<div class="timeline">{cards}</div>')
    else:
        html(f'''<div class="empty"><span class="icon-chip lg" style="margin:0 auto">{icon("image", 20)}</span>
            <b>Henüz görsel eklenmedi</b>İlk görsel değerlendirmeyi başlatmak için “Görsel yükle” butonunu kullanın.</div>''')

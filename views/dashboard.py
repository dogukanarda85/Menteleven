"""Takım paneli (giriş sonrası ana ekran)."""
from datetime import date, timedelta

import streamlit as st

from core.i18n import upper

from core.assets import player_photo
from core.data import METRIC_LABELS, METRICS, TEAM_TREND
from core.roster import active_roster, previous_scores
from core.scoring import STATUS_VERIFY, STATUS_WATCH, classify, concerns
from core.state import navigate, select_player
from ui.components import (
    app_header, html, kpi_card, metric_bars, page_title, player_avatar, radar_chart, ring,
    sparkline, status_pill, today_label, trend_chart, wellbeing_index,
)


def team_average(players):
    return {key: round(sum(p[key] for p in players) / len(players)) for key, _, _, _ in METRICS}


def _main_issue(player):
    """Puanlama modelindeki en ciddi iki sorun (bant sırasına göre)."""
    if player["status"] == STATUS_VERIFY:
        return "Yanıtlar tutarsız · doğrulanmalı"
    flagged = concerns({m: player[m] for m in METRIC_LABELS})
    return " · ".join(f"{METRIC_LABELS[m]} {player[m]}" for m, _ in flagged[:2]) or "Hafif sapma"


def _open(player):
    select_player(player)
    navigate("player_profile")


def _list_view(players):
    head = st.columns([2.3, 1.1, 3.2, 1.2, 1.1], gap="medium")
    for col, text in zip(head, ["Oyuncu", "Endeks", "Metrikler", "Durum", ""]):
        col.caption(upper(text, "tr"))
    for i, player in enumerate(players):
        with st.container(key=f"prow_{i}_{player['name'].replace(' ', '_')}"):
            info, idx, bars, status, action = st.columns([2.3, 1.1, 3.2, 1.2, 1.1], vertical_alignment="center", gap="medium")
            with info:
                html(f'''<div class="prow"><span class="no">{player["number"]}</span>{player_avatar(player)}
                    <div><b>{player["name"]}</b><span>{player["position"]}</span></div></div>''')
            with idx:
                html(f'<div class="prow"><div class="ringwrap">{ring(wellbeing_index(player))}<small>Wellbeing<br>endeksi</small></div></div>')
            with bars:
                html(f'<div style="display:grid;grid-template-columns:1fr 1fr;column-gap:22px">'
                     f'<div>{metric_bars(player, ["motivation", "energy", "sleep"])}</div>'
                     f'<div>{metric_bars(player, ["readiness", "stress", "fatigue"])}</div></div>')
            with status:
                html(status_pill(player))
            with action:
                if st.button("Profili aç", key=f"open_{i}_{player['name']}", width="stretch"):
                    _open(player)


def _card_view(players):
    cols = st.columns(4, gap="medium")
    for i, player in enumerate(players):
        with cols[i % 4]:
            with st.container(key=f"pcard_{i}_{player['name'].replace(' ', '_')}"):
                html(f'''<div class="pc-top" style="background-image:url('{player_photo(player)}')">
                    <span class="no">{player["number"]}</span><span class="st">{status_pill(player)}</span>
                    <div class="nm"><b>{player["name"]}</b><span>{player["position"]}</span></div>
                    <span class="rg">{ring(wellbeing_index(player), size=44)}</span></div>
                    <div class="pc-body">{metric_bars(player, ["motivation", "energy", "stress", "fatigue"])}</div>''')
                if st.button("Profili aç  →", key=f"copen_{i}_{player['name']}", width="stretch"):
                    _open(player)


def show_dashboard():
    app_header("dashboard")
    roster = active_roster()
    avg = team_average(roster)
    watch = [p for p in roster if p["status"] in (STATUS_WATCH, STATUS_VERIFY)]
    # Önceki ölçüme göre gerçek değişim (önceki ölçümü olan oyuncular üzerinden)
    with_prev = [(p, previous_scores(p)) for p in roster if previous_scores(p)]
    prev_avg = ({m: round(sum(ps[m] for _, ps in with_prev) / len(with_prev)) for m, _, _, _ in METRICS} if with_prev else None)
    now_avg_same = ({m: round(sum(p[m] for p, _ in with_prev) / len(with_prev)) for m, _, _, _ in METRICS} if with_prev else None)
    prev_watch = sum(1 for _, ps in with_prev if classify(ps) == STATUS_WATCH)
    d = (lambda m: now_avg_same[m] - prev_avg[m]) if with_prev else (lambda m: None)

    head, actions = st.columns([1.3, 1], vertical_alignment="bottom")
    with head:
        page_title(f"Demo FC · A Takım · {today_label()}", "Günaydın, Murat 👋", "Son oyuncu değerlendirmesi bugün 09:30'da tamamlandı.")
    with actions:
        with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
            if st.button("Görsel analiz", key="quick_visual_cta", icon=":material/add_photo_alternate:"):
                navigate("visual_upload")
            if st.button("+ Yeni oyuncu", key="new_player_cta", type="primary"):
                navigate("new_player")
        f1, f2 = st.columns([1.2, 1], vertical_alignment="bottom")
        with f1:
            st.date_input("Tarih aralığı", value=(date.today() - timedelta(days=7), date.today()), format="DD.MM.YYYY")
        with f2:
            status_filter = st.selectbox("Durum", ["Tüm oyuncular", "Dengeli", "Takip Edilmeli", "Doğrulama Gerekli"])

    team_index = round(sum(wellbeing_index(p) for p in roster) / len(roster))
    prev_index = (round(sum(wellbeing_index({**p, **ps}) for p, ps in with_prev) / len(with_prev)) if with_prev else None)
    idx_delta = (round(sum(wellbeing_index(p) for p, _ in with_prev) / len(with_prev)) - prev_index) if with_prev else None
    # Demo trend çizgisi bugünkü gerçek ortalamada biter
    trend = {k: v for k, v in TEAM_TREND.items()}
    for m in ("motivation", "energy", "sleep"):
        shift = avg[m] - TEAM_TREND[m][-1]
        trend[m] = [v + shift for v in TEAM_TREND[m]]
    html(f'''<div class="grid-4" style="margin-top:6px">
        {kpi_card("Takım wellbeing endeksi", team_index, "heart", "", delta=idx_delta, sub="önceki ölçüme göre", suffix="/100", spark=sparkline([v - (trend["motivation"][-1] - team_index) for v in trend["motivation"]]))}
        {kpi_card("Takım motivasyonu", avg["motivation"], "zap", "", delta=d("motivation"), sub="önceki ölçüme göre", suffix="/100", spark=sparkline(trend["motivation"]))}
        {kpi_card("Ortalama enerji", avg["energy"], "activity", "blue", delta=d("energy"), sub="önceki ölçüme göre", suffix="/100", spark=sparkline(trend["energy"], "#3B82F6"))}
        {kpi_card("Takip / doğrulama", len(watch), "alert", "amber", delta=(len(watch) - prev_watch) if with_prev else None, higher_is_better=False, sub=f"/ {len(roster)} oyuncu")}
    </div>''')
    st.write("")

    left, right = st.columns([1.55, 1], gap="medium")
    with left:
        with st.container(key="card_trend"):
            html('<div class="card-head"><b>Son 7 günlük takım trendi</b><span>Demo trend · bugün gerçek ortalama</span></div>')
            trend_chart(trend, height=330, key="team_trend")
    with right:
        with st.container(key="card_priorities"):
            html('<div class="card-head"><b>Bugünün öncelikleri</b><span>Takip listesi</span></div>'
                 '<p class="card-sub">Takım ortalamasından belirgin sapma gösteren oyuncular</p>')
            items = "".join(
                f'''<div class="prio-item">{player_avatar(p)}<div><b>{p["name"]}</b><span>{_main_issue(p)}</span></div>
                <span class="tagx">{"DOĞRULA" if p["status"] == STATUS_VERIFY else "TAKİP"}</span></div>''' for p in watch
            ) or '<div class="empty">Bugün takip gerektiren oyuncu yok.</div>'
            html(f'<div class="prio-list">{items}</div>')
            radar_chart({**avg, "name": "Takım"}, height=210, key="team_radar")

    title_col, view_col = st.columns([3, 1], vertical_alignment="bottom")
    with title_col:
        html('<div class="section-head" style="margin:30px 0 4px"><h2 style="font-size:22px;margin:0">Oyuncular</h2><p>Detaylı wellbeing profilini açmak için bir oyuncu seçin.</p></div>')
    with view_col:
        with st.container(horizontal=True, horizontal_alignment="right"):
            view = st.segmented_control("Görünüm", ["Kartlar", "Liste"], default="Kartlar", key="roster_view", label_visibility="collapsed")
    players = roster if status_filter == "Tüm oyuncular" else [p for p in roster if p["status"] == status_filter]
    if not players:
        html('<div class="empty"><b>Bu filtrede oyuncu yok</b>Farklı bir durum seçmeyi deneyin.</div>')
    elif view == "Liste":
        _list_view(players)
    else:
        _card_view(players)
    st.caption("Bu sonuçlar psikolojik veya tıbbi teşhis değildir; uzman karar sürecini destekler.")

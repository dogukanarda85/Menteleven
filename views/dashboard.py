"""Takım paneli (giriş sonrası ana ekran)."""
from datetime import date, timedelta

import streamlit as st

from core.assets import player_photo
from core.data import METRICS, PLAYERS, TEAM_TREND
from core.state import navigate, select_player
from ui.components import (
    app_header, html, kpi_card, metric_bars, page_title, player_avatar, radar_chart, ring,
    sparkline, status_pill, today_label, trend_chart, wellbeing_index,
)


def team_average(players):
    return {key: round(sum(p[key] for p in players) / len(players)) for key, _, _, _ in METRICS}


def _main_issue(player):
    issues = []
    if player["stress"] >= 60:
        issues.append(f"Stres {player['stress']}")
    if player["fatigue"] >= 65:
        issues.append(f"Yorgunluk {player['fatigue']}")
    if player["sleep"] < 65:
        issues.append(f"Uyku {player['sleep']}")
    return " · ".join(issues[:2]) or "Hafif sapma"


def _open(player):
    select_player(player)
    navigate("player_profile")


def _list_view(players):
    head = st.columns([2.3, 1.1, 3.2, 1.2, 1.1], gap="medium")
    for col, text in zip(head, ["Oyuncu", "Endeks", "Metrikler", "Durum", ""]):
        col.caption(text.upper())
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
    roster = PLAYERS + [p for p in st.session_state.get("custom_players", []) if p.get("status") != "Anket Bekleniyor"]
    avg = team_average(roster)
    watch = [p for p in roster if p["status"] == "Takip Edilmeli"]

    head, filters = st.columns([1.5, 1.6], vertical_alignment="bottom")
    with head:
        page_title(f"Demo FC · A Takım · {today_label()}", "Günaydın, Murat 👋", "Son oyuncu değerlendirmesi bugün 09:30'da tamamlandı.")
    with filters:
        f1, f2, f3 = st.columns([1.35, 1, 1.05], vertical_alignment="bottom")
        with f1:
            st.date_input("Tarih aralığı", value=(date.today() - timedelta(days=7), date.today()), format="DD.MM.YYYY")
        with f2:
            status_filter = st.selectbox("Durum", ["Tüm oyuncular", "Dengeli", "Takip Edilmeli"])
        with f3:
            if st.button("+ Yeni oyuncu", key="new_player_cta", type="primary", width="stretch"):
                navigate("new_player")

    team_index = round(sum(wellbeing_index(p) for p in roster) / len(roster))
    html(f'''<div class="grid-4" style="margin-top:6px">
        {kpi_card("Takım wellbeing endeksi", team_index, "heart", "", delta=3, sub="geçen haftaya göre", suffix="/100", spark=sparkline([66, 67, 66, 68, 69, 70, team_index]))}
        {kpi_card("Takım motivasyonu", avg["motivation"], "zap", "", delta=4, sub="geçen haftaya göre", suffix="/100", spark=sparkline(TEAM_TREND["motivation"]))}
        {kpi_card("Ortalama enerji", avg["energy"], "activity", "blue", delta=-2, sub="geçen haftaya göre", suffix="/100", spark=sparkline(TEAM_TREND["energy"], "#3B82F6"))}
        {kpi_card("Takip edilmeli", len(watch), "alert", "amber", delta=1, higher_is_better=False, sub=f"/ {len(roster) + 19} oyuncu")}
    </div>''')
    st.write("")

    left, right = st.columns([1.55, 1], gap="medium")
    with left:
        with st.container(key="card_trend"):
            html('<div class="card-head"><b>Son 7 günlük takım trendi</b><span>Takım ortalaması</span></div>')
            trend_chart(TEAM_TREND, height=330, key="team_trend")
    with right:
        with st.container(key="card_priorities"):
            html('<div class="card-head"><b>Bugünün öncelikleri</b><span>Takip listesi</span></div>'
                 '<p class="card-sub">Takım ortalamasından belirgin sapma gösteren oyuncular</p>')
            items = "".join(
                f'''<div class="prio-item">{player_avatar(p)}<div><b>{p["name"]}</b><span>{_main_issue(p)}</span></div>
                <span class="tagx">TAKİP</span></div>''' for p in watch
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

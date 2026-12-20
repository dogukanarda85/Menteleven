"""Tekrar kullanılan arayüz bileşenleri: başlıklar, kartlar, grafikler, vücut haritası."""
import textwrap
from datetime import date
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from core.assets import asset_uri, player_photo
from core.data import METRIC_COLORS, METRIC_LABELS, METRICS
from core.i18n import LANGUAGES, current_lang, set_lang, t
from core.state import set_page
from ui.flags import flag_css
from ui.icons import icon, svg_img

CSS_PATH = Path(__file__).resolve().parent / "theme.css"
CHART_CONFIG = {"displayModeBar": False, "responsive": True}
FONT = "Inter, system-ui, sans-serif"
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def html(content):
    from core.i18n import current_lang
    lang = current_lang()
    st.html(f'<div lang="{lang}" style="display:contents">' + textwrap.dedent(content) + "</div>")


@st.cache_data(show_spinner=False)
def _theme_css(mtime: float, logo_uri: str):
    # mtime önbellek anahtarıdır: theme.css güncellenince yeniden okunur.
    return CSS_PATH.read_text(encoding="utf-8").replace("__LOGO__", logo_uri) + "\n" + flag_css()


def load_css():
    st.html(f"<style>{_theme_css(CSS_PATH.stat().st_mtime, asset_uri('menteleven-logo-dark.svg'))}</style>")


def today_label():
    today = date.today()
    return f"{today.day} {MONTHS[today.month - 1]} {today.year}"


# ------------------------------------------------------------------ başlıklar
NAV_ROUTES = [
    ("product", "nav.product"),
    ("how_it_works", "nav.how"),
    ("analyses", "nav.analyses"),
    ("security", "nav.security"),
    ("contact", "nav.contact"),
]


def brand(key):
    st.button("Menteleven", key=f"brand_{key}", help=t("nav.home"), on_click=set_page, args=("landing",))


def language_picker(ctx):
    """Bayraklı dil seçici (popover). Bayraklar CSS ile: [class*=st-key-lp_xx_] ve [class*=st-key-lo_xx_]."""
    current = current_lang()
    short = next(s for c, s, _ in LANGUAGES if c == current)
    with st.container(key=f"lp_{current}_{ctx}", width="content"):
        with st.popover(short):
            for code, abbr, name in LANGUAGES:
                prefix = "loactive" if code == current else "lo"
                with st.container(key=f"{prefix}_{code}_{ctx}"):
                    st.button(f"{abbr} · {name}", key=f"lang_{code}_{ctx}", type="tertiary",
                              width="stretch", on_click=set_lang, args=(code,))


def public_header(active="landing"):
    # Masaüstü: esnek tek satır (sabit sütun oranı yok, uzun dillerde de kırılmaz)
    with st.container(key=f"bar_public_{active}", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        brand(f"public_{active}")
        with st.container(key=f"navgroup_{active}", horizontal=True, gap="small", width="content", vertical_alignment="center"):
            for route, key in NAV_ROUTES:
                prefix = "navactive" if route == active else "nav"
                with st.container(key=f"{prefix}_{route}_{active}", width="content"):
                    st.button(t(key), key=f"btn_{route}_{active}", type="tertiary", on_click=set_page, args=(route,))
        with st.container(key=f"ctagroup_{active}", horizontal=True, gap="small", width="content", vertical_alignment="center"):
            language_picker(f"d{active}")
            st.button(t("nav.login"), key=f"login_{active}", on_click=set_page, args=("demo_login",))
            st.button(t("nav.demo"), key=f"signup_{active}", type="primary", on_click=set_page, args=("register",))
    # Mobil: logo + dil + hamburger
    with st.container(key=f"mbar_public_{active}", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        brand(f"m_{active}")
        with st.container(horizontal=True, gap="small", width="content", vertical_alignment="center"):
            language_picker(f"m{active}")
            with st.container(key=f"mmenu_{active}", width="content"):
                with st.popover(t("nav.menu"), icon=":material/menu:"):
                    for route, key in [("landing", "nav.home")] + NAV_ROUTES:
                        prefix = "navactive" if route == active else "nav"
                        with st.container(key=f"{prefix}_m_{route}_{active}"):
                            st.button(t(key), key=f"mbtn_{route}_{active}", type="tertiary", width="stretch",
                                      on_click=set_page, args=(route,))
                    st.divider()
                    st.button(t("nav.login"), key=f"mlogin_{active}", width="stretch", on_click=set_page, args=("demo_login",))
                    st.button(t("nav.demo"), key=f"msignup_{active}", type="primary", width="stretch",
                              on_click=set_page, args=("register",))


def app_header(section, back=None):
    """Giriş sonrası üst çubuk. back = (etiket, sayfa)"""
    labels = t("app.nav")
    items = [("dashboard", labels[0]), ("new_player", labels[1])]
    user = f'''<div><b>Murat Demir</b><span>{t("app.role")}</span></div>'''
    with st.container(key=f"bar_app_{section}", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        brand(f"app_{section}")
        with st.container(key=f"appnavgroup_{section}", horizontal=True, gap="small", width="content", vertical_alignment="center"):
            for route, label in items:
                prefix = "navactive" if route == section else "nav"
                with st.container(key=f"{prefix}_app_{route}_{section}", width="content"):
                    st.button(label, key=f"appnav_{route}_{section}", type="tertiary", on_click=set_page, args=(route,))
            if back and back[1] != "dashboard":
                with st.container(key=f"nav_app_back_{section}", width="content"):
                    st.button(f"← {back[0]}", key=f"appback_{section}", type="tertiary", on_click=set_page, args=(back[1],))
        with st.container(key=f"appusergroup_{section}", horizontal=True, gap="small", width="content", vertical_alignment="center"):
            html(f'<div class="userchip">{user}<div class="av">MD</div></div>')
            language_picker(f"app{section}")
            st.button(t("app.logout"), key=f"logout_{section}", type="tertiary", on_click=set_page, args=("landing",))
    # Mobil
    with st.container(key=f"mbar_app_{section}", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        brand(f"mapp_{section}")
        with st.container(horizontal=True, gap="small", width="content", vertical_alignment="center"):
            language_picker(f"mapp{section}")
            with st.container(key=f"mmenu_app_{section}", width="content"):
                with st.popover(t("app.menu"), icon=":material/menu:"):
                    html(f'''<div class="userchip" style="justify-content:flex-start;margin-bottom:6px"><div class="av">MD</div>{user}</div>''')
                    for route, label in items:
                        prefix = "navactive" if route == section else "nav"
                        with st.container(key=f"{prefix}_mapp_{route}_{section}"):
                            st.button(label, key=f"mappnav_{route}_{section}", type="tertiary", width="stretch",
                                      on_click=set_page, args=(route,))
                    if back and back[1] != "dashboard":
                        st.button(f"← {back[0]}", key=f"mappback_{section}", type="tertiary", width="stretch",
                                  on_click=set_page, args=(back[1],))
                    st.divider()
                    st.button(t("app.logout"), key=f"mlogout_{section}", width="stretch", on_click=set_page, args=("landing",))


def page_title(eyebrow, title, subtitle=""):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    html(f'<div class="page-title"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1>{sub}</div>')


def section_head(eyebrow, title, copy="", center=False):
    cls = "section-head center" if center else "section-head"
    copy_html = f"<p>{copy}</p>" if copy else ""
    html(f'<div class="{cls}"><div class="eyebrow">{eyebrow}</div><h2>{title}</h2>{copy_html}</div>')


def footer():
    html(f'''<div class="footer"><span>{t("footer.left", year=date.today().year)}</span>
    <span>{t("footer.right")}</span></div>''')


# ------------------------------------------------------------------ küçük parçalar
def metric_bars(player, keys=None, labels=None):
    """labels: METRICS sırasıyla 6 etiket (çeviri için); verilmezse Türkçe."""
    rows = []
    for i, (key, label, color, _) in enumerate(METRICS):
        if keys and key not in keys:
            continue
        label = labels[i] if labels else label
        value = player[key]
        rows.append(f'<div class="mbar"><span>{label}</span><div class="track"><i style="width:{value}%;background:{color}"></i></div><b>{value}</b></div>')
    return "".join(rows)


def status_pill(player):
    status = player.get("status", "Dengeli")
    cls = {"Dengeli": "good", "Takip Edilmeli": "watch", "Doğrulama Gerekli": "verify"}.get(status, "wait")
    return f'<span class="status {cls}">{status}</span>'


def delta_badge(delta, higher_is_better=True):
    if delta == 0:
        return '<span class="delta neutral">0</span>'
    good = (delta > 0) == higher_is_better
    arrow = "↑" if delta > 0 else "↓"
    return f'<span class="delta {"up" if good else "down"}">{arrow} {abs(delta)}</span>'


def kpi_card(label, value, icon_name, tone="", delta=None, higher_is_better=True, sub="", suffix="", spark=""):
    delta_html = delta_badge(delta, higher_is_better) if delta is not None else ""
    suffix_html = f"<small> {suffix}</small>" if suffix else ""
    return f'''<div class="kpi"><div class="top"><span class="label">{label}</span><span class="icon-chip {tone}">{icon(icon_name, 17, tone=tone)}</span></div>
    <div class="kpi-mid"><div class="value">{value}{suffix_html}</div>{spark}</div><div>{delta_html}<span class="sub">{sub}</span></div></div>'''


def notice(text, tone="", icon_name="info"):
    return f'<div class="notice {tone}">{icon(icon_name, 17, tone={"": "warn"}.get(tone, tone))}<div>{text}</div></div>'


def player_avatar(player, size_class="ph"):
    return f'<div class="{size_class}" style="background-image:url(\'{player_photo(player)}\')"></div>'


# ------------------------------------------------------------------ grafikler
def _base_layout(fig, height):
    fig.update_layout(
        height=height, margin=dict(l=10, r=10, t=10, b=10),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color="#64748B", size=12), showlegend=False,
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor="#E3E8EF", font=dict(family=FONT, color="#0F1B2D")),
    )
    return fig


def radar_chart(player, compare=None, height=330, key=None):
    labels = [label for _, label, _, _ in METRICS]
    values = [player[key_] for key_, _, _, _ in METRICS]
    fig = go.Figure()
    if compare:
        comp_values = [compare[key_] for key_, _, _, _ in METRICS]
        fig.add_trace(go.Scatterpolar(
            r=comp_values + comp_values[:1], theta=labels + labels[:1], name="Takım ort.",
            line=dict(color="#94A3B8", width=1.5, dash="dot"), fill="none",
            hovertemplate="%{theta}: %{r}<extra>Takım ort.</extra>",
        ))
    fig.add_trace(go.Scatterpolar(
        r=values + values[:1], theta=labels + labels[:1], name=player.get("name", "Oyuncu"),
        line=dict(color="#0E9F7E", width=2.5), fill="toself", fillcolor="rgba(14,159,126,.14)",
        marker=dict(size=6, color="#0E9F7E"), hovertemplate="%{theta}: <b>%{r}</b><extra></extra>",
    ))
    fig.update_layout(polar=dict(
        bgcolor="rgba(0,0,0,0)",
        radialaxis=dict(range=[0, 100], tickvals=[25, 50, 75, 100], showticklabels=False, gridcolor="#E3E8EF", linecolor="rgba(0,0,0,0)"),
        angularaxis=dict(gridcolor="#E3E8EF", linecolor="#E3E8EF", tickfont=dict(size=12, color="#334155")),
    ))
    _base_layout(fig, height)
    fig.update_layout(margin=dict(l=50, r=50, t=24, b=24))
    if compare:
        fig.update_layout(showlegend=True, legend=dict(orientation="h", y=-0.08, x=0.5, xanchor="center", font=dict(size=12)))
    st.plotly_chart(fig, config=CHART_CONFIG, width="stretch", key=key)


def trend_chart(trend, height=300, key=None):
    fig = go.Figure()
    for metric in ("motivation", "energy", "sleep"):
        color = METRIC_COLORS[metric]
        fig.add_trace(go.Scatter(
            x=trend["days"], y=trend[metric], name=METRIC_LABELS[metric], mode="lines+markers",
            line=dict(color=color, width=2.5, shape="spline", smoothing=.6),
            marker=dict(size=6, color="#FFFFFF", line=dict(color=color, width=2)),
            hovertemplate="%{x}: <b>%{y}</b><extra>" + METRIC_LABELS[metric] + "</extra>",
        ))
    _base_layout(fig, height)
    fig.update_layout(
        showlegend=True, legend=dict(orientation="h", y=1.12, x=0, font=dict(size=12, color="#334155")),
        xaxis=dict(showgrid=False, linecolor="#E3E8EF", tickfont=dict(color="#64748B")),
        yaxis=dict(range=[50, 100], gridcolor="#EEF2F6", zeroline=False, tickfont=dict(color="#94A3B8")),
        hovermode="x unified", margin=dict(l=10, r=10, t=36, b=10),
    )
    st.plotly_chart(fig, config=CHART_CONFIG, width="stretch", key=key)


# ------------------------------------------------------------------ vücut haritası
# 3D mesh vücut haritası üzerindeki bölge konumları (% olarak: sol, üst).
# MakeHuman CC0 modelinin eklem noktalarından hesaplanmıştır (tools/body_model/).
# Ön görünümde oyuncunun sağı izleyicinin solundadır; arka görünümde sağdadır.
ZONE_POSITIONS = {
    "Sağ omuz": (17.5, 21.8),
    "Sağ üst kol": (12.8, 27.5),
    "Sağ dirsek": (9.2, 32.2),
    "Sağ ön kol / bilek": (5.4, 36.3),
    "Sağ kalça / kasık": (20.2, 49.0),
    "Sağ uyluk / adduktor": (20.6, 54.1),
    "Sağ diz": (19.1, 64.6),
    "Sağ baldır": (17.6, 72.7),
    "Sağ ayak bileği": (16.8, 87.7),
    "Sağ ayak / parmak": (17.8, 91.1),
    "Sağ hamstring": (79.9, 53.3),
    "Sağ aşil": (83.2, 86.5),
    "Sol omuz": (32.5, 21.8),
    "Sol üst kol": (37.2, 27.5),
    "Sol dirsek": (40.8, 32.2),
    "Sol ön kol / bilek": (44.6, 36.3),
    "Sol kalça / kasık": (29.8, 49.0),
    "Sol uyluk / adduktor": (29.4, 54.1),
    "Sol diz": (30.9, 64.6),
    "Sol baldır": (32.4, 72.7),
    "Sol ayak bileği": (33.2, 87.7),
    "Sol ayak / parmak": (32.2, 91.1),
    "Sol hamstring": (70.1, 53.3),
    "Sol aşil": (66.8, 86.5),
    "Baş / Yüz": (25.0, 11.1),
    "Boyun": (25.0, 19.1),
    "Göğüs / Kaburga": (24.5, 26.5),
    "Karın": (24.2, 38.0),
    "Sırt": (76.2, 25.3),
    "Bel": (76.3, 39.0),
}


def body_map_svg(selected_zones, compact=False):
    """Ön/arka 3D mesh vücut haritası ve seçili sakatlık bölgeleri."""
    markers = []
    for i, zone in enumerate(selected_zones):
        if zone not in ZONE_POSITIONS:
            continue
        x, y = ZONE_POSITIONS[zone]
        side = "l" if x < 25 or 50 <= x < 75 else "r"
        if side == "l" and (x < 20 or 50 <= x < 70):   # sol kenara çok yakın: etiketi sağa aç
            side = "r"
        elif side == "r" and (44 < x < 50 or x > 80):  # sağ kenara çok yakın: etiketi sola aç
            side = "l"
        label = "" if compact else f'<span class="bm-label {side}">{zone}</span>'
        markers.append(f'<span class="bm-dot" style="left:{x}%;top:{y}%;--d:{i * .15:.2f}s" title="{zone}"><i></i>{label}</span>')
    return f'''<div class="bodymap-mesh {"compact" if compact else ""}">
        <div class="bm-img" style="--bm:url('{asset_uri("body-map-mesh.jpg")}')">{"".join(markers)}</div>
        <div class="bm-caption"><span>ÖN · Sağ ← → Sol</span><span>ARKA · Sol ← → Sağ</span></div>
    </div>'''


# ------------------------------------------------------------------ Menteleven Vision
def vision_stage(photo_uri, holo_uri, hotspots, summary=None, hud_right="", static=False, duration=11, aspect="1400 / 788", holo_class="", extra_class="", texts=None):
    """Fotoğraf üzerinde tarama → hologram mesh → duygusal yorum animasyonu.

    hotspots: [(sol %, üst %, "left"/"right", başlık, alt metin, renk)]
    summary: (başlık, [(etiket, değer, renk)], açıklama)
    texts: (taranıyor, tamamlandı, yorum etiketi) — çeviri için; verilmezse Türkçe
    """
    scanning, done, reading = texts or ("TARANIYOR…", "ANALİZ TAMAMLANDI", "DUYGUSAL YORUM")
    spots = "".join(
        f'<div class="hs {side}" style="left:{x}%;top:{y}%;--c:{color};--d:{i * .28:.2f}s"><i></i>'
        f'<div class="hl"><b>{title}</b><span>{sub}</span></div></div>'
        for i, (x, y, side, title, sub, color) in enumerate(hotspots)
    )
    summary_html = ""
    if summary:
        heading, rows, text = summary
        bars = "".join(
            f'<div class="r"><span>{label}</span><div class="bar"><i style="--w:{value}%;background:{color}"></i></div><b>{value}</b></div>'
            for label, value, color in rows
        )
        summary_html = f'<div class="v-summary"><div class="t">{reading}</div><div class="h">{heading}</div>{bars}<p>{text}</p></div>'
    return f'''<div class="vision {"static" if static else ""} {extra_class}" style="--dur:{duration}s;aspect-ratio:{aspect}">
        <div class="v-photo" style="background-image:url('{photo_uri}')"></div>
        <div class="v-holo {holo_class}" style="background-image:url('{holo_uri}')"></div>
        <div class="v-tint"></div><div class="v-scan"></div>
        <div class="v-corner a"></div><div class="v-corner b"></div><div class="v-corner c"></div><div class="v-corner d"></div>
        <div class="v-hud tl"><span class="v-rec"></span><span class="v-brand">MENTELEVEN VISION</span>
            <span class="chip"><span class="s1">{scanning}</span><span class="s2">{done}</span></span></div>
        <div class="v-hud tr">{hud_right}</div>
        {spots}{summary_html}
    </div>'''


def wellbeing_index(player):
    keys = ["motivation", "energy", "sleep", "readiness"]
    values = [player[k] for k in keys] + [100 - player["stress"], 100 - player["fatigue"]]
    return round(sum(values) / len(values))


def ring(value, size=46, stroke=5, color=None, label=True):
    """Dairesel ilerleme göstergesi (SVG, CSS arka planı olarak)."""
    color = color or ("#0E9F7E" if value >= 65 else "#D98A0B" if value >= 50 else "#E5484D")
    r = (size - stroke) / 2
    circ = 2 * 3.14159 * r
    dash = circ * value / 100
    text = (f'<text x="50%" y="50%" dominant-baseline="central" text-anchor="middle" font-family="Inter, Arial, sans-serif" '
            f'font-size="{size * .3:.0f}" font-weight="700" fill="#0F1B2D">{value}</text>') if label else ""
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 {size} {size}">'
           f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="#EEF2F6" stroke-width="{stroke}"/>'
           f'<circle cx="{size/2}" cy="{size/2}" r="{r}" fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
           f'stroke-dasharray="{dash:.1f} {circ:.1f}" transform="rotate(-90 {size/2} {size/2})"/>{text}</svg>')
    return svg_img(svg, size, size, alt=f"{value}/100")


def sparkline(values, color="#0E9F7E", width=96, height=30):
    lo, hi = min(values), max(values)
    span = (hi - lo) or 1
    pts = [(i * (width - 4) / (len(values) - 1) + 2, height - 3 - (v - lo) / span * (height - 6)) for i, v in enumerate(values)]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    area = f"2,{height} " + line + f" {width - 2},{height}"
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">'
           f'<polygon points="{area}" fill="{color}" fill-opacity=".12"/>'
           f'<polyline points="{line}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
           f'<circle cx="{pts[-1][0]:.1f}" cy="{pts[-1][1]:.1f}" r="2.6" fill="{color}"/></svg>')
    return svg_img(svg, width, height)


def body_turntable(legend="Sakatlık kaydı"):
    """Ana sayfa: dönen 3D mesh model + yanıp sönen sakatlık işaretleri.

    Sprite ve ikon yörüngeleri (theme.css içindeki tt-z* keyframes) tools/body_model/turntable.py ile üretilir.
    Sprite 12x6 ızgaradır (çok geniş tek şerit Safari'de sorun çıkarabildiği için).
    """
    icons = "".join(f'<span class="tt-ico tt-z{i}" title="{name}"><i>+</i></span>'
                    for i, name in enumerate(["Sağ diz", "Sol hamstring", "Sağ omuz", "Bel"]))
    return f'''<div class="turntable"><div class="tt-strip" style="background-image:url('{asset_uri("body-turntable.jpg")}')"></div>
        {icons}<span class="tt-hud">3D · 360°</span><span class="tt-legend"><b></b>{legend}</span></div>'''

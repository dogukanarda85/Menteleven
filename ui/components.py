"""Tekrar kullanılan arayüz bileşenleri: başlıklar, kartlar, grafikler, vücut haritası."""
import textwrap
from datetime import date
from pathlib import Path

import plotly.graph_objects as go
import streamlit as st

from core.assets import asset_uri, player_photo
from core.data import BACK_ZONE_TERMS, INJURY_ZONES, METRIC_COLORS, METRIC_LABELS, METRICS
from core.state import set_page
from ui.icons import icon, svg_img

CSS_PATH = Path(__file__).resolve().parent / "theme.css"
CHART_CONFIG = {"displayModeBar": False, "responsive": True}
FONT = "Inter, system-ui, sans-serif"
MONTHS = ["Ocak", "Şubat", "Mart", "Nisan", "Mayıs", "Haziran", "Temmuz", "Ağustos", "Eylül", "Ekim", "Kasım", "Aralık"]


def html(content):
    st.html(textwrap.dedent(content))


@st.cache_data(show_spinner=False)
def _theme_css():
    return CSS_PATH.read_text(encoding="utf-8").replace("__LOGO__", asset_uri("menteleven-logo-dark.svg"))


def load_css():
    st.html(f"<style>{_theme_css()}</style>")


def today_label():
    today = date.today()
    return f"{today.day} {MONTHS[today.month - 1]} {today.year}"


# ------------------------------------------------------------------ başlıklar
NAV_ITEMS = [
    ("product", "Ürün"),
    ("how_it_works", "Nasıl Çalışır?"),
    ("analyses", "Analizler"),
    ("security", "Güvenlik"),
    ("contact", "İletişim"),
]


def brand(key):
    st.button("Menteleven", key=f"brand_{key}", help="Ana sayfa", on_click=set_page, args=("landing",))


def public_header(active="landing"):
    with st.container(key=f"bar_public_{active}"):
        logo_col, nav_col, cta_col = st.columns([1.2, 3.6, 1.9], vertical_alignment="center")
        with logo_col:
            brand(f"public_{active}")
        with nav_col:
            with st.container(horizontal=True, horizontal_alignment="center", gap="small"):
                for route, label in NAV_ITEMS:
                    prefix = "navactive" if route == active else "nav"
                    with st.container(key=f"{prefix}_{route}_{active}", width="content"):
                        st.button(label, key=f"btn_{route}_{active}", type="tertiary", on_click=set_page, args=(route,))
        with cta_col:
            with st.container(horizontal=True, horizontal_alignment="right", gap="small"):
                st.button("Giriş Yap", key=f"login_{active}", on_click=set_page, args=("demo_login",))
                st.button("Demoyu Başlat", key=f"signup_{active}", type="primary", on_click=set_page, args=("demo_login",))


def app_header(section, back=None):
    """Giriş sonrası üst çubuk. back = (etiket, sayfa)"""
    with st.container(key=f"bar_app_{section}"):
        logo_col, nav_col, user_col = st.columns([1.2, 3.2, 2.3], vertical_alignment="center")
        with logo_col:
            brand(f"app_{section}")
        with nav_col:
            with st.container(horizontal=True, gap="small"):
                items = [("dashboard", "Takım Paneli"), ("new_player", "Yeni Oyuncu")]
                for route, label in items:
                    prefix = "navactive" if route == section else "nav"
                    with st.container(key=f"{prefix}_app_{route}_{section}", width="content"):
                        st.button(label, key=f"appnav_{route}_{section}", type="tertiary", on_click=set_page, args=(route,))
                if back and back[1] != "dashboard":
                    with st.container(key=f"nav_app_back_{section}", width="content"):
                        st.button(f"← {back[0]}", key=f"appback_{section}", type="tertiary", on_click=set_page, args=(back[1],))
        with user_col:
            chip, out = st.columns([3, 1.1], vertical_alignment="center")
            with chip:
                html('''<div class="userchip"><div><b>Murat Demir</b><span>Teknik Direktör · Demo FC</span></div><div class="av">MD</div></div>''')
            with out:
                st.button("Çıkış", key=f"logout_{section}", type="tertiary", on_click=set_page, args=("landing",))


def page_title(eyebrow, title, subtitle=""):
    sub = f"<p>{subtitle}</p>" if subtitle else ""
    html(f'<div class="page-title"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1>{sub}</div>')


def section_head(eyebrow, title, copy="", center=False):
    cls = "section-head center" if center else "section-head"
    copy_html = f"<p>{copy}</p>" if copy else ""
    html(f'<div class="{cls}"><div class="eyebrow">{eyebrow}</div><h2>{title}</h2>{copy_html}</div>')


def footer():
    html(f'''<div class="footer"><span>© {date.today().year} Menteleven · Futbol kulüpleri için oyuncu wellbeing platformu</span>
    <span>Demo sürümü · Psikolojik veya tıbbi teşhis değildir</span></div>''')


# ------------------------------------------------------------------ küçük parçalar
def metric_bars(player, keys=None):
    rows = []
    for key, label, color, _ in METRICS:
        if keys and key not in keys:
            continue
        value = player[key]
        rows.append(f'<div class="mbar"><span>{label}</span><div class="track"><i style="width:{value}%;background:{color}"></i></div><b>{value}</b></div>')
    return "".join(rows)


def status_pill(player):
    status = player.get("status", "Dengeli")
    cls = {"Dengeli": "good", "Takip Edilmeli": "watch"}.get(status, "wait")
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
K = 56  # piksel / model birimi
TOP = 16


def _pt(cx, x, z, mirror):
    return cx + (-x if mirror else x) * K, TOP + (4.2 - z) * K


def _figure(cx, mirror):
    """Kapsül şekillerden oluşan sade, cinsiyetsiz silüet."""
    p = lambda x, z: _pt(cx, x, z, mirror)
    limbs = []
    for side in (1, -1):
        arm = [p(side * .74, 2.88), p(side * 1.14, 1.72), p(side * 1.32, 1.0), p(side * 1.38, .70)]
        leg = [p(side * .40, 1.0), p(side * .46, -.68), p(side * .47, -2.12)]
        limbs.append((arm[:3], 18))
        limbs.append((arm[2:], 13))
        limbs.append((leg[:2], 27))
        limbs.append((leg[1:], 20))
        fx, fy = p(side * .50, -2.36)
        limbs.append(([(fx - 7, fy), (fx + 7, fy)], 15))
    torso_pts = [(.80, 2.98), (.62, 2.10), (.56, 1.55), (.66, 1.02), (-.66, 1.02), (-.56, 1.55), (-.62, 2.10), (-.80, 2.98)]
    torso = " ".join(f"{p(x, z)[0]:.1f},{p(x, z)[1]:.1f}" for x, z in torso_pts)
    hx, hy = p(0, 3.80)
    nx1, ny1 = p(0, 3.42)
    nx2, ny2 = p(0, 2.98)

    def strokes(width_extra, color):
        out = []
        for pts, w in limbs:
            d = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
            out.append(f'<polyline points="{d}" fill="none" stroke="{color}" stroke-width="{w + width_extra}" stroke-linecap="round" stroke-linejoin="round"/>')
        out.append(f'<line x1="{nx1:.1f}" y1="{ny1:.1f}" x2="{nx2:.1f}" y2="{ny2:.1f}" stroke="{color}" stroke-width="{15 + width_extra}" stroke-linecap="round"/>')
        out.append(f'<polygon points="{torso}" fill="{color}" stroke="{color}" stroke-width="{18 + width_extra}" stroke-linejoin="round"/>')
        out.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="{20 + width_extra / 2}" fill="{color}"/>')
        return "".join(out)

    return strokes(3, "#CBD5E1") + strokes(0, "#E9EEF4")


def body_map_svg(selected_zones):
    front_cx, back_cx = 118, 338
    markers = []
    for zone in selected_zones:
        x, _, z = INJURY_ZONES[zone]
        is_back = any(term in zone.lower() for term in BACK_ZONE_TERMS)
        # Ön görünümde oyuncunun sağı izleyicinin solundadır (klinik konvansiyon).
        mx, my = _pt(back_cx if is_back else front_cx, x, z, mirror=not is_back)
        markers.append(
            f'<g><circle cx="{mx:.1f}" cy="{my:.1f}" r="13" fill="rgba(229,72,77,.16)"/>'
            f'<circle cx="{mx:.1f}" cy="{my:.1f}" r="6" fill="#E5484D" stroke="#fff" stroke-width="2"/></g>'
        )
    label_y = TOP + 6.75 * K + 22
    height = label_y + 14
    svg = f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 456 {height:.0f}">
        {_figure(front_cx, mirror=True)}{_figure(back_cx, mirror=False)}
        <line x1="228" y1="20" x2="228" y2="{label_y - 18:.0f}" stroke="#E3E8EF" stroke-dasharray="4 5"/>
        <g font-family="Inter, Arial, sans-serif" font-size="11" font-weight="600" fill="#94A3B8" text-anchor="middle">
            <text x="{front_cx}" y="{label_y:.0f}">ÖN</text><text x="{back_cx}" y="{label_y:.0f}">ARKA</text>
            <text x="{front_cx - 92}" y="{TOP + 10}">Sağ</text><text x="{front_cx + 92}" y="{TOP + 10}">Sol</text>
            <text x="{back_cx - 92}" y="{TOP + 10}">Sol</text><text x="{back_cx + 92}" y="{TOP + 10}">Sağ</text>
        </g>
        {"".join(markers)}
    </svg>'''
    return f'<div class="bodymap">{svg_img(svg, cls="bodymap-img", alt="Ön ve arka vücut haritası")}</div>'


# ------------------------------------------------------------------ Menteleven Vision
def vision_stage(photo_uri, holo_uri, hotspots, summary=None, hud_right="", static=False, duration=11, aspect="1400 / 788", holo_class="", extra_class=""):
    """Fotoğraf üzerinde tarama → hologram mesh → duygusal yorum animasyonu.

    hotspots: [(sol %, üst %, "left"/"right", başlık, alt metin, renk)]
    summary: (başlık, [(etiket, değer, renk)], açıklama)
    """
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
        summary_html = f'<div class="v-summary"><div class="t">DUYGUSAL YORUM</div><div class="h">{heading}</div>{bars}<p>{text}</p></div>'
    return f'''<div class="vision {"static" if static else ""} {extra_class}" style="--dur:{duration}s;aspect-ratio:{aspect}">
        <div class="v-photo" style="background-image:url('{photo_uri}')"></div>
        <div class="v-holo {holo_class}" style="background-image:url('{holo_uri}')"></div>
        <div class="v-tint"></div><div class="v-scan"></div>
        <div class="v-corner a"></div><div class="v-corner b"></div><div class="v-corner c"></div><div class="v-corner d"></div>
        <div class="v-hud tl"><span class="v-rec"></span>MENTELEVEN VISION
            <span class="chip"><span class="s1">TARANIYOR…</span><span class="s2">ANALİZ TAMAMLANDI</span></span></div>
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

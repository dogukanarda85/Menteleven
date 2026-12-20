"""Herkese açık sayfalar: ana sayfa, ürün, nasıl çalışır, analizler, güvenlik, iletişim.

Tüm metinler core/locales.py içindedir; t(anahtar) seçili dildeki karşılığını döndürür.
"""
import streamlit as st

from core.assets import asset_uri
from core.data import PLAYERS
from core.i18n import t
from core.state import set_page
from ui.components import body_turntable, footer, html, metric_bars, notice, public_header, section_head, vision_stage
from ui.icons import icon


def _check(text):
    return f'<span>{icon("check", 16, 2.5)}{text}</span>'


def _feature(icon_name, tone, title, copy, tag=""):
    tag_html = f'<span class="tag">{tag}</span>' if tag else ""
    return f'''<div class="feature">{tag_html}<span class="icon-chip lg {tone}">{icon(icon_name, 20, tone=tone)}</span>
    <h3>{title}</h3><p>{copy}</p></div>'''


def _subhero(key):
    eyebrow, title, accent, copy = t(key)
    html(f'''<div class="subhero"><span class="pill"><span class="dot"></span>{eyebrow}</span>
    <h1>{title} <span class="accent">{accent}</span></h1><p>{copy}</p></div>''')


def _steps(items, line=False):
    cls = "grid-4 steps-line" if line else "grid-4"
    return f'<div class="{cls}">' + "".join(
        f'<div class="step"><div class="num">{i}</div><h3>{title}</h3><p>{copy}</p></div>'
        for i, (title, copy) in enumerate(items, 1)
    ) + '</div>'


# ------------------------------------------------------------------ ana sayfa
# (sol %, üst %, etiket yönü, renk) — metinler locales: hero.hotspots
HERO_SPOTS = [
    (48.9, 17.0, "left", "#5EECFF"),
    (52.6, 20.5, "right", "#FFB547"),
    (47.4, 34.5, "left", "#FF6B7A"),
    (57.4, 49.0, "right", "#7CF5C4"),
    (45.6, 79.5, "left", "#5EECFF"),
]
HERO_VALUES = [(72, "#FFB547"), (84, "#5EECFF"), (66, "#7CF5C4")]


def _bento():
    holo = asset_uri("holo-player-crop.jpg")
    v_title, v_text = t("bento.vision")
    inj_title, inj_text = t("bento.injury")
    team_title, team_text = t("bento.team")
    ai_title, ai_text = t("bento.ai")
    rec_title, rec_prio = t("bento.ai_rec")
    eth_title, eth_text = t("bento.ethics")
    kpis = t("bento.team_kpis")
    tags = "".join(f"<span>{tag}</span>" for tag in t("bento.vision_tags"))
    ethics = "".join(f"<li>{icon('check', 15, 2.5)}{item}</li>" for item in t("bento.ethics_items"))
    return f'''<div class="bento">
        <div class="b-card b-wide dark" style="--img:url('{holo}')">
            <div class="b-copy"><span class="pill dark"><span class="dot"></span>Menteleven Vision</span>
            <h3>{v_title}</h3><p>{v_text}</p><div class="b-tags">{tags}</div></div>
        </div>
        <div class="b-card b-injury">
            <div class="b-head"><span class="icon-chip red">{icon("user", 18, tone="red")}</span><h3>{inj_title}</h3></div>
            <p>{inj_text}</p>
            {body_turntable(t("bento.tt_legend"))}
        </div>
        <div class="b-card">
            <span class="icon-chip lg">{icon("activity", 20)}</span>
            <h3>{team_title}</h3><p>{team_text}</p>
            <div class="b-kpis"><div><b>82</b><span>{kpis[0]}</span></div><div><b>76</b><span>{kpis[1]}</span></div><div><b>2</b><span>{kpis[2]}</span></div></div>
        </div>
        <div class="b-card">
            <span class="icon-chip lg violet">{icon("sparkle", 20, tone="violet")}</span>
            <h3>{ai_title}</h3><p>{ai_text}</p>
            <div class="b-rec"><b>{rec_title}</b><span class="prio">{rec_prio}</span></div>
        </div>
        <div class="b-card">
            <span class="icon-chip lg amber">{icon("shield", 20, tone="amber")}</span>
            <h3>{eth_title}</h3><p>{eth_text}</p>
            <ul class="b-list">{ethics}</ul>
        </div>
    </div>'''


def _pricing():
    from core.i18n import current_lang
    from core.pricing import PLANS, money, per_athlete, per_month, yearly_saving

    lang = current_lang()
    section_head(*t("sec.pricing"), center=True)
    labels = t("pricing.billing")
    _, mid, _ = st.columns([1, 1.15, 1])
    with mid, st.container(key="billing_toggle", horizontal=True, horizontal_alignment="center"):
        choice = st.segmented_control("billing", labels, default=labels[1], key=f"billing_{lang}", label_visibility="collapsed")
    billing = "monthly" if choice == labels[0] else "yearly"

    band = "".join(f'<div><span class="icon-chip {tone}">{icon(ic, 16, tone=tone)}</span><div><b>{a}</b><span>{b}</span></div></div>'
                   for (a, b), (ic, tone) in zip(t("pricing.band"), [("calendar", ""), ("users", "blue"), ("zap", "amber")]))
    html(f'<div class="pricing-band">{band}</div>')

    with st.container(key="planrow"):
        cols = st.columns(4, gap="small")
        for col, plan, (name, sub, desc, items, cta) in zip(cols, PLANS, t("pricing.plans")):
            with col, st.container(key=f"{'planpro' if plan['dark'] else 'plan'}_{plan['key']}"):
                if plan["monthly"] is None:
                    price = (f'<div class="amount quote">{t("pricing.quote")}</div>'
                             f'<div class="billed">{t("pricing.custom")}</div><div class="athlete" style="margin-top:6px">{desc}</div>')
                else:
                    amount = money(per_month(plan, billing), lang)
                    if billing == "yearly":
                        billed = (f'<div class="billed">{t("pricing.billed_yearly", amount=money(plan["yearly"], lang))}</div>'
                                  f'<div class="saving">{t("pricing.saving", amount=money(yearly_saving(plan), lang))}</div>')
                    else:
                        billed = (f'<div class="billed">{t("pricing.billed_monthly")}</div>'
                                  f'<div class="saving muted-saving">{t("pricing.saving_hint", amount=money(yearly_saving(plan), lang))}</div>')
                    athlete = t("pricing.athlete", amount=money(per_athlete(plan, billing), lang))
                    price = f'<div class="amount">{amount}<small>{t("pricing.per")}</small></div>{billed}<div class="athlete">{athlete}</div>'
                lis = "".join(f"<li>{icon('check', 15, 2.5)}{item}</li>" for item in items)
                name_lang = ' lang="en"' if plan.get("brand") else ""  # marka adı Türkçe büyük harf kuralına girmez
                html(f'<div class="plan-body"><div class="plan-name"{name_lang}>{name}</div><div class="plan-sub">{sub}</div>{price}<ul>{lis}</ul></div>')
                target = "contact" if plan["monthly"] is None else "register"
                st.button(cta, key=f"pcta_{plan['key']}", type="secondary" if plan["dark"] else "primary",
                          width="stretch", on_click=set_page, args=(target,))
    html(f'<p class="pricing-foot">{t("pricing.footnote")}</p>')


def show_landing_page():
    public_header("landing")

    html(f'''<div class="hero center">
        <span class="pill fade-up"><span class="dot"></span>{t("hero.pill")}</span>
        <h1 class="fade-up d1">{t("hero.h1")}</h1>
        <p class="lead fade-up d2">{t("hero.lead")}</p>
    </div>''')
    with st.container(horizontal=True, horizontal_alignment="center", gap="small", key="hero_ctas"):
        st.button(t("hero.cta_demo"), key="hero_demo", type="primary", on_click=set_page, args=("demo_login",))
        st.button(t("hero.cta_how"), key="hero_how", on_click=set_page, args=("how_it_works",))
    html(f'<div class="checks center fade-up d3">{"".join(_check(c) for c in t("hero.checks"))}</div>')

    spots = [(x, y, side, title, sub, color)
             for (x, y, side, color), (title, sub) in zip(HERO_SPOTS, t("hero.hotspots"))]
    rows = [(label, value, color) for label, (value, color) in zip(t("hero.summary_rows"), HERO_VALUES)]
    summary = (t("hero.summary_title"), rows, t("hero.summary_text"))
    html('<div class="stage-wrap fade-up d3">' + vision_stage(
        asset_uri("hero-footballer.jpg"), asset_uri("holo-duel.jpg"), spots, summary,
        hud_right=t("hero.hud"), texts=(t("vision.scanning"), t("vision.done"), t("vision.label")),
    ) + f'<div class="stage-caption">{t("hero.caption")}</div></div>')

    html('<div class="stat-strip value-strip">' + "".join(
        f'<div><span class="icon-chip {tone}">{icon(ic, 18, tone=tone)}</span><b>{title}</b><span>{text}</span></div>'
        for ic, tone, title, text in t("stats")) + '</div>')

    section_head(*t("sec.features"), center=True)
    html(_bento())

    section_head(*t("sec.steps"), center=True)
    html(_steps(t("steps"), line=True))

    _pricing()

    st.write("")
    cta_title, cta_text = t("cta")
    with st.container(key="cta_band"):
        text_col, btn_col = st.columns([3, 1.1], vertical_alignment="center")
        with text_col:
            html(f'<div class="cta-copy"><h3>{cta_title}</h3><p>{cta_text}</p></div>')
        with btn_col:
            st.button(t("cta.contact"), key="cta_contact", type="primary", width="stretch", on_click=set_page, args=("contact",))
            st.button(t("cta.demo"), key="cta_demo", width="stretch", on_click=set_page, args=("demo_login",))

    band_title, band_text = t("band")
    html(f'''<div class="band"><span class="icon-chip lg">{icon("shield", 22)}</span><div>
        <h3>{band_title}</h3><p>{band_text}</p></div></div>''')
    footer()


# ------------------------------------------------------------------ alt sayfalar
PRODUCT_ICONS = [("users", ""), ("trending_up", "blue"), ("sparkle", "violet"), ("image", "cyan"), ("user", "red"), ("heart", "amber")]
ANALYSIS_ICONS = [("clipboard", ""), ("image", "cyan"), ("sparkle", "violet")]
SECURITY_ICONS = [("file", ""), ("users", "blue"), ("eye", "violet"), ("sparkle", "cyan"), ("database", "amber"), ("lock", "red")]


def show_product_page():
    public_header("product")
    _subhero("product.hero")
    st.write("")
    cards = "".join(_feature(ic, tone, title, copy, f"{i:02d}")
                    for i, ((ic, tone), (title, copy)) in enumerate(zip(PRODUCT_ICONS, t("product.features")), 1))
    html(f'<div class="grid-3">{cards}</div>')
    footer()


def show_how_it_works_page():
    public_header("how_it_works")
    _subhero("how.hero")
    st.write("")
    html(_steps(t("how.steps")))
    st.write("")
    trend_eyebrow, trend_title, trend_items = t("how.trend")
    player_eyebrow, player_title, player_text = t("how.player")
    items = "".join(f"<li>{item}</li>" for item in trend_items)
    html(f'''<div class="grid-2">
        <div class="panel"><div class="eyebrow">{trend_eyebrow}</div><h2>{trend_title}</h2><ul>{items}</ul></div>
        <div class="panel"><div class="eyebrow">{player_eyebrow}</div><h2>{player_title}</h2><p>{player_text}</p></div>
    </div>''')
    footer()


def show_analyses_page():
    public_header("analyses")
    _subhero("analyses.hero")
    st.write("")
    left, right = st.columns([1, 1], gap="medium")
    with left:
        html(f'''<div class="panel"><div class="eyebrow">{t("analyses.sample")}</div><h2>{PLAYERS[0]["name"]}</h2>
            {metric_bars(PLAYERS[0], labels=t("metrics"))}</div>''')
    with right:
        eyebrow, title, text = t("analyses.signals")
        html(f'<div class="panel" style="height:100%"><div class="eyebrow">{eyebrow}</div><h2>{title}</h2><p>{text}</p></div>')
    st.write("")
    cards = "".join(_feature(ic, tone, title, copy) for (ic, tone), (title, copy) in zip(ANALYSIS_ICONS, t("analyses.features")))
    html(f'<div class="grid-3">{cards}</div>')
    footer()


def show_security_page():
    public_header("security")
    _subhero("security.hero")
    st.write("")
    cards = "".join(_feature(ic, tone, title, copy) for (ic, tone), (title, copy) in zip(SECURITY_ICONS, t("security.items")))
    html(f'<div class="grid-3">{cards}</div>')
    st.write("")
    html(notice(t("security.notice"), "", "alert"))
    footer()


def show_contact_page():
    public_header("contact")
    _subhero("contact.hero")
    st.write("")
    intro_col, form_col = st.columns([.85, 1.3], gap="large")
    with intro_col:
        eyebrow, title, text = t("contact.panel")
        (i1_title, i1_text), (i2_title, i2_text) = t("contact.items")
        html(f'''<div class="panel"><div class="eyebrow">{eyebrow}</div><h2>{title}</h2><p>{text}</p>
            <div style="display:flex;gap:12px;margin-top:20px"><span class="icon-chip">{icon("calendar", 17)}</span><div><b>{i1_title}</b><p>{i1_text}</p></div></div>
            <div style="display:flex;gap:12px;margin-top:14px"><span class="icon-chip blue">{icon("users", 17, tone="blue")}</span><div><b>{i2_title}</b><p>{i2_text}</p></div></div>
        </div>''')
    with form_col:
        with st.form("contact_form", clear_on_submit=True, border=False, enter_to_submit=False):
            a, b = st.columns(2)
            name = a.text_input(t("form.name")[0], placeholder=t("form.name")[1], autocomplete="off")
            organisation = b.text_input(t("form.org")[0], placeholder=t("form.org")[1], autocomplete="off")
            c, d = st.columns(2)
            title = c.text_input(t("form.title")[0], placeholder=t("form.title")[1], autocomplete="off")
            phone = d.text_input(t("form.phone")[0], placeholder=t("form.phone")[1], autocomplete="off")
            email = st.text_input(t("form.email")[0], placeholder=t("form.email")[1], autocomplete="off")
            message = st.text_area(t("form.message")[0], placeholder=t("form.message")[1], height=130)
            consent = st.checkbox(t("form.consent"))
            submitted = st.form_submit_button(t("form.submit"), type="primary", width="stretch")
        if submitted:
            missing = not all(v.strip() for v in [name, organisation, title, phone, email, message])
            valid_email = "@" in email and "." in email.split("@")[-1]
            if missing:
                st.error(t("form.err_missing"))
            elif not valid_email:
                st.error(t("form.err_email"))
            elif not consent:
                st.error(t("form.err_consent"))
            else:
                st.success(t("form.success"))
    footer()

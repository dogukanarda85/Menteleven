"""Demo giriş ekranı."""
import streamlit as st

from core.assets import asset_uri
from core.i18n import t
from core.state import navigate, set_page
from ui.components import brand, html, language_picker


def _login(email="admin@demofc.com"):
    st.session_state.admin_email = email or "admin@demofc.com"
    navigate("dashboard")


def show_demo_login():
    with st.container(key="bar_login", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        brand("login")
        with st.container(horizontal=True, gap="small", width="content", vertical_alignment="center"):
            language_picker("login")
            st.button(t("login.back"), key="login_back", type="tertiary", on_click=set_page, args=("landing",))

    st.write("")
    quote, quote_by = t("login.quote")
    eyebrow, title, subtitle = t("login.head")
    image_col, form_col = st.columns([1.05, 1], gap="large")
    with image_col:
        html(f'''<div class="auth-side" style="background-image:url('{asset_uri("emotional-heatmap-base.jpg")}')">
            <div class="quote"><p>{quote}</p><span>{quote_by}</span></div></div>''')
    with form_col:
        html(f'''<div class="page-title" style="margin-top:36px"><div class="eyebrow">{eyebrow}</div>
            <h1>{title}</h1><p>{subtitle}</p></div>''')
        email = st.text_input(t("login.email"), placeholder="admin@demofc.com", autocomplete="off")
        st.text_input(t("login.password"), type="password", placeholder="••••••••", autocomplete="off")
        kvkk_ok = st.checkbox(t("login.consent"), key="kvkk_consent")
        if st.button(t("login.submit"), key="form_login", type="primary", width="stretch", disabled=not kvkk_ok):
            _login(email)
        html(f'<div class="divider">{t("login.or")}</div>')
        g, a = st.columns(2)
        with g:
            if st.button(t("login.google"), key="google_login", width="stretch", disabled=not kvkk_ok):
                _login()
        with a:
            if st.button(t("login.apple"), key="apple_login", width="stretch", disabled=not kvkk_ok):
                _login()
        if st.button(t("login.forgot"), key="forgot_password", type="tertiary"):
            st.info(t("login.forgot_info"))
        st.caption(t("login.caption"))

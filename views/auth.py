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
        with st.container(horizontal=True, gap="small", vertical_alignment="center", key="loginswitch"):
            html(f'<div class="auth-switch" style="margin:0">{t("reg.no_account")}</div>')
            st.button(t("reg.signup"), key="login_to_register", type="tertiary", on_click=set_page, args=("register",))


def _auth_bar(key):
    with st.container(key=f"bar_{key}", horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
        brand(key)
        with st.container(horizontal=True, gap="small", width="content", vertical_alignment="center"):
            language_picker(key)
            st.button(t("reg.back"), key=f"{key}_back", type="tertiary", on_click=set_page, args=("landing",))


def show_register():
    _auth_bar("register")
    st.write("")
    eyebrow, title, subtitle = t("reg.head")
    side_title, perks = t("reg.side")
    image_col, form_col = st.columns([.9, 1.1], gap="large")
    with image_col:
        items = "".join(f"<li>{p}</li>" for p in perks)
        html(f'''<div class="auth-side" style="background-image:url('{asset_uri("hero-footballer.jpg")}');min-height:900px">
            <div class="perks"><b>{side_title}</b><ul>{items}</ul></div></div>''')
    with form_col:
        html(f'<div class="page-title" style="margin-top:12px"><div class="eyebrow">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>')
        done = st.session_state.get("registered")
        if done:
            st.success(t("reg.success", **done))
            if st.button(t("reg.go"), key="reg_go", type="primary", width="stretch"):
                st.session_state.admin_email = done["email"]
                st.session_state.registered = None
                navigate("dashboard")
            return

        req = lambda k: f'{t(k)[0]} *'  # noqa: E731
        with st.form("register_form", border=False, enter_to_submit=False):
            a, b = st.columns(2)
            first = a.text_input(req("reg.first"), placeholder=t("reg.first")[1], autocomplete="off")
            last = b.text_input(req("reg.last"), placeholder=t("reg.last")[1], autocomplete="off")
            c, d = st.columns(2)
            email = c.text_input(req("reg.email"), placeholder=t("reg.email")[1], autocomplete="off")
            phone = d.text_input(req("reg.phone"), placeholder=t("reg.phone")[1], autocomplete="off")
            club = st.text_input(req("reg.club"), placeholder=t("reg.club")[1], autocomplete="off")
            e, f = st.columns(2)
            position = e.selectbox(req("reg.position"), t("reg.positions"), index=None, placeholder=t("reg.position")[1])
            team = f.selectbox(t("reg.team")[0], t("reg.teams"), index=None, placeholder=t("reg.team")[1])
            g, h = st.columns(2)
            pw = g.text_input(req("reg.password"), type="password", placeholder=t("reg.password")[1], autocomplete="new-password")
            pw2 = h.text_input(req("reg.password2"), type="password", placeholder=t("reg.password2")[1], autocomplete="new-password")
            st.text_area(t("reg.message")[0], placeholder=t("reg.message")[1], height=90)
            consent = st.checkbox(t("reg.consent") + " *")
            st.checkbox(t("reg.news"))
            submitted = st.form_submit_button(t("reg.submit"), type="primary", width="stretch")
        if submitted:
            if not all(v.strip() for v in (first, last, email, phone, club)) or not position:
                st.error(t("reg.err_missing"))
            elif "@" not in email or "." not in email.split("@")[-1]:
                st.error(t("reg.err_email"))
            elif len(pw) < 8 or pw != pw2:
                st.error(t("reg.err_pw"))
            elif not consent:
                st.error(t("reg.err_consent"))
            else:
                st.session_state.registered = {"name": first.strip(), "club": club.strip(), "email": email.strip(),
                                               "position": position, "team": team}
                st.rerun()
        with st.container(horizontal=True, gap="small", vertical_alignment="center", key="regswitch"):
            html(f'<div class="auth-switch" style="margin:0">{t("reg.have")}</div>')
            st.button(t("reg.login"), key="reg_to_login", type="tertiary", on_click=set_page, args=("demo_login",))

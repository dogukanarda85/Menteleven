"""Demo giriş ekranı."""
import streamlit as st

from core.assets import asset_uri
from core.state import navigate, set_page
from ui.components import brand, html


def _login(email="admin@demofc.com"):
    st.session_state.admin_email = email or "admin@demofc.com"
    navigate("dashboard")


def show_demo_login():
    with st.container(key="bar_login"):
        left, right = st.columns([4, 1], vertical_alignment="center")
        with left:
            brand("login")
        with right:
            with st.container(horizontal=True, horizontal_alignment="right"):
                st.button("← Siteye dön", key="login_back", type="tertiary", on_click=set_page, args=("landing",))

    st.write("")
    image_col, form_col = st.columns([1.05, 1], gap="large")
    with image_col:
        html(f'''<div class="auth-side" style="background-image:url('{asset_uri("emotional-heatmap-base.jpg")}')">
            <div class="quote"><p>“Oyuncunun ne hissettiğini bilmek, sahada ne yapacağını anlamanın ilk adımı.”</p>
            <span>Menteleven · Oyuncu wellbeing platformu</span></div></div>''')
    with form_col:
        html('''<div class="page-title" style="margin-top:36px"><div class="eyebrow">Kulüp hesabı</div>
            <h1>Tekrar hoş geldiniz</h1><p>Takımınızın wellbeing kontrol merkezine güvenli şekilde erişin.</p></div>''')
        email = st.text_input("E-posta adresi", placeholder="admin@demofc.com")
        st.text_input("Şifre", type="password", placeholder="••••••••")
        kvkk_ok = st.checkbox(
            "KVKK Aydınlatma Metni'ni okudum ve kabul ediyorum.",
            key="kvkk_consent",
        )
        if st.button("Giriş yap", key="form_login", type="primary", width="stretch", disabled=not kvkk_ok):
            _login(email)
        html('<div class="divider">VEYA</div>')
        g, a = st.columns(2)
        with g:
            if st.button("Google ile devam et", key="google_login", width="stretch", disabled=not kvkk_ok):
                _login()
        with a:
            if st.button("Apple ile devam et", key="apple_login", width="stretch", disabled=not kvkk_ok):
                _login()
        f1, f2 = st.columns([1, 1])
        with f1:
            if st.button("Şifremi unuttum", key="forgot_password", type="tertiary"):
                st.info("Demo sürümünde şifre yenileme bağlantısı gönderilmez.")
        st.caption("Demo için alanları boş bırakıp yalnızca KVKK kutucuğunu işaretleyerek giriş yapabilirsiniz.")

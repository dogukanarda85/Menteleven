"""Sayfa yönlendirme ve oturum durumu yardımcıları."""
import streamlit as st

from core.locales import LOCALES

PUBLIC_ROUTES = {"landing", "product", "how_it_works", "analyses", "security", "contact", "register"}


def init_state():
    if "page" not in st.session_state:
        st.session_state.page = "landing"
    query_page = st.query_params.get("page")
    if query_page in PUBLIC_ROUTES:
        st.session_state.page = query_page
    query_lang = st.query_params.get("lang")
    if query_lang in LOCALES:
        st.session_state.lang = query_lang
    st.session_state.setdefault("visual_records", [])
    st.session_state.setdefault("injury_records", [])


def set_page(page):
    """Buton callback'i: sayfa yeniden çizilmeden önce çalışır."""
    lang = st.session_state.get("lang")
    st.query_params.clear()
    if lang and lang != "tr":
        st.query_params["lang"] = lang  # dil seçimi sayfa geçişlerinde korunur
    st.session_state.page = page


def navigate(page):
    set_page(page)
    st.rerun()


def select_player(player):
    # Kadrodaki kaydın kendisi (kopya değil): anket sonucu tüm ekranlara yansır
    st.session_state.selected_player = player


def start_survey():
    st.session_state.survey_step = 0
    st.session_state.survey_answers = {}
    for key in [k for k in st.session_state.keys() if str(k).startswith("survey_q_")]:
        del st.session_state[key]

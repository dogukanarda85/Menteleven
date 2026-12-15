"""Sayfa yönlendirme ve oturum durumu yardımcıları."""
import streamlit as st

PUBLIC_ROUTES = {"landing", "product", "how_it_works", "analyses", "security", "contact"}


def init_state():
    if "page" not in st.session_state:
        st.session_state.page = "landing"
    query_page = st.query_params.get("page")
    if query_page in PUBLIC_ROUTES:
        st.session_state.page = query_page
    st.session_state.setdefault("visual_records", [])
    st.session_state.setdefault("injury_records", [])


def set_page(page):
    """Buton callback'i: sayfa yeniden çizilmeden önce çalışır."""
    st.query_params.clear()
    st.session_state.page = page


def navigate(page):
    set_page(page)
    st.rerun()


def select_player(player):
    st.session_state.selected_player = dict(player)


def start_survey():
    st.session_state.survey_step = 0
    st.session_state.survey_answers = {}
    for key in [k for k in st.session_state.keys() if str(k).startswith("survey_q_")]:
        del st.session_state[key]

"""Menteleven · Player Wellbeing Intelligence (v2 arayüz)."""
import streamlit as st

st.set_page_config(
    page_title="Menteleven | Player Wellbeing Intelligence",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="collapsed",
)

from core.state import init_state  # noqa: E402
from ui.components import load_css  # noqa: E402
from views import auth, dashboard, new_player, player, public, survey, visual  # noqa: E402

ROUTES = {
    "landing": public.show_landing_page,
    "product": public.show_product_page,
    "how_it_works": public.show_how_it_works_page,
    "analyses": public.show_analyses_page,
    "security": public.show_security_page,
    "contact": public.show_contact_page,
    "demo_login": auth.show_demo_login,
    "register": auth.show_register,
    "dashboard": dashboard.show_dashboard,
    "player_profile": player.show_player_profile,
    "new_player": new_player.show_new_player,
    "visual_upload": visual.show_visual_upload,
    "visual_result": visual.show_visual_result,
    "survey": survey.show_survey,
}

init_state()
load_css()
ROUTES.get(st.session_state.page, dashboard.show_dashboard)()

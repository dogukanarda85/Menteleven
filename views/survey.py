"""60 soruluk oyuncu anketi (6 kategori × 10 ifade), 5 dilde.

Yanıtlar 1–5 arası sayı olarak saklanır; ekranda yalnızca seçili dildeki metin gösterilir.
Böylece anketin ortasında dil değiştirmek verilen yanıtları etkilemez.
"""
import streamlit as st

from core.i18n import current_lang, t
from core.insights import score_survey
from core.state import navigate
from core.survey_locales import CATEGORY_KEYS, SURVEY_I18N
from ui.components import app_header, html, page_title

SCALE = [1, 2, 3, 4, 5]


def show_survey():
    lang = current_lang()
    texts = SURVEY_I18N[lang]
    step = st.session_state.setdefault("survey_step", 0)
    answers = st.session_state.setdefault("survey_answers", {})
    category = CATEGORY_KEYS[step]            # iç anahtar (puanlama için)
    category_label = texts["categories"][step]
    player = st.session_state.get("selected_player", {"name": "—"})

    app_header("survey", back=(t("survey.exit"), "player_profile"))

    stepper = "".join(
        f'<div class="{"done" if i < step else "active" if i == step else ""}"><i></i>{name}</div>'
        for i, name in enumerate(texts["categories"])
    )
    page_title(t("survey.section", name=player["name"], i=step + 1, n=len(CATEGORY_KEYS)),
               t("survey.title", category=category_label), t("survey.subtitle"))
    html(f'<div class="stepper">{stepper}</div>')
    st.write("")

    options = texts["options"]
    for index, question in enumerate(texts["questions"][step], start=1):
        answer_key = f"{category}_{index}"
        previous = answers.get(answer_key)
        with st.container(key=f"q_{step}_{index}"):
            html(f'<div class="qtext"><span>{index:02d}</span>{question}</div>')
            answer = st.radio(
                t("survey.answer"), SCALE, index=previous - 1 if previous else None,
                format_func=lambda v: f"{v} · {options[v - 1]}",
                # Anahtar dile özgü: dil değişince bileşen temiz başlar ve değerini answers'tan alır.
                key=f"survey_q_{step}_{index}_{lang}", horizontal=True, label_visibility="collapsed",
            )
            if answer:
                answers[answer_key] = int(answer)

    answered = sum(1 for i in range(1, 11) if f"{category}_{i}" in answers)
    completed = answered == 10
    st.write("")
    with st.container(key="card_survey_nav"):
        back_col, info_col, next_col = st.columns([1, 2, 1], vertical_alignment="center")
        with back_col:
            if step > 0 and st.button(t("survey.prev"), width="stretch"):
                st.session_state.survey_step -= 1
                st.rerun()
        with info_col:
            st.progress(answered / 10, text=t("survey.progress", n=answered))
        with next_col:
            if step < len(CATEGORY_KEYS) - 1:
                if st.button(t("survey.next"), type="primary", disabled=not completed, width="stretch"):
                    st.session_state.survey_step += 1
                    st.rerun()
            elif st.button(t("survey.finish"), type="primary", disabled=not completed, width="stretch"):
                scores = score_survey(answers)
                player = st.session_state.selected_player
                player.update(scores)
                player["status"] = "Takip Edilmeli" if scores["stress"] >= 70 or scores["fatigue"] >= 70 else "Dengeli"
                if player.get("custom"):
                    custom = st.session_state.setdefault("custom_players", [])
                    custom[:] = [p for p in custom if p["name"] != player["name"]] + [player]
                st.toast(t("survey.toast"))
                navigate("player_profile")

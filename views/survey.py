"""60 soruluk oyuncu anketi (6 kategori × 10 ifade)."""
import streamlit as st

from core.data import ANSWER_OPTIONS, SURVEY
from core.insights import score_survey
from core.state import navigate
from ui.components import app_header, html, page_title


def show_survey():
    categories = list(SURVEY.keys())
    step = st.session_state.setdefault("survey_step", 0)
    answers = st.session_state.setdefault("survey_answers", {})
    category = categories[step]
    player = st.session_state.get("selected_player", {"name": "Oyuncu"})

    app_header("survey", back=("Kaydet ve çık", "player_profile"))

    stepper = "".join(
        f'<div class="{"done" if i < step else "active" if i == step else ""}"><i></i>{name}</div>'
        for i, name in enumerate(categories)
    )
    page_title(f'{player["name"]} · Bölüm {step + 1} / {len(categories)}', f"{category} değerlendirmesi",
               "Her ifade için son 7 gündeki durumunuzu en iyi anlatan seçeneği işaretleyin.")
    html(f'<div class="stepper">{stepper}</div>')
    st.write("")

    for index, question in enumerate(SURVEY[category], start=1):
        widget_key = f"survey_q_{step}_{index}"
        answer_key = f"{category}_{index}"
        previous = answers.get(answer_key)
        with st.container(key=f"q_{step}_{index}"):
            html(f'<div class="qtext"><span>{index:02d}</span>{question}</div>')
            answer = st.radio(
                "Yanıt", ANSWER_OPTIONS, index=previous - 1 if previous else None,
                key=widget_key, horizontal=True, label_visibility="collapsed",
            )
            if answer:
                answers[answer_key] = int(answer[0])

    answered = sum(1 for i in range(1, 11) if f"{category}_{i}" in answers)
    completed = answered == 10
    st.write("")
    with st.container(key="card_survey_nav"):
        back_col, info_col, next_col = st.columns([1, 2, 1], vertical_alignment="center")
        with back_col:
            if step > 0 and st.button("← Önceki bölüm", width="stretch"):
                st.session_state.survey_step -= 1
                st.rerun()
        with info_col:
            st.progress(answered / 10, text=f"Bu bölümde {answered}/10 ifade yanıtlandı")
        with next_col:
            if step < len(categories) - 1:
                if st.button("Sonraki bölüm  →", type="primary", disabled=not completed, width="stretch"):
                    st.session_state.survey_step += 1
                    st.rerun()
            elif st.button("Anketi bitir", type="primary", disabled=not completed, width="stretch"):
                scores = score_survey(answers)
                player = st.session_state.selected_player
                player.update(scores)
                player["status"] = "Takip Edilmeli" if scores["stress"] >= 70 or scores["fatigue"] >= 70 else "Dengeli"
                if player.get("custom"):
                    custom = st.session_state.setdefault("custom_players", [])
                    custom[:] = [p for p in custom if p["name"] != player["name"]] + [player]
                st.toast("Anket tamamlandı, profil güncellendi.")
                navigate("player_profile")

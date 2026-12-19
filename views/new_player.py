"""Yeni oyuncu kaydı + sakatlık haritası."""
from datetime import date

import streamlit as st

from core.assets import uploaded_file_uri
from core.data import INJURY_TYPES, INJURY_ZONES, POSITIONS
from core.roster import get_roster
from core.state import navigate, start_survey
from ui.components import app_header, body_map_svg, html, page_title
from ui.icons import icon


def show_new_player():
    app_header("new_player", back=None)
    page_title("Oyuncu kaydı", "Yeni oyuncu oluşturun", "Temel bilgileri ve geçmiş sakatlık bölgelerini kaydedin; ardından ilk anket başlar.")

    form_col, body_col = st.columns([1, 1], gap="large")
    with form_col:
        with st.container(key="card_player_info"):
            html('<div class="card-head"><b>Temel bilgiler</b></div>')
            photo_col, upload_col = st.columns([1, 3], vertical_alignment="center")
            profile_upload = upload_col.file_uploader("Profil fotoğrafı (opsiyonel)", type=["jpg", "jpeg", "png"], key="new_player_profile_photo")
            with photo_col:
                if profile_upload:
                    st.image(profile_upload, width=88)
                else:
                    html(f'<div class="icon-chip lg" style="width:72px;height:72px;border-radius:18px">{icon("user", 28)}</div>')
            a, b = st.columns(2)
            first_name = a.text_input("Ad", placeholder="Emre")
            last_name = b.text_input("Soyad", placeholder="Demir")
            c, d, e = st.columns([1.6, .8, .8])
            position = c.selectbox("Mevki", POSITIONS)
            age = d.number_input("Yaş", min_value=15, max_value=50, value=23)
            number = e.text_input("Forma no", placeholder="7")

        st.write("")
        with st.container(key="card_injury_form"):
            html('<div class="card-head"><b>Sakatlık kaydı</b><span>Opsiyonel</span></div>')
            f, g = st.columns(2)
            injury_type = f.selectbox("Sakatlık türü", INJURY_TYPES)
            injury_date = g.date_input("Sakatlık tarihi", value=date.today(), format="DD.MM.YYYY")
            previous_injuries = st.text_area("Geçmiş sakatlık özeti", placeholder="Örn. 2024 sağ diz bağ zorlanması", height=80)
            injury_note = st.text_area("Açıklama", placeholder="Şiddeti, tedavi süreci ve mevcut durum", height=80)

    with body_col:
        with st.container(key="card_bodymap"):
            html('<div class="card-head"><b>Sakatlık bölgeleri</b><span>Ön / arka görünüm</span></div>')
            selected_zones = st.multiselect(
                "Bir veya daha fazla bölge seçin", options=list(INJURY_ZONES.keys()),
                placeholder="Örn. Sağ diz, sol hamstring…", key="injury_zone_selector",
            )
            html(body_map_svg(selected_zones))
            st.caption("Sırt, bel, hamstring ve aşil bölgeleri arka görünümde; diğerleri ön görünümde işaretlenir. Ön görünümde oyuncunun sağı solunuzdadır.")

    injury_records = st.session_state.setdefault("injury_records", [])
    st.write("")
    add_col, save_col = st.columns([1, 1.4], gap="medium")
    with add_col:
        if st.button("+ Sakatlığı listeye ekle", key="add_injury_record", width="stretch"):
            if not selected_zones:
                st.warning("Önce en az bir sakatlık bölgesi seçin.")
            else:
                injury_records.append({
                    "regions": list(selected_zones), "type": injury_type,
                    "date": injury_date.strftime("%d.%m.%Y"),
                    "summary": previous_injuries.strip(), "note": injury_note.strip(),
                })
                st.toast(f"{len(injury_records)}. sakatlık kaydı eklendi.")
    with save_col:
        save = st.button("Kaydet ve görsel analize geç  →", key="save_player", type="primary", width="stretch")
        save_survey = st.button("Kaydet ve anketi başlat (isteğe bağlı)", key="save_player_survey", width="stretch")

    if injury_records:
        items = "".join(
            f'''<div class="injury-item"><span class="icon-chip red">{icon("activity", 16, tone="red")}</span><div><b>{i}. {r["type"]}</b> · {r["date"]}<br>
            {"".join(f'<span class="zone-chip">{z}</span>' for z in r["regions"])}</div></div>'''
            for i, r in enumerate(injury_records, 1)
        )
        html(f'<div style="margin-top:10px"><b>Eklenen sakatlık kayıtları ({len(injury_records)})</b>{items}</div>')

    if save or save_survey:
        full_name = f"{first_name.strip()} {last_name.strip()}".strip() or "Yeni Oyuncu"
        st.session_state.selected_player = {
            "number": number.strip() or "—", "name": full_name, "position": position, "age": age,
            "injuries": previous_injuries, "injury_note": injury_note,
            "injury_zones": list(selected_zones), "injury_records": list(injury_records),
            "profile_photo": uploaded_file_uri(profile_upload),
            "motivation": 0, "energy": 0, "sleep": 0, "readiness": 0, "stress": 0, "fatigue": 0,
            "status": "Anket Bekleniyor", "portrait_index": 0, "custom": True,
        }
        st.session_state.injury_records = []
        get_roster().append(st.session_state.selected_player)
        if save_survey:
            start_survey()
            navigate("survey")
        else:
            navigate("visual_upload")

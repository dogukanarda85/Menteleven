"""Görsel yükleme ve görsel analiz sonucu."""
from datetime import date

import streamlit as st

from core.assets import uploaded_file_uri
from core.state import navigate
from ui.components import app_header, html, kpi_card, notice, page_title, vision_stage
from ui.icons import icon


def show_visual_upload():
    player = st.session_state.get("selected_player", {"name": "Emre Demir"})
    app_header("visual_upload", back=("Oyuncu profili", "player_profile"))
    page_title(player["name"], "Maç veya antrenman görseli ekleyin", "Görselin bağlamını tanımlayın, ön izlemeyi kontrol edin ve demo analizini başlatın.")

    form_col, preview_col = st.columns([.95, 1.05], gap="large")
    with form_col:
        with st.container(key="card_visual_form"):
            a, b = st.columns(2)
            visual_type = a.selectbox("Görsel türü", ["Maç", "Antrenman", "Rehabilitasyon", "Diğer"], key="visual_type")
            visual_date = b.date_input("Tarih", value=date.today(), format="DD.MM.YYYY", key="visual_date")
            context = st.text_input("Bağlam", placeholder="Örn. Demo FC – Rakip FC veya Dayanıklılık antrenmanı", key="visual_context")
            minute = st.number_input("Dakika / antrenman süresi", min_value=0, max_value=180, value=45, key="visual_minute")
            note = st.text_area("Uzman notu", placeholder="Görselin çekildiği an veya oyuncunun durumu hakkında kısa not", key="visual_note")
            upload_permission = st.checkbox("Bu görseli kulüp adına yükleme ve değerlendirme yetkim olduğunu onaylıyorum.", key="visual_permission")
    with preview_col:
        with st.container(key="card_visual_preview"):
            visual_file = st.file_uploader("JPG veya PNG görsel", type=["jpg", "jpeg", "png"], key="assessment_visual")
            visual_uri = uploaded_file_uri(visual_file)
            if visual_uri:
                html(f'<div class="media" style="background-image:url(\'{visual_uri}\')"><span class="tag">ÖN İZLEME · {visual_type.upper()}</span></div>')
            else:
                html(f'''<div class="empty" style="min-height:300px;display:grid;place-items:center;margin-top:10px"><div>
                    <span class="icon-chip lg" style="margin:0 auto">{icon("upload", 20)}</span>
                    <b>Görsel ön izlemesi</b>Dosya seçtiğinizde burada görüntülenecek.</div></div>''')

    st.write("")
    _, btn = st.columns([2, 1])
    with btn:
        ready = bool(visual_uri and upload_permission)
        if st.button("Görseli analiz et  →", key="run_visual_analysis", type="primary", width="stretch", disabled=not ready):
            record = {
                "player": player["name"], "image": visual_uri, "type": visual_type,
                "date": visual_date.strftime("%d.%m.%Y"),
                "context": context.strip() or f"{visual_type} değerlendirmesi",
                "minute": minute, "note": note.strip(), "load": 64, "readiness": 72, "focus": 78, "stress": 41,
            }
            st.session_state.setdefault("visual_records", []).append(record)
            st.session_state.current_visual_result = record
            navigate("visual_result")
        if not ready:
            st.caption("Analiz için görsel seçin ve yetki onayını işaretleyin.")


def show_visual_result():
    record = st.session_state.get("current_visual_result")
    if not record:
        navigate("player_profile")
        return
    app_header("visual_result", back=("Oyuncu profili", "player_profile"))
    page_title(f'{record["type"]} · {record["date"]}', record["context"],
               "Görsel sinyaller, oyuncunun öz bildirimi ve uzman değerlendirmesiyle birlikte ele alınmalıdır.")

    summary = (
        "Orta düzey duygusal yük",
        [("Duygusal yük", record["load"], "#FFB547"), ("Odak", record["focus"], "#5EECFF"), ("Stres sinyali", record["stress"], "#FF6B7A")],
        "Sonuç, anket ve uzman gözlemiyle birlikte değerlendirilmelidir.",
    )
    with st.container(key="card_vr_scan"):
        html(f'<div class="card-head"><b>Görsel tarama ve duygusal yük haritası</b><span>{record["minute"]}. dakika · demo</span></div>'
             '<p class="card-sub">Görsel taranır, ısı haritası katmanı ve duygusal yorum özeti oluşturulur.</p>'
             + vision_stage(record["image"], record["image"], [], summary, hud_right=f'{record["type"].upper()} · {record["date"]}',
                            aspect="16 / 9", holo_class="heat", extra_class="cover", duration=10))
    st.write("")
    html(f'''<div class="grid-4">
        {kpi_card("Duygusal yük", record["load"], "heart", "red", suffix="/100")}
        {kpi_card("Hazırlık", record["readiness"], "target", "cyan", suffix="/100")}
        {kpi_card("Odak", record["focus"], "eye", "blue", suffix="/100")}
        {kpi_card("Stres sinyali", record["stress"], "activity", "amber", suffix="/100")}
    </div>''')
    st.write("")
    text = record["note"] or "Görselde orta düzey duygusal yük sinyali görülmektedir. Sonuç, anket değerleri ve teknik ekip gözlemleriyle birlikte değerlendirilmelidir."
    with st.container(key="card_vr_note"):
        html(f'<div class="card-head"><b>Uzman değerlendirme notu</b><span>Teşhis değildir</span></div><p style="margin:8px 0 12px;line-height:1.7">{text}</p>')
        html(notice("Bu çıktı demo amaçlıdır; görsel analiz tek başına karar dayanağı olarak kullanılmamalıdır.", "info"))

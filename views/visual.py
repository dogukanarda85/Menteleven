"""Hareket ve duruş analizi: görsel yükleme, rıza ve gerçek model sonuçları."""
from datetime import date, datetime

import streamlit as st

from core.i18n import upper

from core.assets import uploaded_file_uri
from core.roster import get_roster
from core.state import navigate, start_survey
from core.vision import analyze as va
from ui.components import app_header, html, kpi_card, notice, page_title
from ui.icons import icon

POSE_CARDS = [
    # anahtar, etiket, ikon, ton, açıklama
    ("trunk_lean", "Gövde eğimi", "activity", "cyan", "Dikeye göre · 0° dik"),
    ("knee_flex_left", "Sol diz bükülmesi", "zap", "blue", "0° düz bacak"),
    ("knee_flex_right", "Sağ diz bükülmesi", "zap", "blue", "0° düz bacak"),
    ("knee_asymmetry", "Diz asimetrisi", "alert", "amber", "≥25° belirgin"),
    ("shoulder_tilt", "Omuz hattı eğimi", "layers", "violet", "Yataya göre · ≥10° belirgin"),
    ("hip_tilt", "Kalça hattı eğimi", "layers", "violet", "Yataya göre · ≥10° belirgin"),
]
REGIONS = {"Tüm görsel": None, "Sol yarı": (0.0, 0.55), "Orta": (0.25, 0.75), "Sağ yarı": (0.45, 1.0)}

METHOD = """
**Duruş ölçümü.** Google MediaPipe Pose Landmarker görüntüde 33 eklem noktası bulur. Açılar yalnızca ilgili
eklemler net görünüyorsa (görünürlük > %50) hesaplanır. Ölçümler görüntü düzlemindedir (2D, tek kare):
kameraya doğru ya da kameradan uzaklaşan hareketler ölçülemez, perspektif açıları etkiler.

**Yüz ifadesi (isteğe bağlı, açık rızayla).** MediaPipe Face Landmarker yüzdeki 52 kas hareketini ölçer
(kaş çatma, göz kısma, gülümseme…). Sakin bir yüzün dinlenme seviyesi çıkarıldıktan sonra kalan hareketler
şeffaf kurallarla bir ifade sinyaline dönüştürülür. Yüz hareketleri duyguyu birebir göstermez
(Barrett ve ark., 2019): maç anında efor veya temas yüzü gergin gösterebilir. Bu yüzden sonuç her zaman
oyuncunun kendi bildirimiyle (anket) yan yana okunur.

**Veri.** Görsel ve sonuçlar bu demo oturumunda tutulur; sunucuya kaydedilmez. Analiz yerel modelle yapılır,
görsel üçüncü taraf bir servise gönderilmez.
"""


def _region_preview(uri, rng):
    if not rng:
        shade = ""
    else:
        x0, x1 = rng[0] * 100, rng[1] * 100
        shade = (f'<span style="position:absolute;inset:0;background:linear-gradient(90deg,rgba(6,18,31,.62) {x0}%,transparent {x0}%,'
                 f'transparent {x1}%,rgba(6,18,31,.62) {x1}%)"></span>'
                 f'<span style="position:absolute;top:0;bottom:0;left:{x0}%;width:{x1 - x0}%;border:2px dashed #5EECFF;border-radius:8px"></span>')
    return f'<div class="media" style="background-image:url(\'{uri}\');background-size:contain;background-repeat:no-repeat;background-color:#0b1520">{shade}<span class="tag">ÖN İZLEME</span></div>'


def show_visual_upload():
    roster = get_roster()
    current = st.session_state.get("selected_player") or roster[0]
    if current not in roster:
        roster.append(current)
    app_header("visual_upload", back=("Oyuncu profili", "player_profile"))
    page_title("Görsel analiz · anket gerekmez", "Hareket ve duruş analizi",
               "Maç veya antrenman fotoğrafı yükleyin. Model eklem noktalarını bulur, açıları ölçer; oyuncunun açık rızası varsa yüz ifadesi sinyalini de ekler.")

    ready_models = va.available()
    if not ready_models:
        html(notice("Görsel analiz modelleri bu sunucuda yüklü değil (mediapipe). Yönetici kurulum yapana kadar analiz başlatılamaz.", "", "alert"))

    form_col, preview_col = st.columns([.95, 1.05], gap="large")
    with form_col:
        with st.container(key="card_visual_form"):
            names = [p["name"] for p in roster]
            chosen = st.selectbox("Oyuncu", names, index=names.index(current["name"]), key="visual_player")
            player = roster[names.index(chosen)]
            st.session_state.selected_player = player
            a, b = st.columns(2)
            visual_type = a.selectbox("Görsel türü", ["Maç", "Antrenman", "Rehabilitasyon", "Diğer"], key="visual_type")
            visual_date = b.date_input("Tarih", value=date.today(), format="DD.MM.YYYY", key="visual_date")
            context = st.text_input("Bağlam", placeholder="Örn. Demo FC – Rakip FC veya sprint antrenmanı", key="visual_context")
            minute = st.number_input("Dakika / antrenman süresi", min_value=0, max_value=180, value=45, key="visual_minute")
            note = st.text_area("Uzman notu", placeholder="Görselin çekildiği an veya oyuncunun durumu hakkında kısa not", key="visual_note")
        st.write("")
        with st.container(key="card_visual_consent"):
            html(f'<div class="card-head"><b>Rıza ve izinler</b><span>KVKK</span></div>'
                 '<p class="card-sub">Hareket analizi için bilgilendirme yeterlidir. Yüz ifadesi analizi biyometrik veri işlediği için oyuncunun yazılı açık rızası gerekir ve istediği an geri çekilebilir.</p>')
            pose_ok = st.checkbox("Oyuncu bu görselin hareket ve duruş analizinde kullanılacağı konusunda bilgilendirildi; kulüp adına yükleme yetkim var.", key="visual_permission")
            if va.emotion_allowed():
                face_ok = st.checkbox("Oyuncunun yüz ifadesi analizi için yazılı açık rızası alındı (isteğe bağlı).", key="visual_face_consent")
            else:
                face_ok = False
                html(notice("Yüz ifadesi analizi bu kulübün bölgesinde kapalıdır.", "info", "lock"))
    with preview_col:
        with st.container(key="card_visual_preview"):
            visual_file = st.file_uploader("JPG veya PNG görsel", type=["jpg", "jpeg", "png"], key="assessment_visual")
            region_label = st.segmented_control("Analiz edilecek oyuncu", list(REGIONS), default="Tüm görsel", key="visual_region",
                                                help="Karede birden çok oyuncu varsa analiz edilecek oyuncunun bulunduğu alanı seçin. Model seçili alandaki en büyük kişiyi analiz eder.")
            rng = REGIONS.get(region_label or "Tüm görsel")
            visual_uri = uploaded_file_uri(visual_file)
            if visual_uri:
                html(_region_preview(visual_uri, rng))
            else:
                html(f'''<div class="empty" style="min-height:300px;display:grid;place-items:center;margin-top:10px"><div>
                    <span class="icon-chip lg" style="margin:0 auto">{icon("upload", 20)}</span>
                    <b>Görsel ön izlemesi</b>Tüm vücudun göründüğü, oyuncunun kadrajda büyük olduğu fotoğraflar en iyi sonucu verir.</div></div>''')

    st.write("")
    _, btn = st.columns([2, 1])
    with btn:
        ready = bool(visual_file and pose_ok and ready_models)
        if st.button("Analizi başlat  →", key="run_visual_analysis", type="primary", width="stretch", disabled=not ready):
            with st.spinner("Eklem noktaları ve yüz hareketleri çıkarılıyor…"):
                try:
                    result = va.run(visual_file.getvalue(), region=(rng[0], rng[1], 0.0, 1.0) if rng else None,
                                    face_consent=face_ok, player=player)
                except Exception as exc:  # bozuk dosya vb.
                    st.error(f"Görsel analiz edilemedi: {exc}")
                    return
            stamp = datetime.now().strftime("%d.%m.%Y %H:%M")
            record = {
                "player": player["name"], "type": visual_type, "date": visual_date.strftime("%d.%m.%Y"),
                "context": context.strip() or f"{visual_type} değerlendirmesi", "minute": minute, "note": note.strip(),
                "region": region_label or "Tüm görsel", "verified": False,
                "consent": {"pose": stamp, "face": stamp if face_ok else None},
                **result,
            }
            record["summary"] = _summary(record)
            st.session_state.setdefault("visual_records", []).append(record)
            st.session_state.current_visual_result = record
            navigate("visual_result")
        if not ready:
            st.caption("Analiz için görsel seçin ve bilgilendirme onayını işaretleyin.")


def _summary(rec):
    m = (rec.get("pose") or {}).get("metrics") or {}
    parts = []
    if "trunk_lean" in m:
        parts.append(f'Gövde {m["trunk_lean"]}°')
    if "knee_asymmetry" in m:
        parts.append(f'Diz farkı {m["knee_asymmetry"]}°')
    face = rec.get("face")
    if face and face.get("found"):
        from core.vision.face import label_of
        parts.append(f'İfade: {label_of(face["top"])}')
    return " · ".join(parts) or "Ölçüm yapılamadı"


def _bars(rows, color):
    return "".join(f'<div class="mbar" style="grid-template-columns:150px 1fr 34px"><span>{label}</span>'
                   f'<div class="track"><i style="width:{max(2, round(v * 100))}%;background:{color}"></i></div><b>{round(v * 100)}</b></div>'
                   for label, v in rows)


def _heat_css(v):
    return "#0EA5C6" if v < 0.25 else ("#F59E0B" if v < 0.6 else "#EF4455")


def _face_section(rec):
    from core.vision.face import MOVEMENT_LABELS, label_of
    status, face = rec.get("face_status"), rec.get("face")
    with st.container(key="card_vr_face"):
        html('<div class="card-head"><b>Yüz odaklı analiz</b><span>Açık rızayla · 478 yüz noktası · 52 kas hareketi</span></div>')
        if status != "tamam":
            msg = {
                "rıza yok": "Bu analiz için oyuncunun yüz ifadesi rızası işaretlenmedi; yalnızca hareket ve duruş analizi yapıldı.",
                "bölge": "Yüz ifadesi analizi bu kulübün bölgesinde kapalıdır.",
                "yüz yok": "Yüz bulunamadı ya da çok küçük. Yüzün net göründüğü, daha yakın bir kare deneyin.",
            }.get(status, "Yüz analizi yapılmadı.")
            html(f'<div class="empty" style="margin-top:10px"><span class="icon-chip lg" style="margin:0 auto">{icon("lock" if status != "yüz yok" else "eye", 20)}</span><b>Yüz analizi yok</b>{msg}</div>')
            return

        conf_cls = {"yüksek": "b0", "orta": "b1", "düşük": "b2"}[face["confidence"]]
        left, right = st.columns([1, 1.25], gap="large")
        with left:
            html(f'''<div class="media" style="background-image:url('{face["overlay"]}');background-size:cover;min-height:0;aspect-ratio:1/1">
                <span class="tag">YÜZ AĞI · BÖLGE AKTİVASYONU</span></div>
                <div style="display:flex;align-items:center;gap:10px;margin-top:10px;font-size:12px;color:var(--muted)">
                <span>Sakin</span><span style="flex:1;height:6px;border-radius:99px;background:linear-gradient(90deg,#5EECFF,#FFB547,#FF5C6C)"></span><span>Belirgin</span></div>
                <div class="muted" style="font-size:12px;margin-top:6px">Yüz {face["face_px"]} px{" · küçük olduğu için büyütülerek analiz edildi" if face["upscaled"] else ""}</div>''')
        with right:
            html(f'''<p class="card-sub" style="margin:0">Baskın ifade sinyali</p>
                <div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap">
                <div style="font-family:var(--font-display);font-size:30px;font-weight:800;color:var(--text)">{label_of(face["top"])}</div>
                <span class="band-chip {conf_cls}" style="margin:0">GÜVEN: {upper(face["confidence"], "tr")}</span></div>''')
            regions = face.get("regions") or {}
            cells = "".join(
                f'''<div style="border:1px solid var(--border);border-radius:12px;padding:12px 14px;background:var(--surface)">
                <div style="display:flex;justify-content:space-between;font-size:12.5px;color:var(--muted)"><span>{r["label"]}</span><b style="color:{_heat_css(r["value"])}">{round(r["value"] * 100)}</b></div>
                <div class="track" style="height:6px;border-radius:99px;background:var(--surface-2);margin:8px 0 6px;overflow:hidden"><i style="display:block;height:100%;width:{max(3, round(r["value"] * 100))}%;background:{_heat_css(r["value"])}"></i></div>
                <div style="font-size:12px;color:var(--text-2)">{MOVEMENT_LABELS[r["driver"]] if r["value"] > 0.05 else "Dinlenme seviyesinde"}</div></div>'''
                for r in regions.values())
            html(f'<p class="card-sub" style="margin:16px 0 8px">Yüz bölgeleri (dinlenme seviyesinin üstündeki hareket)</p><div class="grid-2" style="gap:10px">{cells}</div>')
            head = face.get("head")
            if head:
                stat = lambda lbl, v: (f'<div style="flex:1;border:1px solid var(--border);border-radius:12px;padding:10px 12px"><div style="font-size:12px;color:var(--muted)">{lbl}</div>'  # noqa: E731
                                       f'<div style="font-family:var(--font-display);font-size:20px;font-weight:800;color:var(--text)">{abs(v)}°</div></div>')
                notes = "".join(f'<li style="margin:4px 0">{n}</li>' for n in face.get("head_notes", []))
                html(f'<p class="card-sub" style="margin:16px 0 8px">Baş pozisyonu</p><div style="display:flex;gap:10px">{stat("Yana dönüş", head["yaw"])}{stat("Yana yatıklık", head["roll"])}{stat("Yukarı / aşağı", head["pitch"])}</div>'
                     f'<ul style="margin:10px 0 0;padding-left:20px;font-size:13px;line-height:1.55;color:var(--text-2)">{notes}</ul>')

        probs = sorted(face["probabilities"].items(), key=lambda kv: -kv[1])
        movs = sorted(face["movements"].items(), key=lambda kv: -kv[1])
        a, b = st.columns(2, gap="large")
        with a:
            html(f'<p class="card-sub" style="margin-top:14px">İfade sinyali dağılımı</p>{_bars([(label_of(k), v) for k, v in probs], "#7C6CF2")}')
        with b:
            html(f'<p class="card-sub" style="margin-top:14px">Ölçülen yüz hareketleri (ham, 0–100)</p>{_bars([(MOVEMENT_LABELS[k], v) for k, v in movs[:5]], "#0EA5C6")}')
        cmp = rec.get("self_report")
        if not cmp:
            html(notice("Bu oyuncu için anket yok, bu yüzden ifade sinyali öz bildirimle karşılaştırılmadı. "
                        "Anket isteğe bağlıdır; doldurulursa sonraki analizlerde karşılaştırma eklenir.", "info", "clipboard"))
        else:
            tone = {"uyumlu": "", "çelişkili": "", "bağlam": "info", "nötr": "good"}[cmp[0]]
            html(notice(f"<b>Öz bildirimle karşılaştırma ({cmp[0]}).</b> {cmp[1]}", tone, "message"))
        html(notice("Bu bir ifade sinyalidir; oyuncunun ne hissettiğini göstermez. Tek bir kareye dayanarak karar verilmemeli, sonuç oyuncuyla yapılacak görüşmede konuşma başlangıcı olarak kullanılmalıdır.", "info"))


def show_visual_result():
    rec = st.session_state.get("current_visual_result")
    if not rec or "pose" not in rec:
        navigate("player_profile")
        return
    app_header("visual_result", back=("Oyuncu profili", "player_profile"))
    page_title(f'{rec["type"]} · {rec["date"]} · {rec["minute"]}. dk', rec["context"],
               "Yüz ve duruş ölçümleri tek bir kareye dayanır; uzman onayı ve oyuncunun öz bildirimiyle birlikte değerlendirin.")

    pose = rec["pose"]
    with st.container(key="card_vr_scan"):
        people = pose.get("people") or 0
        head = f'{people} kişi algılandı' + (" · en büyük olan analiz edildi" if people > 1 else "")
        html(f'<div class="card-head"><b>Görsel ve model çıktısı</b><span>{head}</span></div>')
        box = 'background-size:contain;background-repeat:no-repeat;background-position:center;background-color:#0b1520;min-height:0;aspect-ratio:{a}'
        a = rec.get("aspect", "4 / 3")
        html(f'''<div class="grid-2" style="margin-top:8px">
            <div class="media" style="background-image:url('{rec["image"]}');{box.format(a=a)}"><span class="tag">ORİJİNAL · {upper(rec["region"], "tr")}</span></div>
            <div class="media" style="background-image:url('{rec["overlay"]}');{box.format(a=a)}"><span class="tag">MODEL ÇIKTISI</span></div></div>''')

    face_first = rec.get("face_status") == "tamam"
    if face_first:
        st.write("")
        _face_section(rec)
    st.write("")
    if not pose.get("found"):
        html(notice("Görselde analiz edilebilecek bir kişi bulunamadı. Oyuncunun tüm vücudunun göründüğü, daha yakın bir fotoğraf deneyin veya analiz alanını değiştirin.", "", "alert"))
    else:
        html('<div class="section-head" style="margin:30px 0 12px"><div class="eyebrow">Vücut</div><h2 style="font-size:22px;margin:8px 0 0">Hareket ve duruş ölçümleri</h2></div>')
        m = pose.get("metrics") or {}
        cards = "".join(kpi_card(label, m[key] if key in m else "—", ic, tone, suffix="°" if key in m else "",
                                 sub=desc if key in m else "Eklem net görünmüyor")
                        for key, label, ic, tone, desc in POSE_CARDS)
        html(f'<div class="grid-3">{cards}</div>')
        st.write("")
        with st.container(key="card_vr_notes"):
            notes = "".join(f'<li style="margin:6px 0">{n}</li>' for n in pose.get("notes") or [])
            html(f'<div class="card-head"><b>Duruş yorumu</b><span>Eklem görünürlüğü %{pose.get("coverage", 0)}</span></div>'
                 f'<ul style="margin:8px 0 4px;padding-left:20px;line-height:1.6;color:var(--text-2)">{notes}</ul>')
    if not face_first:
        st.write("")
        _face_section(rec)

    st.write("")
    with st.container(key="card_vr_note"):
        html('<div class="card-head"><b>Uzman onayı</b><span>Teşhis değildir</span></div>'
             '<p class="card-sub">Temas anlarında iskelet başka oyuncuya kayabilir. Çizimi kontrol edip onaylayın; onaylanmamış kayıtlar profilde “onay bekliyor” olarak görünür.</p>')
        if rec["note"]:
            html(f'<p style="margin:6px 0 10px;line-height:1.7"><b>Not:</b> {rec["note"]}</p>')
        verified = st.checkbox("İskelet doğru oyuncuya oturdu, ölçümler bağlamla tutarlı.", value=rec.get("verified", False), key=f"vr_verify_{rec['analyzed_at']}")
        rec["verified"] = verified
        player = st.session_state.get("selected_player") or {}
        if player.get("status") == "Anket Bekleniyor" and st.button("Sonraki adım: anketi başlat (isteğe bağlı)", key="vr_to_survey", icon=":material/assignment:"):
            start_survey()
            navigate("survey")
        with st.expander("Yöntem ve sınırlamalar"):
            st.markdown(METHOD)
            consent = rec.get("consent") or {}
            st.caption(f'Rıza kaydı · hareket analizi: {consent.get("pose") or "—"} · yüz ifadesi: {consent.get("face") or "alınmadı"}')

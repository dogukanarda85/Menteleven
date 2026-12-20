"""Dil seçimi ve metin erişimi."""
import streamlit as st

from core.locales import LOCALES

# kod, kısaltma, yerel ad
LANGUAGES = [
    ("tr", "TR", "Türkçe"),
    ("en", "EN", "English"),
    ("es", "ES", "Español"),
    ("fr", "FR", "Français"),
    ("de", "DE", "Deutsch"),
]
CODES = [code for code, _, _ in LANGUAGES]
DEFAULT = "tr"


def current_lang():
    lang = st.session_state.get("lang", DEFAULT)
    return lang if lang in LOCALES else DEFAULT


def t(key, **fmt):
    """Seçili dildeki metni döndürür; eksikse Türkçeye düşer."""
    value = LOCALES[current_lang()].get(key, LOCALES[DEFAULT].get(key, key))
    return value.format(**fmt) if fmt and isinstance(value, str) else value


def set_lang(code):
    """Buton callback'i: dili değiştirir ve adres çubuğunda ?lang= olarak saklar."""
    if code not in CODES:
        return
    st.session_state.lang = code
    if code == DEFAULT:
        st.query_params.pop("lang", None)
    else:
        st.query_params["lang"] = code


def upper(text, lang=None):
    """Dil duyarlı büyük harf: Türkçede i → İ, ı → I (str.upper() 'i'yi 'I' yapar)."""
    lang = lang or current_lang()
    if lang == "tr":
        text = text.replace("i", "İ").replace("ı", "I")
    return text.upper()

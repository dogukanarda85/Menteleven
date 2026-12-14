"""Görselleri bir kez okuyup önbellekte tutar (her etkileşimde yeniden kodlanmaz)."""
import base64
from pathlib import Path

import streamlit as st

ASSET_DIR = Path(__file__).resolve().parent.parent / "assets"
MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".svg": "image/svg+xml"}


@st.cache_data(show_spinner=False)
def _encode(path_str: str, mtime: float) -> str:
    """Dosyanın değiştirilme zamanı önbellek anahtarına dahildir: dosya güncellenince önbellek yenilenir."""
    path = Path(path_str)
    mime = MIME.get(path.suffix.lower(), "application/octet-stream")
    return f"data:{mime};base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def asset_uri(relative_path: str) -> str:
    path = ASSET_DIR / relative_path
    if not path.exists():
        return ""
    return _encode(str(path), path.stat().st_mtime)


def portrait_uri(index: int) -> str:
    return asset_uri(f"portraits/p{int(index) % 5}.jpg")


def player_photo(player: dict) -> str:
    return player.get("profile_photo") or portrait_uri(player.get("portrait_index", 0))


def uploaded_file_uri(uploaded_file) -> str:
    if uploaded_file is None:
        return ""
    mime = uploaded_file.type or "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(uploaded_file.getvalue()).decode('ascii')}"

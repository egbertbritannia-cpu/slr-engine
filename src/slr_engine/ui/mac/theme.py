"""Load the app-owned, static stylesheet for the research workspace."""

from pathlib import Path
from base64 import b64encode
from functools import lru_cache

import streamlit as st


@lru_cache(maxsize=1)
def font_styles() -> str:
    root = Path(__file__).parent / "fonts"
    return "\n".join(
        f"@font-face{{font-family:'{family}';src:url(data:font/ttf;base64,{b64encode((root / name).read_bytes()).decode('ascii')}) format('truetype');font-weight:100 900;font-style:normal;font-display:swap;}}"
        for family, name in (("ChiKareGo2 SLR", "ChiKareGo2SLR.ttf"), ("FindersKeepers SLR", "FindersKeepersSLR.ttf"))
    )


@lru_cache(maxsize=1)
def mac_styles() -> str:
    return font_styles() + "\n" + (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")


def load_mac_theme() -> None:
    st.html(f"<style>{mac_styles()}</style>")

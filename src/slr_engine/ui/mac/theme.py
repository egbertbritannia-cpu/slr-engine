"""Load the app-owned, static stylesheet for the research workspace."""

from pathlib import Path

import streamlit as st


def load_mac_theme() -> None:
    css = (Path(__file__).parent / "styles.css").read_text(encoding="utf-8")
    st.html(f"<style>{css}</style>")

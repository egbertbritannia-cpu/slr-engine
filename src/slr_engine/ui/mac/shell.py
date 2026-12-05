"""Reusable fixed window; Streamlit retains ownership of its widgets."""

import streamlit as st
from html import escape


def render_screen_heading(title: str, *, pattern: str, help_text: str) -> None:
    if pattern not in {"teal", "lavender", "sand"}:
        raise ValueError("Unknown pattern")
    st.html(f'<div class="mac-screen-heading"><span class="mac-pattern {pattern}" aria-hidden="true"></span>'
            f'<h1>{escape(title)}</h1><details class="mac-help"><summary aria-label="Trợ giúp về màn hình">?</summary>'
            f'<div class="mac-balloon">{escape(help_text)}</div></details></div>')


def render_note(text: str, *, tone: str = "info") -> None:
    if tone not in {"info", "warning", "success"}:
        raise ValueError("Unknown note tone")
    st.html(f'<div class="mac-note {tone}" role="note">{escape(text)}</div>')


def mac_panel(title: str, *, key: str):
    """Return a native container, with a non-interactive window title inside it."""
    if title != "Không gian nghiên cứu":
        raise ValueError("Only the predefined window title is supported")
    return st.container(key=key, gap=None)


def workspace_columns():
    left, right = st.columns([248, 1100], gap=None)
    with left:
        navigation = st.container(key="mac-stage-sidebar", height=800, border=False, gap="small")
    with right:
        content = st.container(key="mac-content", height=800, border=False)
    return navigation, content

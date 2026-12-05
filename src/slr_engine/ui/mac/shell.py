"""Reusable fixed window; Streamlit retains ownership of its widgets."""

import streamlit as st


def mac_panel(title: str, *, key: str):
    """Return a native container, with a non-interactive window title inside it."""
    panel = st.container(key=key)
    with panel:
        # This title is static application copy, never research data.
        if title != "Không gian nghiên cứu":
            raise ValueError("Only the predefined window title is supported")
        st.html('<div class="mac-titlebar"><span>Không gian nghiên cứu</span></div>')
    return panel

"""Accessible, isolated interactive controls for the fixed Mac-inspired shell."""

import streamlit as st
from .theme import font_styles

_navigation = st.components.v2.component(
    "slr_engine.mac_navigation",
    html='<nav aria-label="Giai đoạn nghiên cứu"><div class="label">Giai đoạn</div><div class="items"></div></nav>',
    css=font_styles()+"""
      :host { display: block; font-family: 'ChiKareGo2 SLR', monospace; color: #000; }
      .label { font-size: 14px; margin: 4px 0 8px; }
      .items { background: #f3f3f3; padding: 4px 0; }
      button { display: block; width: 100%; border: 0; border-radius: 0;
        background: transparent; color: #000; font: inherit; font-size:16px; text-align: left;
        min-height: 32px; padding: 5px 10px; cursor: pointer; overflow-wrap: anywhere; }
      button[aria-current="page"] { color: #fff; background: #000; }
      button:hover:not([aria-current="page"]) { background: #e5e5e5; }
      button:focus-visible { outline: 3px solid #000; outline-offset: -3px; }
      button[aria-current="page"]:focus-visible { outline-color: #fff; }
    """,
    js="""
      export default function({parentElement, data, setStateValue}) {
        const items = parentElement.querySelector('.items');
        while (items.children.length > data.stages.length) items.lastChild.remove();
        data.stages.forEach((stage, index) => {
          let button = items.children[index];
          if (!button) {
            button = document.createElement('button');
            button.type = 'button';
            items.appendChild(button);
          }
          button.textContent = stage;
          if (stage === data.selected) button.setAttribute('aria-current', 'page');
          else button.removeAttribute('aria-current');
              const emit=()=>setStateValue('event', {selection:stage,id:crypto.randomUUID()});
              button.onclick = emit;
          button.onkeydown = (event) => {
            if (event.key === 'Enter' || event.key === ' ') {
              event.preventDefault();
              emit();
            }
          };
        });
      }
    """,
)


def render_navigation(stages: list[str], *, key: str, selected: str | None = None) -> str:
    state = st.session_state.get(key, {})
    selected = selected or (state.get("selection", stages[0]) if state else stages[0])
    if selected not in stages:
        selected = stages[0]
    result = _navigation(
        key=key,
        data={"stages": stages, "selected": selected},
        default={"event": None},
        on_event_change=lambda: None,
    )
    event = result.event
    seen_key = f"{key}_seen"
    if isinstance(event, dict) and event.get("selection") in stages and event.get("id") != st.session_state.get(seen_key):
        st.session_state[seen_key] = event["id"]
        return event["selection"]
    return selected

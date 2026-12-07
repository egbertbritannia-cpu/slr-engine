"""Accessible, isolated interactive controls for the fixed Mac-inspired shell."""

import html
import re
import streamlit as st
from .theme import font_styles

_STOPWORDS = frozenset({
    "the", "and", "for", "with", "from", "that", "this", "are", "was", "were",
    "not", "into", "using", "use", "used", "based", "study", "studies", "paper",
    "papers", "only", "non", "without", "have", "has", "had", "can", "will",
    "than", "then", "also", "such", "all", "any", "each", "both", "between",
    "among", "about", "over", "under", "more", "most", "other", "some", "their",
    "there", "these", "those", "which", "what", "when", "where", "who", "how",
    "của", "các", "cho", "với", "trong", "trên", "từ", "những", "được", "không",
    "hoặc", "như", "khi", "theo", "bằng", "này", "đó", "một", "hai", "cần",
    "phải", "chỉ", "sau", "trước", "hay", "để", "về", "bài", "nghiên", "cứu",
})

_ENTITY_RE_SRC = r"&(?:#x[0-9A-Fa-f]+|#[0-9]+|[A-Za-z]+);"
_TOKEN_RE = re.compile(r"[^\W_](?:[^\W_]|[-'])*", flags=re.UNICODE)

_MARK_STYLES = {
    "pico": "background:#ffe58f;color:#000;border:1px solid #000;padding:0 2px;",
    "ic": "background:#e0f5d9;color:#000;border:1px dashed #000;padding:0 2px;",
    "ec": "background:#ffe0e3;color:#000;border:1px dotted #000;text-decoration:underline;padding:0 2px;",
}
_DEFAULT_MARK_STYLE = "background:#efefef;color:#000;border:1px solid #000;padding:0 2px;"


def extract_protocol_highlight_terms(protocol_content: dict) -> list[tuple[str, str]]:
    """Extract P/I/C/O (>=3 chars, non-stopword) and IC/EC highlight terms."""
    if not isinstance(protocol_content, dict):
        return []
    terms: list[tuple[str, str]] = []
    seen: set[str] = set()

    def _add_tokens(kind: str, text: object) -> None:
        if not isinstance(text, str) or not text.strip():
            return
        for match in _TOKEN_RE.finditer(text):
            token = match.group(0).strip("-'")
            lowered = token.casefold()
            if len(token) < 3 or token.isdigit() or lowered in _STOPWORDS:
                continue
            if lowered not in seen:
                seen.add(lowered)
                terms.append((kind, token))

    pico = protocol_content.get("pico")
    if isinstance(pico, dict):
        for key in ("P", "I", "C", "O", "p", "i", "c", "o"):
            if key in pico:
                _add_tokens("pico", pico.get(key))

    for field, kind in (("inclusion", "ic"), ("exclusion", "ec")):
        values = protocol_content.get(field)
        if isinstance(values, list):
            for item in values:
                _add_tokens(kind, item)

    return terms


def highlight_terms_html(text: str, terms: list[tuple[str, str]]) -> str:
    """Escape text first, then insert non-nested <mark> tags without corrupting HTML entities."""
    escaped = html.escape(text or "", quote=True)
    if not escaped or not terms:
        return escaped

    deduped: list[tuple[str, str]] = []
    kind_by_lower: dict[str, str] = {}
    for raw_kind, raw_term in terms:
        if not isinstance(raw_term, str) or not raw_term.strip():
            continue
        escaped_term = html.escape(raw_term.strip(), quote=True)
        lowered = escaped_term.casefold()
        if lowered not in kind_by_lower:
            kind = str(raw_kind or "pico").strip().lower() or "pico"
            kind_by_lower[lowered] = kind
            deduped.append((kind, escaped_term))

    if not deduped:
        return escaped

    deduped.sort(key=lambda item: len(item[1]), reverse=True)
    term_branches: list[str] = []
    for _, escaped_term in deduped:
        prefix = r"(?<!\w)" if (escaped_term[0].isalnum() or escaped_term[0] == "_") else ""
        suffix = r"(?!\w)" if (escaped_term[-1].isalnum() or escaped_term[-1] == "_") else ""
        term_branches.append(f"{prefix}{re.escape(escaped_term)}{suffix}")

    pattern = re.compile(rf"({_ENTITY_RE_SRC})|({'|'.join(term_branches)})", flags=re.IGNORECASE)

    def _replace(match: re.Match[str]) -> str:
        entity = match.group(1)
        if entity is not None:
            return entity
        matched = match.group(2)
        kind = kind_by_lower.get(matched.casefold(), "pico")
        style_key = "pico" if kind.startswith("pico") else kind
        style = _MARK_STYLES.get(style_key, _DEFAULT_MARK_STYLE)
        safe_kind = html.escape(kind, quote=True)
        return f'<mark data-kind="{safe_kind}" style="{style}">{matched}</mark>'

    return pattern.sub(_replace, escaped)


def retracted_badge_html(source: str | None = None, *, label: str = "") -> str:
    """Return an escaped Classic Mac high-contrast [RETRACTED] badge."""
    source_text = f" ({html.escape(source, quote=True)})" if source else ""
    label_html = f" <span>{html.escape(label, quote=True)}</span>" if label else ""
    return (
        '<span class="mac-retracted-badge" role="status" '
        'style="display:inline-block;background:#000;color:#fff;border:2px solid #000;'
        "padding:2px 8px;font-family:'ChiKareGo2 SLR',monospace;font-size:14px;"
        'font-weight:bold;letter-spacing:0.5px;margin:2px 0;">'
        f"[RETRACTED]{source_text}</span>{label_html}"
    )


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

_screening_hotkeys = st.components.v2.component(
    "slr_engine.mac_screening_hotkeys",
    html='<div class="hotkey-bar" role="region" aria-label="Phím tắt sàng lọc"><span class="title">Phím tắt:</span><div class="keys"></div></div>',
    css=font_styles()+"""
      :host { display: block; font-family: 'ChiKareGo2 SLR', monospace; color: #000; }
      .hotkey-bar { display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
        border: 1px solid #111; background: #f3f3f3; padding: 6px 10px; font-size: 14px; }
      .hotkey-bar.disabled { opacity: 0.55; }
      .title { font-weight: bold; }
      .keys { display: flex; flex-wrap: wrap; gap: 10px; }
      .item { display: inline-flex; align-items: center; gap: 4px; }
      kbd { border: 1px solid #111; background: #fff; padding: 1px 5px; font: inherit; font-size: 13px; }
    """,
    js="""
      export default function({parentElement, data, setStateValue}) {
        parentElement.__slrHotkeyState = { data, setStateValue };
        const bar = parentElement.querySelector('.hotkey-bar');
        const keysEl = parentElement.querySelector('.keys');
        bar.classList.toggle('disabled', !data.enabled);
        while (keysEl.firstChild) keysEl.firstChild.remove();
        const order = ['I', 'E', 'U', 'J', 'K'];
        const labels = data.target_labels || {};
        order.forEach((shortcut) => {
          const item = document.createElement('span');
          item.className = 'item';
          const kbd = document.createElement('kbd');
          kbd.textContent = shortcut;
          const desc = document.createElement('span');
          desc.textContent = String(labels[shortcut] || '');
          item.appendChild(kbd);
          item.appendChild(desc);
          keysEl.appendChild(item);
        });
        if (!parentElement.__slrHotkeyBound) {
          parentElement.__slrHotkeyBound = true;
          const onKeyDown = (event) => {
            if (!parentElement.isConnected) {
              document.removeEventListener('keydown', onKeyDown);
              return;
            }
            const state = parentElement.__slrHotkeyState;
            if (!state || !state.data || !state.data.enabled) return;
            if (event.ctrlKey || event.metaKey || event.altKey) return;
            const active = document.activeElement;
            const activeTag = active ? active.tagName : '';
            const targetTag = event.target && event.target.tagName ? event.target.tagName : '';
            if (['INPUT', 'TEXTAREA', 'SELECT'].includes(activeTag) || ['INPUT', 'TEXTAREA', 'SELECT'].includes(targetTag)) return;
            if ((active && active.isContentEditable) || (event.target && event.target.isContentEditable)) return;
            if (active && active.closest && active.closest('[role="dialog"]')) return;
            const key = (event.key || '').toUpperCase();
            const map = { I: 'include', E: 'exclude', U: 'unsure', J: 'next', K: 'prev' };
            const action = map[key];
            if (!action) return;
            event.preventDefault();
            state.setStateValue('event', { action, key, id: crypto.randomUUID() });
          };
          document.addEventListener('keydown', onKeyDown);
        }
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


def render_screening_hotkeys(
    *,
    enabled: bool,
    target_labels: dict[str, str],
    key: str = "mac-screening-hotkeys",
) -> str | None:
    """Bind offline I/E/U/J/K screening hotkeys when focus is outside form inputs."""
    result = _screening_hotkeys(
        key=key,
        data={"enabled": bool(enabled), "target_labels": dict(target_labels)},
        default={"event": None},
        on_event_change=lambda: None,
    )
    event = result.event
    seen_key = f"{key}_seen"
    if (
        enabled
        and isinstance(event, dict)
        and event.get("action") in ("include", "exclude", "unsure", "next", "prev")
        and event.get("id")
        and event.get("id") != st.session_state.get(seen_key)
    ):
        st.session_state[seen_key] = event["id"]
        return event["action"]
    return None

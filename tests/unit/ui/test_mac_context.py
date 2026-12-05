import pytest
from slr_engine.ui.mac.context import WorkspaceContext, HeaderEvent, resolve_context, apply_header_event

PROJECTS = {"a": ["a1", "a2"], "b": ["b1"], "empty": []}


def test_empty_projects_show_scr00():
    assert resolve_context({}, WorkspaceContext("a", "a1", "04")) == WorkspaceContext(None, None, "00")


def test_switch_project_drops_foreign_protocol():
    result, consumed, create = apply_header_event(WorkspaceContext("a", "a2", "04"), HeaderEvent("1", "project", "b"), PROJECTS, None)
    assert result == WorkspaceContext("b", "b1", "04")
    assert consumed == "1" and not create
    result, _, _ = apply_header_event(result, HeaderEvent("2", "project", "empty"), PROJECTS, consumed)
    assert result.protocol_id is None


def test_unapproved_or_foreign_protocol_is_rejected():
    for value in ("b1", "draft", None):
        with pytest.raises(ValueError):
            apply_header_event(WorkspaceContext("a", "a1", "01"), HeaderEvent("1", "protocol", value), PROJECTS, None)


def test_unknown_screen_is_rejected():
    with pytest.raises(ValueError):
        apply_header_event(WorkspaceContext("a", "a1", "01"), HeaderEvent("1", "screen", "999"), PROJECTS, None)


def test_replayed_create_event_is_noop():
    current = WorkspaceContext("a", "a1", "01")
    result, consumed, create = apply_header_event(current, HeaderEvent("1", "create_project", None), PROJECTS, None)
    assert create and result == current
    assert apply_header_event(result, HeaderEvent("1", "create_project", None), PROJECTS, consumed) == (current, "1", False)


def test_removed_selection_falls_back_to_current_store():
    assert resolve_context(PROJECTS, WorkspaceContext("removed", "old", "01")) == WorkspaceContext("a", "a1", "01")
    assert resolve_context(PROJECTS, WorkspaceContext("a", "removed", "01")).protocol_id == "a1"


def test_unknown_project_action_and_event_id_are_rejected():
    for event in (HeaderEvent("1", "project", "alien"), HeaderEvent("1", "other", "a"), HeaderEvent("", "create_project", None)):
        with pytest.raises(ValueError):
            apply_header_event(WorkspaceContext("a", "a1", "01"), event, PROJECTS, None)


def test_protocol_revisions_with_same_question_have_distinct_labels():
    from slr_engine.ui.mac import context
    options=context.protocol_choices([
        {'id':'a1111111-aaaa','content':{'rq':'Cùng câu hỏi'}},
        {'id':'b2222222-bbbb','content':{'rq':'Cùng câu hỏi'}},
    ])
    assert options[0]['label']!=options[1]['label']
    assert 'a1111111' in options[0]['label'] and 'b2222222' in options[1]['label']


def test_selecting_checked_project_preserves_revision():
    current=WorkspaceContext('a','a2','02')
    updated,consumed,create=apply_header_event(current,HeaderEvent('checked','project','a'),PROJECTS,None)
    assert updated==current
    assert consumed=='checked' and not create

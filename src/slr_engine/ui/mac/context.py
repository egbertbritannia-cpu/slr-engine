"""Validate browser selections against the currently available store records."""
from dataclasses import dataclass, replace


@dataclass(frozen=True)
class WorkspaceContext:
    project_id: str | None = None
    protocol_id: str | None = None
    screen: str = "00"


@dataclass(frozen=True)
class HeaderEvent:
    event_id: str
    action: str
    value: str | None


def protocol_choices(protocols: list[dict]) -> list[dict]:
    """Immutable revision IDs distinguish amendments that keep the same RQ."""
    return [{"id": p["id"], "label": f'{p["content"]["rq"][:60]} · {p["id"][:8]} — Đã duyệt'} for p in protocols]


def resolve_context(project_protocols: dict[str, list[str]], current: WorkspaceContext) -> WorkspaceContext:
    if not project_protocols:
        return WorkspaceContext()
    project = current.project_id if current.project_id in project_protocols else next(iter(project_protocols))
    protocols = project_protocols[project]
    protocol = current.protocol_id if current.protocol_id in protocols else next(iter(protocols), None)
    screen = current.screen if current.screen in {f"{i:02}" for i in range(1, 14)} else "01"
    return WorkspaceContext(project, protocol, screen)


def apply_header_event(current: WorkspaceContext, event: HeaderEvent, project_protocols: dict[str, list[str]], consumed_event_id: str | None) -> tuple[WorkspaceContext, str | None, bool]:
    if not isinstance(event.event_id, str) or not event.event_id or len(event.event_id) > 128:
        raise ValueError("Sự kiện menu không hợp lệ.")
    if event.event_id == consumed_event_id:
        return current, consumed_event_id, False
    current = resolve_context(project_protocols, current)
    if event.action == "create_project":
        return current, event.event_id, True
    if event.action == "project":
        if event.value not in project_protocols:
            raise ValueError("Dự án không còn khả dụng.")
        if event.value != current.project_id:
            current = resolve_context(project_protocols, replace(current, project_id=event.value, protocol_id=None))
    elif event.action == "protocol":
        if event.value not in project_protocols.get(current.project_id, []):
            raise ValueError("Protocol không thuộc dự án hoặc chưa được duyệt.")
        current = replace(current, protocol_id=event.value)
    elif event.action == "screen":
        if event.value not in {f"{i:02}" for i in range(1, 14)} or not current.project_id:
            raise ValueError("Màn hình không hợp lệ.")
        current = replace(current, screen=event.value)
    else:
        raise ValueError("Lệnh menu không hợp lệ.")
    return current, event.event_id, False

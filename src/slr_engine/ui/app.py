"""Local research workspace."""

import json
import os
from datetime import date
from pathlib import Path

import streamlit as st

from slr_engine.core.store import create_project, list_projects, open_store
from slr_engine.core.jobs import interactive_model_lease, list_project_jobs, pause_job, resume_job
from slr_engine.workflows.screening.crosscheck import create_v1_packet, import_v1_reviews
from slr_engine.workflows.search.discovery import authorize_imported_search, import_records, list_papers, list_searches, parse_import, pause_search, resolve_source_error, resume_search, start_openalex_search, verify_legacy_source
from slr_engine.workflows.search.dedup import list_candidates, resolve_candidate
from slr_engine.workflows.extraction.evidence import latest_evidence_candidates
from slr_engine.workflows.protocol import amend_protocol, approve_protocol, export_protocol, import_protocol, list_protocols, save_draft, suggest_protocol_recorded
from slr_engine.workflows.reporting.exporting import export_snapshot
from slr_engine.workflows.reporting.quality import readiness
from slr_engine.workflows.review.stages import STAGES, latest_reviews, project_overview, record_review, review_freshness
from slr_engine.workflows.synthesis.synthesis import list_claims, list_gaps, retract_claim, save_claim, save_gap
from slr_engine.workflows.reporting.snapshot import create_snapshot, get_snapshot
from slr_engine.workflows.review.review_notes import CATEGORIES, list_review_notes, save_review_note

from slr_engine.ui.panels import (screening_form, document_form, v2_panel, evidence_form, bulk_extraction_panel,
                                  automation_panel, snowball_panel, crosscheck_panel,
                                  contribution_panel, synthesis_panel)
from slr_engine.ui.protocol_inputs import lines, parse_fields, parse_source_queries
from slr_engine.ui.mac.shell import mac_panel, workspace_columns, render_screen_heading, render_note
from slr_engine.ui.mac.context import WorkspaceContext, apply_header_event, resolve_context
from slr_engine.ui.mac.header import render_header
from slr_engine.ui.mac.screens import get_screen
from slr_engine.ui.mac.theme import load_mac_theme
from slr_engine.ui.mac.components import render_navigation

st.set_page_config(page_title="SLR Engine", layout="wide")
load_mac_theme()

root = Path(os.environ.get("SLR_ENGINE_DATA", Path.home() / "SLR-Engine"))


STAGE_NAMES = ["Tổng quan", "Protocol", "Tìm và nhập bài", "Sàng lọc V1", "Toàn văn V2", "Snowballing", "Bằng chứng", "Kiểm chéo", "Đóng góp nhóm", "Tổng hợp", "Kiểm định", "Tác vụ", "Xuất hồ sơ"]


def set_workspace(context):
    previous = st.session_state.get("mac-context", WorkspaceContext())
    if (previous.project_id, previous.protocol_id) != (context.project_id, context.protocol_id):
        # Never reuse unsaved widgets/uploads/downloads across data owners.
        consumed = st.session_state.get("mac-consumed-event")
        st.session_state.clear()
        st.session_state["mac-consumed-event"] = consumed
    st.session_state["mac-context"] = context


@st.dialog("Tạo dự án")
def create_project_dialog():
    with st.form("mac-create-project"):
        name = st.text_input("Tên dự án", key="mac-new-project-name")
        if st.form_submit_button("Tạo dự án", type="primary"):
            try:
                with open_store(root) as db:
                    project_id = create_project(db, name)
                set_workspace(WorkspaceContext(project_id, None, "01"))
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


def main():
    with open_store(root) as db:
        projects = list_projects(db)
        choices = {p.id: p for p in projects}
        all_protocols = {p.id: list_protocols(db, p.id) for p in projects}
        project_protocols = {pid: [p["id"] for p in ps if p["status"] == "approved"] for pid, ps in all_protocols.items()}
        context = resolve_context(project_protocols, st.session_state.get("mac-context", WorkspaceContext()))
        set_workspace(context)
        protocols = all_protocols.get(context.project_id, [])
        approved = [p for p in protocols if p["status"] == "approved"]
        with st.container(key="mac-menu", gap=None):
            event = render_header([{"id":p.id,"label":p.title} for p in projects],
                [{"id":p["id"],"label":p["content"]["rq"][:80]+" — Đã duyệt"} for p in approved], context, key="mac-header")
        if event:
            try:
                updated, consumed, create = apply_header_event(context, event, project_protocols, st.session_state.get("mac-consumed-event"))
                st.session_state["mac-consumed-event"] = consumed
                if updated != context:
                    set_workspace(updated)
                    st.rerun()
                if create:
                    create_project_dialog()
            except ValueError as exc:
                st.error(str(exc))
        if context.project_id is None:
            with st.container(key="mac-content", height=800, border=False):
                render_screen_heading("Dự án nghiên cứu", pattern="teal", help_text="Chọn Dự án → Tạo dự án… trên thanh menu để bắt đầu.")
                render_note("Tạo dự án để bắt đầu chuẩn bị protocol.")
            return
        navigation, content = workspace_columns()
        project_id, revision = context.project_id, context.protocol_id
        current_page = STAGE_NAMES[int(context.screen)-1]
        with navigation:
            page = render_navigation(STAGE_NAMES, key="mac-navigation", selected=current_page)
            st.caption("Chạy cục bộ · Dữ liệu trên máy")
        if page != current_page:
            set_workspace(WorkspaceContext(project_id, revision, f"{STAGE_NAMES.index(page)+1:02}"))
            st.rerun()
        with content:
            screen = get_screen(page)
            render_screen_heading(screen.title, pattern=screen.pattern, help_text=screen.help_text)
            render_stage(db, project_id, revision, page, approved, protocols)


def render_stage(db, project_id, revision, page, approved, protocols):
    if page == "Tổng quan":
        st.subheader("Quy trình nghiên cứu")
        st.write("Protocol → Tìm kiếm → V1 → V2 → Trích dẫn → Bằng chứng → Kiểm chéo → Tổng hợp")
        if not revision:
            render_note("Duyệt protocol để xem tiến độ các bước của nghiên cứu.", tone="info")
        else:
            overview = project_overview(db, project_id, revision)
            cols = st.columns(4)
            cols[0].metric("Paper chính thức", overview["papers"])
            cols[1].metric("Chờ quyết định V1", overview["v1_pending"])
            cols[2].metric("Chờ quyết định V2", overview["v2_pending"])
            cols[3].metric("Đã nhận V2", overview["v2_included"])
            st.caption("Số liệu theo protocol đang chọn. Tình trạng PDF được đối chiếu lại khi tạo snapshot.")
            st.write(f"Lượt nhập/trang nguồn: {overview['sources']} · Chưa hoàn tất: {overview['sources_pending']} · "
                     f"Lượt tìm chưa hoàn tất: {overview['searches_pending']}")
            st.write(f"V1 đã duyệt: {overview['v1_decided']} · Giữ sang V2: {overview['v1_retained']} · "
                     f"Không lấy được toàn văn: {overview['v2_unavailable']}")
            st.write(f"Paper đã có ô bằng chứng được lưu: {overview['papers_with_saved_evidence']}")
            labels = {"protocol": "Protocol", "discovery": "Tìm kiếm", "v1": "Sàng lọc V1", "v2": "Toàn văn V2",
                      "snowball": "Snowballing", "evidence": "Bằng chứng", "crosscheck": "Kiểm chéo",
                      "quality": "Chất lượng", "synthesis": "Tổng hợp"}
            stale = [labels[stage] for stage, changed in overview["review_stale"].items() if changed]
            if stale:
                render_note("Cần xem lại: " + ", ".join(stale) + ". Đầu vào đã thay đổi sau lần xác nhận trước.", tone="warning")
            statuses = {"approved": "Đã xác nhận", "reviewing": "Đang kiểm tra", "needs_changes": "Cần điều chỉnh"}
            st.dataframe([{"Giai đoạn": labels[stage],
                           "Kiểm định": ("Cần xem lại" if overview["review_stale"].get(stage) else
                                          statuses.get(overview["reviews"].get(stage, {}).get("status"), "Chưa ghi nhận")),
                           "Ghi chú": overview["reviews"].get(stage, {}).get("note", "")}
                          for stage in STAGES], hide_index=True, use_container_width=True)
            st.caption("Ghi hoặc thay đổi xác nhận ở mục Kiểm định; trạng thái có thể cần xem lại nếu đầu vào thay đổi.")
    elif page == "Protocol":
        st.subheader("Tạo protocol")
        def protocol_key(field):
            return f"protocol_{project_id}_{field}"
        with st.expander("Gợi ý từ đề tài"):
            topic = st.text_area("Đề tài hoặc câu hỏi ban đầu")
            suggestion_model = st.text_input("Model gợi ý", value="qwen3.5:4b")
            if st.button("Tạo gợi ý protocol"):
                try:
                    with interactive_model_lease(db):
                        record = suggest_protocol_recorded(db, project_id, topic, suggestion_model)
                        st.session_state[protocol_key("suggestion")] = record["output"]
                        st.session_state[protocol_key("suggestion_id")] = record["id"]
                except Exception as exc:
                    st.error(str(exc))
            suggestion = st.session_state.get(protocol_key("suggestion"))
            if suggestion is None:
                saved_suggestion = db.connection.execute(
                    "SELECT id,output FROM ai_protocol_suggestions WHERE project_id=? AND status='reviewing' ORDER BY rowid DESC LIMIT 1",
                    (project_id,),
                ).fetchone()
                if saved_suggestion:
                    st.session_state[protocol_key("suggestion_id")] = saved_suggestion[0]
                    suggestion = json.loads(saved_suggestion[1])
            if suggestion:
                st.caption("Gợi ý cần được kiểm tra và chỉnh sửa trước khi duyệt.")
                st.json(suggestion)
                suggestion_record = db.connection.execute(
                    """SELECT topic,model,model_digest,runtime,prompt_hash,created_at,status,error
                       FROM ai_protocol_suggestions WHERE project_id=? AND id=?""",
                    (project_id, st.session_state.get(protocol_key("suggestion_id"))),
                ).fetchone()
                if suggestion_record:
                    with st.expander("Thông tin lượt gợi ý protocol"):
                        st.json(dict(zip(("đề tài", "mô hình", "phiên bản mô hình", "runtime",
                                          "hash prompt", "ngày", "trạng thái", "lỗi"), suggestion_record)))
                if st.button("Đưa gợi ý vào biểu mẫu"):
                    for field in ("rq", "p", "i", "c", "o", "search_string"):
                        value = suggestion.get(field)
                        st.session_state[protocol_key(field)] = value if isinstance(value, str) else ""
                    for field in ("inclusion", "exclusion", "branches"):
                        value = suggestion.get(field)
                        st.session_state[protocol_key(field)] = "\n".join(
                            item.strip() for item in value if isinstance(item, str) and item.strip()
                        ) if isinstance(value, list) else ""
                    st.rerun()
        if approved:
            with st.expander("Bắt đầu bản sửa từ protocol đã duyệt"):
                previous_id = st.selectbox("Protocol gốc", [item["id"] for item in approved],
                    format_func=lambda key: next(item["content"].get("rq", "") for item in approved if item["id"] == key))
                if st.button("Nạp nội dung để sửa"):
                    original = next(item["content"] for item in approved if item["id"] == previous_id)
                    for field in ("rq", "initial_gap", "min_year", "search_string"):
                        st.session_state[protocol_key(field)] = str(original.get(field) or "")
                    for field in ("p", "i", "c", "o"):
                        st.session_state[protocol_key(field)] = str((original.get("pico") or {}).get(field.upper()) or "")
                    for field in ("sources", "inclusion", "exclusion"):
                        st.session_state[protocol_key(field)] = "\n".join(original.get(field) or [])
                    st.session_state[protocol_key("source_queries")] = "\n".join(
                        f"{source} | {query}" for source, query in (original.get("source_queries") or {}).items()
                    )
                    st.session_state[protocol_key("branches")] = "\n".join(
                        branch.get("description", "") for branch in original.get("branches", [])
                    )
                    st.session_state[protocol_key("profile")] = original.get("profile", "Tùy chỉnh")
                    st.session_state[protocol_key("parent")] = previous_id
                    try:
                        st.session_state[protocol_key("end_date")] = date.fromisoformat(original.get("end_date") or "")
                    except ValueError:
                        st.session_state[protocol_key("end_date")] = date.today()
                    for section, fields in (
                        ("pilot", ("min_reference", "min_recall", "min_precision", "max_false_exclusions", "max_invalid_outputs")),
                        ("crosscheck", ("v1_ratio", "evidence_ratio", "max_cell_disagreement")),
                        ("quality_gates", ("min_papers", "tool_ratio", "numeric_ratio", "limitations_ratio", "require_metric", "tool_field", "result_field", "limitations_field", "metric_field")),
                    ):
                        for field in fields:
                            if field in (original.get(section) or {}):
                                value = original[section][field]
                                if field in ("min_reference", "max_false_exclusions", "max_invalid_outputs", "min_papers"):
                                    value = int(value)
                                elif field in ("min_recall", "min_precision", "v1_ratio", "evidence_ratio", "max_cell_disagreement", "tool_ratio", "numeric_ratio", "limitations_ratio"):
                                    value = float(value)
                                st.session_state[protocol_key(field)] = value
                    st.session_state[protocol_key("custom_fields")] = "\n".join(
                        f"{field['name']}:{field['type']}" for field in original.get("evidence_fields", [])
                    )
                    st.session_state[protocol_key("snowball_enabled")] = original.get("snowballing", {}).get("enabled", True)
                    st.session_state[protocol_key("counter_required")] = original.get("synthesis", {}).get("require_counter_search", True)
                    st.session_state[protocol_key("ai_evaluation")] = json.dumps(original.get("ai_evaluation", {}), ensure_ascii=False)
                    st.session_state[protocol_key("rag_max_context_chars")] = int(
                        (original.get("rag") or {}).get("max_context_chars", 12000)
                    )
                    st.rerun()
        profile = st.selectbox("Mẫu", ["Tùy chỉnh", "SWT302 W7"], key=protocol_key("profile"))
        with st.form("protocol"):
            st.caption("Làm độc lập: chọn Tùy chỉnh và ghi rõ cách kiểm chéo; SWT302 giữ các điều kiện của môn học.")
            question_cols = st.columns(2)
            rq = question_cols[0].text_area("Câu hỏi nghiên cứu", key=protocol_key("rq"))
            initial_gap = question_cols[1].text_area("Khoảng trống dự kiến ban đầu", key=protocol_key("initial_gap"))
            pico_cols = st.columns(4)
            p = pico_cols[0].text_input("P — đối tượng hoặc bối cảnh", key=protocol_key("p"))
            i = pico_cols[1].text_input("I — phương pháp hoặc can thiệp", key=protocol_key("i"))
            c = pico_cols[2].text_input("C — đối chứng", key=protocol_key("c"))
            o = pico_cols[3].text_input("O — kết quả", key=protocol_key("o"))
            search_cols = st.columns(2)
            sources = search_cols[0].text_area("Nguồn tìm kiếm, mỗi dòng một nguồn", value="OpenAlex", key=protocol_key("sources"))
            query = search_cols[1].text_area("Chuỗi tìm kiếm", key=protocol_key("search_string"))
            source_queries = st.text_area("Truy vấn riêng theo nguồn, mỗi dòng Nguồn | Truy vấn",
                help="Để trống nếu dùng chung chuỗi tìm kiếm. Tên OpenAlex được dùng cho tìm kiếm trực tiếp.",
                key=protocol_key("source_queries"))
            min_year = st.text_input("Năm xuất bản bắt đầu, nếu có", help="Áp dụng làm bộ lọc cho tìm kiếm OpenAlex; với nguồn nhập ngoài, cần tự áp dụng và ghi trong nhật ký nguồn.", key=protocol_key("min_year"))
            end_date = st.date_input("Ngày dừng tìm kiếm", key=protocol_key("end_date"))
            criteria_cols = st.columns(2)
            inclusion = criteria_cols[0].text_area("Tiêu chí chọn, mỗi dòng một tiêu chí", key=protocol_key("inclusion"))
            exclusion = criteria_cols[1].text_area("Tiêu chí loại, mỗi dòng một tiêu chí", key=protocol_key("exclusion"))
            branches = st.text_area("Nhánh đủ điều kiện, mỗi dòng là một điều kiện đầy đủ",
                                    help="Một nhánh phù hợp có thể giữ bài. Các tiêu chí loại được xét riêng.",
                                    key=protocol_key("branches"))
            min_reference = st.number_input("Số bài tối thiểu có nhãn tham chiếu trong pilot", min_value=1, value=24, key=protocol_key("min_reference"))
            min_recall = st.number_input("Recall tối thiểu cho nhóm giữ lại", min_value=0.0, max_value=1.0, value=1.0, step=0.01, key=protocol_key("min_recall"))
            min_precision = st.number_input("Precision tối thiểu cho nhóm giữ lại", min_value=0.0, max_value=1.0, value=0.0, step=0.01, key=protocol_key("min_precision"))
            max_false_exclusions = st.number_input("Số bài loại nhầm tối đa trong pilot", min_value=0, value=0, key=protocol_key("max_false_exclusions"))
            max_invalid_outputs = st.number_input("Số đầu ra model không hợp lệ tối đa", min_value=0, value=0, key=protocol_key("max_invalid_outputs"))
            ai_evaluation_config = st.text_area(
                "Cấu hình đánh giá AI dạng JSON",
                value="{}",
                help='Ví dụ {"k": 5, "reading_budget": 20, "thresholds": {"recall_at_k": 0.8}}',
                key=protocol_key("ai_evaluation"),
            )
            rag_max_context = st.number_input(
                "Giới hạn ngữ cảnh RAG theo ký tự",
                min_value=1000, max_value=200000, value=12000, step=1000,
                help="Chọn phù hợp với giới hạn ngữ cảnh của mô hình Ollama.",
                key=protocol_key("rag_max_context_chars"),
            )
            v1_ratio = st.number_input("Tỷ lệ kiểm chéo V1", min_value=0.0, max_value=1.0, value=0.20, step=0.05,
                                       disabled=profile == "SWT302 W7", key=protocol_key("v1_ratio"))
            evidence_ratio = st.number_input("Tỷ lệ kiểm chéo bằng chứng", min_value=0.0, max_value=1.0,
                                             value=0.20, step=0.05, disabled=profile == "SWT302 W7", key=protocol_key("evidence_ratio"))
            disagreement_threshold = st.number_input("Ngưỡng ô lệch cần rà toàn bảng", min_value=0.0, max_value=1.0,
                                                      value=0.10, step=0.05, disabled=profile == "SWT302 W7", key=protocol_key("max_cell_disagreement"))
            min_papers = st.number_input("P1 — số paper tối thiểu", min_value=0, value=12, disabled=profile == "SWT302 W7", key=protocol_key("min_papers"))
            min_tool = st.number_input("P2 — tỷ lệ có Tool/LLM", min_value=0.0, max_value=1.0, value=0.90, step=0.05,
                                       disabled=profile == "SWT302 W7", key=protocol_key("tool_ratio"))
            min_numeric = st.number_input("P3 — tỷ lệ kết quả số", min_value=0.0, max_value=1.0, value=0.50, step=0.05,
                                          disabled=profile == "SWT302 W7", key=protocol_key("numeric_ratio"))
            min_limitations = st.number_input("P4 — tỷ lệ có hạn chế", min_value=0.0, max_value=1.0, value=0.50, step=0.05,
                                              disabled=profile == "SWT302 W7", key=protocol_key("limitations_ratio"))
            require_metric = st.checkbox("P5 — yêu cầu metric cụ thể", value=True, disabled=profile == "SWT302 W7", key=protocol_key("require_metric"))
            custom_fields = st.text_area("Trường bằng chứng tùy chỉnh, mỗi dòng Tên:text/number/url",
                                         disabled=profile == "SWT302 W7", key=protocol_key("custom_fields"))
            tool_field = st.text_input("Tên trường Tool/LLM", value="Tool/LLM", disabled=profile == "SWT302 W7", key=protocol_key("tool_field"))
            result_field = st.text_input("Tên trường kết quả", value="Kết quả", disabled=profile == "SWT302 W7", key=protocol_key("result_field"))
            limitations_field = st.text_input("Tên trường hạn chế", value="Hạn chế", disabled=profile == "SWT302 W7", key=protocol_key("limitations_field"))
            metric_field = st.text_input("Tên trường metric", value="Metric", disabled=profile == "SWT302 W7", key=protocol_key("metric_field"))
            snowball_enabled = st.checkbox("Thực hiện snowballing", value=True, disabled=profile == "SWT302 W7", key=protocol_key("snowball_enabled"))
            counter_required = st.checkbox("Yêu cầu tìm phản chứng bổ sung", value=True, disabled=profile == "SWT302 W7", key=protocol_key("counter_required"))
            parent = st.selectbox("Phiên bản gốc khi sửa protocol", [""] + [p["id"] for p in approved],
                                  format_func=lambda value: "Tạo mới" if not value else value, key=protocol_key("parent"))
            amendment_reason = st.text_input("Lý do sửa, nếu chọn phiên bản gốc")
            reviewer = st.text_input("Người duyệt")
            submitted = st.form_submit_button("Lưu và duyệt protocol")
            if submitted:
                try:
                    content = {"profile": profile, "rq": rq, "initial_gap": initial_gap,
                        "pico": {"P": p, "I": i, "C": c, "O": o},
                        "sources": lines(sources), "min_year": min_year, "end_date": end_date.isoformat(),
                        "search_string": query, "source_queries": parse_source_queries(source_queries),
                        "ai_evaluation": json.loads(ai_evaluation_config or "{}"),
                        "rag": {"max_context_chars": int(rag_max_context)},
                        "inclusion": lines(inclusion), "exclusion": lines(exclusion),
                        "branches": [{"id": f"B{index + 1}", "description": text} for index, text in enumerate(lines(branches))],
                        "pilot": {"min_reference": int(min_reference), "min_recall": float(min_recall),
                                  "min_precision": float(min_precision),
                                  "max_false_exclusions": int(max_false_exclusions),
                                  "max_invalid_outputs": int(max_invalid_outputs)},
                        "crosscheck": {"v1_ratio": float(v1_ratio), "evidence_ratio": float(evidence_ratio),
                                       "evidence_min_papers": 3 if profile == "SWT302 W7" else 0,
                                       "max_cell_disagreement": float(disagreement_threshold)},
                        "quality_gates": {"min_papers": int(min_papers), "tool_ratio": float(min_tool),
                                          "numeric_ratio": float(min_numeric), "limitations_ratio": float(min_limitations),
                                          "require_metric": bool(require_metric),
                                          "tool_field": tool_field, "result_field": result_field,
                                          "limitations_field": limitations_field, "metric_field": metric_field},
                        "evidence_fields": parse_fields(custom_fields) if profile != "SWT302 W7" else [],
                        "snowballing": {"enabled": bool(snowball_enabled)},
                        "synthesis": {"require_counter_search": bool(counter_required)}}
                    draft = amend_protocol(db, parent, content, reviewer, amendment_reason) if parent else save_draft(db, project_id, content)
                    approve_protocol(db, draft, reviewer)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        if protocols:
            st.subheader("Lịch sử protocol")
            st.dataframe([{"Câu hỏi": p["content"].get("rq", ""), "Trạng thái": p["status"],
                           "Ngày tạo": p["created_at"], "Người duyệt": p["approved_by"]} for p in protocols],
                         hide_index=True, use_container_width=True)
        with st.expander("Trao đổi protocol bằng file"):
            st.caption("Gói chứa nội dung và hash protocol; người nhập cần đọc và tự duyệt trước khi sử dụng.")
            if approved:
                protocol_id = st.selectbox("Protocol để xuất", [item["id"] for item in approved],
                                           format_func=lambda key: next(item["content"].get("rq", "") for item in approved if item["id"] == key))
                st.download_button("Tải protocol", export_protocol(db, protocol_id), file_name="slr-protocol.json", mime="application/json")
            protocol_upload = st.file_uploader("Protocol cần nhập", type=["json"], key="protocol_upload")
            importing_actor = st.text_input("Người duyệt protocol nhập")
            if protocol_upload:
                try:
                    preview = json.loads(protocol_upload.getvalue().decode("utf-8-sig"))
                    st.json(preview.get("content", {}))
                except (UnicodeError, ValueError, AttributeError):
                    st.error("Không đọc được nội dung protocol.")
            if st.button("Duyệt và nhập protocol", disabled=protocol_upload is None):
                try:
                    import_protocol(db, project_id, protocol_upload.getvalue(), importing_actor)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    elif not revision:
        render_note("Hãy duyệt protocol trước khi tiếp tục.", tone="warning")
    elif page == "Tìm và nhập bài":
        st.subheader("Tìm trên OpenAlex")
        if not os.environ.get("OPENALEX_API_KEY"):
            render_note("Chưa cấu hình OPENALEX_API_KEY. Truy xuất cursor sau trang đầu cần khóa OpenAlex.", tone="info")
        active_protocol = next(item["content"] for item in approved if item["id"] == revision)
        default_query = ((active_protocol.get("source_queries") or {}).get("OpenAlex")
                         or active_protocol.get("search_string") or "")
        search_query = st.text_input("Truy vấn OpenAlex", value=default_query, key=f"search_{revision}")
        search_exploratory = st.checkbox("Lượt tìm thăm dò", help="Kết quả thăm dò không tự đi vào tập chính thức hoặc hồ sơ xuất.")
        search_reviewer = st.text_input("Người duyệt truy vấn bổ sung")
        search_reason = st.text_input("Lý do nếu khác truy vấn trong protocol")
        if st.button("Bắt đầu tìm kiếm"):
            try:
                start_openalex_search(db, project_id, revision, search_query,
                                      reviewer=search_reviewer, reason=search_reason,
                                      scope="exploratory" if search_exploratory else "official")
                st.rerun()
            except Exception as exc:
                st.error(f"Không hoàn thành truy vấn: {exc}")
        with st.expander("Tìm trên Semantic Scholar"):
            from slr_engine.workflows.search.source_adapters import start_source_search
            semantic_default = ((active_protocol.get("source_queries") or {}).get("Semantic Scholar")
                                or active_protocol.get("search_string") or "")
            semantic_query = st.text_input("Truy vấn Semantic Scholar", value=semantic_default)
            if st.button("Bắt đầu tìm trên Semantic Scholar"):
                try:
                    start_source_search(db, project_id, revision, "Semantic Scholar", semantic_query,
                                        reviewer=search_reviewer, reason=search_reason,
                                        scope="exploratory" if search_exploratory else "official")
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        searches = list_searches(db, project_id, revision)
        if searches:
            st.dataframe(searches, hide_index=True, use_container_width=True)
            search_id = st.selectbox("Lượt tìm kiếm", [item["id"] for item in searches])
            c1, c2, c3 = st.columns(3)
            if c1.button("Tạm dừng tìm kiếm"):
                pause_search(db, search_id)
                st.rerun()
            if c2.button("Tiếp tục tìm kiếm"):
                try:
                    resume_search(db, search_id)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if c3.button("Cập nhật trạng thái"):
                st.rerun()
        st.subheader("Nhập kết quả tìm kiếm")
        source = st.text_input("Nguồn dữ liệu", "OpenAlex")
        query = st.text_input("Truy vấn đã sử dụng")
        import_purpose = st.selectbox("Mục đích bản nhập", ["main", "counter"],
                                      format_func=lambda value: "Tìm kiếm chính" if value == "main" else "Tìm phản chứng")
        import_exploratory = st.checkbox("Bản nhập thăm dò", disabled=import_purpose == "counter")
        import_reviewer = st.text_input("Người duyệt bản nhập")
        import_reason = st.text_input("Lý do và ngữ cảnh bản nhập")
        upload = st.file_uploader("Chọn file CSV, RIS hoặc BibTeX", type=["csv", "ris", "bib"])
        if st.button("Nhập bản ghi", disabled=upload is None):
            try:
                if not query.strip():
                    raise ValueError("Cần ghi truy vấn đã dùng cho nguồn dữ liệu.")
                if import_purpose == "counter" and (not import_reviewer.strip() or not import_reason.strip()):
                    raise ValueError("Bản nhập phản chứng cần reviewer và lý do.")
                data = upload.getvalue()
                result = import_records(db, project_id, revision, source, parse_import(data, upload.name.rsplit(".", 1)[-1]),
                                        raw=data, query=query, filename=upload.name,
                                        scope="exploratory" if import_exploratory else "official")
                if import_purpose == "counter":
                    authorize_imported_search(db, project_id, revision, result["run_id"], purpose="counter",
                                              reviewer=import_reviewer, reason=import_reason)
                render_note(f"Đã nhận {result['received']} bản ghi, tạo {result['created']} bài, gộp {result['duplicates']} bản trùng.", tone="success")
            except Exception as exc:
                st.error(str(exc))
        st.dataframe(list_papers(db, project_id, revision, include_exploratory=True), hide_index=True, use_container_width=True)
        with st.expander("Tệp nguồn và hash"):
            source_rows = db.connection.execute("""
                SELECT id,source,scope,created_at,raw_sha256 FROM source_runs
                WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC
            """, (project_id, revision)).fetchall()
            st.dataframe([dict(zip(("id", "nguồn", "phạm vi", "ngày", "sha256"), row))
                          for row in source_rows], hide_index=True, use_container_width=True)
            legacy_sources = [row for row in source_rows if not row[4]]
            if legacy_sources:
                st.caption("Nguồn cũ chưa lưu hash: chỉ xác nhận sau khi đối chiếu với SHA-256 đã lưu độc lập của tệp gốc.")
                legacy_id = st.selectbox("Nguồn cần xác nhận hash", [row[0] for row in legacy_sources])
                legacy_hash = st.text_input("SHA-256 gốc đã đối chiếu")
                legacy_actor = st.text_input("Người xác nhận hash")
                legacy_reason = st.text_input("Căn cứ đối chiếu hash")
                if st.button("Xác nhận hash nguồn cũ"):
                    try:
                        verify_legacy_source(db, project_id, revision, legacy_id, legacy_hash, legacy_actor, legacy_reason)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
        source_errors = db.connection.execute("""
            SELECT e.id,e.reason,e.raw FROM source_errors e JOIN source_runs r ON r.id=e.run_id
            WHERE r.project_id=? AND r.protocol_id=? AND e.status='pending' ORDER BY e.rowid
        """, (project_id, revision)).fetchall()
        if source_errors:
            st.subheader("Bản ghi nguồn thiếu thông tin")
            st.dataframe([dict(zip(("id", "lỗi", "dữ liệu gốc"), row)) for row in source_errors],
                         hide_index=True, use_container_width=True)
            error_id = st.selectbox("Bản ghi không thể sàng lọc", [row[0] for row in source_errors])
            actor = st.text_input("Người phân xử bản ghi lỗi")
            reason = st.text_input("Lý do bản ghi không sử dụng được")
            if st.button("Ghi nhận bản ghi không sử dụng được"):
                try:
                    resolve_source_error(db, project_id, error_id, actor, reason)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        candidates = [item for item in list_candidates(db, project_id) if item["status"] == "open"]
        if candidates:
            st.subheader("Bản ghi cần phân xử trùng")
            st.dataframe(candidates, hide_index=True, use_container_width=True)
            chosen = st.selectbox("Ứng viên", [item["id"] for item in candidates])
            action = st.selectbox("Quyết định", ["keep_both", "keep_a", "keep_b"],
                format_func=lambda value: {"keep_both": "Giữ cả hai", "keep_a": "Giữ paper A", "keep_b": "Giữ paper B"}[value])
            actor = st.text_input("Người phân xử trùng")
            if st.button("Lưu quyết định khử trùng"):
                try:
                    resolve_candidate(db, project_id, chosen, action, actor)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    elif page in ("Sàng lọc V1", "Toàn văn V2", "Bằng chứng"):
        papers = list_papers(db, project_id, revision)
        if page == "Sàng lọc V1":
            pilot_papers = list_papers(db, project_id, revision, include_exploratory=True)
            if pilot_papers:
                automation_panel(db, project_id, revision, pilot_papers)
        if not papers:
            render_note("Chưa có paper từ nguồn chính thức của protocol này. Có thể dùng nguồn thăm dò cho pilot.", tone="info")
            return
        paper_lookup = {paper["id"]: paper for paper in papers}
        paper_choices = list(paper_lookup)
        if page == "Sàng lọc V1":
            full_run = db.connection.execute(
                "SELECT id FROM screening_runs WHERE project_id=? AND protocol_id=? AND mode='full' ORDER BY rowid DESC LIMIT 1",
                (project_id, revision),
            ).fetchone()
            if full_run:
                from slr_engine.ai.active_learning import prioritize_v1
                try:
                    prioritized = prioritize_v1(db, full_run[0])
                    paper_choices = [paper_id for paper_id in prioritized if paper_id in paper_lookup]
                    paper_choices += [paper_id for paper_id in paper_lookup if paper_id not in set(paper_choices)]
                except ImportError:
                    render_note("Cần cài scikit-learn để sắp xếp theo active learning.", tone="warning")
        paper_id = st.selectbox("Paper", paper_choices,
                                format_func=lambda key: paper_lookup[key]["title"])
        paper = paper_lookup[paper_id]
        st.caption(f"Năm: {paper['year'] or '—'}  ·  DOI: {paper['doi'] or '—'}")
        st.write(paper["abstract"] or "Chưa có abstract.")
        if page == "Sàng lọc V1":
            screening_form(db, project_id, revision, paper_id, "V1")
        elif page == "Toàn văn V2":
            document_form(db, project_id, paper_id)
            v2_panel(db, project_id, revision, paper_id)
            screening_form(db, project_id, revision, paper_id, "V2")
        else:
            bulk_extraction_panel(db, project_id, revision, papers)
            evidence_form(db, project_id, revision, paper_id)
    elif page == "Snowballing":
        snowball_panel(db, project_id, revision)
    elif page == "Kiểm chéo":
        st.subheader("Kiểm chéo độc lập V1")
        st.caption("Phiếu chỉ chứa tiêu đề và abstract. Người kiểm chéo điền nhãn, lý do và tên vào file.")
        seed = st.number_input("Seed chọn mẫu", min_value=0, value=42)
        ratio = st.number_input("Tỷ lệ mẫu", min_value=0.01, max_value=1.0, value=0.20, step=0.01)
        if st.button("Tạo phiếu kiểm chéo"):
            try:
                packet_id, data = create_v1_packet(db, project_id, revision, int(seed), float(ratio))
                st.session_state["packet"] = (project_id, revision, packet_id, data)
            except ValueError as exc:
                st.error(str(exc))
        if st.session_state.get("packet", (None, None))[:2] == (project_id, revision):
            _, _, packet_id, data = st.session_state["packet"]
            st.write(f"Mã phiếu: {packet_id}")
            st.download_button("Tải phiếu CSV", data, file_name="v1-review.csv", mime="text/csv")
        packet_id = st.text_input("Mã phiếu cần nhập")
        reviewed = st.file_uploader("Phiếu CSV đã hoàn thành", type=["csv"])
        if st.button("Nhập kết quả kiểm chéo", disabled=not reviewed or not packet_id):
            try:
                count = import_v1_reviews(db, packet_id.strip(), reviewed.getvalue())
                render_note(f"Đã nhập {count} quyết định kiểm chéo.", tone="success")
            except (ValueError, UnicodeError) as exc:
                st.error(str(exc))
        crosscheck_panel(db, project_id, revision)
    elif page == "Đóng góp nhóm":
        contribution_panel(db, project_id, revision)
    elif page == "Tổng hợp":
        st.subheader("Nhận định theo câu hỏi nghiên cứu")
        claims = list_claims(db, project_id, revision)
        st.dataframe(claims, hide_index=True, use_container_width=True)
        if claims:
            with st.expander("Thu hồi nhận định cần sửa"):
                claim_lookup = {item["id"]: item for item in claims}
                claim_to_retract = st.selectbox("Nhận định", list(claim_lookup),
                    format_func=lambda key: claim_lookup[key]["claim"][:100])
                retract_actor = st.text_input("Người thu hồi nhận định")
                retract_reason = st.text_input("Lý do thu hồi nhận định")
                if st.button("Thu hồi nhận định"):
                    try:
                        retract_claim(db, project_id, revision, claim_to_retract, retract_actor, retract_reason)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
        synthesis_panel(db, project_id, revision)
        st.subheader("Phạm vi và hạn chế của review")
        st.dataframe(list_review_notes(db, project_id, revision), hide_index=True, use_container_width=True)
        with st.form("review-limitations"):
            category = st.selectbox("Loại hạn chế", list(CATEGORIES), format_func=lambda key: CATEGORIES[key])
            note = st.text_area("Mô tả phạm vi hoặc hạn chế")
            reviewer = st.text_input("Người duyệt mô tả")
            if st.form_submit_button("Lưu hạn chế review"):
                try:
                    save_review_note(db, project_id, revision, category, note, reviewer)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        evidence = latest_evidence_candidates(db, project_id, revision)
        st.caption("Nguồn và quyết định V2 của bằng chứng được kiểm tra khi lưu nhận định hoặc gap.")
        lookup = {item["id"]: item for item in evidence}
        with st.form("claim"):
            rq = st.text_input("Câu hỏi nghiên cứu")
            claim = st.text_area("Nhận định")
            selected = st.multiselect("Bằng chứng", list(lookup),
                format_func=lambda key: f"{lookup[key]['title']} — {lookup[key]['field']}: {lookup[key]['value'][:80]}")
            counter = st.multiselect("Bằng chứng trái chiều", list(lookup),
                format_func=lambda key: f"{lookup[key]['title']} — {lookup[key]['field']}: {lookup[key]['value'][:80]}")
            actor = st.text_input("Người duyệt")
            if st.form_submit_button("Lưu nhận định"):
                try:
                    save_claim(db, project_id, revision, rq, claim, selected, actor, counter)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        st.subheader("Khoảng trống nghiên cứu")
        st.dataframe(list_gaps(db, project_id, revision), hide_index=True, use_container_width=True)
        with st.form("research-gap"):
            rq = st.text_input("RQ liên quan")
            statement = st.text_area("Câu mô tả khoảng trống")
            gap_type = st.selectbox("Loại khoảng trống", ["GAP-T", "GAP-M", "GAP-D", "GAP-C"])
            supporting = st.multiselect("Bằng chứng nêu hạn chế", list(lookup),
                format_func=lambda key: f"{lookup[key]['title']} — {lookup[key]['field']}")
            counter = st.multiselect("Bằng chứng trái chiều hoặc đã giải quyết", list(lookup),
                format_func=lambda key: f"{lookup[key]['title']} — {lookup[key]['field']}")
            solved = st.multiselect("Bằng chứng giải quyết hạn chế", list(lookup),
                format_func=lambda key: f"{lookup[key]['title']} — {lookup[key]['field']}")
            feasibility = st.text_area("Đánh giá khả thi và phương án thu hẹp")
            actor = st.text_input("Người duyệt gap")
            if st.form_submit_button("Lưu gap"):
                try:
                    save_gap(db, project_id, revision, rq, statement, gap_type, supporting, counter, solved, feasibility, actor)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    elif page == "Kiểm định":
        st.subheader("Kiểm định từng giai đoạn")
        reviews = latest_reviews(db, project_id, revision)
        stale = review_freshness(db, project_id, revision, reviews)
        st.dataframe([{"Giai đoạn": stage, "Trạng thái": "Cần xem lại" if stale.get(stage) else reviews.get(stage, {}).get("status", "Chưa ghi nhận"),
                       "Ghi chú": reviews.get(stage, {}).get("note", "")} for stage in STAGES],
                     hide_index=True, use_container_width=True)
        with st.form("stage-review"):
            stage = st.selectbox("Giai đoạn", STAGES)
            status = st.selectbox("Kết quả kiểm định", ["reviewing", "approved", "needs_changes"],
                                  format_func=lambda x: {"reviewing": "Đang kiểm tra", "approved": "Đã xác nhận", "needs_changes": "Cần điều chỉnh"}[x])
            actor = st.text_input("Người kiểm định")
            note = st.text_area("Nhận xét")
            if st.form_submit_button("Lưu kết quả"):
                try:
                    record_review(db, project_id, revision, stage, status, actor, note)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    elif page == "Tác vụ":
        st.subheader("Tiến độ xử lý")
        jobs = list_project_jobs(db, project_id)
        st.dataframe(jobs, hide_index=True, use_container_width=True)
        if jobs:
            from slr_engine.ai.agents.agent_runs import agent_result
            with st.expander("Chi tiết tác vụ theo vai trò"):
                selected_job = st.selectbox("Tác vụ để kiểm tra", [job["id"] for job in jobs])
                st.json(agent_result(db, selected_job))
            pending_jobs = [job["id"] for job in jobs if job["status"] == "pending"]
            if pending_jobs:
                pause_id = st.selectbox("Tác vụ đang chờ", pending_jobs)
                if st.button("Tạm dừng tác vụ đang chờ"):
                    pause_job(db, pause_id)
                    st.rerun()
        failed = [job for job in jobs if job["status"] in ("failed", "paused")]
        if failed:
            job_id = st.selectbox("Tác vụ cần chạy lại", [job["id"] for job in failed])
            if st.button("Chạy lại tác vụ"):
                try:
                    job = next(item for item in failed if item["id"] == job_id)
                    if job["kind"] in ("openalex_page", "semantic_scholar_page"):
                        resume_search(db, job["payload"]["batch_id"])
                    else:
                        resume_job(db, job_id)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        if st.button("Làm mới tiến độ"):
            st.rerun()
    elif page == "Xuất hồ sơ":
        st.subheader("Hồ sơ nghiên cứu")
        snapshot_key = f"export_snapshot_{project_id}_{revision}"
        if st.button("Tạo snapshot"):
            try:
                st.session_state[snapshot_key] = create_snapshot(db, revision)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
        snapshots = db.connection.execute(
            "SELECT id,created_at FROM snapshots WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
            (project_id, revision),
        ).fetchall()
        if snapshots:
            snapshot_id = st.selectbox("Snapshot", [row[0] for row in snapshots],
                format_func=lambda key: next(row[1] for row in snapshots if row[0] == key),
                key=snapshot_key)
            snapshot = get_snapshot(db, snapshot_id)
            state = readiness(snapshot["content"])
            st.write("Trạng thái:", "Đủ điều kiện" if state["ready"] else "Còn nội dung cần xử lý")
            if state["problems"]:
                render_note(f'Còn {len(state["problems"])} điều kiện chưa đạt. Xem chi tiết trước khi xuất hồ sơ chính thức.', tone="warning")
                with st.expander("Các điều kiện cần xử lý"):
                    for problem in state["problems"]:
                        st.write("• " + problem)
            kind = st.selectbox("Loại hồ sơ", ["draft", "official"],
                                format_func=lambda value: "Bản nháp" if value == "draft" else "Chính thức")
            if st.button("Chuẩn bị hồ sơ"):
                try:
                    st.session_state["export"] = (snapshot_id, kind, export_snapshot(db, snapshot_id, kind))
                except ValueError as exc:
                    st.error(str(exc))
            prepared = st.session_state.get("export")
            if prepared and prepared[0] == snapshot_id and prepared[1] == kind:
                st.download_button("Tải hồ sơ", prepared[2], file_name=f"slr-{kind}.zip", mime="application/zip")
            with st.expander("Dữ liệu PRISMA, chất lượng và kiểm chéo"):
                st.json({"prisma": state["prisma"], "quality": state["gates"], "crosscheck": state["crosscheck"]}, expanded=False)




if __name__ == "__main__":
    with mac_panel("Không gian nghiên cứu", key="mac-window"):
        main()

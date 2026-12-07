"""Local research workspace."""

import csv
import io
import json
import random
import re

import streamlit as st
from slr_engine.ui.mac.components import retracted_badge_html
from slr_engine.ui.mac.shell import render_note

from slr_engine.workflows.screening.crosscheck import (
    create_evidence_packet, import_evidence_packet,
    resolve_conflict, save_evidence_review,
)
from slr_engine.workflows.screening.automation import (
    approve_pilot, approve_proposals, create_screening_run, export_pilot_reference, freeze_screening_input,
    import_pilot_reference, pending_living_v1_papers, pilot_report, save_reference, set_run_paused, start_pilot,
)
from slr_engine.workflows.search.discovery import list_papers, start_openalex_search
from slr_engine.workflows.extraction.documents import (
    attach_pdf,
    crop_pdf_region,
    extract_page_tables,
    latest_document,
    pdf_sanity_checks,
    render_page_with_highlight,
    resolve_open_pdf,
    transcribe_page,
)
from slr_engine.workflows.extraction.evidence import FIELDS, evidence_for, save_evidence
from slr_engine.workflows.extraction.extraction import (
    approve_evidence_proposal,
    field_acceptance_telemetry,
    set_extraction_paused,
    start_extraction,
)
from slr_engine.workflows.extraction.studies import create_study, link_paper_to_study, list_studies
from slr_engine.workflows.extraction.xlsx_io import export_extraction_workbook
from slr_engine.ai.agents.critic import queue_critique, resolve_finding
from slr_engine.workflows.reporting.prisma_svg import records_to_ris
from slr_engine.workflows.reporting.quality import living_review_delta
from slr_engine.workflows.reporting.snapshot import get_snapshot
from slr_engine.workflows.synthesis.meta_analysis import (
    extract_verified_meta_inputs,
    render_forest_svg,
    render_funnel_svg,
    run_meta_analysis,
)
from slr_engine.workflows.synthesis.rubric import (
    QUESTIONS,
    RUBRIC_FRAMEWORKS,
    render_stoplight_svg,
    rob_stoplight_summary,
    save_rubric,
)
from slr_engine.workflows.protocol import get_protocol
from slr_engine.ai.active_learning import prioritize_v1
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set, get_eval_draft, save_eval_draft
from slr_engine.workflows.screening.screening import current_v2, decide, decision_history, latest_decision
from slr_engine.core.jobs import interactive_model_lease
from slr_engine.workflows.synthesis.synthesis import (
    approve_suggestion, set_synthesis_paused, start_synthesis, start_synthesis_merge, suggest_counter_queries,
)
from slr_engine.workflows.search.snowball import (
    approve_seed,
    import_snowball,
    mine_seed_references_to_candidates,
    revalidate_seed,
    set_citation_paused,
    start_openalex_snowball,
    suggest_seeds,
)
from slr_engine.workflows.search.usage_policies import is_ai_allowed_for_paper, list_issn_policies, set_issn_policy
from slr_engine.workflows.screening.v2 import set_v2_paused, start_v2, v2_summary
from slr_engine.workflows.review.team_import import (
    accept_contribution_decision, accept_contribution_evidence, export_contribution, import_contribution,
    import_extraction_workbook, resolve_contribution_item,
)


def issn_policy_panel(db, project_id: str, *, key_prefix: str) -> None:
    """Manage per-ISSN AI usage rights on SCR-02 / SCR-03."""
    with st.expander("Chính sách sử dụng AI theo ISSN (Usage Rights)", expanded=False):
        policies = list_issn_policies(db, project_id)
        if policies:
            st.dataframe(
                [
                    {
                        "ISSN": item["issn"],
                        "Nhà xuất bản": item["publisher"],
                        "Cho phép AI": item["ai_allowed"],
                        "Ghi chú": item["note"],
                        "Người duyệt": item["reviewer"],
                        "Cập nhật": item["created_at"],
                    }
                    for item in policies
                ],
                hide_index=True,
                use_container_width=True,
            )
        with st.form(f"issn_policy_form_{key_prefix}_{project_id}", enter_to_submit=False):
            issn_code = st.text_input("Mã ISSN (XXXX-XXXX)", key=f"issn_code_{key_prefix}_{project_id}")
            publisher = st.text_input("Nhà xuất bản / Tạp chí", key=f"issn_pub_{key_prefix}_{project_id}")
            ai_allowed = st.checkbox(
                "Cho phép AI xử lý bài thuộc ISSN này",
                value=True,
                key=f"issn_allowed_{key_prefix}_{project_id}",
            )
            note = st.text_input("Ghi chú chính sách ISSN", key=f"issn_note_{key_prefix}_{project_id}")
            policy_reviewer = st.text_input("Người duyệt chính sách ISSN", key=f"issn_rev_{key_prefix}_{project_id}")
            if st.form_submit_button("Lưu chính sách ISSN"):
                try:
                    set_issn_policy(
                        db,
                        project_id,
                        issn_code,
                        ai_allowed=bool(ai_allowed),
                        publisher=publisher,
                        note=note,
                        reviewer=policy_reviewer,
                    )
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))

def pdf_split_viewer(db, project_id: str, paper_id: str, document: dict, *, stage_tag: str):
    """Render an inline PDF page viewer with quote highlighting, sanity checks, and cropper."""
    doc_id = document["id"]
    page_key = f"pdf_viewer_page_{stage_tag}_{paper_id}_{doc_id}"
    quote_key = f"pdf_viewer_quote_{stage_tag}_{paper_id}_{doc_id}"
    hl_input_key = f"pdf_viewer_hl_input_{stage_tag}_{paper_id}_{doc_id}"
    crop_key = f"pdf_viewer_crop_{stage_tag}_{paper_id}_{doc_id}"

    if f"{page_key}_pending" in st.session_state:
        st.session_state[page_key] = st.session_state.pop(f"{page_key}_pending")
    if f"{quote_key}_pending" in st.session_state:
        jumped_quote = st.session_state.pop(f"{quote_key}_pending")
        st.session_state[quote_key] = jumped_quote
        st.session_state[hl_input_key] = jumped_quote

    def _jump(target_page: int | None, target_quote: str) -> None:
        st.session_state[f"{page_key}_pending"] = max(1, int(target_page or 1))
        st.session_state[f"{quote_key}_pending"] = str(target_quote or "")

    try:
        sanity_warnings = pdf_sanity_checks(db, paper_id, doc_id)
    except ValueError:
        sanity_warnings = []
    for code in sanity_warnings:
        if code == "title_not_in_pdf":
            render_note("Cảnh báo kiểm tra PDF (title_not_in_pdf): Không tìm thấy tiêu đề trong 2 trang đầu.", tone="warning")
        elif code == "author_not_in_pdf":
            render_note("Cảnh báo kiểm tra PDF (author_not_in_pdf): Không tìm thấy họ tác giả trong 2 trang đầu.", tone="warning")
        else:
            render_note(f"Cảnh báo kiểm tra PDF: {code}", tone="warning")

    current_page = max(1, int(st.session_state.get(page_key, 1) or 1))
    if hl_input_key not in st.session_state:
        st.session_state[hl_input_key] = st.session_state.get(quote_key, "")
    active_quote = st.text_input("Đoạn tô sáng trên PDF", key=hl_input_key)
    st.session_state[quote_key] = active_quote

    try:
        rendered = render_page_with_highlight(db, project_id, doc_id, current_page, active_quote)
    except ValueError:
        current_page = 1
        st.session_state[page_key] = 1
        try:
            rendered = render_page_with_highlight(db, project_id, doc_id, current_page, active_quote)
        except ValueError as exc:
            st.error(str(exc))
            return _jump

    page_count = rendered["page_count"]
    nav_cols = st.columns([1.0, 1.0, 1.2])
    if nav_cols[0].button("◀ Trang trước", disabled=current_page <= 1, key=f"pdf_prev_{stage_tag}_{paper_id}_{doc_id}"):
        st.session_state[page_key] = max(1, current_page - 1)
        st.rerun()
    if nav_cols[1].button("Trang sau ▶", disabled=current_page >= page_count, key=f"pdf_next_{stage_tag}_{paper_id}_{doc_id}"):
        st.session_state[page_key] = min(page_count, current_page + 1)
        st.rerun()
    nav_cols[2].caption(f"Trang {rendered['page']} / {page_count}")

    st.image(rendered["png"], caption=f"Trang PDF {rendered['page']} / {page_count}")
    if rendered["bboxes"]:
        st.caption(f"Đã định vị {len(rendered['bboxes'])} vùng khớp trên trang {rendered['page']}.")

    with st.expander(f"Bảng trích xuất từ trang {rendered['page']} (PyMuPDF)", expanded=False):
        try:
            page_tables = extract_page_tables(document["path"], rendered["page"])
        except Exception as exc:
            page_tables = []
            st.error(str(exc))
        if not page_tables:
            st.caption("Không phát hiện bảng trên trang này.")
        else:
            for t_idx, tbl in enumerate(page_tables, start=1):
                st.caption(f"Bảng {t_idx} (trang {rendered['page']})")
                if tbl.get("markdown"):
                    st.code(tbl["markdown"], language=None)
                if tbl.get("rows"):
                    st.dataframe(tbl["rows"], hide_index=True, use_container_width=True)

    with st.expander("Cắt vùng PDF (Crop)", expanded=False):
        c_cols = st.columns(4)
        x0 = c_cols[0].number_input("x0", min_value=0.0, max_value=1.0, value=0.0, step=0.05, key=f"crop_x0_{stage_tag}_{paper_id}_{doc_id}")
        y0 = c_cols[1].number_input("y0", min_value=0.0, max_value=1.0, value=0.0, step=0.05, key=f"crop_y0_{stage_tag}_{paper_id}_{doc_id}")
        x1 = c_cols[2].number_input("x1", min_value=0.0, max_value=1.0, value=1.0, step=0.05, key=f"crop_x1_{stage_tag}_{paper_id}_{doc_id}")
        y1 = c_cols[3].number_input("y1", min_value=0.0, max_value=1.0, value=0.5, step=0.05, key=f"crop_y1_{stage_tag}_{paper_id}_{doc_id}")
        if st.button("Cắt vùng PDF", key=f"crop_btn_{stage_tag}_{paper_id}_{doc_id}"):
            try:
                cropped = crop_pdf_region(db, project_id, doc_id, rendered["page"], (float(x0), float(y0), float(x1), float(y1)))
                st.session_state[crop_key] = (rendered["page"], cropped)
            except ValueError as exc:
                st.error(str(exc))
        saved_crop = st.session_state.get(crop_key)
        if saved_crop:
            st.image(saved_crop[1], caption=f"Vùng cắt trang {saved_crop[0]}")

    return _jump


def screening_form(db, project_id, revision, paper_id, stage, *, on_saved=None, on_jump_to_quote=None):
    st.subheader(f"Quyết định {stage}")
    previous = latest_decision(db, paper_id, revision, stage)
    if previous:
        st.text(f"Quyết định gần nhất: {previous['label']} — {previous['reason']}")
        if stage == "V2" and (previous.get("quote") or "").strip() and callable(on_jump_to_quote):
            if st.button("Jump to PDF Quote", key=f"jump_v2_prev_{paper_id}_{revision}"):
                on_jump_to_quote(previous.get("document_page") or 1, previous["quote"])
                st.rerun()
        if stage == "V2" and not current_v2(db, paper_id, revision):
            render_note("Quyết định V2 cần xem lại vì V1 hoặc tài liệu đã thay đổi.", tone="warning")
        with st.expander("Lịch sử quyết định"):
            st.dataframe(decision_history(db, paper_id, revision, stage), hide_index=True, use_container_width=True)
    with st.form(f"screen-{stage}"):
        options = ["INCLUDE", "EXCLUDE", "Unsure"] + (["UNAVAILABLE"] if stage == "V2" else [])
        label = st.selectbox("Nhãn", options)
        reason = st.text_area("Lý do và tiêu chí")
        quote = st.text_area("Đoạn dẫn nguyên văn")
        page = st.number_input("Trang chứa đoạn dẫn V2", min_value=1, value=1) if stage == "V2" else None
        near_rq = st.multiselect("Các yếu tố PICO khớp", ["P", "I", "C", "O"]) if stage == "V2" else []
        reviewer = st.text_input("Người duyệt")
        if st.form_submit_button("Lưu quyết định"):
            try:
                decide(db, project_id, revision, paper_id, stage, label, reason, quote, reviewer,
                       near_rq=near_rq, page=int(page) if page is not None else None)
                if callable(on_saved):
                    on_saved()
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


def document_form(db, project_id, paper_id):
    st.subheader("Toàn văn")
    with st.expander("Tìm PDF mở qua DOI"):
        from slr_engine.workflows.extraction.documents import fetch_oa_with_fallback
        contact_email = st.text_input("Email dùng với Unpaywall", key=f"unpaywall_email_{paper_id}")
        if st.button("Tìm và tải PDF mở", key=f"find_oa_{paper_id}"):
            try:
                fetch_oa_with_fallback(db, project_id, paper_id, email=contact_email)
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
    try:
        open_pdf = resolve_open_pdf(db, project_id, paper_id)
        if open_pdf:
            st.text(f"Liên kết open access trong metadata: {open_pdf}")
            if st.button("Tải PDF open access"):
                try:
                    fetch_oa_with_fallback(db, project_id, paper_id, email=contact_email)
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
    except ValueError as exc:
        st.error(str(exc))
    upload = st.file_uploader("Nhập PDF được phép sử dụng", type=["pdf"])
    if st.button("Lưu PDF", disabled=upload is None):
        try:
            attach_pdf(db, project_id, paper_id, upload.getvalue())
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    document = latest_document(db, paper_id)
    if document:
        st.write(f"Trạng thái PDF: {document['status']} · {len(document['pages'])} trang")
        with st.expander("Lập chỉ mục bằng chứng"):
            embedding_model = st.text_input("Mô hình embedding Ollama", value="nomic-embed-text",
                                            key=f"embed_model_{paper_id}")
            if st.button("Lập chỉ mục PDF", key=f"index_{paper_id}"):
                try:
                    from slr_engine.ai.retrieval import queue_document_index
                    queue_document_index(db, project_id, document["id"], embedding_model)
                    render_note("Đã đưa PDF vào hàng đợi. Xem tiến độ ở mục Tác vụ.", tone="success")
                except Exception as exc:
                    st.error(str(exc))
        if document["transcription"]:
            render_note("Bản văn bản này có trang do người dùng nhập và xác nhận; cần đối chiếu với PDF gốc.", tone="warning")
            if not document["transcription"]["page_count_verified"]:
                render_note("Bộ đọc không xác định được tổng số trang PDF; số trang do người dùng cung cấp.", tone="warning")
        if document["integrity"] == "verified":
            from pathlib import Path
            st.download_button("Mở PDF đã lưu", Path(document["path"]).read_bytes(),
                               file_name=f"{paper_id}.pdf", mime="application/pdf")
        if document["pages"]:
            missing_pages = sum(not text.strip() for text in document["pages"])
            if missing_pages:
                render_note(f"{missing_pages} trang chưa có văn bản; AI chỉ xử lý các đoạn văn bản hiện có.", tone="warning")
            page = st.number_input("Xem trang", min_value=1, max_value=len(document["pages"]), value=1)
            st.text_area("Văn bản trích xuất", document["pages"][page - 1], height=200, disabled=True)
        with st.expander("Nhập văn bản trang thủ công"):
            st.caption("Dùng khi PDF thiếu lớp chữ hoặc bộ đọc gặp lỗi. Nội dung bạn nhập sẽ được ghi là bản chép do người dùng xác nhận và tạo phiên bản tài liệu mới.")
            with st.form("manual_pdf_transcription"):
                manual_page = st.number_input("Số trang trong PDF", min_value=1, max_value=10000, value=1)
                manual_text = st.text_area("Văn bản đã đối chiếu với trang PDF")
                manual_reviewer = st.text_input("Người xác nhận văn bản")
                confirmed = st.checkbox("Tôi đã đối chiếu nội dung và số trang với PDF gốc")
                if st.form_submit_button("Lưu trang đã nhập"):
                    try:
                        if not confirmed:
                            raise ValueError("Cần xác nhận đã đối chiếu với PDF gốc.")
                        transcribe_page(db, project_id, paper_id, int(manual_page), manual_text, manual_reviewer)
                        st.rerun()
                    except (OSError, ValueError) as exc:
                        st.error(str(exc))


def v2_panel(db, project_id, revision, paper_id, *, on_jump_to_quote=None):
    ai_allowed, restricted_issn = is_ai_allowed_for_paper(db, project_id, paper_id)
    with st.expander("Đọc toàn văn với Ollama"):
        if not ai_allowed:
            render_note(
                f"Chính sách ISSN ({restricted_issn}): Bài này chỉ được xử lý thủ công; AI bị hạn chế.",
                tone="warning",
            )
        model = st.text_input("Model đọc toàn văn", value="qwen3.5:4b")
        if st.button("Tạo lượt đọc V2", disabled=not ai_allowed):
            try:
                start_v2(db, project_id, revision, paper_id, model)
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        rows = db.connection.execute(
            "SELECT id,created_at FROM v2_runs WHERE project_id=? AND protocol_id=? AND paper_id=? ORDER BY rowid DESC",
            (project_id, revision, paper_id),
        ).fetchall()
        if rows:
            run_id = st.selectbox("Lượt đọc V2", [row[0] for row in rows])
            pause, resume, refresh = st.columns(3)
            if pause.button("Tạm dừng đọc V2"):
                try:
                    set_v2_paused(db, run_id, True)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if resume.button("Tiếp tục đọc V2"):
                try:
                    set_v2_paused(db, run_id, False)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if refresh.button("Cập nhật đọc V2"):
                st.rerun()
            summary = v2_summary(db, run_id)
            st.json(summary)
            if callable(on_jump_to_quote):
                jump_targets: list[tuple[int, str]] = []
                seen_targets: set[tuple[int, str]] = set()
                if (summary.get("quote") or "").strip():
                    pair = (int(summary.get("page") or 1), summary["quote"])
                    seen_targets.add(pair)
                    jump_targets.append(pair)
                for finding in summary.get("findings") or []:
                    if isinstance(finding, dict):
                        q_text = str(finding.get("quote") or "").strip()
                        if q_text:
                            pair = (int(finding.get("page") or 1), q_text)
                            if pair not in seen_targets:
                                seen_targets.add(pair)
                                jump_targets.append(pair)
                for idx, (q_page, q_text) in enumerate(jump_targets):
                    j_cols = st.columns([2.5, 1.0])
                    j_cols[0].text(f"Trang {q_page}: {q_text[:80]}")
                    if j_cols[1].button("Jump to PDF Quote", key=f"jump_v2_ai_{run_id}_{idx}"):
                        on_jump_to_quote(q_page, q_text)
                        st.rerun()


def _render_rob_stoplight_preview(db, project_id: str, revision: str, preferred_framework: str | None = None) -> None:
    rob_rows = rob_stoplight_summary(db, project_id, revision)
    if not rob_rows:
        return
    active_fw = preferred_framework if any(r["framework"] == preferred_framework for r in rob_rows) else rob_rows[-1]["framework"]
    st.subheader("Bảng tóm tắt Risk of Bias (Stoplight)")
    st.dataframe(
        [
            {
                "Bài báo": row["title"],
                "Khung": row["framework"],
                "Tổng thể": row["overall"],
                "Mức rủi ro": row["overall_tier"],
                "Chi tiết": ", ".join(f"{k}={v}" for k, v in row["domains"].items()),
            }
            for row in rob_rows
        ],
        hide_index=True,
        use_container_width=True,
    )
    st.image(render_stoplight_svg(rob_rows, active_fw), caption=f"RoB Stoplight ({active_fw})")


def evidence_form(db, project_id, revision, paper_id, *, on_jump_to_quote=None):
    st.subheader("Bằng chứng đã duyệt")
    saved_entries = evidence_for(db, paper_id, revision)
    st.dataframe(saved_entries, hide_index=True, use_container_width=True)
    if callable(on_jump_to_quote):
        jumpable_entries = [
            entry for entry in saved_entries
            if (entry.get("quote") or "").strip() and entry.get("page")
        ]
        for entry in jumpable_entries:
            j_cols = st.columns([2.5, 1.0])
            j_cols[0].text(f"{entry['field']} (tr. {entry['page']}): {entry['quote'][:70]}")
            if j_cols[1].button("Jump to PDF Quote", key=f"jump_ev_cell_{entry['id']}"):
                on_jump_to_quote(int(entry["page"]), entry["quote"])
                st.rerun()

    document = latest_document(db, paper_id)
    protocol = get_protocol(db, revision)["content"]
    custom_fields = protocol.get("evidence_fields") or []
    is_custom_schema = bool(custom_fields and protocol.get("profile") != "SWT302 W7")
    fields = [item["name"] for item in custom_fields] if is_custom_schema else FIELDS
    field_specs = {item["name"]: item for item in custom_fields} if is_custom_schema else {}
    gate_config = protocol.get("quality_gates") or {}

    try:
        workbook_bytes = export_extraction_workbook(db, project_id, revision)
        st.download_button(
            "Tải bảng trích xuất (.xlsx)",
            workbook_bytes,
            file_name="extraction-workbook.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"dl_xlsx_scr07_{project_id}_{revision}_{paper_id}",
            on_click="ignore",
        )
    except ValueError:
        pass

    telemetry_rows = field_acceptance_telemetry(db, project_id, revision)
    if telemetry_rows:
        with st.expander("Thống kê chấp nhận đề xuất theo trường", expanded=False):
            st.dataframe(telemetry_rows, hide_index=True, use_container_width=True)

    studies = list_studies(db, project_id, revision)
    with st.expander("Nhóm bài báo thành Study (1:N)", expanded=False):
        if studies:
            st.dataframe(
                [
                    {
                        "Study ID": s["id"],
                        "Tên Study": s["label"],
                        "Số bài": len(s["papers"]),
                        "Các bài": ", ".join(f"{p['role']}: {p['title']}" for p in s["papers"]),
                    }
                    for s in studies
                ],
                hide_index=True,
                use_container_width=True,
            )
        official_papers = list_papers(db, project_id, revision)
        paper_titles = {p["id"]: p["title"] for p in official_papers}
        with st.form(f"create_study_form_{project_id}_{revision}_{paper_id}", enter_to_submit=False):
            study_label = st.text_input("Tên Study mới", key=f"study_label_{project_id}_{revision}_{paper_id}")
            default_pids = [paper_id] if paper_id in paper_titles else []
            selected_pids = st.multiselect(
                "Các bài báo thuộc Study",
                list(paper_titles),
                default=default_pids,
                format_func=lambda pid: paper_titles.get(pid, pid),
                key=f"study_papers_{project_id}_{revision}_{paper_id}",
            )
            if st.form_submit_button("Tạo Study"):
                try:
                    create_study(db, project_id, revision, study_label, selected_pids)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        if studies and paper_id in paper_titles:
            study_labels = {s["id"]: s["label"] for s in studies}
            with st.form(f"link_study_form_{project_id}_{revision}_{paper_id}", enter_to_submit=False):
                target_study = st.selectbox(
                    "Chọn Study để liên kết bài hiện tại",
                    list(study_labels),
                    format_func=lambda sid: study_labels[sid],
                    key=f"link_study_sel_{project_id}_{revision}_{paper_id}",
                )
                link_role = st.selectbox(
                    "Vai trò trong Study",
                    ["companion", "primary"],
                    key=f"link_study_role_{project_id}_{revision}_{paper_id}",
                )
                if st.form_submit_button("Liên kết bài vào Study"):
                    try:
                        link_paper_to_study(db, target_study, paper_id, role=link_role)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))

    ev_ai_allowed, ev_restricted_issn = is_ai_allowed_for_paper(db, project_id, paper_id)
    with st.expander("Đề xuất bằng chứng bằng Ollama"):
        if not ev_ai_allowed:
            render_note(
                f"Chính sách ISSN ({ev_restricted_issn}): Bài này chỉ trích xuất thủ công; AI bị hạn chế.",
                tone="warning",
            )
        model = st.text_input("Model trích xuất", value="qwen3.5:4b")
        if st.button("Bắt đầu trích xuất", disabled=not ev_ai_allowed):
            try:
                start_extraction(db, project_id, revision, paper_id, model)
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        runs = db.connection.execute("""
            SELECT id,model,status,created_at FROM evidence_extraction_runs
            WHERE project_id=? AND protocol_id=? AND paper_id=? ORDER BY rowid DESC
        """, (project_id, revision, paper_id)).fetchall()
        if runs:
            run_id = st.selectbox("Lượt trích xuất", [r[0] for r in runs])
            st.write("Trạng thái:", next(r[2] for r in runs if r[0] == run_id))
            pause_col, resume_col = st.columns(2)
            if pause_col.button("Tạm dừng trích xuất"):
                try:
                    set_extraction_paused(db, run_id, True)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if resume_col.button("Tiếp tục trích xuất"):
                try:
                    set_extraction_paused(db, run_id, False)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            proposals = db.connection.execute("""
                SELECT id,field,value,page,quote,status,details FROM evidence_proposals WHERE run_id=? ORDER BY rowid
            """, (run_id,)).fetchall()
            st.dataframe([dict(zip(("id", "trường", "giá trị", "trang", "đoạn dẫn", "trạng thái", "chi tiết"), row))
                          for row in proposals], hide_index=True, use_container_width=True)
            if callable(on_jump_to_quote):
                for p_row in proposals:
                    if (p_row[4] or "").strip() and p_row[3]:
                        jp_cols = st.columns([2.5, 1.0])
                        jp_cols[0].text(f"Đề xuất {p_row[1]} (tr. {p_row[3]}): {p_row[4][:70]}")
                        if jp_cols[1].button("Jump to PDF Quote", key=f"jump_ev_prop_{p_row[0]}"):
                            on_jump_to_quote(int(p_row[3]), p_row[4])
                            st.rerun()
            pending_proposals = [row for row in proposals if row[5] == "needs_review"]
            if pending_proposals:
                proposal_id = st.selectbox("Đề xuất cần duyệt", [r[0] for r in pending_proposals],
                    format_func=lambda key: next(f"{r[1]} — trang {r[3]}" for r in proposals if r[0] == key))
                actor = st.text_input("Người duyệt đề xuất bằng chứng")
                verified_number = st.checkbox("Xác nhận đề xuất là kết quả số có đủ ngữ cảnh")
                verified_metric = st.checkbox("Xác nhận đề xuất là metric cụ thể")
                if st.button("Duyệt đề xuất bằng chứng"):
                    try:
                        prop_row = next(r for r in pending_proposals if r[0] == proposal_id)
                        bbox_json = None
                        if document and document.get("integrity") == "verified" and (prop_row[4] or "").strip() and prop_row[3]:
                            try:
                                bboxes = render_page_with_highlight(
                                    db, project_id, document["id"], int(prop_row[3]), prop_row[4]
                                )["bboxes"]
                                if bboxes:
                                    bbox_json = json.dumps(bboxes, ensure_ascii=False)
                            except ValueError:
                                bbox_json = None
                        approve_evidence_proposal(
                            db, proposal_id, actor,
                            numeric_result_verified=verified_number,
                            specific_metric_verified=verified_metric,
                            bbox_json=bbox_json,
                        )
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
            if st.button("Cập nhật trích xuất"):
                st.rerun()

    field = st.selectbox("Trường", fields, key=f"evidence_field_{paper_id}")
    field_spec = field_specs.get(field, {"name": field, "type": "text"})
    field_type = field_spec.get("type", "text")
    field_options = list(field_spec.get("options") or [])
    with st.form("evidence", enter_to_submit=False):
        if field_type in ("boolean", "integer", "date", "select_one", "select_many"):
            mark_na = st.checkbox("Đánh dấu N/A (không áp dụng)", key=f"evidence_na_{paper_id}_{field}")
            if field_type == "boolean":
                bool_val = st.checkbox("Giá trị boolean (true/false)", key=f"evidence_bool_{paper_id}_{field}")
                value = "N/A" if mark_na else ("true" if bool_val else "false")
            elif field_type == "integer":
                int_val = st.number_input("Giá trị số nguyên", step=1, value=0, format="%d", key=f"evidence_int_{paper_id}_{field}")
                value = "N/A" if mark_na else str(int(int_val))
            elif field_type == "date":
                date_val = st.date_input("Giá trị ngày (YYYY-MM-DD)", key=f"evidence_date_{paper_id}_{field}")
                value = "N/A" if mark_na else date_val.isoformat()
            elif field_type == "select_one":
                sel_val = st.selectbox("Giá trị chọn một", field_options, key=f"evidence_s1_{paper_id}_{field}")
                value = "N/A" if mark_na else str(sel_val)
            else:
                multi_val = st.multiselect("Giá trị chọn nhiều", field_options, key=f"evidence_sm_{paper_id}_{field}")
                value = "N/A" if mark_na else ";".join(multi_val)
        else:
            val_key = f"evidence_value_{paper_id}" if field_type == "text" else f"evidence_value_{paper_id}_{field}"
            value = st.text_area("Giá trị", key=val_key)

        numeric_verified = st.checkbox(f"Xác nhận đây là kết quả số (chỉ áp dụng cho {gate_config.get('result_field', 'Kết quả')})")
        metric_verified = st.checkbox(f"Xác nhận metric cụ thể (chỉ áp dụng cho {gate_config.get('metric_field', 'Metric')})")
        page = st.number_input("Trang PDF", min_value=1, value=1)
        quote = st.text_area("Đoạn dẫn nguyên văn", key=f"evidence_quote_{paper_id}")
        reviewer = st.text_input("Người duyệt", key=f"evidence_reviewer_{paper_id}")
        linked_studies = [s for s in studies if any(p["paper_id"] == paper_id for p in s.get("papers", []))]
        with st.expander("Phân tầng Arm × Timepoint × Outcome (tùy chọn)", expanded=False):
            selected_study_id = st.selectbox(
                "Study gắn với bằng chứng",
                [""] + [s["id"] for s in linked_studies],
                format_func=lambda sid: "Không gắn Study (mặc định)" if not sid else next(s["label"] for s in linked_studies if s["id"] == sid),
                key=f"ev_study_{paper_id}_{revision}",
            )
            arm_label = st.text_input("Nhánh nghiên cứu (Arm)", key=f"ev_arm_{paper_id}_{revision}")
            timepoint_label = st.text_input("Thời điểm (Timepoint)", key=f"ev_timepoint_{paper_id}_{revision}")
            repeat_raw = st.text_input("Chỉ số lặp (Repeat Index)", key=f"ev_repeat_{paper_id}_{revision}")
            parent_row_id = st.selectbox(
                "Dòng bằng chứng cha (Parent Row)",
                [""] + [entry["id"] for entry in saved_entries],
                format_func=lambda eid: "Không có (dòng gốc)" if not eid else next(f"{entry['field']}: {entry['value'][:40]}" for entry in saved_entries if entry["id"] == eid),
                key=f"ev_parent_{paper_id}_{revision}",
            )
        if st.form_submit_button("Lưu bằng chứng"):
            try:
                parsed_repeat = None
                if repeat_raw.strip():
                    if not re.fullmatch(r"[0-9]+", repeat_raw.strip()):
                        raise ValueError("Chỉ số lặp phải là số nguyên không âm.")
                    parsed_repeat = int(repeat_raw.strip())
                bbox_json = None
                if document and document.get("integrity") == "verified" and value.strip().upper() != "N/A" and quote.strip():
                    try:
                        bboxes = render_page_with_highlight(
                            db, project_id, document["id"], int(page), quote
                        )["bboxes"]
                        if bboxes:
                            bbox_json = json.dumps(bboxes, ensure_ascii=False)
                    except ValueError:
                        bbox_json = None
                save_evidence(
                    db, project_id, revision, paper_id, field, value,
                    document["id"] if document else None, int(page) if document else None,
                    quote, reviewer,
                    numeric_result_verified=numeric_verified,
                    specific_metric_verified=metric_verified,
                    bbox_json=bbox_json,
                    study_id=selected_study_id or None,
                    parent_row_id=parent_row_id or None,
                    arm_label=arm_label or None,
                    timepoint_label=timepoint_label or None,
                    repeat_index=parsed_repeat,
                )
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

    if protocol.get("profile") == "SWT302 W7":
        entries = evidence_for(db, paper_id, revision)
        evidence_lookup = {entry["id"]: entry for entry in entries}
        ratings = [entry for entry in entries if entry["field"] == "Tin cậy"]
        with st.expander("Rubric Tin cậy SWT302"):
            st.caption("Trước tiên lưu ô Tin cậy theo kết quả 4 câu, sau đó ghi rubric và dẫn chứng từng câu.")
            if not ratings:
                render_note("Chưa có ô Tin cậy đã lưu.", tone="info")
            else:
                with st.form("rubric"):
                    rating_id = st.selectbox("Ô Tin cậy", [item["id"] for item in ratings],
                        format_func=lambda key: evidence_lookup[key]["value"])
                    answers = {}
                    for key, question in QUESTIONS.items():
                        answer = st.selectbox(question, ["NO", "YES"], key=f"rubric_{key}")
                        sources = st.multiselect(f"Bằng chứng cho {question}", list(evidence_lookup),
                            format_func=lambda item_id: f"{evidence_lookup[item_id]['field']} — {evidence_lookup[item_id]['value'][:60]}",
                            key=f"rubric_source_{key}")
                        answers[key] = {"answer": answer, "evidence_ids": sources}
                    actor = st.text_input("Người duyệt rubric")
                    if st.form_submit_button("Lưu rubric"):
                        try:
                            save_rubric(db, project_id, revision, paper_id, rating_id, answers, actor)
                            st.rerun()
                        except ValueError as exc:
                            st.error(str(exc))
        _render_rob_stoplight_preview(db, project_id, revision, "SWT302_4ITEM")
    else:
        available_frameworks = ["ROB2", "ROBINS_I", "NOS", "JBI", "CUSTOM_CUTOFF"]
        selected_fw = st.selectbox(
            "Khung đánh giá Risk of Bias",
            available_frameworks,
            format_func=lambda k: RUBRIC_FRAMEWORKS[k]["label"],
            key=f"rob_framework_{paper_id}_{revision}",
        )
        with st.expander("Đánh giá Risk of Bias (RoB / QA)", expanded=False):
            entries = evidence_for(db, paper_id, revision)
            supporting_entries = [
                entry for entry in entries
                if (entry.get("value") or "").strip().upper() != "N/A" and (entry.get("quote") or "").strip()
            ]
            if not supporting_entries:
                render_note("Cần lưu ít nhất một bằng chứng có đoạn dẫn nguyên văn (không phải N/A) trước khi đánh giá RoB.", tone="info")
            else:
                evidence_lookup = {entry["id"]: entry for entry in supporting_entries}
                with st.form(f"rob_form_{paper_id}_{selected_fw}", enter_to_submit=False):
                    domain_judgments: dict[str, dict] = {}
                    config_error: str | None = None
                    if selected_fw in ("ROB2", "ROBINS_I", "JBI"):
                        fw_spec = RUBRIC_FRAMEWORKS[selected_fw]
                        opts = list(fw_spec["options"])
                        for dom_key, dom_label in fw_spec["domains"].items():
                            choice = st.selectbox(dom_label, opts, key=f"rob_dom_{selected_fw}_{dom_key}_{paper_id}")
                            eids = st.multiselect(
                                f"Bằng chứng cho {dom_label}",
                                list(evidence_lookup),
                                format_func=lambda item_id: f"{evidence_lookup[item_id]['field']} — {evidence_lookup[item_id]['value'][:50]}",
                                key=f"rob_ev_{selected_fw}_{dom_key}_{paper_id}",
                            )
                            domain_judgments[dom_key] = {"judgment": choice, "evidence_ids": eids}
                    elif selected_fw == "NOS":
                        fw_spec = RUBRIC_FRAMEWORKS["NOS"]
                        for dom_key, dom_label in fw_spec["domains"].items():
                            max_s = int(fw_spec["max_stars"][dom_key])
                            stars = st.number_input(
                                dom_label,
                                min_value=0,
                                max_value=max_s,
                                value=0,
                                step=1,
                                key=f"rob_dom_NOS_{dom_key}_{paper_id}",
                            )
                            eids = st.multiselect(
                                f"Bằng chứng cho {dom_label}",
                                list(evidence_lookup),
                                format_func=lambda item_id: f"{evidence_lookup[item_id]['field']} — {evidence_lookup[item_id]['value'][:50]}",
                                key=f"rob_ev_NOS_{dom_key}_{paper_id}",
                            )
                            domain_judgments[dom_key] = {"stars": int(stars), "evidence_ids": eids}
                    else:
                        raw_weights = protocol.get("rubric_weights")
                        if not isinstance(raw_weights, dict) or not raw_weights:
                            config_error = "Protocol chưa cấu hình rubric_weights cho CUSTOM_CUTOFF."
                        else:
                            weights_map = raw_weights["weights"] if isinstance(raw_weights.get("weights"), dict) else raw_weights
                            if not weights_map:
                                config_error = "Protocol chưa cấu hình rubric_weights hợp lệ cho CUSTOM_CUTOFF."
                            else:
                                opts = list(RUBRIC_FRAMEWORKS["CUSTOM_CUTOFF"]["options"])
                                for dom_key, spec in weights_map.items():
                                    dom_label = str(spec.get("label") or dom_key) if isinstance(spec, dict) else str(dom_key)
                                    choice = st.selectbox(dom_label, opts, key=f"rob_dom_CUSTOM_{dom_key}_{paper_id}")
                                    eids = st.multiselect(
                                        f"Bằng chứng cho {dom_label}",
                                        list(evidence_lookup),
                                        format_func=lambda item_id: f"{evidence_lookup[item_id]['field']} — {evidence_lookup[item_id]['value'][:50]}",
                                        key=f"rob_ev_CUSTOM_{dom_key}_{paper_id}",
                                    )
                                    domain_judgments[dom_key] = {"judgment": choice, "evidence_ids": eids}
                    if config_error:
                        render_note(config_error, tone="warning")
                    rob_reviewer = st.text_input("Người đánh giá RoB", key=f"rob_reviewer_{paper_id}_{revision}_{selected_fw}")
                    if st.form_submit_button("Lưu đánh giá RoB", disabled=bool(config_error)):
                        try:
                            save_rubric(
                                db, project_id, revision, paper_id, None, None, rob_reviewer,
                                framework=selected_fw, domain_judgments=domain_judgments,
                            )
                            st.rerun()
                        except ValueError as exc:
                            st.error(str(exc))
        _render_rob_stoplight_preview(db, project_id, revision, selected_fw)


def bulk_extraction_panel(db, project_id, revision, papers):
    with st.expander("Trích xuất nhiều paper"):
        st.caption("Có thể chọn 2–3 paper để hiệu chỉnh cách trích xuất trước, sau đó chọn các paper còn lại.")
        invalid_outputs = db.connection.execute(
            """SELECT id,run_id,task_key,raw_output,error,created_at FROM ai_invalid_outputs
               WHERE project_id=? AND protocol_id=? AND kind='extraction' ORDER BY rowid DESC""",
            (project_id, revision),
        ).fetchall()
        if invalid_outputs:
            render_note(f"Có {len(invalid_outputs)} đầu ra trích xuất lỗi cần xem.", tone="warning")
            invalid_id = st.selectbox("Đầu ra lỗi", [row[0] for row in invalid_outputs],
                                      format_func=lambda key: next(
                                          f"{row[5]} · lượt {row[1]} · đoạn {row[2]}"
                                          for row in invalid_outputs if row[0] == key))
            invalid = next(row for row in invalid_outputs if row[0] == invalid_id)
            st.text(invalid[4])
            st.text_area("Đầu ra nguyên gốc", value=invalid[3], disabled=True, key=f"invalid_extraction_{invalid_id}")
        included = [paper for paper in papers if (current_v2(db, paper["id"], revision) or {}).get("label") == "INCLUDE"]
        if not included:
            render_note("Chưa có paper được nhận ở V2.", tone="info")
            return
        names = {paper["id"]: paper["title"] for paper in included}
        selected = st.multiselect("Các paper cần trích xuất", list(names), format_func=lambda key: names[key])
        model = st.text_input("Model cho lượt trích xuất nhiều paper", value="qwen3.5:4b")
        if st.button("Đưa các paper đã chọn vào hàng đợi"):
            if not selected:
                st.error("Chọn ít nhất một paper.")
                return
            created, failures = [], []
            for selected_id in selected:
                try:
                    created.append(start_extraction(db, project_id, revision, selected_id, model))
                except Exception as exc:
                    failures.append(f"{names[selected_id]}: {exc}")
            if created:
                render_note(f"Đã xếp hàng {len(created)} paper. Xem tiến độ tại mục Tác vụ.", tone="success")
            for failure in failures:
                st.error(failure)


def evaluation_set_panel(db, project_id, revision):
    with st.expander("Bộ tham chiếu AI"):
        papers = list_papers(db, project_id, revision)
        if papers:
            st.caption("Mã bài có thể dùng trong bản nháp và được giữ khi đóng ứng dụng.")
            st.dataframe([{"paper_id": paper["id"], "title": paper["title"]} for paper in papers],
                         hide_index=True, use_container_width=True)
        reference_upload = st.file_uploader(
            "Bộ tham chiếu AI (JSON)", type=["json"], key=f"ai_evaluation_manifest_{project_id}_{revision}",
            help=("Cấu trúc gồm dataset_kind, train, replay, holdout, retrieval_queries và extraction."),
        )
        draft = get_eval_draft(db, project_id, revision) or {
            "dataset_kind": "synthetic", "train": [], "replay": [], "holdout": [],
            "retrieval_queries": [], "extraction": [],
        }
        draft_text = st.text_area("Bản nháp bộ tham chiếu", value=json.dumps(draft, ensure_ascii=False, indent=2),
                                  key=f"ai_eval_draft_{project_id}_{revision}", height=180)
        if st.button("Lưu nháp bộ tham chiếu"):
            try:
                save_eval_draft(db, project_id, revision, json.loads(draft_text))
                render_note("Đã lưu bản nháp bộ tham chiếu.", tone="success")
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
        if st.button("Khóa bản nháp bộ tham chiếu"):
            try:
                reference_id = freeze_eval_set(db, project_id, revision, json.loads(draft_text))
                render_note(f"Đã khóa bộ tham chiếu {reference_id}.", tone="success")
            except (ValueError, TypeError) as exc:
                st.error(str(exc))
        if st.button("Khóa bộ tham chiếu AI", disabled=reference_upload is None):
            try:
                manifest = json.loads(reference_upload.getvalue().decode("utf-8-sig"))
                reference_id = freeze_eval_set(db, project_id, revision, manifest)
                render_note(f"Đã khóa bộ tham chiếu {reference_id}.", tone="success")
            except (ValueError, UnicodeError) as exc:
                st.error(str(exc))


def automation_panel(db, project_id, revision, papers):
    evaluation_set_panel(db, project_id, revision)
    with st.expander("Pilot và sàng lọc bằng Ollama"):
        st.caption("Model đánh giá các tiêu chí; bạn xác nhận quyết định. Kết quả chưa duyệt không thay đổi nhãn V1.")
        exploratory = st.checkbox("Tập thăm dò cho pilot", help="Cho phép pilot khi một nguồn còn chưa hoàn tất.")
        if st.button("Chốt tập đầu vào V1"):
            try:
                freeze_screening_input(db, project_id, revision, exploratory=exploratory)
                st.rerun()
            except Exception as exc:
                st.error(str(exc))
        inputs = db.connection.execute(
            "SELECT id,paper_ids,created_at,is_exploratory FROM screening_inputs WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
            (project_id, revision),
        ).fetchall()
        if not inputs:
            render_note("Chốt tập đầu vào trước khi tạo pilot.", tone="info")
            return
        input_id = st.selectbox("Tập V1 đã chốt", [row[0] for row in inputs],
            format_func=lambda key: next(f"{row[2]} · {len(json.loads(row[1]))} bài · {'thăm dò' if row[3] else 'chính thức'}" for row in inputs if row[0] == key))
        ids = json.loads(next(row[1] for row in inputs if row[0] == input_id))
        pending_v1 = pending_living_v1_papers(db, project_id, revision, ids)
        st.caption(f"Bài chưa có quyết định V1 chính thức (Living V1 pending): {len(pending_v1)} / {len(ids)}")
        model = st.text_input("Model Ollama", value="qwen3.5:4b")
        mode = st.selectbox("Loại lượt", ["pilot", "full"], format_func=lambda value: "Pilot" if value == "pilot" else "Toàn bộ")
        skip_verified = False
        if mode == "full":
            st.caption("Lượt chính thức dùng pilot đã duyệt gần nhất cùng protocol, model, prompt và cấu hình. Tập pilot có thể khác tập chính thức; cần xem phạm vi mẫu trước khi suy rộng kết quả.")
            skip_verified = st.checkbox(
                "Bỏ qua bài đã có quyết định V1 chính thức (skip_verified_primaries)",
                value=False,
                key=f"v1_skip_verified_{project_id}_{revision}_{input_id}",
            )
        sample_size = st.number_input("Số bài pilot", min_value=1, max_value=len(ids), value=min(24, len(ids)))
        seed = st.number_input("Seed pilot", value=42, min_value=0)
        names = {paper["id"]: paper["title"] for paper in papers}
        controls = st.multiselect("Bài đối chứng hoặc trường hợp sát ranh đưa vào pilot", ids,
                                  format_func=lambda key: names.get(key, key))
        if st.button("Tạo lượt V1"):
            try:
                selected_ids = ids
                if mode == "pilot":
                    if len(controls) > int(sample_size):
                        raise ValueError("Số đối chứng vượt kích thước pilot.")
                    remaining = [paper_id for paper_id in ids if paper_id not in controls]
                    selected_ids = controls + random.Random(int(seed)).sample(remaining, int(sample_size) - len(controls))
                run_id = create_screening_run(
                    db, project_id, revision, mode, model, selected_ids, input_id,
                    int(seed) if mode == "pilot" else None,
                    skip_verified_primaries=bool(skip_verified and mode == "full"),
                )
                render_note(f"Đã tạo lượt {run_id}. " + ("Hãy khóa nhãn tham chiếu trước khi chạy pilot." if mode == "pilot" else "Worker xử lý từng bài."), tone="success")
            except Exception as exc:
                st.error(str(exc))
        runs = db.connection.execute(
            "SELECT id,mode,model,status,created_at,input_id,pilot_run_id FROM screening_runs WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
            (project_id, revision),
        ).fetchall()
        if not runs:
            return
        st.dataframe([dict(zip(("id", "loại", "model", "trạng thái", "ngày", "tập đầu vào", "pilot đã duyệt"), row)) for row in runs],
                     hide_index=True, use_container_width=True)
        run_id = st.selectbox("Lượt V1", [row[0] for row in runs])
        run = next(row for row in runs if row[0] == run_id)
        a, b, c = st.columns(3)
        if a.button("Tạm dừng V1"):
            try:
                set_run_paused(db, run_id, True)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
        if b.button("Tiếp tục V1"):
            try:
                set_run_paused(db, run_id, False)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
        if c.button("Cập nhật V1"):
            st.rerun()
        proposals = db.connection.execute("""
            SELECT p.paper_id,pa.title,p.label,p.reason,p.quote,p.needs_review,p.details
            FROM screening_proposals p JOIN papers pa ON pa.id=p.paper_id WHERE p.run_id=? ORDER BY p.rowid
        """, (run_id,)).fetchall()
        if run[1] == "full":
            try:
                priority = prioritize_v1(db, run_id)
                ranks = {paper_id: index for index, paper_id in enumerate(priority)}
                proposals.sort(key=lambda row: ranks.get(row[0], len(ranks)))
                st.caption("Thứ tự ưu tiên được cập nhật từ quyết định V1 đã duyệt.")
            except ImportError:
                render_note("Cần cài scikit-learn để sắp xếp theo active learning.", tone="warning")
        st.dataframe([{"paper_id": r[0], "title": r[1], "label": r[2], "reason": r[3],
                       "quote": r[4], "needs_review": bool(r[5])} for r in proposals], hide_index=True, use_container_width=True)
        if proposals:
            proposal_lookup = {row[0]: row for row in proposals}
            if run[1] == "full":
                selected = st.multiselect("Duyệt các đề xuất rõ", [r[0] for r in proposals if not r[5]],
                    format_func=lambda key: proposal_lookup[key][1])
                actor = st.text_input("Người duyệt đề xuất")
                if st.button("Xác nhận các bài đã chọn"):
                    try:
                        if not selected or not actor.strip():
                            raise ValueError("Cần chọn bài và nhập tên người duyệt.")
                        approve_proposals(db, run_id, selected, actor)
                        render_note(f"Đã lưu {len(selected)} quyết định.", tone="success")
                    except ValueError as exc:
                        st.error(str(exc))
            detail_id = st.selectbox("Xem tiêu chí của bài", [r[0] for r in proposals],
                                     format_func=lambda key: proposal_lookup[key][1])
            st.json(json.loads(proposal_lookup[detail_id][6]).get("assessment", {}))
        if run[1] == "pilot":
            st.write("Đánh giá pilot")
            st.json(pilot_report(db, run_id))
            st.download_button("Tải phiếu pilot chưa có nhãn AI", export_pilot_reference(db, run_id),
                               file_name="pilot-reference.csv", mime="text/csv")
            pilot_upload = st.file_uploader("Phiếu pilot đã gán nhãn độc lập", type=["csv"], key="pilot_reference")
            if st.button("Nhập nhãn tham chiếu pilot", disabled=pilot_upload is None or run[3] != "awaiting_reference"):
                try:
                    import_pilot_reference(db, run_id, pilot_upload.getvalue())
                    st.rerun()
                except (ValueError, UnicodeError) as exc:
                    st.error(str(exc))
            if run[3] == "awaiting_reference":
                pilot_ids = json.loads(db.connection.execute("SELECT paper_ids FROM screening_runs WHERE id=?", (run_id,)).fetchone()[0])
                reference_id = st.selectbox("Bài gán nhãn tham chiếu", pilot_ids,
                                            format_func=lambda key: names.get(key, key))
                reference_label = st.selectbox("Nhãn tham chiếu", ["INCLUDE", "EXCLUDE", "Unsure"])
                reference_actor = st.text_input("Người gán nhãn tham chiếu")
                if st.button("Lưu nhãn tham chiếu"):
                    try:
                        save_reference(db, run_id, reference_id, reference_label, reference_actor)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
                if st.button("Khóa nhãn và chạy pilot"):
                    try:
                        start_pilot(db, run_id)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
            if proposals and run[3] not in ("approved", "awaiting_reference"):
                reference_actor = st.text_input("Người duyệt pilot")
                if st.button("Duyệt pilot"):
                    try:
                        approve_pilot(db, run_id, reference_actor)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))


def snowball_panel(db, project_id, revision):
    st.subheader("Seed và lượt truy vết")
    try:
        suggestions = suggest_seeds(db, project_id, revision)
        if suggestions:
            st.caption("Seed gợi ý từ các bài V2 đã duyệt và trường Gần RQ.")
            st.dataframe(suggestions, hide_index=True, use_container_width=True)
    except ValueError as exc:
        st.error(str(exc))
    papers = list_papers(db, project_id, revision)
    included = [paper for paper in papers if (current_v2(db, paper["id"], revision) or {}).get("label") == "INCLUDE"]
    if included:
        with st.form("seed"):
            paper_id = st.selectbox("Seed đã nhận ở V2", [p["id"] for p in included],
                format_func=lambda key: next(p["title"] for p in included if p["id"] == key))
            matches = st.multiselect("Yếu tố PICO khớp", ["P", "I", "C", "O"])
            citations = st.number_input("Số trích dẫn", min_value=0)
            actor = st.text_input("Người chọn seed")
            if st.form_submit_button("Duyệt seed"):
                try:
                    approve_seed(db, project_id, revision, paper_id, actor, matches, int(citations))
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    seeds = db.connection.execute("""
        SELECT s.id,p.title,s.reviewer,s.citations FROM snowball_seeds s JOIN papers p ON p.id=s.paper_id
        WHERE s.project_id=? AND s.protocol_id=? ORDER BY s.rowid
    """, (project_id, revision)).fetchall()
    if seeds:
        seed_id = st.selectbox("Seed", [s[0] for s in seeds], format_func=lambda key: next(s[1] for s in seeds if s[0] == key))
        with st.expander("Xác nhận lại seed sau khi sửa V2"):
            seed_actor = st.text_input("Người xác nhận seed")
            seed_reason = st.text_area("Lý do tiếp tục dùng seed và lượt trích dẫn")
            if st.button("Xác nhận lại seed"):
                try:
                    revalidate_seed(db, project_id, revision, seed_id, seed_actor, seed_reason)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
        direction = st.selectbox("Hướng", ["back", "fwd"], format_func=lambda value: "Backward" if value == "back" else "Forward")
        upload = st.file_uploader("Danh sách bài từ seed", type=["csv", "ris", "bib"])
        scanned = st.number_input("Số bài đã lướt", min_value=0)
        filter_text = st.text_input("Bộ lọc P/I đã dùng")
        with st.expander("Mine References from Seed PDF (Bibliomine)", expanded=False):
            try:
                mined_refs = mine_seed_references_to_candidates(db, seed_id)
            except ValueError as exc:
                mined_refs = []
                st.error(str(exc))
            if not mined_refs:
                render_note("Seed chưa có PDF hợp lệ hoặc chưa tìm thấy danh sách tài liệu tham khảo.", tone="info")
            else:
                st.dataframe(
                    [
                        {
                            "Đã có trong dự án": bool(ref["already_in_project"]),
                            "Năm": ref.get("year") or "",
                            "DOI": ref.get("doi") or "",
                            "Tiêu đề": ref.get("title") or "",
                            "Trích dẫn gốc": ref.get("raw") or "",
                        }
                        for ref in mined_refs
                    ],
                    hide_index=True,
                    use_container_width=True,
                )
                ris_rows = [
                    {
                        "record_id": f"bib-{idx + 1}",
                        "title": ref.get("title") or ref.get("raw", "")[:120],
                        "year": ref.get("year") or "",
                        "doi": ref.get("doi") or "",
                    }
                    for idx, ref in enumerate(mined_refs)
                ]
                csv_buf = io.StringIO(newline="")
                writer = csv.DictWriter(csv_buf, fieldnames=["title", "year", "doi", "raw", "already_in_project"])
                writer.writeheader()
                for ref in mined_refs:
                    writer.writerow({
                        "title": ref.get("title") or ref.get("raw", "")[:120],
                        "year": ref.get("year") or "",
                        "doi": ref.get("doi") or "",
                        "raw": ref.get("raw") or "",
                        "already_in_project": bool(ref["already_in_project"]),
                    })
                bm_dl = st.columns(2)
                bm_dl[0].download_button(
                    "Tải tham khảo Bibliomine (.ris)",
                    records_to_ris(ris_rows),
                    file_name=f"bibliomine-{seed_id}.ris",
                    mime="application/x-research-info-systems",
                    key=f"dl_bib_ris_{seed_id}",
                    on_click="ignore",
                )
                bm_dl[1].download_button(
                    "Tải tham khảo Bibliomine (.csv)",
                    csv_buf.getvalue().encode("utf-8-sig"),
                    file_name=f"bibliomine-{seed_id}.csv",
                    mime="text/csv",
                    key=f"dl_bib_csv_{seed_id}",
                    on_click="ignore",
                )
                default_indices = [idx for idx, ref in enumerate(mined_refs) if not ref["already_in_project"]]
                selected_indices = st.multiselect(
                    "Chọn tham khảo để đưa vào Snowballing",
                    list(range(len(mined_refs))),
                    default=default_indices,
                    format_func=lambda idx: f"[{idx + 1}] {mined_refs[idx].get('title') or mined_refs[idx].get('raw', '')[:80]}",
                    key=f"bib_select_{seed_id}",
                )
                if st.button("Đưa tham khảo đã chọn vào Snowballing (chờ V1/V2)", key=f"bib_import_{seed_id}"):
                    try:
                        if not selected_indices:
                            raise ValueError("Cần chọn ít nhất một tài liệu tham khảo để đưa vào Snowballing.")
                        stage_buf = io.StringIO(newline="")
                        stage_writer = csv.DictWriter(stage_buf, fieldnames=["title", "year", "doi", "abstract", "authors"])
                        stage_writer.writeheader()
                        for idx in selected_indices:
                            ref = mined_refs[idx]
                            stage_writer.writerow({
                                "title": ref.get("title") or ref.get("raw", "")[:120],
                                "year": ref.get("year") or "",
                                "doi": ref.get("doi") or "",
                                "abstract": ref.get("raw") or "",
                                "authors": "",
                            })
                        import_snowball(
                            db,
                            seed_id,
                            direction,
                            stage_buf.getvalue().encode("utf-8-sig"),
                            "csv",
                            len(mined_refs),
                            filter_text,
                        )
                        render_note("Đã đưa tham khảo Bibliomine vào Snowballing; các bài mới cần qua V1 và V2.", tone="success")
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
        if st.button("Tìm trích dẫn qua OpenAlex"):
            try:
                start_openalex_snowball(db, seed_id, direction, filter_text)
                render_note("Đã thêm lượt tìm trích dẫn vào hàng đợi.", tone="success")
            except ValueError as exc:
                st.error(str(exc))
        if st.button("Nhập một lượt", disabled=upload is None):
            try:
                import_snowball(db, seed_id, direction, upload.getvalue(), upload.name.rsplit(".", 1)[-1], int(scanned), filter_text)
                render_note("Đã nhập; các bài mới cần đi qua V1 và V2.", tone="success")
            except ValueError as exc:
                st.error(str(exc))
        batches = db.connection.execute("""
            SELECT b.id,r.direction,b.status,b.cursor,b.error,r.scanned,r.added
            FROM citation_batches b JOIN snowball_runs r ON r.id=b.snowball_run_id
            WHERE r.seed_id=? ORDER BY b.rowid DESC
        """, (seed_id,)).fetchall()
        if batches:
            st.dataframe([dict(zip(("id", "hướng", "trạng thái", "cursor", "lỗi", "đã lướt", "đã thêm"), row)) for row in batches],
                         hide_index=True, use_container_width=True)
            selected_batch = st.selectbox("Lượt trích dẫn", [row[0] for row in batches])
            pause, resume, refresh = st.columns(3)
            if pause.button("Tạm dừng trích dẫn"):
                try:
                    set_citation_paused(db, selected_batch, True)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if resume.button("Tiếp tục trích dẫn"):
                try:
                    set_citation_paused(db, selected_batch, False)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if refresh.button("Cập nhật trích dẫn"):
                st.rerun()


def crosscheck_panel(db, project_id, revision):
    st.subheader("Kiểm chéo bằng chứng")
    evidence_seed = st.number_input("Seed mẫu bằng chứng", min_value=0, value=42)
    evidence_ratio = st.number_input("Tỷ lệ mẫu bằng chứng", min_value=0.01, max_value=1.0, value=0.20, step=0.01)
    if st.button("Tạo phiếu kiểm chéo bằng chứng"):
        try:
            st.session_state["evidence_packet"] = create_evidence_packet(
                db, project_id, revision, int(evidence_seed), float(evidence_ratio)
            ) + (project_id, revision)
        except ValueError as exc:
            st.error(str(exc))
    if st.session_state.get("evidence_packet", (None, None, None, None))[2:] == (project_id, revision):
        packet_id, data, _, _ = st.session_state["evidence_packet"]
        st.write(f"Mã phiếu bằng chứng: {packet_id}")
        st.download_button("Tải phiếu bằng chứng", data, file_name="evidence-review.csv", mime="text/csv")
    packet_id = st.text_input("Mã phiếu bằng chứng cần nhập")
    packet_file = st.file_uploader("Phiếu bằng chứng đã kiểm chéo", type=["csv"], key="evidence_review_upload")
    if st.button("Nhập phiếu bằng chứng", disabled=not packet_id or packet_file is None):
        try:
            count = import_evidence_packet(db, packet_id.strip(), packet_file.getvalue())
            render_note(f"Đã nhập {count} ô đã kiểm chéo.", tone="success")
        except (ValueError, UnicodeError) as exc:
            st.error(str(exc))
    rows = db.connection.execute("""
        SELECT e.id,p.title,e.field,e.value FROM evidence_values e JOIN papers p ON p.id=e.paper_id
        WHERE p.project_id=? AND e.protocol_id=? ORDER BY e.rowid
    """, (project_id, revision)).fetchall()
    if rows:
        evidence_id = st.selectbox("Ô bằng chứng", [row[0] for row in rows],
            format_func=lambda key: next(f"{row[1]} — {row[2]}" for row in rows if row[0] == key))
        value = st.text_input("Giá trị người kiểm chéo ghi nhận")
        actor = st.text_input("Người kiểm chéo bằng chứng")
        note = st.text_area("Bằng chứng hoặc ghi chú")
        if st.button("Lưu kiểm chéo bằng chứng"):
            try:
                save_evidence_review(db, project_id, revision, evidence_id, actor, value, note)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))


        critic_model = st.text_input("Model phản biện", value="qwen3.5:4b")
        if st.button("Đưa ô vào hàng đợi critic"):
            try:
                queue_critique(db, project_id, revision, evidence_id, critic_model)
                render_note("Đã thêm công việc phản biện.", tone="success")
            except Exception as exc:
                st.error(str(exc))
    findings = db.connection.execute("""
        SELECT id,evidence_id,verdict,reason,status FROM critic_findings
        WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC
    """, (project_id, revision)).fetchall()
    if findings:
        st.subheader("Nhận xét critic")
        st.dataframe([dict(zip(("id", "evidence_id", "verdict", "reason", "status"), row)) for row in findings],
                     hide_index=True, use_container_width=True)
        pending_findings = [row for row in findings if row[4] == "pending"]
        if pending_findings:
            finding_id = st.selectbox("Nhận xét cần xử lý", [row[0] for row in pending_findings])
            decision = st.text_input("Kết luận về nhận xét")
            reason = st.text_input("Lý do kết luận")
            actor = st.text_input("Người xử lý nhận xét")
            if st.button("Lưu kết luận critic"):
                try:
                    resolve_finding(db, project_id, revision, finding_id, actor, decision, reason)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
    v1 = db.connection.execute("""
        SELECT i.id,i.paper_id,d.label,i.label,i.reason FROM independent_reviews i
        JOIN review_packets p ON p.id=i.packet_id JOIN screening_decisions d ON d.id=i.initial_decision_id
        WHERE p.project_id=? AND p.protocol_id=? AND i.label<>d.label
    """, (project_id, revision)).fetchall()
    evidence_conflicts = db.connection.execute("""
        SELECT r.id,r.paper_id,e.value,r.value,r.note FROM evidence_reviews r
        JOIN evidence_values e ON e.id=r.evidence_id
        WHERE r.project_id=? AND r.protocol_id=? AND r.value<>e.value
    """, (project_id, revision)).fetchall()
    conflicts = [("v1", *r) for r in v1] + [("evidence", *r) for r in evidence_conflicts]
    if conflicts:
        st.subheader("Bất đồng")
        st.dataframe([{"Loại": r[0], "ID kiểm": r[1], "Paper": r[2], "Ban đầu": r[3], "Kiểm chéo": r[4], "Ghi chú": r[5]} for r in conflicts],
                     hide_index=True, use_container_width=True)
        selected = st.selectbox("Chọn bất đồng", range(len(conflicts)), format_func=lambda i: f"{conflicts[i][0]} — {conflicts[i][1]}")
        decision = st.text_input("Kết luận phân xử")
        reason = st.text_input("Lý do phân xử")
        actor = st.text_input("Người phân xử")
        if st.button("Lưu phân xử"):
            try:
                resolve_conflict(db, project_id, revision, conflicts[selected][0], conflicts[selected][1], decision, reason, actor)
                render_note("Đã lưu phân xử. Nếu cần thay đổi quyết định gốc, hãy sửa tại giai đoạn tương ứng.", tone="success")
            except ValueError as exc:
                st.error(str(exc))


def contribution_panel(db, project_id, revision):
    st.subheader("Trao đổi đóng góp nhóm")
    member = st.text_input("Tên thành viên xuất gói")
    if st.button("Chuẩn bị gói đóng góp"):
        try:
            st.session_state["contribution_export"] = (project_id, revision, export_contribution(db, project_id, revision, member))
        except ValueError as exc:
            st.error(str(exc))
    if st.session_state.get("contribution_export", (None, None))[:2] == (project_id, revision):
        st.download_button("Tải gói đóng góp", st.session_state["contribution_export"][2],
                           file_name="slr-contribution.json", mime="application/json")
    try:
        xlsx_bytes = export_extraction_workbook(db, project_id, revision)
        st.download_button(
            "Tải bảng trích xuất nhóm (.xlsx)",
            xlsx_bytes,
            file_name="extraction-workbook.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=f"dl_xlsx_scr09_{project_id}_{revision}",
            on_click="ignore",
        )
    except ValueError:
        pass
    upload = st.file_uploader("Nhập gói đóng góp", type=["json"])
    if st.button("Nhập gói", disabled=upload is None):
        try:
            import_contribution(db, project_id, revision, upload.getvalue())
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))
    with st.expander("Nhập bảng trích xuất nhóm (.xlsx)", expanded=False):
        xlsx_member = st.text_input("Tên thành viên nộp bảng (.xlsx)", key=f"xlsx_member_{project_id}_{revision}")
        xlsx_upload = st.file_uploader(
            "Chọn file bảng trích xuất (.xlsx)",
            type=["xlsx"],
            key=f"xlsx_upload_{project_id}_{revision}",
        )
        if st.button("Nhập bảng trích xuất (.xlsx)", disabled=xlsx_upload is None, key=f"xlsx_import_btn_{project_id}_{revision}"):
            try:
                contribution_id = import_extraction_workbook(
                    db, project_id, revision, xlsx_upload.getvalue(), xlsx_member
                )
                render_note(f"Đã đưa bảng trích xuất vào hàng chờ duyệt ({contribution_id}).", tone="success")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
    contributions = db.connection.execute(
        "SELECT id,member,created_at FROM contributions WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
        (project_id, revision),
    ).fetchall()
    if not contributions:
        return
    chosen = st.selectbox("Gói đã nhập", [row[0] for row in contributions],
                          format_func=lambda key: next(row[1] for row in contributions if row[0] == key))
    decisions = db.connection.execute(
        "SELECT id,paper_id,stage,label,reason,reviewer,status FROM contribution_decisions WHERE contribution_id=? ORDER BY rowid",
        (chosen,),
    ).fetchall()
    st.dataframe([dict(zip(("id", "paper", "stage", "label", "reason", "reviewer", "status"), row)) for row in decisions],
                 hide_index=True, use_container_width=True)
    pending = [row for row in decisions if row[6] == "pending"]
    if pending:
        selected = st.selectbox("Quyết định cần duyệt", [row[0] for row in pending])
        if st.button("Nhận quyết định"):
            try:
                accept_contribution_decision(db, chosen, selected)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
    evidence = db.connection.execute(
        "SELECT id,paper_id,field,value,reviewer,status FROM contribution_evidence WHERE contribution_id=? ORDER BY rowid",
        (chosen,),
    ).fetchall()
    st.dataframe([dict(zip(("id", "paper", "field", "value", "reviewer", "status"), row)) for row in evidence],
                 hide_index=True, use_container_width=True)
    pending_evidence = [row for row in evidence if row[5] == "pending"]
    if pending_evidence:
        selected = st.selectbox("Bằng chứng cần duyệt", [row[0] for row in pending_evidence])
        if st.button("Nhận bằng chứng"):
            try:
                accept_contribution_evidence(db, chosen, selected)
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
    with st.expander("Phân xử đóng góp chưa thống nhất"):
        kind = st.selectbox("Loại đóng góp", ["decision", "evidence"])
        candidates = pending if kind == "decision" else pending_evidence
        if candidates:
            item_id = st.selectbox("Mục cần phân xử", [row[0] for row in candidates])
            action = st.selectbox("Kết luận", ["keep_existing", "use_imported"],
                                  format_func=lambda value: "Giữ quyết định hiện có" if value == "keep_existing" else "Dùng dữ liệu nhập")
            reviewer = st.text_input("Người phân xử đóng góp")
            reason = st.text_area("Lý do phân xử đóng góp")
            if st.button("Lưu phân xử đóng góp"):
                try:
                    resolve_contribution_item(db, chosen, item_id, kind, action, reviewer, reason)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))


def synthesis_panel(db, project_id, revision):
    notice_key = f"synthesis_notice_{project_id}_{revision}"
    notice = st.session_state.get(notice_key)
    if notice:
        render_note(notice, tone="success")
    snapshots = db.connection.execute(
        "SELECT id,created_at FROM snapshots WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
        (project_id, revision),
    ).fetchall()
    snapshot_id = None
    if snapshots:
        snapshot_ids = [row[0] for row in snapshots]
        persisted_pin_key = f"synthesis_pinned_snapshot_{project_id}_{revision}"
        widget_key = f"synthesis_snapshot_widget_{project_id}_{revision}"
        pending_pin_key = f"{widget_key}_pending"
        pending_pin = st.session_state.pop(pending_pin_key, None)
        if pending_pin in snapshot_ids:
            st.session_state[persisted_pin_key] = pending_pin
            st.session_state[widget_key] = pending_pin
        elif st.session_state.get(persisted_pin_key) not in snapshot_ids:
            st.session_state[persisted_pin_key] = snapshot_ids[0]
        if st.session_state.get(widget_key) not in snapshot_ids:
            st.session_state[widget_key] = st.session_state[persisted_pin_key]
        snapshot_id = st.selectbox(
            "Snapshot dùng tổng hợp",
            snapshot_ids,
            format_func=lambda key: next(row[1] for row in snapshots if row[0] == key),
            key=widget_key,
        )
        st.session_state[persisted_pin_key] = snapshot_id
        try:
            delta = living_review_delta(db, project_id, revision, snapshot_id)
            if delta["has_updates"]:
                render_note(
                    f"Living Review: Có cập nhật mới sau snapshot đang ghim "
                    f"({delta['new_papers']} bài mới, {delta['new_v1_decisions']} quyết định V1, "
                    f"{delta['new_v2_decisions']} quyết định V2, {delta['new_documents']} tài liệu PDF). "
                    f"Tổng hợp vẫn giữ nguyên snapshot {snapshot_id}.",
                    tone="warning",
                )
        except ValueError as exc:
            st.error(str(exc))
        if snapshot_id != snapshot_ids[0]:
            if st.button("Chuyển sang snapshot mới nhất", key=f"btn_unpin_latest_{project_id}_{revision}"):
                st.session_state[persisted_pin_key] = snapshot_ids[0]
                st.session_state[pending_pin_key] = snapshot_ids[0]
                st.rerun()

        snap_content = get_snapshot(db, snapshot_id)["content"]
        base_meta_inputs = extract_verified_meta_inputs(snap_content)
        with st.expander("Phân tích gộp định lượng (Meta-Analysis)", expanded=len(base_meta_inputs) >= 2):
            if len(base_meta_inputs) < 2:
                render_note(
                    "Cần ít nhất 2 nghiên cứu có kết quả số định lượng đã xác minh (numeric_result_verified) để chạy Meta-Analysis.",
                    tone="info",
                )
            else:
                detected_measures = {item.get("measure") for item in base_meta_inputs if item.get("measure")}
                default_measure = next(iter(detected_measures)) if len(detected_measures) == 1 else "MD"
                if default_measure not in ("MD", "SMD", "OR", "RR"):
                    default_measure = "MD"
                m_cols = st.columns(2)
                meta_measure = m_cols[0].selectbox(
                    "Thước đo hiệu ứng",
                    ["MD", "SMD", "OR", "RR"],
                    index=["MD", "SMD", "OR", "RR"].index(default_measure),
                    key=f"meta_measure_{project_id}_{revision}_{snapshot_id}",
                )
                meta_model = m_cols[1].selectbox(
                    "Mô hình Meta-Analysis",
                    ["random", "fixed"],
                    format_func=lambda v: "Random-Effects (DL)" if v == "random" else "Fixed-Effect (IV)",
                    key=f"meta_model_{project_id}_{revision}_{snapshot_id}",
                )
                measured_inputs = extract_verified_meta_inputs(snap_content, field_map={"measure": meta_measure})
                if len(measured_inputs) < 2:
                    st.error("Không đủ 2 nghiên cứu hợp lệ cho thước đo hiệu ứng đã chọn.")
                else:
                    try:
                        analysis = run_meta_analysis(measured_inputs, measure=meta_measure, model=meta_model)
                        stat_cols = st.columns(4)
                        stat_cols[0].metric("Pooled", f"{analysis['pooled_effect']:.3f}")
                        stat_cols[1].metric("95% CI", f"[{analysis['ci_low']:.3f}, {analysis['ci_high']:.3f}]")
                        stat_cols[2].metric("I²", f"{analysis['i2']:.1f}%")
                        stat_cols[3].metric("p-value", f"{analysis['p_value']:.4f}")
                        forest_svg = render_forest_svg(analysis)
                        funnel_svg = render_funnel_svg(analysis)
                        st.image(forest_svg, caption="Forest Plot")
                        st.image(funnel_svg, caption="Funnel Plot")
                    except ValueError as exc:
                        st.error(str(exc))

    with st.expander("Gợi ý tổng hợp và truy vấn phản chứng", expanded=bool(notice),
                     key=f"synthesis_ai_{project_id}_{revision}"):
        model = st.text_input("Model tổng hợp", value="qwen3.5:4b")
        if snapshot_id:
            with st.expander("Quan hệ bằng chứng và câu trả lời AI", expanded=bool(notice),
                             key=f"grounded_ai_{project_id}_{revision}"):
                from slr_engine.ai.evidence_graph import queue_edge_proposals, review_edge, revise_edge, set_graph_paused
                from slr_engine.ai.rag import approve_rag_claim, queue_rag
                if st.button("Đề xuất quan hệ giữa các bằng chứng"):
                    try:
                        count = queue_edge_proposals(db, snapshot_id, model)
                        render_note(f"Đã đưa {count} cặp bằng chứng vào hàng đợi. Xem tiến độ ở mục Tác vụ.", tone="success")
                    except Exception as exc:
                        st.error(str(exc))
                graph_pause, graph_resume = st.columns(2)
                if graph_pause.button("Tạm dừng các cặp chờ"):
                    count = set_graph_paused(db, snapshot_id, True)
                    render_note(f"Đã tạm dừng {count} cặp đang chờ. Cặp đang xử lý sẽ kết thúc trước.", tone="info")
                if graph_resume.button("Tiếp tục các cặp chờ"):
                    count = set_graph_paused(db, snapshot_id, False)
                    render_note(f"Đã tiếp tục {count} cặp.", tone="info")
                edge_rows = db.connection.execute(
                    """SELECT e.id,e.relation,e.explanation,e.source_passage_id,e.target_passage_id,
                              COALESCE((SELECT r.decision FROM ai_graph_reviews r WHERE r.edge_id=e.id
                                        ORDER BY r.rowid DESC LIMIT 1),'pending')
                       FROM ai_graph_edges e WHERE e.project_id=? AND e.protocol_id=? ORDER BY e.rowid DESC""",
                    (project_id, revision),
                ).fetchall()
                if edge_rows:
                    edge_id = st.selectbox("Quan hệ cần xem", [row[0] for row in edge_rows])
                    edge = next(row for row in edge_rows if row[0] == edge_id)
                    from slr_engine.ai.retrieval import read_passage
                    left, right = st.columns(2)
                    left.text(read_passage(db, project_id, edge[3])["text"])
                    right.text(read_passage(db, project_id, edge[4])["text"])
                    st.text(f"{edge[1]} · {edge[2]} · {edge[5]}")
                    # Submit the reviewer and decision atomically. A selectbox
                    # rerun must not race a subsequent save and persist the old choice.
                    with st.form(f"graph-review-{edge_id}", enter_to_submit=False):
                        edge_actor = st.text_input("Người duyệt quan hệ")
                        edge_decision = st.radio("Quyết định quan hệ", ["approved", "rejected", "revoked"], horizontal=True,
                                                     format_func=lambda value: {
                                                         "approved": "Duyệt", "rejected": "Từ chối",
                                                         "revoked": "Thu hồi"}[value])
                        if st.form_submit_button("Lưu quyết định quan hệ"):
                            try:
                                review_edge(db, edge_id, edge_decision, edge_actor)
                                st.rerun()
                            except ValueError as exc:
                                st.error(str(exc))
                        with st.expander("Sửa loại quan hệ"):
                            updated_relation = st.selectbox(
                                "Loại quan hệ", ["supports", "contradicts", "same_method"],
                                format_func=lambda value: {"supports": "Ủng hộ", "contradicts": "Mâu thuẫn",
                                                           "same_method": "Cùng phương pháp"}[value],
                            )
                            updated_explanation = st.text_input("Lý do sửa quan hệ")
                            if st.form_submit_button("Lưu và duyệt quan hệ đã sửa"):
                                try:
                                    revise_edge(db, edge_id, updated_relation, updated_explanation, edge_actor)
                                    st.rerun()
                                except ValueError as exc:
                                    st.error(str(exc))
                question = st.text_input("Câu hỏi tổng hợp có dẫn nguồn")
                top_k = st.number_input("Số đoạn bằng chứng", min_value=1, max_value=20, value=5)
                if st.button("Xem đoạn tìm được"):
                    try:
                        from slr_engine.ai.retrieval import hybrid_search_details, read_passage
                        with interactive_model_lease(db):
                            search_result = hybrid_search_details(db, project_id, revision, question, int(top_k))
                        st.caption(f"Chế độ truy xuất: {search_result['mode']}")
                        for warning in search_result["warnings"]:
                            render_note(warning, tone="warning")
                        for passage_id in search_result["passage_ids"]:
                            passage = read_passage(db, project_id, passage_id)
                            st.caption(f"Đoạn {passage_id} · bài {passage['paper_id']} · trang {passage['page']}")
                            st.text(passage["text"])
                    except Exception as exc:
                        st.error(str(exc))
                if st.button("Tạo câu trả lời có dẫn nguồn"):
                    try:
                        queue_rag(db, snapshot_id, question, model, int(top_k))
                        render_note("Đã đưa lượt tổng hợp vào hàng đợi. Xem tiến độ ở mục Tác vụ.", tone="success")
                    except Exception as exc:
                        st.error(str(exc))
                rag_runs = db.connection.execute(
                    """SELECT r.id,r.question,r.result,r.created_at FROM ai_rag_runs r
                       JOIN snapshots s ON s.id=r.snapshot_id
                       WHERE s.project_id=? AND s.protocol_id=? ORDER BY r.rowid DESC""",
                    (project_id, revision),
                ).fetchall()
                if rag_runs:
                    chosen_trace = st.selectbox(
                        "Lượt trả lời đã lưu", [row[0] for row in rag_runs],
                        format_func=lambda key: next(f"{row[3]} · {row[1]}" for row in rag_runs if row[0] == key),
                    )
                    rag_result = json.loads(next(row[2] for row in rag_runs if row[0] == chosen_trace))
                    st.json(rag_result)
                    distillations = rag_result.get("distillations")
                    if isinstance(distillations, dict) and distillations:
                        st.subheader("Chưng cất bằng chứng (RCS)")
                        for pid, item in distillations.items():
                            if not isinstance(item, dict):
                                continue
                            score = item.get("score", 0)
                            fact = str(item.get("fact") or "")
                            d_quote = str(item.get("quote") or "")
                            st.text(f"Đoạn {pid} · Điểm: {score}/3 — {fact}")
                            if d_quote:
                                st.text("> " + d_quote)
                    for index, claim in enumerate(rag_result.get("claims", [])):
                        st.text(claim["text"])
                        for citation_index, citation in enumerate(claim["citations"]):
                            from slr_engine.ai.retrieval import read_passage
                            passage = read_passage(db, project_id, citation["passage_id"])
                            retraction_row = db.connection.execute(
                                "SELECT retraction_status, retraction_source FROM papers WHERE id=?",
                                (passage["paper_id"],),
                            ).fetchone()
                            if retraction_row and retraction_row[0] == "retracted":
                                st.html(retracted_badge_html(retraction_row[1], label=passage["paper_id"]))
                            st.caption(f"Bài {passage['paper_id']} · trang {passage['page']}")
                            st.text("> " + citation["quote"])
                            original = db.connection.execute(
                                "SELECT path,sha256 FROM documents WHERE id=? AND paper_id=?",
                                (passage["document_id"], passage["paper_id"]),
                            ).fetchone()
                            if original:
                                from pathlib import Path
                                from slr_engine.workflows.extraction.documents import document_integrity
                                if document_integrity(original[0], original[1]) == "verified":
                                    st.download_button(
                                        "Mở PDF nguồn", Path(original[0]).read_bytes(),
                                        file_name=f"{passage['paper_id']}.pdf", mime="application/pdf",
                                        key=f"rag_pdf_{rag_result['trace_id']}_{index}_{citation_index}",
                                    )
                                    if st.button("Xem trang dẫn chứng",
                                                 key=f"rag_page_{rag_result['trace_id']}_{index}_{citation_index}"):
                                        try:
                                            from slr_engine.workflows.extraction.documents import render_evidence_page
                                            page_image = render_evidence_page(
                                                db, project_id, passage["document_id"],
                                                passage["page"], citation["quote"],
                                            )
                                            st.image(page_image, caption=f"Trang {passage['page']}")
                                        except Exception as exc:
                                            st.error(str(exc))
                    if rag_result.get("claims"):
                        choice = st.selectbox("Nhận định cần duyệt", range(len(rag_result["claims"])),
                                              format_func=lambda i: rag_result["claims"][i]["text"][:100])
                        rag_reviewer = st.text_input("Người duyệt nhận định có dẫn nguồn")
                        if st.button("Duyệt nhận định có dẫn nguồn"):
                            try:
                                approve_rag_claim(db, rag_result["trace_id"], choice, rag_reviewer)
                                st.session_state[notice_key] = "Đã lưu nhận định và đường dẫn bằng chứng."
                                st.rerun()
                            except ValueError as exc:
                                st.error(str(exc))
                    if rag_result.get("claims"):
                        from slr_engine.ai.evaluation.ai_evaluation import assess_claim
                        with st.form(f"rag_assessment_{rag_result['trace_id']}"):
                            evaluation_index = st.selectbox(
                                "Nhận định cần đánh giá", range(len(rag_result["claims"])),
                                format_func=lambda i: rag_result["claims"][i]["text"][:100],
                            )
                            assessment_actor = st.text_input("Người đánh giá căn cứ")
                            supported = st.checkbox("Bằng chứng hỗ trợ đầy đủ nhận định")
                            assessment_note = st.text_input("Ghi chú đánh giá")
                            if st.form_submit_button("Lưu đánh giá căn cứ"):
                                try:
                                    assess_claim(db, rag_result["trace_id"], evaluation_index, supported,
                                                 assessment_actor, assessment_note)
                                    st.session_state[notice_key] = "Đã lưu đánh giá. Tạo snapshot mới để chốt kết quả."
                                    st.rerun()
                                except ValueError as exc:
                                    st.error(str(exc))
                eval_sets = db.connection.execute(
                    "SELECT id,created_at FROM ai_evaluation_sets WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
                    (project_id, revision),
                ).fetchall()
                if eval_sets:
                    eval_set = st.selectbox("Bộ tham chiếu đánh giá AI", [row[0] for row in eval_sets])
                    if st.button("Chạy đánh giá tìm kiếm trên thư viện"):
                        try:
                            from slr_engine.ai.evaluation.retrieval_evaluation import queue_retrieval_evaluation
                            count = queue_retrieval_evaluation(db, snapshot_id, eval_set, model)
                            render_note(f"Đã xếp {count} câu hỏi vào hàng đợi. Tạo snapshot mới sau khi hoàn tất.", tone="success")
                        except Exception as exc:
                            st.error(str(exc))
                    if st.button("Tạo báo cáo đánh giá AI"):
                        try:
                            from slr_engine.ai.evaluation.ai_evaluation import evaluate_ai
                            st.json(evaluate_ai(db, snapshot_id, eval_set))
                        except Exception as exc:
                            st.error(str(exc))
            if st.button("Tạo gợi ý tổng hợp"):
                try:
                    start_synthesis(db, snapshot_id, model)
                    st.rerun()
                except Exception as exc:
                    st.error(str(exc))
        else:
            render_note("Tạo snapshot tại mục Xuất hồ sơ trước khi tổng hợp.", tone="info")
        runs = db.connection.execute(
            "SELECT id,status,created_at FROM synthesis_runs WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
            (project_id, revision),
        ).fetchall()
        if runs:
            run_id = st.selectbox("Lượt tổng hợp", [row[0] for row in runs])
            st.caption("Trạng thái: " + next(row[1] for row in runs if row[0] == run_id))
            pause, resume = st.columns(2)
            if pause.button("Tạm dừng tổng hợp"):
                try:
                    set_synthesis_paused(db, run_id, True)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            if resume.button("Tiếp tục tổng hợp"):
                try:
                    set_synthesis_paused(db, run_id, False)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
            suggestions = db.connection.execute("""
                SELECT id,claim,supporting,counter,gap_type,status FROM synthesis_suggestions
                WHERE run_id=? ORDER BY rowid
            """, (run_id,)).fetchall()
            st.dataframe([dict(zip(("id", "nhận định", "bằng chứng", "trái chiều", "gap", "trạng thái"), row))
                          for row in suggestions], hide_index=True, use_container_width=True)
            if len(suggestions) >= 2:
                suggestion_names = {row[0]: row[1] for row in suggestions}
                merge_ids = st.multiselect("Gợi ý từ các lô cần so sánh chung", list(suggestion_names),
                                           format_func=lambda key: suggestion_names[key][:120])
                if st.button("Tạo gợi ý tổng hợp giữa các lô"):
                    try:
                        start_synthesis_merge(db, run_id, merge_ids)
                        render_note("Đã đưa lượt tổng hợp chung vào hàng đợi; theo dõi tại mục Tác vụ.", tone="success")
                    except ValueError as exc:
                        st.error(str(exc))
            pending = [row for row in suggestions if row[5] == "pending"]
            if pending:
                suggestion = st.selectbox("Gợi ý cần duyệt", [row[0] for row in pending])
                rq = st.text_input("RQ của gợi ý")
                actor = st.text_input("Người duyệt gợi ý")
                if st.button("Duyệt gợi ý"):
                    try:
                        approve_suggestion(db, suggestion, rq, actor)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
            if st.button("Làm mới gợi ý"):
                st.rerun()
        rq = st.text_input("RQ để tìm phản chứng")
        gap = st.text_input("Khoảng trống cần kiểm tra")
        if st.button("Gợi ý truy vấn phản chứng"):
            try:
                with interactive_model_lease(db):
                    st.session_state["counter_queries"] = (project_id, revision, suggest_counter_queries(rq, gap, model))
            except Exception as exc:
                st.error(str(exc))
        stored_queries = st.session_state.get("counter_queries", (None, None, []))
        queries = stored_queries[2] if stored_queries[:2] == (project_id, revision) else []
        if queries:
            query = st.selectbox("Truy vấn phản chứng", queries)
            counter_reviewer = st.text_input("Người duyệt truy vấn phản chứng")
            counter_reason = st.text_input("Lý do tìm phản chứng")
            if st.button("Tìm phản chứng trên OpenAlex"):
                try:
                    start_openalex_search(db, project_id, revision, query, purpose="counter",
                                          reviewer=counter_reviewer, reason=counter_reason)
                    render_note("Đã tạo lượt tìm. Các bài mới vẫn cần qua V1 và V2.", tone="success")
                except ValueError as exc:
                    st.error(str(exc))


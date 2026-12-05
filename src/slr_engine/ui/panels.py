"""Local research workspace."""

import json
import random

import streamlit as st
from slr_engine.ui.mac.shell import render_note

from slr_engine.workflows.screening.crosscheck import (
    create_evidence_packet, import_evidence_packet,
    resolve_conflict, save_evidence_review,
)
from slr_engine.workflows.screening.automation import (
    approve_pilot, approve_proposals, create_screening_run, export_pilot_reference, freeze_screening_input,
    import_pilot_reference, pilot_report, save_reference, set_run_paused, start_pilot,
)
from slr_engine.workflows.search.discovery import list_papers, start_openalex_search
from slr_engine.workflows.extraction.documents import attach_pdf, latest_document, resolve_open_pdf, transcribe_page
from slr_engine.workflows.extraction.evidence import FIELDS, evidence_for, save_evidence
from slr_engine.workflows.extraction.extraction import approve_evidence_proposal, set_extraction_paused, start_extraction
from slr_engine.ai.agents.critic import queue_critique, resolve_finding
from slr_engine.workflows.synthesis.rubric import QUESTIONS, save_rubric
from slr_engine.workflows.protocol import get_protocol
from slr_engine.ai.active_learning import prioritize_v1
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set, get_eval_draft, save_eval_draft
from slr_engine.workflows.screening.screening import current_v2, decide, decision_history, latest_decision
from slr_engine.core.jobs import interactive_model_lease
from slr_engine.workflows.synthesis.synthesis import (
    approve_suggestion, set_synthesis_paused, start_synthesis, start_synthesis_merge, suggest_counter_queries,
)
from slr_engine.workflows.search.snowball import approve_seed, import_snowball, revalidate_seed, set_citation_paused, start_openalex_snowball, suggest_seeds
from slr_engine.workflows.screening.v2 import set_v2_paused, start_v2, v2_summary
from slr_engine.workflows.review.team_import import (
    accept_contribution_decision, accept_contribution_evidence, export_contribution, import_contribution,
    resolve_contribution_item,
)

def screening_form(db, project_id, revision, paper_id, stage):
    st.subheader(f"Quyết định {stage}")
    previous = latest_decision(db, paper_id, revision, stage)
    if previous:
        st.text(f"Quyết định gần nhất: {previous['label']} — {previous['reason']}")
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


def v2_panel(db, project_id, revision, paper_id):
    with st.expander("Đọc toàn văn với Ollama"):
        model = st.text_input("Model đọc toàn văn", value="qwen3.5:4b")
        if st.button("Tạo lượt đọc V2"):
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
            st.json(v2_summary(db, run_id))


def evidence_form(db, project_id, revision, paper_id):
    st.subheader("Bằng chứng đã duyệt")
    st.dataframe(evidence_for(db, paper_id, revision), hide_index=True, use_container_width=True)
    document = latest_document(db, paper_id)
    protocol = get_protocol(db, revision)["content"]
    custom_fields = protocol.get("evidence_fields") or []
    fields = [item["name"] for item in custom_fields] if custom_fields and protocol.get("profile") != "SWT302 W7" else FIELDS
    gate_config = protocol.get("quality_gates") or {}
    with st.expander("Đề xuất bằng chứng bằng Ollama"):
        model = st.text_input("Model trích xuất", value="qwen3.5:4b")
        if st.button("Bắt đầu trích xuất"):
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
            pending_proposals = [row for row in proposals if row[5] == "needs_review"]
            if pending_proposals:
                proposal_id = st.selectbox("Đề xuất cần duyệt", [r[0] for r in pending_proposals],
                    format_func=lambda key: next(f"{r[1]} — trang {r[3]}" for r in proposals if r[0] == key))
                actor = st.text_input("Người duyệt đề xuất bằng chứng")
                verified_number = st.checkbox("Xác nhận đề xuất là kết quả số có đủ ngữ cảnh")
                verified_metric = st.checkbox("Xác nhận đề xuất là metric cụ thể")
                if st.button("Duyệt đề xuất bằng chứng"):
                    try:
                        approve_evidence_proposal(db, proposal_id, actor, numeric_result_verified=verified_number,
                                                  specific_metric_verified=verified_metric)
                        st.rerun()
                    except ValueError as exc:
                        st.error(str(exc))
            if st.button("Cập nhật trích xuất"):
                st.rerun()
    with st.form("evidence"):
        field = st.selectbox("Trường", fields, key=f"evidence_field_{paper_id}")
        value = st.text_area("Giá trị", key=f"evidence_value_{paper_id}")
        numeric_verified = st.checkbox(f"Xác nhận đây là kết quả số (chỉ áp dụng cho {gate_config.get('result_field', 'Kết quả')})")
        metric_verified = st.checkbox(f"Xác nhận metric cụ thể (chỉ áp dụng cho {gate_config.get('metric_field', 'Metric')})")
        page = st.number_input("Trang PDF", min_value=1, value=1)
        quote = st.text_area("Đoạn dẫn nguyên văn", key=f"evidence_quote_{paper_id}")
        reviewer = st.text_input("Người duyệt", key=f"evidence_reviewer_{paper_id}")
        if st.form_submit_button("Lưu bằng chứng"):
            try:
                save_evidence(db, project_id, revision, paper_id, field, value,
                              document["id"] if document else None, page if document else None, quote, reviewer,
                              numeric_result_verified=numeric_verified, specific_metric_verified=metric_verified)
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
        model = st.text_input("Model Ollama", value="qwen3.5:4b")
        mode = st.selectbox("Loại lượt", ["pilot", "full"], format_func=lambda value: "Pilot" if value == "pilot" else "Toàn bộ")
        if mode == "full":
            st.caption("Lượt chính thức dùng pilot đã duyệt gần nhất cùng protocol, model, prompt và cấu hình. Tập pilot có thể khác tập chính thức; cần xem phạm vi mẫu trước khi suy rộng kết quả.")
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
                run_id = create_screening_run(db, project_id, revision, mode, model, selected_ids, input_id,
                                              int(seed) if mode == "pilot" else None)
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
    upload = st.file_uploader("Nhập gói đóng góp", type=["json"])
    if st.button("Nhập gói", disabled=upload is None):
        try:
            import_contribution(db, project_id, revision, upload.getvalue())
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
    with st.expander("Gợi ý tổng hợp và truy vấn phản chứng", expanded=bool(notice),
                     key=f"synthesis_ai_{project_id}_{revision}"):
        snapshots = db.connection.execute(
            "SELECT id,created_at FROM snapshots WHERE project_id=? AND protocol_id=? ORDER BY rowid DESC",
            (project_id, revision),
        ).fetchall()
        model = st.text_input("Model tổng hợp", value="qwen3.5:4b")
        if snapshots:
            snapshot_id = st.selectbox("Snapshot dùng tổng hợp", [row[0] for row in snapshots],
                format_func=lambda key: next(row[1] for row in snapshots if row[0] == key))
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
                    for index, claim in enumerate(rag_result.get("claims", [])):
                        st.text(claim["text"])
                        for citation_index, citation in enumerate(claim["citations"]):
                            from slr_engine.ai.retrieval import read_passage
                            passage = read_passage(db, project_id, citation["passage_id"])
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


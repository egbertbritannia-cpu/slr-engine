from __future__ import annotations

from pathlib import Path
import pytest

from slr_engine.core.backup import backup, restore
from slr_engine.core.store import open_store
from slr_engine.workflows.extraction.documents import attach_pdf, latest_document, transcribe_page
from slr_engine.workflows.search.boolean_ast import BooleanSyntaxError, parse_boolean_query
from slr_engine.workflows.search.discovery import list_papers
from tests.integration.test_acceptance_core import FIXTURES, import_csv, study


@pytest.mark.parametrize("expr", ["(vqa OR )", "(vqa AND )", "(NOT )"])
def test_boolean_missing_operand_before_rparen_gives_clear_error(expr):
    with pytest.raises(BooleanSyntaxError, match="Thiếu toán hạng sau toán tử"):
        parse_boolean_query(expr)


def test_transcribe_page_reuses_pdf_file_and_survives_backup_restore(study, isolated_data_dir, tmp_path):
    db, project, revision, _ = study
    import_csv(study)
    paper = list_papers(db, project, revision)[0]["id"]
    orig_doc = attach_pdf(db, project, paper, (FIXTURES / "source.pdf").read_bytes())
    orig_path = Path(latest_document(db, paper)["path"])
    trans_doc = transcribe_page(db, project, paper, 1, "Manual page 1 text", "researcher")
    trans_doc_2 = transcribe_page(db, project, paper, 2, "Manual page 2 text", "researcher")
    assert trans_doc_2 != trans_doc != orig_doc
    assert Path(latest_document(db, paper)["path"]) == orig_path
    pdf_files = list((isolated_data_dir / "projects" / project / "documents").glob("*.pdf"))
    assert len(pdf_files) == 1

    archive = tmp_path / "transcribed-backup.zip"
    restored_dir = tmp_path / "restored-store"
    backup(isolated_data_dir, archive)
    restore(archive, restored_dir)
    with open_store(restored_dir) as recovered:
        doc = latest_document(recovered, paper)
        assert doc["id"] == trans_doc_2
        assert Path(doc["path"]).is_file()
        assert doc["pages"][0] == "Manual page 1 text"
        assert doc["pages"][1] == "Manual page 2 text"

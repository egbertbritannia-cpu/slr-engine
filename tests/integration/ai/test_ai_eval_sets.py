"""Reference partitions cannot leak evaluation labels."""

import pytest

from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set
from tests.integration.test_acceptance_core import study, import_csv
from slr_engine.workflows.search.discovery import list_papers


def test_split_rejects_same_paper_in_train_and_holdout(study):
    db, project, revision, _ = study
    import_csv(study)
    paper = list_papers(db, project, revision)[0]["id"]
    row = {"paper_id": paper, "label": "INCLUDE"}
    with pytest.raises(ValueError, match="train"):
        freeze_eval_set(db, project, revision,
                        {"dataset_kind": "synthetic", "train": [row], "holdout": [row]})


def test_split_rejects_alias_leakage(study):
    from slr_engine.workflows.search.discovery import import_records
    from slr_engine.workflows.search.dedup import list_candidates, resolve_candidate
    db, project, revision, _ = study
    records = [{"title": "Museum heritage benchmark", "year": 2020, "doi": "10.5555/one"},
               {"title": "Museum heritage benchmark", "year": 2020, "doi": "10.5555/two"}]
    import_records(db, project, revision, "Synthetic A", records, raw=b"alias fixture")
    candidate = list_candidates(db, project)[0]
    resolve_candidate(db, project, candidate['id'], 'keep_a', 'fixture-primary')
    with pytest.raises(ValueError, match='holdout'):
        freeze_eval_set(db, project, revision, {'dataset_kind': 'synthetic',
            'train': [{'paper_id': candidate['paper_a'], 'label': 'INCLUDE'}],
            'holdout': [{'paper_id': candidate['paper_b'], 'label': 'INCLUDE'}]})


def test_frozen_reference_keeps_old_labels_when_new_version_is_saved(study):
    import json
    db, project, revision, _ = study
    import_csv(study)
    paper = list_papers(db, project, revision)[0]['id']
    first = freeze_eval_set(db, project, revision, {'dataset_kind': 'synthetic',
        'holdout': [{'paper_id': paper, 'label': 'INCLUDE'}]})
    before = db.connection.execute('SELECT manifest,sha256 FROM ai_evaluation_sets WHERE id=?', (first,)).fetchone()
    second = freeze_eval_set(db, project, revision, {'dataset_kind': 'synthetic',
        'holdout': [{'paper_id': paper, 'label': 'EXCLUDE'}]})
    assert first != second
    assert db.connection.execute('SELECT manifest,sha256 FROM ai_evaluation_sets WHERE id=?', (first,)).fetchone() == before
    assert json.loads(before[0])['holdout'][0]['label'] == 'INCLUDE'

"""Tests for P0-4 ELAS active learning, WSS@95/ATD/loss metrics, and publisher DOI normalization."""

import json
import pytest

from slr_engine.ai.active_learning import prioritize_v1, select_prioritized_order, stopping_telemetry
from slr_engine.ai.evaluation.ai_evaluation import (
    _replay_active_learning,
    compute_al_loss,
    compute_atd,
    compute_erf_at_budget,
    compute_recall_curve,
    compute_wss_at_recall,
    evaluate_ai,
)
from slr_engine.ai.evaluation.evaluation_sets import freeze_eval_set
from slr_engine.ai.evaluation.retrieval_evaluation import (
    match_paper_record,
    normalize_publisher_doi,
    tiered_match_records,
)
from slr_engine.workflows.protocol import amend_protocol, approve_protocol
from slr_engine.workflows.reporting.snapshot import create_snapshot
from slr_engine.workflows.screening.automation import create_screening_run, freeze_screening_input
from slr_engine.workflows.screening.screening import decide
from slr_engine.workflows.search.discovery import import_records, list_papers
from tests.integration.test_acceptance_core import study


def test_select_prioritized_order_elas_hybrid_and_svc_and_hybrid_determinism():
    texts_train = [
        "neural network museum heritage retrieval benchmark",
        "cultural heritage question answering transformer",
        "soil irrigation crop yield agriculture",
        "wheat fertilizer greenhouse farming irrigation",
    ]
    labels_train = ["INCLUDE", "INCLUDE", "EXCLUDE", "EXCLUDE"]
    texts_unread = [
        "soil moisture wheat irrigation schedule",
        "museum heritage question answering system",
        "crop fertilizer nitrogen agriculture",
        "heritage archive neural retrieval",
    ]

    order_lr_1, algo_lr = select_prioritized_order(
        texts_train, labels_train, texts_unread, algorithm="elas_hybrid", hybrid_ratio=0.95, seed=42
    )
    order_lr_2, _ = select_prioritized_order(
        texts_train, labels_train, texts_unread, algorithm="elas_hybrid", hybrid_ratio=0.95, seed=42
    )
    assert algo_lr == "elas_hybrid"
    assert order_lr_1 == order_lr_2
    assert set(order_lr_1) == {0, 1, 2, 3}
    assert set(order_lr_1[:2]) == {1, 3}

    order_svc, algo_svc = select_prioritized_order(
        texts_train, labels_train, texts_unread, algorithm="elas_svc", hybrid_ratio=1.0, seed=42
    )
    assert algo_svc == "elas_svc"
    assert set(order_svc[:2]) == {1, 3}

    # Bigram signal: unigrams are identical ("not" + "relevant" vs "relevant" + "study"),
    # only ngram_range=(1, 2) distinguishes "highly relevant" from "not relevant".
    bigram_train = ["highly relevant museum study", "not relevant museum study"]
    bigram_labels = ["INCLUDE", "EXCLUDE"]
    bigram_unread = ["not relevant museum study", "highly relevant museum study"]
    bigram_order, _ = select_prioritized_order(
        bigram_train, bigram_labels, bigram_unread, algorithm="elas_svc", hybrid_ratio=1.0, seed=42
    )
    assert bigram_order[0] == 1

    # HybridMaxRandom exploration vs pure exploit determinism on larger unread pool
    large_unread = [
        "soil irrigation agriculture" if i % 2 == 0 else "heritage museum question answering"
        for i in range(40)
    ]
    pure_order, _ = select_prioritized_order(
        texts_train, labels_train, large_unread, algorithm="elas_hybrid", hybrid_ratio=1.0, seed=7
    )
    mixed_a, _ = select_prioritized_order(
        texts_train, labels_train, large_unread, algorithm="elas_hybrid", hybrid_ratio=0.5, seed=7
    )
    mixed_b, _ = select_prioritized_order(
        texts_train, labels_train, large_unread, algorithm="elas_hybrid", hybrid_ratio=0.5, seed=7
    )
    assert mixed_a == mixed_b
    assert set(mixed_a) == set(range(40))
    assert mixed_a != pure_order

    # Fallback on single-class or empty vocabulary
    single_order, single_algo = select_prioritized_order(
        texts_train[:2], ["INCLUDE", "INCLUDE"], texts_unread, algorithm="elas_hybrid"
    )
    assert single_algo == "original"
    assert single_order == [0, 1, 2, 3]

    empty_order, empty_algo = select_prioritized_order(
        ["   ", ""], ["INCLUDE", "EXCLUDE"], texts_unread, algorithm="elas_svc"
    )
    assert empty_algo == "original"
    assert empty_order == [0, 1, 2, 3]


def test_select_prioritized_order_three_class_with_unsure():
    texts_train = [
        "neural network museum heritage retrieval benchmark",
        "cultural heritage question answering transformer",
        "soil irrigation crop yield agriculture",
        "wheat fertilizer greenhouse farming irrigation",
        "ambiguous archival metadata cataloguing note",
        "preliminary library digitization poster",
    ]
    labels_train = ["INCLUDE", "INCLUDE", "EXCLUDE", "EXCLUDE", "Unsure", "Unsure"]
    texts_unread = [
        "soil moisture wheat irrigation schedule",
        "museum heritage question answering system",
        "archival metadata poster note",
        "heritage archive neural retrieval",
    ]

    for algorithm in ("elas_hybrid", "elas_svc"):
        order, returned_algo = select_prioritized_order(
            texts_train, labels_train, texts_unread, algorithm=algorithm, hybrid_ratio=1.0, seed=42
        )
        assert returned_algo == algorithm
        assert set(order) == {0, 1, 2, 3}
        assert set(order[:2]) == {1, 3}


def test_prioritize_v1_excludes_holdout_supports_svc_and_stopping_telemetry(study, fake_services):
    db, project, old_rev, content = study
    content_svc = dict(content, active_learning={"algorithm": "elas_svc", "hybrid_ratio": 1.0, "seed": 42})
    revision = amend_protocol(db, old_rev, content_svc, "researcher", "Enable elas_svc")
    approve_protocol(db, revision, "researcher")

    records = [
        {"title": "Train include paper", "abstract": "Heritage museum question answering", "doi": "10.5555/t1", "year": 2024},
        {"title": "Train exclude paper", "abstract": "Agriculture irrigation crops", "doi": "10.5555/t2", "year": 2024},
        {"title": "Holdout include paper", "abstract": "Heritage museum retrieval", "doi": "10.5555/h1", "year": 2024},
        {"title": "Unread heritage paper", "abstract": "Heritage question answering archive", "doi": "10.5555/u1", "year": 2024},
        {"title": "Unread crop paper", "abstract": "Crop irrigation fertilizer", "doi": "10.5555/u2", "year": 2024},
    ]
    import_records(db, project, revision, "Synthetic A", records, raw=json.dumps(records).encode())
    papers = list_papers(db, project, revision)
    by_doi = {p["doi"]: p for p in papers}

    # Lock holdout paper so its V1 decision cannot enter active learning training
    freeze_eval_set(
        db,
        project,
        revision,
        {"dataset_kind": "synthetic", "holdout": [{"paper_id": by_doi["10.5555/h1"]["id"], "label": "INCLUDE"}]},
    )

    frozen = freeze_screening_input(db, project, revision)
    ids = [p["id"] for p in papers]
    fake_services.enqueue("GET", "/api/tags", {"json": {"models": [{"name": "model", "digest": "digest"}]}})
    fake_services.enqueue("GET", "/api/version", {"json": {"version": "runtime"}})
    run_id = create_screening_run(db, project, revision, "pilot", "model", ids, frozen)

    # Holdout INCLUDE + Train EXCLUDE must still fall back to original (only 1 non-holdout class)
    decide(db, project, revision, by_doi["10.5555/h1"]["id"], "V1", "INCLUDE", "ok", "Heritage", "researcher")
    decide(db, project, revision, by_doi["10.5555/t2"]["id"], "V1", "EXCLUDE", "no", "Agriculture", "researcher")
    fallback_order = prioritize_v1(db, run_id)
    assert fallback_order == [pid for pid in ids if pid not in {by_doi["10.5555/h1"]["id"], by_doi["10.5555/t2"]["id"]}]

    # Adding non-holdout INCLUDE enables elas_svc training
    decide(db, project, revision, by_doi["10.5555/t1"]["id"], "V1", "INCLUDE", "ok", "Heritage", "researcher")
    svc_order = prioritize_v1(db, run_id)
    assert svc_order[0] == by_doi["10.5555/u1"]["id"]
    cached_row = db.connection.execute(
        "SELECT algorithm FROM ai_queue_orders WHERE run_id=? ORDER BY rowid DESC LIMIT 1", (run_id,)
    ).fetchone()
    assert cached_row[0] == "elas_svc"

    # Stopping telemetry before and after trailing excludes
    telemetry_1 = stopping_telemetry(db, project, revision)
    assert telemetry_1 == {
        "total_official": 5,
        "v1_decided": 3,
        "v1_included": 2,
        "v1_excluded": 1,
        "consecutive_excludes_since_last_include": 0,
        "include_rate": pytest.approx(2 / 3),
    }

    decide(db, project, revision, by_doi["10.5555/u2"]["id"], "V1", "EXCLUDE", "no", "Crop", "researcher")
    telemetry_2 = stopping_telemetry(db, project, revision)
    assert telemetry_2["consecutive_excludes_since_last_include"] == 1
    assert telemetry_2["v1_decided"] == 4
    assert telemetry_2["v1_excluded"] == 2


def test_wss95_atd_loss_and_replay_metrics(study):
    assert compute_wss_at_recall([], 0.95) is None
    assert compute_atd([]) is None
    assert compute_al_loss([]) is None
    assert compute_wss_at_recall(["EXCLUDE", "EXCLUDE"], 0.95) is None

    oracle = ["INCLUDE", "INCLUDE", "EXCLUDE", "EXCLUDE", "EXCLUDE"]
    assert compute_wss_at_recall(oracle, 0.95) == pytest.approx(0.95 - 2 / 5)
    assert compute_atd(oracle) == pytest.approx(1.5)
    assert compute_al_loss(oracle) == pytest.approx(0.0)
    assert compute_recall_curve(oracle) == pytest.approx([0.5, 1.0, 1.0, 1.0, 1.0])
    assert compute_erf_at_budget(oracle, 2) == pytest.approx(1.0 - 2 / 5)

    worst = ["EXCLUDE", "EXCLUDE", "EXCLUDE", "INCLUDE", "INCLUDE"]
    assert compute_al_loss(worst) == pytest.approx(1.0)
    assert compute_atd(worst) == pytest.approx(4.5)
    assert compute_wss_at_recall(worst, 0.95) == pytest.approx(0.95 - 5 / 5)

    db, project, revision, _ = study
    records = [
        {"title": "T1", "abstract": "heritage museum archive", "doi": "10.5555/r1", "year": 2024},
        {"title": "T2", "abstract": "agriculture irrigation soil", "doi": "10.5555/r2", "year": 2024},
        {"title": "R1", "abstract": "crop soil irrigation", "doi": "10.5555/r3", "year": 2024},
        {"title": "R2", "abstract": "heritage museum question answering", "doi": "10.5555/r4", "year": 2024},
        {"title": "R3", "abstract": "farming fertilizer tractor", "doi": "10.5555/r5", "year": 2024},
        {"title": "H1", "abstract": "holdout paper", "doi": "10.5555/r6", "year": 2024},
    ]
    import_records(db, project, revision, "Synthetic A", records, raw=json.dumps(records).encode())
    by_title = {p["title"]: p["id"] for p in list_papers(db, project, revision)}
    freeze_screening_input(db, project, revision)

    manifest = {
        "dataset_kind": "synthetic",
        "train": [
            {"paper_id": by_title["T1"], "label": "INCLUDE"},
            {"paper_id": by_title["T2"], "label": "EXCLUDE"},
        ],
        "replay": [
            {"paper_id": by_title["R1"], "label": "EXCLUDE"},
            {"paper_id": by_title["R2"], "label": "INCLUDE"},
            {"paper_id": by_title["R3"], "label": "EXCLUDE"},
        ],
        "holdout": [{"paper_id": by_title["H1"], "label": "INCLUDE"}],
    }
    eval_set_id = freeze_eval_set(db, project, revision, manifest)
    snapshot_id = create_snapshot(db, revision)
    from slr_engine.workflows.reporting.snapshot import get_snapshot

    content = get_snapshot(db, snapshot_id)["content"]
    original_ids = json.loads(content["screening_inputs"][-1]["paper_ids"])
    positions = {pid: idx for idx, pid in enumerate(original_ids)}
    ordered_replay = sorted(manifest["replay"], key=lambda row: positions[row["paper_id"]])
    expected_baseline = sum(row["label"] == "INCLUDE" for row in ordered_replay[:1])

    replay = _replay_active_learning(manifest, content, budget=1)
    assert replay["status"] == "measured"
    assert replay["active_found"] == 1
    assert replay["read_ids"] == [by_title["R2"]]
    assert replay["baseline_found"] == expected_baseline
    assert replay["wss_95"] == pytest.approx(0.95 - 1 / 3)
    assert replay["atd"] == pytest.approx(1.0)
    assert replay["loss"] == pytest.approx(0.0)
    assert replay["erf_at_budget"] == pytest.approx(1.0 - 1 / 3)
    assert replay["recall_curve"] == pytest.approx([1.0, 1.0, 1.0])

    report = evaluate_ai(db, snapshot_id, eval_set_id)
    assert report["metrics"]["active_recall_at_budget"] == 1.0
    assert report["metrics"]["wss_95"] == pytest.approx(0.95 - 1 / 3)
    assert report["metrics"]["atd"] == pytest.approx(1.0)
    assert report["metrics"]["al_loss"] == pytest.approx(0.0)


def test_normalize_publisher_doi_and_tiered_matching():
    assert normalize_publisher_doi("https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1467-8659.2009.01600.x") == "10.1111/j.1467-8659.2009.01600.x"
    assert normalize_publisher_doi("https://onlinelibrary.wiley.com/doi/full/10.1111/itor.12345?cookieSet=1") == "10.1111/itor.12345"
    assert normalize_publisher_doi("https://link.springer.com/article/10.1007/s10664-020-09891-w#Sec3") == "10.1007/s10664-020-09891-w"
    assert normalize_publisher_doi("https://link.springer.com/content/pdf/10.1007/s10664-020-09891-w.pdf") == "10.1007/s10664-020-09891-w"
    assert normalize_publisher_doi("https://ieeexplore.ieee.org/iel7/32/9000/10.1109/TSE.2020.1234567") == "10.1109/tse.2020.1234567"
    assert normalize_publisher_doi("https://ieeexplore.ieee.org/xpl/articleDetails.jsp?arnumber=9123&doi=10.1109/TSE.2020.999") == "10.1109/tse.2020.999"
    assert normalize_publisher_doi("https://ieeexplore.ieee.org/document/9123456") is None
    assert normalize_publisher_doi("https://dx.doi.org/10.1145/3377811.3380369") == "10.1145/3377811.3380369"
    assert normalize_publisher_doi("doi: 10.1016/j.infsof.2021.106600") == "10.1016/j.infsof.2021.106600"
    assert normalize_publisher_doi(None) is None

    targets = [
        {"id": "p-pmid", "pmid": "12345678", "doi": "10.1000/a", "title": "First Title"},
        {"id": "p-doi", "doi": "https://link.springer.com/article/10.1007/s10664-020-09891-w", "title": "Different Title"},
        {"id": "p-title", "title": "Museum Question Answering: A Survey!"},
    ]
    # Priority 1: pmid beats conflicting doi/title
    m1, t1 = match_paper_record(
        {"pmid": "PMID: 12345678", "doi": "10.1007/s10664-020-09891-w", "title": "Museum Question Answering A Survey"},
        targets,
    )
    assert (m1["id"], t1) == ("p-pmid", "pmid")

    # Priority 2: publisher URL DOI beats title
    m2, t2 = match_paper_record(
        {"url": "https://link.springer.com/content/pdf/10.1007/s10664-020-09891-w.pdf", "title": "Museum Question Answering A Survey"},
        targets,
    )
    assert (m2["id"], t2) == ("p-doi", "doi")

    # Priority 3: normalized title fallback
    m3, t3 = match_paper_record({"title": "museum question answering, a survey"}, targets)
    assert (m3["id"], t3) == ("p-title", "normalized_title")

    # Unmatched
    m4, t4 = match_paper_record({"title": "Completely unrelated paper"}, targets)
    assert (m4, t4) == (None, None)

    batch = tiered_match_records([{"pmid": "12345678"}, {"title": "Unmatched"}], targets)
    assert [row["tier"] for row in batch] == ["pmid", None]

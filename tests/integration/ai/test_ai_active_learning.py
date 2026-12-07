"""Human review changes priority without dropping unread papers."""

from slr_engine.ai.active_learning import prioritize_v1
from slr_engine.workflows.screening.automation import create_screening_run, freeze_screening_input
from slr_engine.workflows.search.discovery import list_papers
from slr_engine.workflows.screening.screening import decide
from tests.integration.test_acceptance_core import study, import_csv


def test_queue_preserves_unread_records_and_handles_one_class(study, fake_services):
    db, project, revision, _ = study
    import_csv(study)
    papers = list_papers(db, project, revision)
    ids = [row["id"] for row in papers]
    frozen = freeze_screening_input(db, project, revision)
    fake_services.enqueue("GET", "/api/tags", {"json": {"models": [{"name": "model", "digest": "digest"}]}})
    fake_services.enqueue("GET", "/api/version", {"json": {"version": "runtime"}})
    run = create_screening_run(db, project, revision, "pilot", "model", ids, frozen)
    assert prioritize_v1(db, run) == ids
    first = next(row for row in papers if row.get("abstract"))
    decide(db, project, revision, first["id"], "V1", "INCLUDE", "Synthetic", first["title"], "researcher")
    assert prioritize_v1(db, run) == [pid for pid in ids if pid != first["id"]]
    second = next(row for row in papers if row["id"] != first["id"] and row.get("abstract"))
    decide(db, project, revision, second["id"], "V1", "EXCLUDE", "Synthetic", second["title"], "researcher")
    ranked = prioritize_v1(db, run)
    assert set(ranked) == set(ids) - {first["id"], second["id"]}
    assert len(ranked) == len(set(ranked))


def test_prioritize_v1_caches_order_uses_balanced_weights_and_limits_jobs(study, fake_services, monkeypatch):
    from sklearn.linear_model import LogisticRegression
    from slr_engine.core.jobs import enqueue_many, list_project_jobs

    db, project, revision, _ = study
    import_csv(study)
    papers = list_papers(db, project, revision)
    ids = [row["id"] for row in papers]
    frozen = freeze_screening_input(db, project, revision)
    fake_services.enqueue("GET", "/api/tags", {"json": {"models": [{"name": "model", "digest": "digest"}]}})
    fake_services.enqueue("GET", "/api/version", {"json": {"version": "runtime"}})
    run = create_screening_run(db, project, revision, "pilot", "model", ids, frozen)
    with_abs = [row for row in papers if row.get("abstract")]
    decide(db, project, revision, with_abs[0]["id"], "V1", "INCLUDE", "ok", with_abs[0]["title"], "researcher")
    decide(db, project, revision, with_abs[1]["id"], "V1", "EXCLUDE", "no", with_abs[1]["title"], "researcher")

    seen = {"fits": 0, "weights": []}
    orig_fit = LogisticRegression.fit

    def spy_fit(self, X, y, *a, **kw):
        seen["fits"] += 1
        seen["weights"].append(self.class_weight)
        return orig_fit(self, X, y, *a, **kw)

    monkeypatch.setattr(LogisticRegression, "fit", spy_fit)
    first_order = prioritize_v1(db, run)
    second_order = prioritize_v1(db, run)
    assert first_order == second_order
    assert seen["fits"] == 1
    assert seen["weights"] == ["balanced"]

    with db.connection:
        enqueue_many(db, "v1_paper", [{"project_id": project, "run_id": run, "paper_id": f"p-{i}"} for i in range(10)])
    assert len(list_project_jobs(db, project, limit=3)) == 3


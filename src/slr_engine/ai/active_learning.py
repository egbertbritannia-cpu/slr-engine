"""Prioritize unread V1 records using human screening decisions."""

import json
import random
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.ai.evaluation.evaluation_sets import holdout_paper_ids


def _hybrid_max_random(
    scores: list[float],
    *,
    hybrid_ratio: float = 0.95,
    seed: int = 42,
) -> list[int]:
    """Deterministically interleave top-scoring exploit picks with seeded exploration."""
    if not 0.0 <= hybrid_ratio <= 1.0:
        raise ValueError("hybrid_ratio phải nằm trong khoảng 0 đến 1.")
    n = len(scores)
    if n <= 1:
        return list(range(n))
    max_order = sorted(range(n), key=lambda idx: (-scores[idx], idx))
    if hybrid_ratio >= 1.0:
        return max_order
    rng = random.Random(seed)
    rand_order = list(range(n))
    rng.shuffle(rand_order)
    used = [False] * n
    result: list[int] = []
    max_ptr = 0
    rand_ptr = 0
    for _ in range(n):
        if rng.random() < hybrid_ratio:
            while used[max_order[max_ptr]]:
                max_ptr += 1
            chosen = max_order[max_ptr]
            max_ptr += 1
        else:
            while used[rand_order[rand_ptr]]:
                rand_ptr += 1
            chosen = rand_order[rand_ptr]
            rand_ptr += 1
        used[chosen] = True
        result.append(chosen)
    return result


def select_prioritized_order(
    texts_train: list[str],
    labels_train: list[str],
    texts_unread: list[str],
    *,
    algorithm: str = "elas_hybrid",
    hybrid_ratio: float = 0.95,
    seed: int = 42,
) -> tuple[list[int], str]:
    """Return prioritized indices into ``texts_unread`` and the algorithm label."""
    if algorithm not in ("elas_hybrid", "elas_svc", "tfidf-logistic-v1"):
        raise ValueError(f"Thuật toán active learning không được hỗ trợ: {algorithm}")
    default_order = list(range(len(texts_unread)))
    if not texts_unread or {lbl for lbl in labels_train if lbl in ("INCLUDE", "EXCLUDE")} != {"INCLUDE", "EXCLUDE"}:
        return default_order, "original"
    if not any(text.strip() for text in texts_train):
        return default_order, "original"

    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.svm import LinearSVC

    try:
        vectorizer = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
        vectors = vectorizer.fit_transform(texts_train)
        unread_vectors = vectorizer.transform(texts_unread)
        if algorithm == "elas_svc":
            classifier = LinearSVC(random_state=seed, class_weight="balanced")
            classifier.fit(vectors, labels_train)
            raw_scores = classifier.decision_function(unread_vectors)
            classes = list(classifier.classes_)
            include_index = classes.index("INCLUDE")
            if getattr(raw_scores, "ndim", 1) > 1:
                scores = [float(row[include_index]) for row in raw_scores]
            else:
                sign = 1.0 if include_index == 1 else -1.0
                scores = [float(sign * value) for value in raw_scores]
            order = _hybrid_max_random(scores, hybrid_ratio=hybrid_ratio, seed=seed)
            return order, "elas_svc"
        classifier = LogisticRegression(random_state=seed, class_weight="balanced")
        classifier.fit(vectors, labels_train)
        probabilities = classifier.predict_proba(unread_vectors)
        include_index = list(classifier.classes_).index("INCLUDE")
        scores = [float(row[include_index]) for row in probabilities]
        effective_ratio = 1.0 if algorithm == "tfidf-logistic-v1" else hybrid_ratio
        order = _hybrid_max_random(scores, hybrid_ratio=effective_ratio, seed=seed)
        return order, algorithm
    except ValueError as exc:
        if "empty vocabulary" not in str(exc):
            raise
        return default_order, "original"


def prioritize_v1(db, run_id: str, *, algorithm: str | None = None) -> list[str]:
    run = db.connection.execute(
        "SELECT project_id,protocol_id,paper_ids,input_id FROM screening_runs WHERE id=?",
        (run_id,),
    ).fetchone()
    if not run:
        raise ValueError("Không tìm thấy lượt V1.")
    project_id, revision, serialized_ids, input_id = run
    protocol_row = db.connection.execute(
        "SELECT content FROM protocol_versions WHERE id=?",
        (revision,),
    ).fetchone()
    protocol_content = json.loads(protocol_row[0]) if protocol_row and protocol_row[0] else {}
    al_config = protocol_content.get("active_learning") or {}
    selected_algorithm = algorithm or al_config.get("algorithm", "elas_hybrid")
    hybrid_ratio = float(al_config.get("hybrid_ratio", 0.95))
    seed = int(al_config.get("seed", 42))

    original = list(dict.fromkeys(json.loads(serialized_ids)))
    aliases = dict(db.connection.execute(
        "SELECT a.duplicate_id,a.canonical_id FROM paper_aliases a JOIN papers p ON p.id=a.duplicate_id WHERE p.project_id=?",
        (project_id,),
    ).fetchall())

    def canonical(paper_id: str) -> str:
        seen = set()
        while paper_id in aliases and paper_id not in seen:
            seen.add(paper_id)
            paper_id = aliases[paper_id]
        return paper_id

    decisions = db.connection.execute(
        """SELECT d.id,d.paper_id,d.label FROM screening_decisions d
           WHERE d.project_id=? AND d.protocol_id=? AND d.stage='V1'
           AND d.rowid=(SELECT MAX(d2.rowid) FROM screening_decisions d2
                        WHERE d2.project_id=d.project_id AND d2.protocol_id=d.protocol_id
                        AND d2.paper_id=d.paper_id AND d2.stage='V1')
           ORDER BY d.rowid""",
        (project_id, revision),
    ).fetchall()
    reviewed = {canonical(row[1]) for row in decisions}
    unread = [paper_id for paper_id in original if canonical(paper_id) not in reviewed]
    holdout = holdout_paper_ids(db, project_id, revision)
    latest_by_canonical = {}
    for row in decisions:
        latest_by_canonical[canonical(row[1])] = row
    training = [row for canon_id, row in latest_by_canonical.items()
                if row[2] in ("INCLUDE", "EXCLUDE") and canon_id not in holdout]
    decision_ids = json.dumps([row[0] for row in training])
    previous = db.connection.execute(
        "SELECT decision_ids,paper_ids,algorithm FROM ai_queue_orders WHERE run_id=? ORDER BY rowid DESC LIMIT 1",
        (run_id,),
    ).fetchone()
    if previous and previous[0] == decision_ids and previous[2] in (selected_algorithm, "original"):
        cached = json.loads(previous[1])
        if len(cached) == len(unread) and set(cached) == set(unread):
            return cached

    ordered = unread
    effective_algorithm = "original"
    metadata_row = db.connection.execute(
        "SELECT paper_metadata FROM screening_inputs WHERE id=?", (input_id,)
    ).fetchone()
    metadata = json.loads(metadata_row[0]) if metadata_row else {}

    def paper_text(paper_id: str) -> str:
        record = metadata.get(paper_id)
        if record is None:
            row = db.connection.execute(
                "SELECT title,abstract FROM papers WHERE id=? AND project_id=?",
                (paper_id, project_id),
            ).fetchone()
            record = {"title": row[0], "abstract": row[1]} if row else {}
        return " ".join(str(record.get(key) or "") for key in ("title", "abstract"))

    if unread and {row[2] for row in training} == {"INCLUDE", "EXCLUDE"}:
        indices, effective_algorithm = select_prioritized_order(
            [paper_text(row[1]) for row in training],
            [row[2] for row in training],
            [paper_text(paper_id) for paper_id in unread],
            algorithm=selected_algorithm,
            hybrid_ratio=hybrid_ratio,
            seed=seed,
        )
        ordered = [unread[idx] for idx in indices]

    order_json = json.dumps(ordered)
    if previous != (decision_ids, order_json, effective_algorithm):
        with db.connection:
            db.connection.execute(
                "INSERT INTO ai_queue_orders (id,run_id,decision_ids,paper_ids,algorithm,created_at) VALUES (?,?,?,?,?,?)",
                (str(uuid4()), run_id, decision_ids, order_json, effective_algorithm,
                 datetime.now(timezone.utc).isoformat()),
            )
    return ordered


def stopping_telemetry(db, project_id: str, revision: str) -> dict:
    """Compute strictly read-only V1 screening progress and consecutive-exclude telemetry."""
    official_rows = db.connection.execute(
        """SELECT p.id FROM papers p
           WHERE p.project_id=? AND p.id NOT IN (SELECT duplicate_id FROM paper_aliases)
           AND EXISTS (
               SELECT 1 FROM source_records s JOIN source_runs r ON r.id=s.run_id
               WHERE s.paper_id=p.id AND r.project_id=p.project_id AND r.protocol_id=? AND r.scope='official'
           )""",
        (project_id, revision),
    ).fetchall()
    official_ids = {row[0] for row in official_rows}
    aliases = dict(db.connection.execute(
        "SELECT a.duplicate_id,a.canonical_id FROM paper_aliases a JOIN papers p ON p.id=a.duplicate_id WHERE p.project_id=?",
        (project_id,),
    ).fetchall())

    def canonical(paper_id: str) -> str:
        seen = set()
        while paper_id in aliases and paper_id not in seen:
            seen.add(paper_id)
            paper_id = aliases[paper_id]
        return paper_id

    rows = db.connection.execute(
        """SELECT paper_id, label, rowid FROM screening_decisions
           WHERE project_id=? AND protocol_id=? AND stage='V1'
           ORDER BY rowid ASC""",
        (project_id, revision),
    ).fetchall()
    latest_by_paper: dict[str, tuple[str, int]] = {}
    for paper_id, label, rowid in rows:
        canon = canonical(paper_id)
        if canon in official_ids:
            latest_by_paper[canon] = (label, rowid)

    ordered_latest = sorted(latest_by_paper.values(), key=lambda item: item[1])
    v1_decided = len(ordered_latest)
    v1_included = sum(1 for label, _ in ordered_latest if label == "INCLUDE")
    v1_excluded = sum(1 for label, _ in ordered_latest if label == "EXCLUDE")
    consecutive_excludes = 0
    for label, _ in reversed(ordered_latest):
        if label != "EXCLUDE":
            break
        consecutive_excludes += 1
    return {
        "total_official": len(official_ids),
        "v1_decided": v1_decided,
        "v1_included": v1_included,
        "v1_excluded": v1_excluded,
        "consecutive_excludes_since_last_include": consecutive_excludes,
        "include_rate": (v1_included / v1_decided) if v1_decided else 0.0,
    }

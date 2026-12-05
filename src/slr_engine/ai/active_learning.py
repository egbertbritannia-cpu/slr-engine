"""Prioritize unread V1 records using human screening decisions."""

import json
from datetime import datetime, timezone
from uuid import uuid4

from slr_engine.ai.evaluation.evaluation_sets import _canonical_paper, holdout_paper_ids


def prioritize_v1(db, run_id: str) -> list[str]:
    run = db.connection.execute(
        "SELECT project_id,protocol_id,paper_ids,input_id FROM screening_runs WHERE id=?",
        (run_id,),
    ).fetchone()
    if not run:
        raise ValueError("Không tìm thấy lượt V1.")
    project_id, revision, serialized_ids, input_id = run
    original = list(dict.fromkeys(json.loads(serialized_ids)))
    decisions = db.connection.execute(
        """SELECT d.id,d.paper_id,d.label FROM screening_decisions d
           WHERE d.project_id=? AND d.protocol_id=? AND d.stage='V1'
           AND d.rowid=(SELECT MAX(d2.rowid) FROM screening_decisions d2
                        WHERE d2.project_id=d.project_id AND d2.protocol_id=d.protocol_id
                        AND d2.paper_id=d.paper_id AND d2.stage='V1')
           ORDER BY d.rowid""",
        (project_id, revision),
    ).fetchall()
    reviewed = {_canonical_paper(db, project_id, row[1]) for row in decisions}
    unread = [paper_id for paper_id in original
              if _canonical_paper(db, project_id, paper_id) not in reviewed]
    holdout = holdout_paper_ids(db, project_id, revision)
    latest_by_canonical = {}
    for row in decisions:
        latest_by_canonical[_canonical_paper(db, project_id, row[1])] = row
    training = [row for canonical, row in latest_by_canonical.items()
                if row[2] in ("INCLUDE", "EXCLUDE") and canonical not in holdout]
    ordered = unread
    algorithm = "original"
    metadata_row = db.connection.execute(
        "SELECT paper_metadata FROM screening_inputs WHERE id=?", (input_id,)
    ).fetchone()
    metadata = json.loads(metadata_row[0]) if metadata_row else {}

    def paper_text(paper_id):
        record = metadata.get(paper_id)
        if record is None:
            row = db.connection.execute(
                "SELECT title,abstract FROM papers WHERE id=? AND project_id=?",
                (paper_id, project_id),
            ).fetchone()
            record = {"title": row[0], "abstract": row[1]} if row else {}
        return " ".join(str(record.get(key) or "") for key in ("title", "abstract"))

    if unread and {row[2] for row in training} == {"INCLUDE", "EXCLUDE"}:
        from sklearn.feature_extraction.text import TfidfVectorizer
        from sklearn.linear_model import LogisticRegression

        texts = [paper_text(row[1]) for row in training]
        if any(text.strip() for text in texts):
            try:
                vectorizer = TfidfVectorizer()
                vectors = vectorizer.fit_transform(texts)
                classifier = LogisticRegression(random_state=42)
                classifier.fit(vectors, [row[2] for row in training])
                probabilities = classifier.predict_proba(
                    vectorizer.transform([paper_text(paper_id) for paper_id in unread])
                )
                include_index = list(classifier.classes_).index("INCLUDE")
                ordered = [paper_id for _, paper_id in sorted(
                    enumerate(unread), key=lambda item: (-probabilities[item[0]][include_index], item[0])
                )]
                algorithm = "tfidf-logistic-v1"
            except ValueError as exc:
                if "empty vocabulary" not in str(exc):
                    raise

    decision_ids = json.dumps([row[0] for row in training])
    order_json = json.dumps(ordered)
    previous = db.connection.execute(
        "SELECT decision_ids,paper_ids,algorithm FROM ai_queue_orders WHERE run_id=? ORDER BY rowid DESC LIMIT 1",
        (run_id,),
    ).fetchone()
    if previous != (decision_ids, order_json, algorithm):
        with db.connection:
            db.connection.execute(
                "INSERT INTO ai_queue_orders VALUES (?,?,?,?,?,?)",
                (str(uuid4()), run_id, decision_ids, order_json, algorithm,
                 datetime.now(timezone.utc).isoformat()),
            )
    return ordered

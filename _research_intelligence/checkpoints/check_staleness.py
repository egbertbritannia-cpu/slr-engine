"""Check _research_intelligence/FILE_KNOWLEDGE_INDEX.jsonl against live SHA-256 hashes."""
from __future__ import annotations
import hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
IDX = ROOT / "_research_intelligence" / "FILE_KNOWLEDGE_INDEX.jsonl"

def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1048576), b""):
            h.update(chunk)
    return h.hexdigest()

stale, missing, clean = [], [], 0
for line in IDX.read_text(encoding="utf-8").splitlines():
    if not line.strip():
        continue
    row = json.loads(line)
    fp = ROOT / row["rel_path"]
    if not fp.exists():
        missing.append(row["rel_path"])
    elif sha256(fp) != row["sha256"]:
        stale.append(row["rel_path"])
    else:
        clean += 1

print(json.dumps({"clean": clean, "stale": stale, "missing": missing}, indent=2))
sys.exit(1 if (stale or missing) else 0)

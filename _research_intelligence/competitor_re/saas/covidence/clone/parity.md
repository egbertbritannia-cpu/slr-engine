# Parity tests

| Test | Rule | Feature | Summary | Clone status |
|---|---|---|---|---|
| PT-001 | R-002 | F-003 | Auto-detect duplicates on import & log in PRISMA without silent deletion | partial (`discovery.py` + `dedup_candidates`) |
| PT-002 | R-003 | F-002 | Undo erroneous import batch & tag snowballed imports separately | partial (snowballing tagged in `snowball.py`; no import undo) |
| PT-003 | R-004 | F-004 | Blind independent voting + conflict queue (`Yes`/`No`/`Maybe`) | partial (`crosscheck.py` CSV packet + `team_import.py`) |
| PT-004 | R-005 | F-009 | Export full voting history and pre-resolution conflict logs | yes (`exporting.py` `audit/screening-decisions.json` & `crosscheck.json` — beats Covidence) |
| PT-005 | R-007 | F-005 | Reorder unscreened queue via active learning without altering decisions | yes (`ai/active_learning.py`) |
| PT-006 | R-008 | F-008 | Require structured exclusion reason at Full-Text stage | yes (`screening.py`) |
| PT-007 | R-009 | F-010 | Merge/un-merge multiple references into one Study record | no (`paper_aliases` handles dedup only, not multi-paper trial studification) |
| PT-008 | R-011 | F-012 | AI extraction suggestions show verbatim PDF quote and require human approval | yes (`workflows/extraction/extraction.py`) |

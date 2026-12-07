# C-004 BibTeX Upload & Raw Paste Importer
Product name: `Bootstrap/Django` · Used in: S-007 · Status: draft

## Anatomy
Per-source import widget accepting either `.bib` file upload or direct raw BibTeX paste (`blog/16`), plus Elsevier preview search (`[doc SRC-007]`).

## States
| State | Visual change | Evidence |
|---|---|---|
| Default | Standard Bootstrap 3 panels and forms | [doc SRC-001], [doc SRC-007] |
| Error | Generic `Error 500` or `"An expected error occurred."` | [doc SRC-009] |

## Not tested
- Exact keyboard focus behavior and authenticated DOM states (`Q-002`).

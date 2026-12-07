# FL-003 Full-Text Retrieval & Smart Evidence Extraction (SEE) Flow

```
[S-006] Full-text PDF lookup (DOI.org / Unpaywall / PMC / RightFind / Article Galaxy)
   |--> POST /projects/{id}/references/{refid}/attachments
   v
[C-002/C-003] Extraction Level-Forms (parent_form_id, is_repeatable) + SEE GenAI
   |--> SEE extracts table/text candidates with linked evidence (ai_evidence)
   '-- Human validates & submits final response set (21 CFR Part 11 audit trail)
```
Source: `[doc SRC-001]`, `[doc SRC-003]`, `[doc SRC-005]`.

## Step Details
1. Full-text retrieval combines free OA connectors (DOI, Unpaywall, PMC) with commercial RightFind / Article Galaxy links on Departmental+ plans (`[doc SRC-001]`, `[doc SRC-003]`).
2. Hierarchical forms (`parent_form_id`, `is_repeatable`) support nested intervention/outcome extraction, assisted by SEE table/text parsing (`[doc SRC-003]`, `[doc SRC-005]`).

## Not tested
- Whether SEE supports multi-PDF comparison per reference (`Q-003`).

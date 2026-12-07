# FL-001 Import, Deduplication & Reference Allocation Flow

```
[S-002] Upload bibliographic file / JSON import (POST /datarama/import) OR LitConnect alert
   v
[C-001] Automated duplicate detection & Tag/Label assignment
   v
[S-003/S-004] Reference Allocation Filters route eligible refs into Level 1 queue
```
Source: `[doc SRC-001]`, `[doc SRC-005]`, `[doc SRC-010]`.

## Step Details
1. References enter via manual bibliographic uploads, `POST /datarama/import` (Departmental+), or automated `LitConnect` alerts (Research Project+) (`[doc SRC-001]`, `[doc SRC-005]`).
2. Automated duplicate tools flag duplicates; Reference Allocation Filters determine which items surface for active review, a step users sometimes misinterpret when counts differ from total uploads (`[doc SRC-010]`).

## Not tested
- Live LitConnect webhook retry/schedule cadence (`Q-002`).

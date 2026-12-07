# S-005 Upload Citations & Batch Status
Features: F-004, F-015 · URL: `Settings > Upload [inf] Q-001` · Status: draft

## Purpose
Drag-and-drop citation uploader supporting 15+ source formats (`PMID`, `RIS`, `BibTeX`, `.enw`, `.cml`, `.ciw`, `.xml`, `.xlsx`) + batch audit grid (`Batch ID`, `No of Records`, error eye icon, delete batch) (`[doc SRC-008]`).

## Entry points
- See `inventory/screens.md` (`[doc SRC-005]`–`[doc SRC-011]`).

## Anatomy
Public L4 observation only (no authenticated screenshot captured `[inf] Q-001`).

| # | Region | Contents | Component | Evidence |
|---|---|---|---|---|
| 1 | File uploader & format dialog | Drag-and-drop + `Select Source File Format` modal | — | [doc SRC-008] |
| 2 | Uploaded batches grid | `Source`, `File Name`, `Upload Status`, `Batch ID`, `No of Records`, `View Details`, `Delete Batch` | — | [doc SRC-008] |

## States
| State | How to reach it | What it shows | Evidence |
|---|---|---|---|
| Empty | New project before citation upload | Empty batch table; `Upload Articles` prompt | [doc SRC-008] |
| Typical | Active dual-review project | Dashboard counters + `ARCTIC` updates | [doc SRC-007] |
| Error | Incomplete required RoB/Extraction fields (`*`) | Warning dialog prompting checklist review + `Refresh` icon | [doc SRC-010] |
| Plan-gated | Free tier clicking `Ask AI` or `LibKey` | Restricted `Ask AI` access / licensed-user section | [doc SRC-002], [doc SRC-006] |

## Not tested
- Live authenticated `picoportal.net` DOM, ASP.NET XHR payloads, and `View Criteria` modal vs side-pane layout (`Q-001`, `Q-011`).

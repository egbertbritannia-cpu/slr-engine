# FL-006 Living Review Nest Versioning & PRISMA Sharing
User goal: Freeze a reproducible Synthesis snapshot while continuing AutoLit living updates, and share PRISMA 2020 outputs. · Features: F-019, F-020, F-021, F-022 · Status: L4-doc-reconstructed

Happy path: ~4 clicks (`Settings` -> `Save a Version` -> check `Synthesis` pin -> `Synthesis` -> `PRISMA` share/download) [doc SRC-008], [doc SRC-012].

## Steps
| # | Screen | User action | System response | Evidence |
|---|---|---|---|---|
| 1 | S-014 | Open `Nest Versions` and click `Save a Version` | Captures manual point-in-time snapshot of AutoLit + Synthesis (`R-025`) | [doc SRC-008] |
| 2 | S-014 | Check the `Synthesis` box on a saved version (or click `Restore Copy` to fork) | Pins `S-013` Synthesis to that version while AutoLit continues live living updates | [doc SRC-008] |
| 3 | S-013 | Open `PRISMA`, toggle `2009`/`2020`, set optional date cutoff, export 1200 DPI PNG/TIFF/JPEG or QR share | Renders reproducible PRISMA with Expert Recommendations lane (`R-024`) | [doc SRC-012] |

## Branches and errors
| At step | Condition | What happens | Evidence |
|---|---|---|---|
| 1 | User tries to save a backdated version | Blocked; versions can only be captured at present timestamp | [doc SRC-008] |
| 1 | User deletes a saved Nest Version | Irreversible deletion; removes `Restore Copy` capability for that snapshot | [doc SRC-008] |

## Diagram
```mermaid
flowchart LR
    Save[S-014 Save Nest Version] --> Pin{Pin Synthesis?}
    Pin -->|Yes| Freeze[S-013 Renders Snapshot]
    Pin -->|No| Live[S-013 Live AutoLit Sync]
    Save --> Fork[Restore Copy -> Editable Fork]
```

## Not tested
- Behavior of public embed iframes when switching pinned Synthesis Version (`Q-009`) (L4 observe-only).

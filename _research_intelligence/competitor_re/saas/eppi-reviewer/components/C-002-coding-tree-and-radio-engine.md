# C-002 Hierarchical Coding Tree & Radio-Button Engine

## Purpose
Core polymorphic classification tree shared across screening, RoB, qualitative synthesis, and quantitative extraction (`Codesets`, `Codes`, `Radio-button codes`). `[doc SRC-003]`, `[doc SRC-004]`

## Behavior
- Renders checkbox or round radio-button controls per `Item Details` setting (`V6.18.1.0` leaves main list screen unmarked, showing circle icon in Edit Tools and round buttons in Item Details). `[doc SRC-004]`
- Enforces mutual exclusivity strictly among radio-button siblings sharing the same parent code; allows radio and non-radio codes to coexist at the same level. `[doc SRC-004]`
- Enforces structural immutability constraints: radio->non-radio conversion is allowed, non-radio->radio conversion is blocked, and moving a radio code to a different immediate parent is blocked. `[doc SRC-004]`

## Used By
- `S-003`, `S-004`, `S-005`

## Not tested
- Concurrent double-coding race behavior when two coders edit the same non-blinded item (`Q-001`).

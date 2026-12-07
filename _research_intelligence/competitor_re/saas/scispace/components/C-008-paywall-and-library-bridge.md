# C-008: Paywall Fallback & Institutional Library Bridge

- **Used on**: `S-002`, `S-003`, `S-009` `[doc SRC-016]`
- **Purpose**: Prompt displayed when a paid subscriber tries to download or inspect a paywalled paper in the `280M+` index, instructing them to connect their university library (`6af032e6...`) or upload a PDF manually `[doc SRC-016]`.
- **State & Data**: Open-access PDF availability flag, institutional library link status, manual PDF upload trigger `[doc SRC-016]`.

## Not tested
Live institutional Shibboleth/EZProxy integration flow inside `/library` was not exercised.

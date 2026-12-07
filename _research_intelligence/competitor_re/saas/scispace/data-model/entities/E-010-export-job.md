# E-010: ExportJob

- **Purpose**: Tabular or bibliographic download action (`CSV`, `BibTeX`, `RIS`) from Literature Matrix (`E-002`) or SLR (`E-003`) `[doc SRC-011]` `[doc SRC-016]`.
- **Key Fields**:
  - `export_id` (`string`), `source_kind` (`matrix | slr`), `format` (`csv | bibtex | ris`), `tokens_charged` (`integer`) `[doc SRC-011]` `[doc SRC-016]`.
  - `status` (`completed | truncated | failed` `[inf] Q-002`) `[doc SRC-011]`.
- **Relationships**: Consumes credits from `SubscriptionCreditLedger` (`E-011`) even on repeat downloads (`692334c8...`) `[doc SRC-016]`.

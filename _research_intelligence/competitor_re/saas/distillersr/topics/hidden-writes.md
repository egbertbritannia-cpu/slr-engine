# Hidden Writes & Background Side Effects: DistillerSR

1. **Reference Allocation Filter Mismatch**: Newly uploaded references may appear excluded from immediate review counts when Reference Allocation Filters or duplicate rules hold items back, confusing first-time users (`[doc SRC-010]`).
2. **DAISY Cross-Level Cascade (`daisy_exclude_old_levels`)**: Automated DAISY form submissions can automatically exclude references across earlier levels when enabled on `LevelFormSettings` (`[doc SRC-005]`).
3. **Export-to-L1 Re-ingestion (`export_to_l1`)**: `DataramaRequest` includes `export_to_l1` and `l1_path`, meaning a report query can trigger write-back into another project level (`[doc SRC-005]`).
4. **Trial/POC Data Expiry & >60-Day Lapse Risk**: ToS Sec 2 allows deletion of Trial/POC data upon expiry, and Sec 3.4 removes guaranteed forward compatibility after 60 days of subscription lapse (`[doc SRC-004]`).

## Not tested
- Exact audit log payload written when `daisy_submit_response` runs asynchronously (`Q-004`).

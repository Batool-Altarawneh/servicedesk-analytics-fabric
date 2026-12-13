# Step 10 DAX validation archive
Baseline: requirements v1.5 (draft). Snapshot: December 12, 2026.

Copy validation/dax into the repository root. .dax files are plain UTF-8 text; open in Notepad or VS Code. Run each file separately in sm_servicedesk > DAX Query View as owner. Do not use Update model with changes. DEFINE measures are query-scoped helpers only. Do not paste the combined text as one query.

Source: Step 10 workbook, conversation, observed outputs. Original browser-session queries were lost; files marked reconstructed are not exact exports and have not been run against Fabric in this session. Recorded files preserve observed logic, with formatting/comments normalized. Two companion queries (07 and 09) consolidate observed behavior rather than claim a separate original query existed. SM-08 and actual-account security checks used the report, not DAX Query View. No model measure or RLS rule is installed by this archive.

Expected values are historical benchmarks, not hard-coded output data; rerun after changes. AC-03 passed; AC-05 passed within tested scope; SEC-14 simulation blocked with root cause unconfirmed.

- 01_sm01_kpi_baseline.dax — Recorded logic
- 02_sm02_date_filters.dax — Reconstructed / companion
- 03_sm03_team_filters.dax — Reconstructed / companion
- 05_sm04_priority_filters.dax — Reconstructed / companion
- 04_sm03a_team_blank_diagnostic.dax — Reconstructed / companion
- 06_sm05_combined_filters.dax — Reconstructed / companion
- 07_sm06_zero_blank_checks.dax — Reconstructed / companion
- 08_sm07_dst_validation.dax — Reconstructed / companion
- 09_sm07_freshness.dax — Reconstructed / companion
- 10_ac05_fixed_identity_regression.dax — Recorded logic
- 11_ac03_team_integrity.dax — Recorded logic
- 12_ac03_priority_integrity.dax — Recorded logic
- 13_ac03_opening_date_integrity.dax — Recorded logic
- 14_ac03_resolution_date_integrity.dax — Recorded logic
- 15_ac03_date_key_null_validation.dax — Recorded logic

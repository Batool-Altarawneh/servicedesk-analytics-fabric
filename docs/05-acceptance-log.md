# Northbridge Logistics – IT Service Desk Analytics
## Acceptance Log

**Document ID:** NBL-AC-001 | **Version:** v1.2 – Final | **Implementation baseline:** December 12, 2026 (ET) | **Documentation review:** December 13, 2026 (ET)

**Baseline:** `docs/01-requirements.md` v1.7. Simulated consulting engagement for a fictional company, using ServiceNow PDI demonstration data and a Microsoft Fabric trial. Technical acceptance is not real-client approval or production certification.

**Summary:** All 9 acceptance criteria passed within their documented and tested PoC scopes. Implementation was completed on December 12, 2026, with final documentation and repository evidence-path validation completed on December 13, 2026. All 68 detected file references were verified, with zero missing paths. AC-06 is supported by previously successful scheduled executions. AC-08 reflects the completed security review and sanitization; the post-credential-rotation scheduled regression was not verified. Dates below identify recorded execution dates where available, otherwise the date of the consolidated review. Paths are relative to the repository root. This acceptance confirms completion within the agreed PoC scope and does not constitute production certification or real-client approval.

## 1. Acceptance register

| ID | Criterion | Status | Date (2026) | Evidence path | Scope notes / observed result |
|---|---|---|---|---|---|
| AC-01 | All incidents ingested | PASS | Dec 12 | `validation/evidence/source_refresh_validation.txt`; `validation/evidence/reciprocal_rls_publication_results.txt` | Independent Aggregate API count 67; extracted and published bronze/fact counts 67. Count agreement is not a transactional source snapshot guarantee. |
| AC-02 | Pagination works | PASS | Dec 12 review | `validation/evidence/source_refresh_validation.txt`; `fabric/nb_transform.ipynb` | Six pages of 10, one of 7 and one empty termination page; 67 distinct IDs, zero duplicates and zero invalid IDs. Page size 10, offset placeholder, ordered by sys_id. |
| AC-03 | Star schema valid | PASS | Dec 12 | `validation/evidence/reciprocal_rls_prepublication_validation.txt`; `validation/dax/11_ac03_team_integrity.dax` through `15_ac03_date_key_null_validation.dax`; `images/ac03_team_integrity.png`, `images/ac03_priority_integrity.png`, `images/ac03_opening_date_integrity.png`, `images/ac03_resolution_date_integrity.png`, `images/ac03_date_key_null_validation.png`, `images/semantic_model_star_schema.png` | Four one-to-many single-direction relationships; no non-null orphan keys. Zero blank opening keys; 40 permitted blank resolution keys; zero populated timestamps without date keys and zero resolved-state incidents without resolution keys. Extra blank team/priority members have no associated incidents; engine-level origin unconfirmed. |
| AC-04 | KPIs correct | PASS | Dec 12 consolidated review | `validation/evidence/ac04_validation_results.txt`; `validation/ac04/ac04_field_validation.csv`; `validation/ac04/ac04_test_summary.csv`; `validation/ac04/sm04_priority_spark_benchmarks.csv`; `validation/ac04/sm05_combined_spark_benchmarks.csv`; `validation/dax/README.md`; `images/sm01_unfiltered_kpi_retest.png`, `images/sm02_date_filter_after_fix.png`, `images/sm03_team_spark_benchmarks.png` | Independent raw-data recalculation: 10 edge cases, 110/110 field checks passed. Semantic baseline: Open 40, Created 67, MTTR 1,789.62 h, SLA 76.47%; date/team/priority filters validated. PoC SLA is simplified; suspect source timestamps make MTTR/SLA unsuitable for staffing decisions. |
| AC-05 | Dynamic RLS works | PASS within tested scope | Dec 12 | `validation/ac05/reciprocal_rls_validation.md`; `validation/evidence/reciprocal_rls_prepublication_validation.txt`; `validation/evidence/reciprocal_rls_publication_results.txt`; `validation/dax/16_sec15_reciprocal_rls_regression.dax`; `images/rls_reciprocal_network_actual_user.png`, `images/rls_reciprocal_software_actual_user.png`, `images/rls_reciprocal_unmapped_actual_user.png`, `images/rls_network_lakehouse_access_denied.png`, `images/rls_network_sql_endpoint_access_denied.png`, `images/final_report_network.png`, `images/final_report_unmapped.png` | Owner, reciprocal Network/Software isolation and unmapped default deny tested with actual accounts; final report retested for Network and unmapped. SEC-14 simulation blocked, not passed. See scope below. |
| AC-06 | Automated refresh | PASS | Dec 9 | `validation/ac06/scheduled_pipeline_performance.md`; `images/pipeline_daily_schedule.png`, `images/pipeline_scheduled_runs_dec05_dec09.png`, `images/pipeline_scheduled_run_details.png`, `images/pipeline_spark_monitoring.png` | Scheduled start 06:00:22, completion 06:14:40 ET, before 08:00 deadline. Additional December 13 scheduled regression was removed from the close-out plan; its outcome was not reviewed. The revised two-mapping notebook passed manual publication validation on December 12. |
| AC-07 | Report complete | PASS | Dec 12 | `validation/ac07/rpt01_kpi_validation.py`; `validation/ac07/rpt01_kpi_validation_results.txt`; `images/final_report_owner.png`, `images/final_report_kpi_validation.png`, `images/final_report_date_filter_validation.png`, `images/final_report_combined_filter_validation.png`, `images/final_report_network.png`, `images/final_report_unmapped.png` | One-page report, required visuals, slicers and disclaimer; 4/4 PySpark comparisons passed; combined and date filter tests passed; actual-user isolation reconfirmed. Accessibility, screenshot collection and sharing settings confirmed by implementer. Fixed saved end date documented. |
| AC-08 | Credentials protected | PASS within reviewed scope | Dec 13 review | `docs/01-requirements.md` §11–12; `fabric/nb_transform.ipynb`; `images/semantic_model_fixed_identity_binding.png`; `validation/security/final_security_scan_results.txt` | Encrypted Fabric connection uses the dedicated integration account (implementer-confirmed). Admin password rotation confirmed by implementer. Public copy excludes raw JSON, notebook outputs and private connection artifacts; identifiers and test accounts sanitized. Repository review reported no secrets in scanned text and identified eight screenshots for improved redaction; implementer confirmed all eight were corrected. No post-rotation scheduled run or independent reinspection of the corrected images is claimed. Final staged-file review remains a publication control. |
| AC-09 | Assessment and documentation complete | PENDING final evidence-path check | Dec 13 review | `docs/04-fabric-assessment.md`; `validation/bpa/bpa_full_results.csv`; `validation/bpa/bpa_severity_summary.csv`; `validation/bpa/bpa_category_summary.csv`; `validation/bpa/bpa_rule_summary.csv`; `images/capacity_metrics_health.png`, `images/capacity_metrics_compute.png`; `README.md`; this log | Assessment v1.1 revised and review complete: nine findings, three quick wins, three phases; BPA 94 findings (73 Info, 21 Warning, 0 Error). README and handover content completed; repository organization and fictional-company wording updated by implementer. Final local evidence-path verification remains before acceptance closure. |

## 2. Supporting closure notes (moved from requirements v1.6)

### Publication and recovery

- The December 4 fail-fast test deliberately failed validation before publication. All six table versions remained at 4, with unchanged counts and commit timestamps; recovery version 5 is recorded for all six tables. Evidence: `validation/evidence/fail_fast_comparison.csv`, `validation/evidence/fail_fast_recovery_history.csv`, `images/pipeline_fail_fast_test.png`, `images/pipeline_recovery_run_success.png`. This demonstrates the tested pre-publication gate, not atomic multi-table writes.
- On December 12, Cell 6 was restored after an incomplete execution failed the publication-readiness assertion. It resets `publication_ready` and validates two mappings before publication. All six table writes passed; fact 67 rows, 24 columns; security mapping 2 rows; zero duplicate, invalid or orphaned mappings. Evidence: reciprocal prepublication/publication TXT files listed under AC-05.

### Security coverage and regression (December 12)

| Actual account role | Open | Created (all time) | MTTR hours | SLA breach | Visible mappings |
|---|---:|---:|---:|---:|---:|
| Owner | 40 | 67 | 1,789.62 | 76.47% | 2 |
| Network | 3 | 6 | 1,359.23 | 0% | 1 |
| Software | 6 | 9 | 2,172.41 | 100% | 1 |
| Unmapped | 0 | 0 | Blank | Blank | 0 |

- Network direct Lakehouse and SQL endpoint interface access denied. SEC-14 Test as role blocked with SSO-related error; root cause unconfirmed. Actual-account testing used instead. Direct OneLake API, external SQL clients, all production teams and negative Bronze access using the workspace identity itself were not tested.
- Hidden diagnostic measure retained; temporary `rpt_servicedesk_rls_test` deleted after evidence collection (`images/workspace_after_step10_cleanup.png`, `images/semantic_model_hidden_diagnostic_measure.png`). Hiding is not an access control.
- Final report default period January 1–December 12, 2026: owner 40 open, 47 created, MTTR 2099.5 h, SLA 100% (13/13); Network 3 open, 5 created, MTTR 2023.6 h, SLA blank; unmapped 0/0/blank/blank and empty team dropdown. Network all-time values reconfirmed; Software reciprocal tests were performed on the earlier test report, not repeated on the final report.
- Combined test June 1–30, Service Desk, P1: 3 open, 0 created, MTTR 2093.1 h, SLA 100%. December 1–12 date-only test retained 40 open, 0 created and blank MTTR/SLA. Saved default restored.
- Data As Of is DST-aware according to recorded Step 10 results (TZ-01–TZ-06); the archived DAX query `validation/dax/08_sm07_dst_validation.dax` is reconstructed, not an original executed query export.

### Scheduled performance (December 9)

Pipeline 14m 18s; notebook activity 12m 11s; notebook execution 2m 06s; Spark running 1m 48s; Spark queue 0s. Activity/execution difference 10m 05s, cause unconfirmed. No configuration change was made. See `validation/ac06/scheduled_pipeline_performance.md`.

## 3. Additional scheduled regression – not reviewed

The close-out decision on December 13 was to retain the December 12 implementation baseline and rely on previously demonstrated scheduled-refresh evidence for AC-06. The additional December 13 scheduled regression is not required for this portfolio close-out. Its execution status and results were not reviewed, and no pass is claimed for it.

The revised two-mapping notebook was validated through manual publication on December 12, as documented under AC-05. Scheduled execution of that revised configuration after the credential rotation remains unverified. This is a documented limitation, not evidence of failure. The previously demonstrated AC-06 pass remains valid within its original tested scope.

## 4. Evidence provenance and remaining publication controls

- This log consolidates existing project records; no Fabric tests were rerun while drafting it. Some TXT outputs identify themselves as transcriptions, not native log exports. The DAX archive includes reconstructed and companion queries; see its README. The reciprocal RLS narrative was repaired during repository cleanup, as confirmed by the implementer.
- The earlier AC-04 data-layer TXT says semantic validation was pending at the time it was captured. Later semantic checks supersede that interim status; retain the original output unchanged.
- Repository cleanup corrected the CSV double extensions and placed scheduled performance evidence under `validation/ac06/`. The screenshot `sla_eligible_incidents_tooltip.png` was excluded from the public copy and its reference removed from this log.
- Public repository security review reported 83 text files clean under its search scope and 50 screenshots individually reviewed. Eight screenshots required stronger redaction; the implementer confirmed that all eight were corrected using solid blocks on December 13. The corrected copies have not been independently reinspected for this update. The earlier scan record remains a historical record and does not constitute a comprehensive security audit.
- Test identities in public artifacts use example.com placeholders; live authorization mappings remain separate. The implementer confirmed rotation of the ServiceNow administrator password and use of a dedicated Fabric integration account. No credential values are reproduced in this log.
- The public copy was reported to have no existing Git history before initialization. Before publication, inspect staged files and verify that excluded raw data, private connection files and credentials are absent. No GitHub publication is claimed here.
- AC-09 remains pending until the final local evidence-path check confirms that referenced files exist and handover links are consistent. Update the README and this log to reflect the final acceptance status after that check. No new technical feature or additional scheduled regression is required for this close-out decision.

### Final Evidence Path Validation

- Validation date: December 13, 2026.
- Documents checked: README.md and docs/05-acceptance-log.md.
- File references checked: 68.
- Missing paths: 0.
- Result: PASS.

AC-09 is closed within the agreed PoC scope.
Implementation completion date: December 12, 2026.
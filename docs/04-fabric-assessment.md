# Northbridge Logistics – IT Service Desk Analytics
## Microsoft Fabric Assessment

> **Simulated engagement for portfolio purposes.** Northbridge Logistics and its stakeholders are fictional. The technical evidence comes from a Fabric trial and ServiceNow Personal Developer Instance (PDI) demonstration data, not a production client environment.

| Document control | Detail |
|---|---|
| Document ID | NBL-ASMT-001 |
| Version / status | v1.1 – Revised draft for review, not approved |
| Assessment date | December 12, 2026 |
| Audience | Dana Reyes, IT Service Manager; Mark, Director of IT; Priya, analyst (fictional) |
| Baseline | `01-requirements.md` v1.6; Step 11 report validation |
| Overall status | **AMBER – technically functional; not production-ready** |

**Revision note (v1.1):** Executive summary simplified for decision-makers; F-04 separated into scheduled overhead and development consumption; F-06 reduced to Low; capacity figures rounded; DST wording corrected against the requirements and recorded Step 10 results.

## 1. Executive summary

**Status: Amber. The platform works; the numbers are not yet trustworthy.**

- **What works:** ServiceNow incidents are scheduled to load into Fabric every morning; the observed December 9 run completed at about 06:15 ET. Record counts and uniqueness are checked, the four KPIs use consistent definitions, and tested team leads see only their authorized team's data.
- **What is not ready:** 20 of the 27 resolved incidents have suspect resolution dates, consistent with a possible bulk update; until this is resolved, **MTTR and SLA Breach % should not be used for staffing decisions**, and the PoC SLA clock remains simplified.
- **What we need from you:** Dana and Mark should resolve decision D-01 after reviewing ServiceNow audit history, then agree on a production phase covering failure alerts, business-hours SLA, licensing and capacity sizing.

## 2. Scope and method

| Area | Assessment method and evidence |
|---|---|
| Capacity | Fabric Capacity Metrics Health and Compute pages captured December 12; scheduled pipeline and Spark monitoring |
| Cost | Measured trial CU consumption and reviewed the proposed F8 licensing assumption; no monetary estimate |
| Governance | Reviewed fixed Workspace Identity, OneLake permissions, item-level Read sharing, dynamic RLS and actual-user test results |
| Pipelines | Reviewed REST pagination, independent source counts, fail-fast and recovery evidence, refresh schedule and raw-file retention |
| Power BI | Reviewed Direct Lake model, KPI benchmarks, final report tests and BPA output from `nb_fabric_assessment` |
| AI readiness | Reviewed business definitions, semantic metadata, source-data reliability and Copilot availability constraints |

Assessment targets: `ws-servicedesk`, `lh_servicedesk`, `pl_servicedesk_daily`, `nb_transform`, `nb_dq_profile`, `nb_fabric_assessment`, `sm_servicedesk` and `rpt_servicedesk_poc`.

The assessment uses observed PoC behavior and distinguishes verified evidence, design decisions and unconfirmed causes. Production-scale load, actual client users, monetary costs, storage consumption, full security penetration testing and AI answer quality were not assessed.

### 2.1 Technical baseline

- The independent source count and fact table contain 67 incidents. Pagination, uniqueness and referential integrity checks passed for the 67-record dataset.
- Ten selected edge cases passed 110 field-level checks; semantic KPIs matched independent benchmarks. The final report's four default-period KPIs also matched PySpark.
- The scheduled December 9 run completed before the 08:00 ET target. The revised two-mapping notebook passed manual publication; its next scheduled regression remains outstanding.
- Actual-user tests demonstrated Network and Software isolation and unmapped-user default deny in Step 10. Network and unmapped access were repeated on the final report in Step 11.
- AC-01 through AC-07 are recorded as PASS as documented in the acceptance evidence. AC-08 remains subject to final credential review; AC-09 requires this assessment and the README in the repository.

## 3. Findings

Severity reflects business impact in the proposed production context, not merely the BPA rule severity: **High** blocks trustworthy operational use; **Medium** represents a material improvement or control gap; **Low** is an optimization or investigation opportunity; **Info** is a planning consideration.

| ID | Area | Finding | Evidence | Impact | Severity | Recommendation |
|---|---|---|---|---|---|---|
| F-01 | Data quality | Suspect resolution timestamps make MTTR and SLA results unreliable (R-07). | 20/27 resolved incidents flagged; 20 resolved after closure; 17 share two timestamps one second apart. Default report SLA is 13/13 breached. | Incorrect staffing and service-performance conclusions. | High | Review ServiceNow audit history and obtain D-01 before changing KPI treatment. Retain the PoC disclaimer. |
| F-02 | Data quality | State and closure timestamps disagree. | 8/40 open incidents have a closure timestamp; `dq_open_with_close_date`. | Potentially misleading backlog interpretation. | Medium | Investigate source workflow and agree on reconciliation rules; retain state-based PoC logic until approved. |
| F-03 | Pipelines | No automated failure notification; raw JSON is overwritten each run. | Current pipeline design and fixed raw paths; fail-fast/recovery evidence. | Delayed incident detection and limited historical raw replay. | Medium | Add failure notification and retain raw incident/count files by date and run ID; define retention and recovery procedures. |
| F-04a | Pipelines / capacity | Scheduled notebook activity has unexplained overhead. | Dec 9 activity 12m 11s vs execution 2m 06s; difference 10m 05s. | Potential refresh variability; the observed run met the deadline. | Low | Compare several scheduled runs and investigate the delay before changing Spark sizing. |
| F-04b | Capacity / governance | Development and validation dominate measured compute. | 62.39% from `nb_dq_profile` and 3.11% from `nb_fabric_assessment`; 65.50% combined. | Exploratory workloads could compete with the 06:00 refresh if resources are shared. | Info | Separate development, test and production workspaces; evaluate separate capacities or workload scheduling if resource isolation is needed. |
| F-05 | Governance / security | End-user row isolation in the report depends on semantic-model RLS with fixed source identity; elevated permissions can bypass RLS. Test as role was blocked. | SEC-14/15 and actual-user evidence; restricted users receive item-level Read without Build/Reshare; fixed identity scoped to five tables. | Excess privileges could expose other teams' data. | Medium | Maintain least privilege, review effective access, protect mapping maintenance and expand negative access tests before production. |
| F-06 | Power BI | BPA identified potential storage, numeric-type and formatting improvements. | 94 observations: 73 Info, 21 Warning, 0 Error; 5 V-Order flags and 3 floating-point flags. Metadata gaps are addressed in F-07. | Opportunities to improve maintainability and performance; no measured defect. | Low | Review applicable formatting rules and benchmark V-Order and numeric-type alternatives; retain documented design exceptions. |
| F-07 | AI readiness | Business measures are documented, but visible metadata is incomplete and source KPIs are unreliable; Copilot has not been validated. | BPA: 15 columns and 4 tables lack descriptions; F-01; trial environment. | AI-generated explanations could misinterpret fields or repeat misleading KPI conclusions. | Medium | Improve metadata and data trust; verify supported paid capacity, tenant settings and permissions, then test grounded AI answers. |
| F-08 | Cost / licensing | Trial measurements do not establish production F8 sizing or cost. | FTL64 trial; 173,084 displayed CU-seconds over 14 days; proposed F8 and five Pro viewer licenses in requirements. | Risk of underestimating or overestimating production budget. | Info | Confirm actual capacity, existing licenses and workload; model compute, storage, licensing and operational costs before procurement. |

### 3.1 F-01 and F-02 — Data quality and KPI trust

| Metric | All-time current PoC | Sensitivity: exclude suspect resolved records |
|---|---:|---:|
| Resolved incidents | 27 | 7 |
| MTTR (hours) | 1,789.62 | 697.20 |
| SLA-eligible incidents | 17 | 6 |
| SLA-breached incidents | 13 | 2 |
| SLA Breach % | 76.47% | 33.33% |

The sensitivity analysis is not an approved alternative KPI. The remaining sample is small and unflagged records are not proven correct. The clustered timestamps are consistent with a bulk update, but the cause has not been confirmed through audit history.

The saved report period (January 1–December 12, 2026) contains 47 created incidents, 23 resolved incidents and 13 SLA-eligible incidents, all of which breached the simplified target. MTTR displays 2,099.5 hours. The open snapshot remains 40 regardless of date filtering. These results demonstrate calculation consistency, not actual service performance. In addition, the PoC uses elapsed calendar hours for all priorities; the production P3/P4 business-day policy requires a separate implementation and validation.

**Decision D-01 — Pending:** Dana and Mark must choose whether to retain recorded timestamps, exclude flagged incidents, use `closed_at` as a fallback, or investigate and correct the source first. The recommended approach is to investigate the source audit history before approving a treatment. No source values or KPI definitions were changed during the assessment.

### 3.2 F-03, F-04a and F-04b — Pipeline and capacity evidence

The December 9 scheduled run started at 06:00:22 ET and completed at 06:14:40 ET. The refresh target was met.

| Timing | Observed duration |
|---|---:|
| Pipeline | 14m 18s |
| Notebook activity | 12m 11s |
| Reported notebook execution | 2m 06s |
| Spark execution | 1m 48s |
| Reported Spark queue | 0s |
| Activity minus reported execution | 10m 05s |

The duration difference is unexplained; it is not established as Spark queueing or startup time. The monitored Spark configuration used 8 vCores and 56 GB memory for driver and executor, with dynamic allocation of 1–9 executors. The configuration may warrant review, but resource sizing efficiency has not been benchmarked. Fail-fast testing showed the tested validation failure did not advance published Delta versions; this does not establish atomic publication across all tables or raw replay capability.

#### Trial capacity health

| Metric | Observed value |
|---|---|
| SKU / region | FTL64 / Canada Central |
| State / health | Active / Healthy |
| Average utilization, last 24 hours | 0.51% |
| Average utilization, last 7 days | 0.16% |
| Throttled capacities / interactive or background rejected capacities | 0 / 0 / 0 (24-hour and 7-day summary) |
| Health table, successful / failed / rejected operations | 4,366 / 1 / 0 (24-hour view) |
| Blocked workspaces | 0 |
| Compute page average / peak utilization | 0.18% / 0.96% (14-day view) |

The Health metrics describe the trial capacity, not a specific pipeline run. The failed operation was not investigated; it cannot be attributed to the earlier deliberate failure test. The app initially showed a missing-credentials error and subsequently returned metrics; the cause of the initial error was not established.

#### Compute consumption by item — displayed 14-day window

All seven items visible in the matrix belong to `ws-servicedesk`. Values below are transcribed from the captured Compute page, not from a separate operation-level export.

| Item | CU seconds | Share of displayed total |
|---|---:|---:|
| `nb_dq_profile` | 107,981 | 62.39% |
| `nb_transform` | 52,663 | 30.43% |
| `nb_fabric_assessment` | 5,376 | 3.11% |
| `lh_servicedesk` (Lakehouse) | 3,694 | 2.13% |
| `pl_servicedesk_daily` | 2,382 | 1.38% |
| `sm_servicedesk` | 719 | 0.42% |
| `lh_servicedesk` (SQL analytics endpoint) | 268 | 0.16% |
| **Total** | **173,084** | **100%** |

CU-seconds and percentages are rounded independently from the displayed source values. Notebooks account for 166,020 CU seconds (95.92%). The diagnostic and assessment notebooks account for 65.50% of displayed consumption and are development/validation activities, not scheduled production steps. Historical `nb_transform` usage also includes manual runs, so recurring production consumption cannot be isolated from these totals. Separate dev/test and production workspaces and use deployment pipelines; assess separate capacities or scheduling controls where shared compute could interfere with the 06:00 refresh. The displayed total equals approximately 48.08 CU-hours, a compute consumption unit rather than elapsed project duration or a currency amount. The app labels the rows Billable, but the trial evidence is not an invoice.

Low measured utilization does not demonstrate that an F8 capacity can support the production workload. Capture operation-level consumption for representative scheduled runs, expected concurrent report usage and larger datasets before recommending a SKU. Storage, separate report-rendering cost, and actual production charges were not measured.

### 3.3 F-05 — Governance and security

The semantic model uses fixed Workspace Identity for source access, scoped to the five required model tables through OneLake permissions. Dynamic RLS filters `dim_team` using the current user's mapped team keys and restricts `security_team_map` to the user's identity. The mapping table is intentionally disconnected. Restricted users have report/model Read access without workspace roles or Build/Reshare grants.

| Test | Observed outcome |
|---|---|
| Network / Software reciprocal isolation (Step 10) | 6 / 9 created incidents respectively, all-time; own teams only |
| Unmapped account (Steps 10 and 11) | Zero incidents; blank MTTR and SLA; no authorized teams |
| Final Network report (Step 11) | 3 open, 5 created, 2,023.6 h MTTR and blank SLA for the saved period; 6 created, 1,359.2 h and 0% SLA when date filter cleared |
| Direct Lakehouse and SQL endpoint interfaces | Network account denied in tested UI paths |
| Test as role (SEC-14) | Blocked by SSO-related error; root cause unconfirmed; actual accounts used instead |

RLS is not a substitute for source or workspace access controls. Workspace Admin, Member and Contributor roles and semantic-model Write permissions must not be granted to restricted consumers. Direct OneLake API and external SQL client tests, negative Bronze access using the Workspace Identity itself, and all production teams remain outside verified scope. The Software test was not repeated on the final report. Maintain an access-review process and separate administrator and consumer identities.

### 3.4 F-06 — Best Practice Analyzer results and disposition

BPA was executed against `sm_servicedesk` in `nb_fabric_assessment`. The full CSV and three summary CSVs reconcile to 94 observations across 14 distinct rules and three categories; no automatic fixes were applied.

| Category | Info | Warning | Total |
|---|---:|---:|---:|
| Formatting | 52 | 9 | 61 |
| Maintenance | 19 | 2 | 21 |
| Performance | 2 | 10 | 12 |
| **Total** | **73** | **21** | **94** |

| Rule / group | Count | BPA severity | Recommended disposition |
|---|---:|---|---|
| Visible objects with no description | 19 | Info | Prioritize descriptions for 15 visible columns and 4 tables. |
| Ensure Direct Lake source tables are V-Ordered | 5 | Warning | Verify storage configuration and benchmark before optimizing; no measured benefit yet. |
| Do not use floating point data types | 3 | Warning | Review integer SLA targets; preserve required fractional resolution precision and retest threshold comparisons. |
| Whole numbers formatting | 6 | Warning | Review object semantics and preserve documented report precision. |
| Date format / percentage format / measure format | 3 | 2 Warning, 1 Info | Review appropriate display formats without changing business definitions. |
| First letter capitalization | 49 | Info | Retain consistent snake_case technical naming; consider friendly labels separately. |
| Mark primary keys | 2 | Info | Review key metadata after confirming uniqueness. |
| Relationship columns should be integers | 1 | Warning | Retain stable source team identifiers for PoC; assess surrogate keys if justified at scale. |
| Ensure tables have relationships | 1 | Warning | Retain intentionally disconnected security mapping table. |
| Remove unnecessary measures | 1 | Warning | Retain hidden `Visible Security Mappings` diagnostic measure. |
| Check if dynamic RLS is necessary / limit RLS logic | 4 | 2 Info, 2 Warning | Retain required security logic and monitor performance. |

The three priority opportunities are metadata descriptions, V-Order evaluation and numeric type review. Only safe metadata and applicable display-format updates are proposed as immediate quick wins; storage and type changes require separate testing. Zero BPA errors does not establish a defect-free model, validated security, or production readiness.

### 3.5 F-07 and F-08 — AI readiness and cost

Existing strengths include a star schema, explicit measure definitions, documented date-filter semantics and tested row isolation. Missing descriptions, unreliable source timestamps and simplified SLA policy remain barriers to trustworthy AI answers. Copilot was not exercised in the trial; supported paid capacity and relevant tenant settings must be confirmed before adoption. Test AI answers against approved KPI benchmarks, including restricted-user visibility and questions about SLA anomalies.

The production scenario assumes F8 and five additional Pro viewer licenses under the proposed access plan, subject to verification of existing entitlements and capacity. The trial's FTL64 SKU and measured consumption cannot validate production licensing or monthly charges. A production cost model should include expected refresh frequency, data volume, report concurrency, storage retention, capacity operating hours, viewer licenses and support effort. No purchase recommendation or monetary estimate is made here.

## 4. Quick wins

Each is a proposed task with less than one working day of implementation effort under suitable permissions and prerequisites. Stakeholder approval or access delays may extend elapsed time. None has been implemented as part of this assessment.

| ID | Action | Finding | Proposed owner | Completion evidence |
|---|---|---|---|---|
| QW-01 | Add pipeline failure notification using an approved Outlook or Teams activity on failure paths. Cover both Copy activities and the transformation; preserve failed-run status. | F-03 | Fabric administrator / engineer | Controlled failure produces a notification with run reference and no secrets; pipeline remains failed. |
| QW-02 | Review and record D-01 with Dana and Mark, supported by sensitivity analysis and a source audit request. | F-01, F-02 | Dana / Mark | Written decision or named owner and due date for investigation; no unapproved KPI changes. |
| QW-03 | Add descriptions to the 19 flagged visible objects and review straightforward applicable formatting/metadata fixes. | F-06, F-07 | BI developer / Priya | BPA rerun shows targeted metadata gaps resolved; KPI and RLS smoke tests remain unchanged. |

## 5. Proposed implementation plan

This roadmap is outside the completed PoC build. Effort estimates, commercial terms and dates belong in a separately agreed SOW.

| Phase | Work packages | Exit conditions |
|---|---|---|
| 1 — Production readiness | Resolve D-01 and source state/timestamp inconsistencies; implement P3/P4 business-hours and Ontario holiday-aware SLA; add alerts and dated raw folders with run IDs; strengthen recovery and credential management; complete production RLS/access checks; benchmark capacity and storage; verify licensing; establish Git and deployment processes with separate dev/test/production workspaces and assess capacity isolation; improve semantic metadata. | Approved KPI definitions, trusted source data, verified refresh and recovery controls, validated least-privilege access, cost/capacity plan and deployment readiness. |
| 2 — Analytics depth | Incremental ingestion with reconciliation; 24-month history; 2024 team reorganization mapping; reopen and assignment-history tracking; additional team access scenarios and approved company-average comparison. | Historical completeness, reliable new metrics, regression tests and stakeholder acceptance. |
| 3 — AI enablement | Enable Copilot on a supported paid capacity only after Phase 1 data-quality and governance gates; enrich model metadata; evaluate AI answers against KPI benchmarks and access restrictions. | Approved AI use cases, validated answer accuracy and security behavior, monitoring and support ownership. |

## 6. Assessment limitations and open items

- This is a portfolio PoC with 67 demonstration incidents, fictional stakeholders and a trial capacity. It is not a production audit, client approval or certification.
- D-01 remains unresolved; anomaly flags identify known patterns, not every possible source defect. The bulk-update explanation and scheduled activity overhead are unconfirmed causes.
- Capacity Metrics snapshots are time-bounded and subject to reporting latency. The displayed totals include development activity; per-run production CU, storage costs and representative workload sizing were not assessed.
- Security conclusions apply only to tested accounts, artifacts and access paths. A complete production security review remains outstanding.
- The report uses a fixed default date period and a simplified 24/7 SLA clock. The Data As Of card reflects processing time, not source extraction or pipeline completion. It is DST-aware, consistent with requirements v1.6 §9; the Step 10 workbook records six passing time-zone scenarios (TZ-01–TZ-06). The archived companion DAX query is reconstructed, not the original executed query or saved measure definition.
- The BPA scan is advisory and does not validate every business rule or measure performance improvements. No BPA fixes or capacity changes were made during the assessment.
- Copilot answer quality, real-user adoption and actual production licensing/cost were not validated.
- Final AC-08 credential evidence review, README/repository completion (AC-09), and the revised notebook's scheduled regression remain open. Requirements/SOW consistency and the planned v1.6 documentation corrections belong to Step 13.

## 7. Evidence register

Repository paths below are the intended evidence locations relative to this document; final existence, sanitization and link integrity are to be checked during handover. The assessment was prepared from the supplied requirements, CSV exports, screenshots and recorded test results.

| Evidence | Intended repository location |
|---|---|
| Requirements and decision/risk log | `docs/01-requirements.md` (v1.6) |
| Source data quality and sensitivity checks | `fabric/` (`nb_dq_profile` export), `validation/evidence/` |
| Scheduled run and Spark timing | `validation/evidence/scheduled_pipeline_performance.md` |
| Reciprocal RLS and semantic checks | `validation/ac05/`, `validation/dax/` (including the reconstructed `08_sm07_dst_validation.dax`); Step 10 workbook records TZ-01–TZ-06 outcomes |
| Final report and KPI tests | `validation/ac07/`, `images/final_report_owner.png`, `images/final_report_network.png`, `images/final_report_unmapped.png` |
| BPA raw and summaries | `validation/bpa/bpa_full_results.csv`, `bpa_severity_summary.csv`, `bpa_category_summary.csv`, `bpa_rule_summary.csv` (all under `validation/bpa/`) |
| Capacity health | `images/capacity_metrics_health.png` |
| Capacity compute | `images/capacity_metrics_compute.png` |

External product documentation (interpretation, not project evidence):

- [Microsoft Learn — Compute page in the Fabric Capacity Metrics app](https://learn.microsoft.com/en-us/fabric/enterprise/metrics-app-compute-page)
- [Microsoft Learn — Plan your capacity size](https://learn.microsoft.com/en-us/fabric/enterprise/plan-capacity)
- [Microsoft Learn — Copilot for Power BI overview](https://learn.microsoft.com/en-us/power-bi/create-reports/copilot-introduction)

**Overall recommendation:** Accept the technical PoC subject to final handover checks. Do not use the current MTTR or SLA Breach % for staffing or operational performance decisions, or commit to a production capacity or AI rollout, until the relevant readiness gates are satisfied.

# Service Desk Analytics | Microsoft Fabric & Power BI

An end-to-end IT Service Management analytics solution integrating ServiceNow, Microsoft Fabric, and Power BI, with automated ingestion, data quality validation, dimensional modeling, and dynamic row-level security.

**Project type:** Simulated data and analytics consulting engagement for a fictional company, Northbridge Logistics.

**Project status:** Completed — PoC scope. Implementation completed December 12, 2026; final documentation and evidence-path validation completed December 13, 2026.

**Technology stack:** Microsoft Fabric · ServiceNow REST API · PySpark · Delta Lake · OneLake · Direct Lake · Power BI · DAX · TMDL · Python

## Architecture

```mermaid
flowchart TD
    A[ServiceNow PDI] --> B[Fabric Data Pipeline]
    B --> C[Incident REST API Copy]
    B --> D[Independent Source Count Copy]
    C --> E[OneLake Raw JSON]
    D --> E
    E --> F[PySpark Transformation Notebook]
    F --> G{Validation Gates}
    G -->|PASS| H[Lakehouse Delta Tables]
    G -->|FAIL| I[Stop Publication]
    H --> J[Direct Lake Semantic Model]
    J --> K[Dynamic Row-Level Security]
    K --> L[Power BI Service Desk Dashboard]
    M[Data Quality and Assessment Notebooks] -.-> H
    M -.-> J
```

The pipeline is scheduled daily at 06:00 Eastern Time, with a business requirement to make updated data available before 08:00.

## Final Dashboard

![Service Desk Performance Dashboard](images/final_report_owner.png)

The report provides four business KPIs, weekly incident trends, SLA breach analysis by team, open incidents by priority, interactive filters, and a data processing timestamp.

## Project Highlights

- **REST API troubleshooting:** Diagnosed incorrect pagination behavior and implemented offset-based pagination with an empty-result termination condition. Retrieved 67 unique incidents matching an independent source count.
- **Validation and operational reliability:** Implemented pre-publication validation gates and tested intentional failure and recovery. A failed completeness check prevented publication to all six Delta tables.
- **Security and governance:** Implemented dynamic RLS with fixed workspace identity, least-privilege access, reciprocal isolation between two independently authenticated team leads, and default-deny behavior for an unmapped user.
- **Business judgment and data quality:** Identified suspect resolution timestamps in 20 of 27 resolved incidents. Documented their impact on performance metrics and raised a stakeholder decision before recommending production use.
- **Fabric platform assessment:** Completed a structured assessment covering capacity, cost, governance, pipelines, Power BI, and AI readiness, supported by Best Practice Analyzer results and measured capacity consumption.

## Business Context

The simulated client relied on a manual weekly Excel reporting process requiring approximately four to five hours of analyst effort.

The IT management team required a consistent view of incident volumes, resolution performance, and SLA compliance to support operational reporting and potential staffing decisions.

The proof of concept was designed to demonstrate:

- Automated and repeatable data ingestion.
- Consistent business KPI definitions.
- Secure reporting for management and team leads.
- Data quality and operational validation.
- A documented path toward production readiness.

## Solution Implementation

### 1. Data Ingestion

The Fabric pipeline retrieves incident records from the ServiceNow Table API and independently retrieves the source record count using the Aggregate API.

Pagination is implemented using `sysparm_limit` and `sysparm_offset`, with an empty result array as the termination condition.

The two copy activities execute in parallel. Transformation begins only after both activities succeed.

![Pipeline recovery execution](images/pipeline_recovery_run_success.png)

### 2. Transformation and Data Quality

The PySpark transformation notebook normalizes source records, applies business rules, prepares dimensional tables, and validates the dataset before publication.

Published Delta tables:

| Table | Purpose |
|---|---|
| `bronze_incident` | Normalized source incident records |
| `fact_incident` | Incident-level analytical facts and KPI flags |
| `dim_date` | Calendar attributes and reporting dates |
| `dim_team` | Current incident team assignments |
| `dim_priority` | Priority definitions and simplified SLA targets |
| `security_team_map` | Authorized user-to-team mappings |

Validation includes source completeness, record uniqueness, mandatory attributes, referential integrity, security mapping integrity, and publication readiness.

The data quality notebook performs diagnostic profiling and independent KPI benchmark calculations.

### 3. Semantic Modeling

The Direct Lake semantic model uses a star schema with an incident fact table and three analytical dimensions.

The date dimension has an active relationship to the opening date and an inactive relationship to the resolution date. DAX measures activate the appropriate relationship according to the business definition.

The security mapping table is intentionally disconnected from the analytical relationships and is referenced by dynamic RLS expressions.

![Semantic model star schema](images/semantic_model_star_schema.png)

### 4. Business KPI Definitions

| KPI | Definition |
|---|---|
| Open Incidents | Current open incident snapshot; independent of the date slicer |
| Incidents Created | Eligible incidents opened within the selected reporting period |
| MTTR (hours) | Average elapsed calendar hours for eligible resolved incidents, filtered by resolution date |
| SLA Breach % | Percentage of SLA-eligible resolved incidents exceeding their applicable target |

MTTR and SLA Breach % return blank when no eligible incidents exist.

The report distinguishes a genuine zero from a metric that cannot be calculated.

### 5. Security Architecture

The solution uses a fixed Fabric workspace identity for underlying data access and dynamic row-level security for restricted report consumers.

The Team Lead role filters authorized teams using the authenticated user's identity:

```dax
[team_key] IN
    CALCULATETABLE(
        VALUES(security_team_map[team_key]),
        security_team_map[user_email]
            = LOWER(USERPRINCIPALNAME())
    )
```

Restricted users receive item-level access rather than elevated workspace roles.

Security was tested using independently authenticated Network, Software, and Unmapped test accounts.

| Test account | Visible team | Open incidents | Visible mappings |
|---|---|---:|---:|
| Network | Network only | 3 | 1 |
| Software | Software only | 6 | 1 |
| Unmapped | None | 0 | 0 |

The table represents the unfiltered historical validation performed on December 12, 2026.

![Unmapped user default-deny validation](images/final_report_unmapped.png)

## Results and Validation

### Data and Model Benchmarks

| Metric | Validated result |
|---|---:|
| Source incidents | 67 |
| Extracted unique incidents | 67 |
| Duplicate incident identifiers | 0 |
| Fact-to-dimension orphaned keys | 0 |
| Current open incidents | 40 |
| Resolved incidents | 27 |
| Native Python field validation checks | 110/110 |
| Security mappings after reciprocal RLS update | 2 |
| Final report KPI comparisons | 4/4 |

### KPI Benchmark Comparison

The following results represent different date filter contexts.

| KPI | All historical dates | Default 2026 report period |
|---|---:|---:|
| Open Incidents | 40 | 40 |
| Incidents Created | 67 | 47 |
| MTTR (hours) | 1789.62 | 2099.5 |
| SLA Breach % | 76.47% | 100.00% |

Default reporting period: January 1–December 12, 2026.

These values validate calculation consistency, not the reliability of the underlying source timestamps for business decision-making.

### Scheduled Execution

The observed scheduled pipeline execution on December 9, 2026, started at 06:00:22 ET and completed successfully at 06:14:40 ET.

Total execution duration: 14 minutes and 18 seconds.

This met the 08:00 ET reporting deadline.

AC-06 is supported by the previously observed successful scheduled executions. The additional scheduled regression after the security mapping update and credential rotation was not verified and is not claimed as a passed test.

### Acceptance Summary

| Criterion | Status |
|---|---|
| AC-01 — Source completeness | PASS |
| AC-02 — Pagination and uniqueness | PASS |
| AC-03 — Referential integrity | PASS |
| AC-04 — KPI validation | PASS |
| AC-05 — Dynamic RLS | PASS within tested scope |
| AC-06 — Scheduled execution | PASS |
| AC-07 — Final Power BI report | PASS |
| AC-08 — Credential security | PASS within reviewed scope |
| AC-09 — Documentation and handover | PASS |

All nine acceptance criteria are recorded as passed within their documented and tested PoC scopes. On December 13, 2026, a local check of the README and Acceptance Log found 68 detected file references and zero missing paths. This check did not validate external links or constitute a production certification.

Detailed acceptance results, evidence references, and testing limitations are available in the [Acceptance Log](docs/05-acceptance-log.md).

## Fabric Assessment

**Overall status: Amber — Technically functional, but not production-ready.**

The assessment identified nine findings, three prioritized quick wins, and a three-phase implementation roadmap.

### Key Observations

| Area | Finding |
|---|---|
| Data quality | 20 of 27 resolved incidents have suspect resolution timestamps |
| State consistency | Eight open incidents have closure timestamps |
| BPA | 94 findings across 14 distinct rules |
| BPA severity | 73 informational findings, 21 warnings, zero errors |
| Trial capacity | FTL64 |
| Average compute utilization | 0.18% |
| Peak compute utilization | 0.96% |
| Measured compute consumption | Approximately 173,084 CU-seconds |
| Development and validation notebook consumption | Approximately 65.5% of measured consumption |

![Fabric capacity consumption](images/capacity_metrics_compute.png)

Capacity measurements reflect the observed trial workload and do not establish production capacity requirements or monetary costs.

The main business recommendation is to resolve the suspect source timestamps before using MTTR and SLA Breach % for staffing decisions.

See the full [Fabric Assessment](docs/04-fabric-assessment.md).

## How to Run

### Prerequisites

- Microsoft Fabric workspace with an appropriate capacity and permissions.
- ServiceNow instance containing incident data.
- Dedicated read-only ServiceNow integration account.
- Fabric Lakehouse and REST connection.
- Power BI semantic model and report access.

### Environment Configuration

The public repository contains sanitized artifacts. Private environment identifiers and test account emails have been replaced with placeholders.

Before deployment:

1. Create a Fabric workspace and Lakehouse.
2. Configure a dedicated encrypted REST connection to the ServiceNow instance.
3. Configure the incident and aggregate-count copy activities.
4. Import the transformation and validation notebooks.
5. Attach the notebooks to the target Lakehouse.
6. Replace environment placeholders with the appropriate workspace, Lakehouse, notebook, and connection identifiers.
7. Configure the security mapping with authorized users in the target tenant.
8. Recreate the fixed identity connection and required OneLake permissions.
9. Configure the Direct Lake semantic model, relationships, DAX measures, and RLS using the provided definitions.
10. Recreate or rebind the Power BI report using the provided report definition references.
11. Run the pipeline manually and validate the results.
12. Enable the daily 06:00 ET schedule after successful validation.

The public artifacts are reference implementations and require environment-specific configuration. A complete redeployment from the sanitized repository has not been independently tested.

### Execution Order

| Component | Execution |
|---|---|
| `pl_servicedesk_daily` | Scheduled or manual |
| `nb_transform` | Invoked by the pipeline |
| `nb_dq_profile` | On-demand validation |
| `nb_fabric_assessment` | On-demand platform assessment and definition export |

The data quality and assessment notebooks are not part of the recurring daily production-style workload.

## Operational Recovery Guide

| Failure scenario | Recommended action |
|---|---|
| REST authentication failure | Verify or update credentials in the encrypted Fabric connection |
| Pagination failure | Review offset substitution, page counts, termination condition, and uniqueness |
| Source count mismatch | Investigate source changes and extraction completeness before rerunning |
| Duplicate incident identifiers | Investigate extraction logic and source records |
| Validation gate failure | Review notebook assertions and correct the underlying issue before publication |
| Partial publication failure | Inspect Delta table versions and consistency before recovery |
| Missing security mappings | Validate authorized user-to-team assignments and dimension references |
| RLS access failure | Review item permissions, role membership, mapping records, and fixed identity configuration |
| Report data not updated | Verify pipeline completion and semantic model data visibility |

After correcting an issue, rerun the pipeline and confirm source counts, table counts, security mappings, and relevant KPI benchmarks.

The fail-fast test demonstrated prevention of publication when pre-publication validation fails. It does not establish atomic transactions across multiple Delta tables.

## Proof of Concept Limitations

- ServiceNow Personal Developer Instance demo data was used.
- Suspect resolution timestamps limit the business reliability of MTTR and SLA Breach %.
- SLA targets use a simplified elapsed calendar-hours clock rather than the required production business-hours calendar.
- Full-load ingestion is used instead of incremental processing.
- Raw files are overwritten rather than retained in dated replayable folders.
- Incident assignment history and reopen tracking are not implemented.
- RLS testing covered two mapped team accounts and one unmapped account.
- Production capacity sizing, monetary costs, and licensing suitability require further assessment.
- Copilot-based analytics have not been validated.
- The report uses a fixed default date range that requires periodic adjustment.
- The public report definition contains extracted design files without the private connection metadata.
- Public artifacts have been sanitized and require configuration before deployment.

## Production Roadmap

### Phase 1 — Production Readiness

Resolve stakeholder decision D-01, implement business-hours SLA calculations, configure failure notifications, retain historical raw files, strengthen deployment and governance controls, and validate capacity and licensing requirements.

### Phase 2 — Analytics Depth

Introduce incremental ingestion, 24-month reporting history, incident reopen tracking, and historical team assignment analysis.

### Phase 3 — AI Enablement

Improve semantic model metadata, validate data quality, and evaluate Copilot on a supported production capacity with appropriate security controls.

## Repository Structure

```text
servicedesk-analytics-fabric/
├── README.md
├── .gitignore
├── docs/
│   ├── 01-requirements.md
│   ├── 02-loe-sow.md
│   ├── 03-communications.md
│   ├── 04-fabric-assessment.md
│   └── 05-acceptance-log.md
├── fabric/
│   ├── nb_transform.ipynb
│   ├── nb_dq_profile.ipynb
│   ├── nb_fabric_assessment.ipynb
│   ├── pipelines/
│   ├── semantic_model/
│   └── report/
├── images/
└── validation/
    ├── ac04/
    ├── ac05/
    ├── ac06/
    ├── ac07/
    ├── bpa/
    ├── dax/
    ├── evidence/
    └── security/
```

## Consulting Deliverables

| Document | Description |
|---|---|
| [Requirements](docs/01-requirements.md) | Business requirements, technical design constraints, and acceptance criteria |
| [LOE and SOW](docs/02-loe-sow.md) | Estimated effort, scope, assumptions, and deliverables |
| [Communications](docs/03-communications.md) | Stakeholder communication and project decision tracking |
| [Fabric Assessment](docs/04-fabric-assessment.md) | Platform findings, quick wins, and implementation roadmap |
| [Acceptance Log](docs/05-acceptance-log.md) | Test results, evidence references, and acceptance status |

## Security and Public Repository Notice

No credentials were identified in the reviewed public implementation artifacts. Private connection information, raw source data, original PBIX files, notebook execution outputs, and private environment identifiers have been excluded or sanitized.

Original validation artifacts are retained privately where required. The repository review identified eight screenshots requiring stronger redaction; the implementer confirmed that these were corrected. The corrected images were not independently re-reviewed. The post-credential-rotation scheduled regression was not verified.

Security review results are documented in [Final Security Scan Results](validation/security/final_security_scan_results.txt).

## Author

**Batool Altarawneh**

Data & Analytics | Microsoft Fabric | Power BI | Data Engineering

---

This project is an independently developed portfolio proof of concept based on a simulated consulting engagement. Northbridge Logistics and its stakeholders represent a fictional client scenario. The project does not claim a commercial deployment, actual client approval, or measured production business benefits.
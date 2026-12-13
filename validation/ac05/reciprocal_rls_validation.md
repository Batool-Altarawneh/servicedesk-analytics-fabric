# SEC-15 — Reciprocal RLS Isolation Validation

**Date:** December 12, 2026

**Requirements baseline:** v1.5

**Final status:** PASS within the tested scope

## Objective

Extend the existing dynamic RLS implementation to validate reciprocal isolation between two independently mapped team leads while preserving default-deny behavior.

## Implementation Changes

- Created a Software Team Lead test account.
- Refactored Cell 6 of `nb_transform` to support multiple user-to-team assignments.
- Preserved the existing security mapping schema.
- Added mapping completeness, uniqueness, mandatory attribute, referential integrity, and default-deny validation.
- Retained the existing dynamic RLS expressions.
- Assigned the Software user to the existing Team Lead role.

## Issue Encountered

The initial partial Cell 6 execution completed security mapping validation but did not execute the remaining pre-publication validation sections.

The publication readiness check returned an AssertionError.

The complete Cell 6 implementation was restored, and the publication readiness flag was explicitly reset at the beginning of validation to prevent stale authorization.

All pre-publication and post-publication checks subsequently passed.

## Publication Results

- Published tables: 6
- Fact records: 67
- Fact columns: 24
- Security mapping records: 2
- Duplicate security assignments: 0
- Invalid security assignments: 0
- Orphaned security references: 0
- Unmapped user assignments: 0
- Fact-to-dimension orphaned keys: 0

## Semantic Model Regression

All business KPI benchmarks remained unchanged after publishing the expanded security mapping table.

The administrator successfully queried both security mapping records, confirming that the expanded mapping configuration was available to the semantic model.

| Metric | Expected | Actual | Status |
|---|---:|---:|---|
| Fact records | 67 | 67 | PASS |
| Security mapping records | 2 | 2 | PASS |
| Open Incidents | 40 | 40 | PASS |
| Incidents Created | 67 | 67 | PASS |
| MTTR (hours) | 1789.62 | 1789.62 | PASS |
| SLA Breach % | 76.47% | 76.47% | PASS |

## Actual-Account RLS Validation

Testing was performed using independently authenticated test accounts rather than relying on the built-in Test as role functionality.

All results below represent the unfiltered historical period.

| Metric | Network | Software | Unmapped |
|---|---:|---:|---:|
| Open Incidents | 3 | 6 | 0 |
| Incidents Created | 6 | 9 | 0 |
| MTTR (hours) | 1359.2 | 2172.4 | BLANK |
| SLA Breach % | 0.00% | 100.00% | BLANK |
| Visible Security Mappings | 1 | 1 | 0 |
| Visible team | Network | Software | None |
| Result | PASS | PASS | PASS |

## Reciprocal Isolation

- The Network test account could access only Network incidents.
- The Software test account could access only Software incidents.
- Neither mapped account could view the other team's incident records.
- Each mapped account could see exactly one security mapping.
- The unmapped account returned zero incident counts, blank resolution metrics, and no visible security mappings.
- The administrator retained unrestricted access to the complete dataset.

## Security Configuration

The existing security architecture was preserved:

- Dynamic RLS through `USERPRINCIPALNAME()`.
- Security mapping table disconnected from the analytical relationships.
- Fixed identity connection using the Fabric workspace identity.
- Item-level Read access for restricted report consumers.
- No workspace-level roles granted to the restricted test accounts.
- No direct Lakehouse access granted to restricted consumers.

The Network account's direct Lakehouse and SQL analytics endpoint access attempts were denied in the earlier security tests.

## Supporting Evidence

| Evidence | Repository path |
|---|---|
| Pre-publication validation | `validation/evidence/reciprocal_rls_prepublication_validation.txt` |
| Post-publication validation | `validation/evidence/reciprocal_rls_publication_results.txt` |
| Semantic model regression query | `validation/dax/16_sec15_reciprocal_rls_regression.dax` |
| Role assignment | `images/rls_reciprocal_role_assignment.png` |
| Network account validation | `images/rls_reciprocal_network_actual_user.png` |
| Software account validation | `images/rls_reciprocal_software_actual_user.png` |
| Unmapped account validation | `images/rls_reciprocal_unmapped_actual_user.png` |
| Lakehouse access denial | `images/rls_network_lakehouse_access_denied.png` |
| SQL endpoint access denial | `images/rls_network_sql_endpoint_access_denied.png` |

## Limitations

- Reciprocal isolation was validated using two mapped team accounts and one unmapped account.
- The built-in Test as role functionality remained unavailable due to an SSO-related error. Actual-account testing was used instead.
- The root cause of the Test as role error was not confirmed.
- Direct API access and external SQL client access were not independently tested.
- Production-wide role assignments and additional teams remain outside the tested PoC scope.
- Public evidence screenshots have been sanitized to protect private environment information.

## Scheduled Regression

The updated transformation notebook was successfully validated and published through manual execution on December 12, 2026.

The scheduled regression run on December 13, 2026, at 06:00 ET remains pending. This follow-up will confirm that automated execution preserves both authorized security mappings.

The scheduled regression result will be recorded in `docs/05-acceptance-log.md`.

## Conclusion

SEC-15: **PASS within the tested scope.**

The implementation demonstrated reciprocal row-level isolation between two independently mapped team leads, preserved administrator access, and maintained default-deny behavior for an unmapped user.

AC-05 remains PASS within the tested PoC scope. Scheduled regression verification remains an open close-out activity.
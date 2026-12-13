
# ============================================================
# RPT-01: FINAL REPORT KPI VALIDATION
# ============================================================
# Purpose:
#   Independently validate Power BI report results using
#   the published Delta fact table and PySpark.
#
# Reporting period:
#   January 1, 2026 to December 12, 2026 (inclusive).
#
# Filter context:
#   All teams and all priorities.
#
# Acceptance criterion:
#   AC-07: Final report validation.
#
# This cell is read-only.
# No Delta tables are modified.
# ============================================================

from pyspark.sql import functions as F


# ------------------------------------------------------------
# 1. LOAD PUBLISHED FACT TABLE
# ------------------------------------------------------------

report_fact = spark.table("fact_incident")

start_date_key = 20260101
end_date_key = 20261212


# ------------------------------------------------------------
# 2. VALIDATE OPEN INCIDENTS
# ------------------------------------------------------------
# Open incidents represent the current snapshot.
# The reporting date range must not affect this metric.

open_incidents = report_fact.filter(
    F.col("is_open") == True
).count()


# ------------------------------------------------------------
# 3. VALIDATE INCIDENTS CREATED
# ------------------------------------------------------------
# Apply the selected period to the opening date.
# Exclude incidents that are not KPI-eligible.

created_incidents = report_fact.filter(

    (F.col("is_kpi_eligible") == True)

    & F.col("opened_date_key").between(
        start_date_key,
        end_date_key
    )

).count()


# ------------------------------------------------------------
# 4. VALIDATE MTTR
# ------------------------------------------------------------
# Apply the selected period to the resolution date,
# not the opening date.

resolved_period = report_fact.filter(

    (F.col("is_resolved") == True)

    & F.col("resolved_date_key").between(
        start_date_key,
        end_date_key
    )

)

resolved_count = resolved_period.count()

mttr_hours = resolved_period.agg(

    F.avg("resolution_hours").alias("mttr")

).first()["mttr"]


# ------------------------------------------------------------
# 5. VALIDATE SLA BREACH PERCENTAGE
# ------------------------------------------------------------
# Use resolution dates for both the numerator and
# denominator of the SLA breach calculation.

sla_period = report_fact.filter(

    F.col("resolved_date_key").between(
        start_date_key,
        end_date_key
    )

)

sla_eligible = sla_period.filter(

    F.col("is_sla_eligible") == True

).count()

sla_breached = sla_period.filter(

    (F.col("is_sla_eligible") == True)

    & (F.col("is_sla_breached") == True)

).count()

sla_breach_pct = (

    sla_breached / sla_eligible * 100

    if sla_eligible > 0

    else None

)


# ------------------------------------------------------------
# 6. PRINT INDEPENDENT RESULTS
# ------------------------------------------------------------

print("=" * 65)
print("RPT-01: FINAL REPORT KPI VALIDATION")
print("=" * 65)

print("Reporting period      : 2026-01-01 to 2026-12-12")
print("Team filter           : All")
print("Priority filter       : All")

print("-" * 65)

print("Total fact records    :", report_fact.count())
print("Open incidents        :", open_incidents)
print("Incidents created     :", created_incidents)
print("Resolved incidents    :", resolved_count)

print(
    "MTTR hours            :",
    round(mttr_hours, 2)
    if mttr_hours is not None else None
)

print("SLA eligible incidents:", sla_eligible)
print("SLA breached incidents:", sla_breached)

print(
    "SLA breach percentage :",
    round(sla_breach_pct, 2)
    if sla_breach_pct is not None else None
)

print("=" * 65)


# ------------------------------------------------------------
# 7. COMPARE SPARK WITH POWER BI
# ------------------------------------------------------------
# Power BI values were recorded from the final report.
# Compare using the same displayed decimal precision.

validation_results = [

    (
        "Open Incidents",
        40.0,
        float(open_incidents)
    ),

    (
        "Incidents Created",
        47.0,
        float(created_incidents)
    ),

    (
        "MTTR (hours)",
        2099.5,
        round(float(mttr_hours), 1)
        if mttr_hours is not None else None
    ),

    (
        "SLA Breach %",
        100.0,
        round(sla_breach_pct, 2)
        if sla_breach_pct is not None else None
    )

]

validation_rows = [

    (
        metric,
        power_bi_value,
        spark_value,
        "PASS" if power_bi_value == spark_value else "FAIL"
    )

    for metric, power_bi_value, spark_value
    in validation_results

]

report_validation = spark.createDataFrame(

    validation_rows,

    """
    metric STRING,
    power_bi_value DOUBLE,
    spark_value DOUBLE,
    status STRING
    """

)

display(report_validation)


# ------------------------------------------------------------
# 8. FINAL ACCEPTANCE CHECK
# ------------------------------------------------------------

failed_checks = report_validation.filter(

    F.col("status") == "FAIL"

).count()

passed_checks = len(validation_rows) - failed_checks

print("=" * 65)
print("FINAL VALIDATION SUMMARY")
print("=" * 65)

print("Total KPI checks:", len(validation_rows))
print("Passed checks   :", passed_checks)
print("Failed checks   :", failed_checks)

assert failed_checks == 0, (
    "RPT-01 failed: Power BI and Spark results do not match."
)

print("RPT-01: PASS")

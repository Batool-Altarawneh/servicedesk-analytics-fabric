# Scheduled Pipeline Performance Investigation

**Investigation date:** December 12, 2026

**Pipeline:** pl_servicedesk_daily

**Execution reviewed:** December 9, 2026

**Run kind:** Scheduled

**Acceptance criterion:** AC-06

**Acceptance status:** PASS

## Observed Performance

The scheduled pipeline execution completed successfully in 14 minutes and 18 seconds, compared with approximately two minutes for a previously observed manual execution.

| Metric | Observed duration |
|---|---:|
| Total pipeline duration | 14m 18s |
| Copy_Incidents | 2m 03s |
| Copy_IncidentCount | 22s |
| Run_nb_transform activity | 12m 11s |
| Notebook execution | 2m 06s |
| Spark application duration | 1m 48s |
| Spark queued duration | 0s |
| Spark running duration | 1m 48s |

The copy activities execute in parallel; their durations should not be added together when calculating the pipeline critical path.

## Root Cause Investigation

Spark monitoring confirmed that the application was submitted on December 9, 2026, at 06:12:39 AM.

The notebook activity accounted for approximately 85.2% of the overall pipeline duration.

However, the reported notebook execution duration was only 2 minutes and 6 seconds.

The difference between the notebook activity duration and the reported notebook execution duration was 10 minutes and 5 seconds.

No Spark application queueing was recorded.

The available monitoring evidence does not conclusively establish whether the additional duration was caused by session initialization, cluster provisioning, orchestration overhead, or another platform-level factor.

The root cause remains unconfirmed.

## Resource Configuration

- Fabric Runtime 2.0
- Spark 4.1
- Delta 4.2
- Driver: 8 vCores and 56 GB memory
- Executor: 8 vCores and 56 GB memory
- Dynamic executor allocation enabled
- Configured executor range: 1–9

The resource configuration may be larger than necessary for the current 67-record demonstration dataset. However, actual resource utilization and capacity consumption would need to be measured before recommending configuration changes.

## Business Impact

The pipeline started at 06:00:22 AM and completed at 06:14:40 AM Eastern Time.

The execution completed 1 hour, 45 minutes, and 20 seconds before the required 08:00 AM deadline.

The observed performance difference does not constitute an acceptance failure.

## Recommendations

1. Collect activity-level and Spark-level durations across multiple scheduled executions.
2. Investigate pre-submission latency using available session and orchestration telemetry.
3. Review actual Spark resource utilization and capacity consumption before adjusting compute settings.
4. Evaluate startup and orchestration optimization options if repeated measurements demonstrate a material business impact.

## Implementation Decision

No pipeline or Spark configuration changes were made as part of this investigation.

The current implementation meets the PoC data availability requirement.

Further performance optimization is deferred until sufficient monitoring evidence is available.

**AC-06 remains PASS.**
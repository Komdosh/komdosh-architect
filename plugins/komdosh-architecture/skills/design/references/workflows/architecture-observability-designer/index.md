# Observability and incident response

Choose a user-visible failure. Explain how an operator would detect, isolate and recover from it even if individual services still report healthy.

- Map [journeys and dependencies](observability-context-inventory.md) to [indicators and objectives](sli-slo-health-designer.md). Specify the eligible population, success condition, time window and treatment of missing data.
- Pick [signals](telemetry-signal-planner.md), [safe logs](logging-diagnostics-planner.md), [trace links](tracing-correlation-planner.md) and [error categories](error-taxonomy-diagnostics-designer.md) that distinguish causes. Follow retries, queues and background jobs across process boundaries.
- Connect [alerts and dashboards](dashboard-alert-planner.md) to [response actions](incident-runbook-support-planner.md), escalation and a recovery check. Justify thresholds by user impact.
- Define [retention, access, cardinality and cost controls](telemetry-governance-retention-planner.md). Use a [signal flow diagram](observability-diagrammer.md) for complex paths. [Check](observability-review-gate.md) that every important signal supports a decision.

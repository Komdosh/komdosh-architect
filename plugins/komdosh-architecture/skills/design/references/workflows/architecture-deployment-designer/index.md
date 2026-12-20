# Deployment and recovery

Map a user operation to the processes, state and external dependencies that must survive a release or failure. Separate the proposed topology from live evidence. Stay at design level.

- Identify [constraints](deployment-context-inventory.md), [deployment units](runtime-topology-designer.md) and [environments](environment-strategy-planner.md). Check tenant isolation, residency, failure domains and promotion rules.
- Trace [network crossings](network-boundary-designer.md) and [state placement](stateful-dependency-placement-planner.md). Name owners for connectivity, backup, restoration and failover.
- Size [scaling units](scaling-capacity-planner.md) for degraded capacity, startup time, quotas and cost. Identify dependencies scaling cannot protect.
- Define [rollout order](rollout-release-planner.md) and abort signals, including mixed versions. Compare [recovery objectives](reliability-dr-planner.md) with measured restore time and data loss in a drill. A backup alone proves neither.
- Cover [configuration, secrets and operations](config-secrets-operations-planner.md). Use a [topology diagram](deployment-diagrammer.md) if helpful. [Review](deployment-review-gate.md) the affected paths and identify any unverified recovery claim.

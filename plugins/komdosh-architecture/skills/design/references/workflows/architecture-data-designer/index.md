# Data ownership and change

Trace a write from the actor to its authoritative owner, derived copies and consumers. Show who can correct a mistake and how long readers can see stale data. Open only the relevant topics.

- Identify [writer authority](data-ownership-bounder.md) and [data boundaries](data-boundary-modeler.md). For multiple writers, require a conflict rule and a way to verify convergence.
- Follow [flows](data-flow-mapper.md) into [projections and caches](read-model-projection-planner.md). Define freshness, rebuild and degraded behavior.
- Carry [privacy, retention and deletion](lifecycle-retention-privacy-planner.md) through replicas, exports and recovery.
- Plan [migration and backfill](migration-backfill-planner.md) around concurrent updates, reconciliation and a cutover with explicit rollback limits or forward recovery. Check [data contracts](data-contract-designer.md) against existing consumers.
- Use an [ownership or flow diagram](data-diagrammer.md) for ambiguous handoffs. [Review](data-review-gate.md) the decisions in scope before proposing physical storage details.

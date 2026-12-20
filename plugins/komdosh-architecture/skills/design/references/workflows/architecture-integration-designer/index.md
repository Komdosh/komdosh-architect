# Integration contracts

Start with the promise a consumer relies on and the observable result if a call times out after the provider commits. Follow the relevant paths only.

- Identify [owners and consumers](integration-surface-inventory.md). Compare [API semantics](api-contract-strategist.md) and [interaction styles](interaction-style-decider.md) against latency, consistency and failure isolation.
- For [events and webhooks](event-webhook-designer.md), trace commit, acknowledgement, redelivery and replay. For [batches and files](batch-file-integration-planner.md), define partial success, reruns and reconciliation.
- Establish [retry and idempotency rules](resilience-idempotency-planner.md) across every side effect. Bound attempts and time spent retrying.
- Check [evolution](versioning-evolution-planner.md) in both directions during rollout and rollback. Cover [access, diagnostics and recovery ownership](integration-security-support-planner.md).
- Use a [sequence or flow diagram](integration-diagrammer.md) for ambiguous handoffs. [Review](integration-review-gate.md) compatibility and failure scenarios before recommending a contract.

# Services, components and modules

Compare a module inside the current deployable with a separate service. Split only if ownership, isolation, release cadence or scaling benefits justify distributed failures and operational cost.

- Define [candidates](service-candidate-modeler.md) and [responsibilities](responsibility-boundary-designer.md). Name authoritative state, lifecycle authority, excluded responsibilities and support owner.
- Map [contracts and collaboration](contract-collaboration-designer.md). Identify [atomic rules](consistency-transaction-bounder.md) and the owner of each cross-boundary process, including partial failure and compensation.
- Check [dependency direction](dependency-rule-planner.md) and where [adapters](adapter-anti-corruption-planner.md) protect domain language. Surface shared storage and synchronous call chains that undermine isolation.
- Use a [component or collaboration diagram](service-diagrammer.md) where helpful. [Review](service-review-gate.md) the recommendation against requirements and name the evidence that would reverse it.

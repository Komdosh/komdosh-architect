# Scope and system boundaries

Name the system of interest and the outcome it owns. For a broad request, separate distinct areas and state which interfaces connect them. Mark unknown ownership before assuming a boundary.

- [Frame the scope](scope-focus-framer.md), adjacent responsibilities and exclusions. Identify [actors](actor-role-mapper.md), including operators and automated jobs.
- Map [external systems](external-system-landscape.md) and the direction, trust level and ownership of each important exchange.
- Trace [use cases and exceptions](use-case-exception-mapper.md). Identify who retries, compensates or intervenes when an external system fails.
- Use a [context diagram](context-landscape-diagrammer.md) if it helps. [Check](scope-review-gate.md) the boundary against migration, legacy coexistence and policy constraints before decomposing the system.

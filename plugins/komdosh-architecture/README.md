# Komdosh Architecture

Use [the design skill](skills/komdosh-design/SKILL.md) to make a decision before writing code or to check whether an existing system still matches its design. Give Codex a question, a constraint that matters and the evidence it can inspect.

```text
$komdosh-architecture:komdosh-design
We need to split billing from orders without interrupting checkout.
Compare two ownership models for payment state. Draw the failure path
for each and identify which contracts must stay compatible. Design only.
```

Ask for a recommendation, the strongest alternative and the evidence that would change the decision. For a review, ask for the gap between the agreed design and the code, its impact and a way to verify it.

## Explore the 14 workflows

- [Domain boundaries](skills/komdosh-design/references/workflows/architecture-domain-modeler/index.md) and [service contracts](skills/komdosh-design/references/workflows/architecture-service-designer/index.md) help decide who owns an operation.
- [Data consistency](skills/komdosh-design/references/workflows/architecture-data-designer/index.md) and [integration design](skills/komdosh-design/references/workflows/architecture-integration-designer/index.md) cover failures across services.
- [All workflows](skills/komdosh-design/references/workflows/README.md) include diagrams, capacity estimates and operational readiness.

Architecture works independently. A design request leaves implementation and delivery for a separate task.

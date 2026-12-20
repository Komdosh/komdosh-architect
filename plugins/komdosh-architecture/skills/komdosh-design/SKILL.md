---
name: komdosh-design
description: Design or review software architecture covering requirements, service and data boundaries, contracts, diagrams, reliability, observability and ADRs. Use for architecture work independent of implementation and delivery.
---

# Architecture decisions

Start with the decision or review requested. Check accepted constraints against code, contracts and runtime evidence at identified revisions. When sources disagree, name the drift and its consequence. Keep review-only work read-only.

Select the reference that resolves the question. For deeper work, use the [detailed architecture workflows](references/workflows/README.md) and open only the relevant steps. This skill designs and reviews; it does not start implementation, create tracker items or deploy.

| Question | Reference |
| --- | --- |
| Who acts, what changes, and which invariants must hold? | [Requirements and domain](references/foundations.md) |
| Who owns state, contracts and compatibility? | [Structure and data](references/structure-data.md) |
| Which failure or capacity constraint changes the design? | [Runtime qualities](references/runtime-quality.md) |
| Where do trust and access boundaries affect the decision? | [Security and risk](references/security-risk.md) |
| Which decisions apply and what differs in the code? | [Decisions and review](references/decisions-review.md) |
| Which interactions should a diagram explain? | [Diagrams](references/diagrams.md) |

Return the recommended design or concrete review findings, the evidence and any material alternative or unresolved owner decision. For implementation handoff, identify affected work items, contract order, compatibility period and observable acceptance checks. When changing a durable contract or stored data, state how existing consumers keep working during rollout and whether rollback restores the original behavior and data. For an implementation run, the main chat tracks technical acceptance. Record owner decisions separately when the project requires them.

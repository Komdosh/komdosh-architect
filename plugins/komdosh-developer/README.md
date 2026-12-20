# Komdosh Developer

An optional set of implementation and review standards. The skill routes to the relevant checks without replacing the project's conventions, the architecture plugin, an orchestrator or a release approval process.

## Where the standards came from

Adapted from [Komdosh Claude Developer at 411fe47](https://github.com/Komdosh/komdosh-claude-developer/tree/411fe475de610a1bcf060d5ff210a36df388429a), MIT, Copyright 2026 Andrey Tabakov. The repository license applies.

| Source area | Retained |
| --- | --- |
| Pre-edit impact and module-boundary checks | Direct and indirect dependencies, independent rollout and generated artifacts |
| Schema compatibility and event consumers | Published baselines, compatibility direction, durable effects, idempotency and recovery |
| Migration immutability, plan review and rollback playbooks | Applied migration history, reviewed changes, staged data evolution and honest reversibility |
| Testing, manual QA and observability | Deterministic regression checks, stable scenario IDs, revision-bound proof and useful production signals |
| Environment promotion and release readiness | Immutable artifact promotion, live verification and coordinated flags |
| Secrets hygiene, data protection and error review | Minimum access, redacted reports and defensive verification |

Not carried over: runtime integrations, hooks, tool allowlists, model names, language conventions, framework defaults, mandatory directories, fixed impact thresholds, or treating a merged migration as evidence that it ran.

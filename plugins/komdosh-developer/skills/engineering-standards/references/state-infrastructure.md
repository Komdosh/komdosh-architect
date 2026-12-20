# Persistent state and managed infrastructure

## Migrations and backfills

Check the environments where the artifact could have executed. A merge is not proof a migration ran, and a missing local record is not proof it never ran. Preserve applied or already distributed migrations unless the project has a controlled repair procedure with deployment evidence; normally add a corrective migration.

For mixed versions, establish the rollout sequence: expand without breaking old readers, migrate or backfill in bounded chunks, verify convergence and new writes, then enforce or remove in a separate step. Make backfills restartable and document limits, completion evidence and abort thresholds. Review lock time, resource use and recovery on representative data.

Classify each state change as reversible, requiring restore or reconciliation, or forward-fix only. A reverse schema operation does not resurrect deleted values or recover new writes. State what survives rollback and what must be coordinated with configuration and traffic.

## Infrastructure changes

Check the environment and account, authoritative desired state and exact planned revision. Review creates, updates, replacements and deletes, including effects on data, identities and unrelated resources. Stable identity and explicit per-environment boundaries reduce accidental replacement. An add-only plan may still increase privileges, expose a route or incur cost.

Prefer the repository's reviewed change path over manual drift. If apply is separately authorized, apply the exact reviewed plan or equivalent immutable input. Stop if it changes or if there is unapproved replacement of stateful resources, access expansion or destructive work. Verify observed state after reconciliation; a successful apply is not application health.

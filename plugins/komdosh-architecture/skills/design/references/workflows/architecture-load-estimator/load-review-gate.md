# Load Review Gate

## Purpose

Review load estimates before they are used for architecture decisions.
Find fake precision, missing workload drivers, missing bottlenecks, and unclear decision implications.

## Required Inputs

Require:

- load-estimation brief or exact diff
- architecture decision context when available

If only estimates are provided, review internal coherence and state that source alignment was not verified.

## METRIC Review

Use `METRIC`:

| Check | Question |
|-------|----------|
| `M` Metrics | Are multiple relevant metrics covered, not only RPS? |
| `E` Evidence | Are known facts, assumptions, formulas, and confidence clear? |
| `T` Traffic | Are baseline, peak, burst, fan-out, concurrency, and queues considered where relevant? |
| `R` Resources | Are data growth, storage, network, CPU, memory, IO, workers, and external limits considered where relevant? |
| `I` Implications | Does each important metric support a decision or optimization option? |
| `C` Concision | Is the final brief clear and short enough for architecture review? |

## Blockers

Check only the requested scope. Flag these blockers when applicable.

- inconsistent units, unbounded backlog presented as stable, or precise estimates without assumptions or formulas
- no stated decision context
- missing peak or burst estimate for user-facing systems
- missing storage/data growth estimate for data-heavy systems
- missing external dependency rate or limit for integration-heavy systems
- bottleneck risks ignored
- no validation or observability plan
- estimates too verbose or unclear to support a decision
- benchmark certainty claimed without measured evidence

Report evidence and impact for each finding. Limit any clean verdict to verified scope.

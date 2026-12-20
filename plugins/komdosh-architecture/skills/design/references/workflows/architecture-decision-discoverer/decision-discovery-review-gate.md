# Decision Discovery Review Gate

## Purpose

Review decision discovery before architecture work uses the result.
Find missing source coverage, unclear ADR status, hidden assumptions, weak drift checks, and accidental ADR authoring.

## Required Inputs

Require:

- decision-context brief or exact diff
- searched source list
- current architecture task when available

If only a brief is provided, review internal coherence and state that source alignment was not verified.

## DECIDE Review

Use `DECIDE`:

| Check | Question |
|-------|----------|
| `D` Discovery | Were relevant authorized sources checked and gaps disclosed? |
| `E` Evidence | Are ADRs, notes, paths, tools, statuses, and confidence levels clear? |
| `C` Constraints | Are accepted decisions, consequences, rejected alternatives, and revisit triggers extracted? |
| `I` Inference control | Are confirmed facts separated from assumptions, memory-derived context, and inferred implications? |
| `D` Drift | Are conflicts between current work and existing decisions called out? |
| `E` Exclusion | Is ADR writing, updating, approving, or superseding kept out of scope? |

## Blockers

Check only the requested scope. Flag these blockers when applicable.

- an available in-scope source was overlooked or a material gap is hidden
- ADR status is missing when it affects constraints
- memory-derived or inferred context is presented as confirmed ADR fact
- accepted decision is ignored or contradicted
- rejected alternative is recommended as if new
- current design drift is hidden
- future ADR need is turned into ADR text
- plugin writes, edits, approves, supersedes, renames, or deletes ADRs
- temporary notes are treated as official decision records

Report evidence and impact for each finding. Limit any clean verdict to verified scope.

# Risk Review Gate

## Purpose

Review the risk evaluation before architecture work moves forward.
Find generic risks, missing evidence, weak prioritization, vague mitigations, hidden owner gaps, and accidental redesign.

## Required Inputs

Require:

- risk-evaluation brief or exact diff
- source architecture context when available
- risk register when produced

If only a risk brief is provided, review internal coherence and state that source alignment was not verified.

## RISKED Review

Use `RISKED`:

| Check | Question |
|-------|----------|
| `R` Relevant | Are risks specific to the architecture and source evidence? |
| `I` Impact | Are likelihood, impact, urgency, confidence, and blast radius clear? |
| `S` Signals | Are assumptions and validation signals defined? |
| `K` Known owner | Does each important risk have owner, trigger, mitigation, fallback, or escalation? |
| `E` Execution readiness | Is go/no-go guidance clear and actionable? |
| `D` Discipline | Does the output evaluate risk without redesigning or over-planning? |

## Blockers

Check only the requested scope. Flag these blockers when applicable.

- risks are generic and not tied to architecture evidence
- critical risk area is missing from scope without explanation
- priorities lack evidence
- accepted risk lacks explicit owner approval or rationale
- high-priority risk has no mitigation, validation, fallback, or escalation path
- assumption risk is hidden as a fact
- readiness conflicts with the risk register or relies on unverified prerequisites
- output rewrites the architecture instead of evaluating risk
- output becomes a project plan instead of a risk evaluation

Report evidence and impact for each finding. Limit any clean verdict to verified scope.

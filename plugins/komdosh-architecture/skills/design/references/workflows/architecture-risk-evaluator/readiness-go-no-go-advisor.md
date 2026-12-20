# Readiness Go No Go Advisor

## Purpose

Summarize whether the architecture is ready to move forward.
Readiness advice should be clear about conditions, blockers, and accepted risk.

## Required Inputs

Require:

- prioritized risks
- mitigation and validation plan
- current implementation or architecture decision point

## Readiness Levels

Use:

- `Go` requires verified prerequisites and evidence of any required risk acceptance. Assigning an owner or scheduling a test is insufficient.
- `Conditional go` names the limited work that can proceed safely, the conditions, owners and checks before the next step.
- `No-go` applies when a blocker or missing essential evidence prevents safe progress.
- `Needs decision` identifies an unresolved choice for an authorized owner. Keep the affected step pending.

## Output

Return:

| Area | Readiness | Reason | Condition/blocker | Owner |
|------|-----------|--------|-------------------|-------|

Then provide:

- overall readiness recommendation
- go/no-go conditions
- blockers
- risks accepted for now
- validation required before or during implementation
- escalation needs

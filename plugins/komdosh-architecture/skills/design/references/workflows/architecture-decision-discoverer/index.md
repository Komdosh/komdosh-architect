# Existing decisions and drift

Find constraints relevant to the question. Discovery is read-only. Distinguish accepted intent from observed behavior at a specific revision.

- Start with [evidence in scope](decision-source-finder.md) and [each record’s status](adr-reader-summarizer.md). Follow supersession links. Keep unsupported recollections separate from verified sources.
- [Extract constraints](decision-constraint-extractor.md), rejected alternatives and revisit triggers. [Compare implementation](decision-drift-detector.md) against active decisions and explain the impact of drift.
- Flag [choices needing a future ADR](future-adr-question-planner.md). Keep [working notes](temporary-decision-note-builder.md) temporary and in the response during read-only work.
- Provide a [short brief](decision-context-brief-builder.md) or [source map](decision-source-map-diagrammer.md) when useful. [Check coverage](decision-discovery-review-gate.md) and name inaccessible evidence. Ask only if the missing record would change the decision.

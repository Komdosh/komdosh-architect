# Domain language and invariants

Start with a [bounded scope](../architecture-scope-bounder/index.md) and a concrete business scenario. Show how a conflicting command or delayed event could violate a rule before proposing any service split.

- Resolve [overloaded terms](domain-language-mapper.md) and classify [concepts and relationships](concept-relationship-modeler.md). Distinguish identity over time from replaceable values and changing policies.
- Trace [transitions](lifecycle-state-modeler.md), guards, reversal and recovery authority. For each [invariant](rule-invariant-cataloger.md), identify enforcement and whether delayed consistency is acceptable.
- Describe [capabilities, commands, queries and events](capability-command-event-modeler.md) in business terms. Label ownership candidates and expose ambiguity that would change the model.
- Use a [lifecycle or concept diagram](domain-diagrammer.md) if helpful. [Check](domain-review-gate.md) the model against examples and exceptions before moving to technical design.

# Change impact

Before changing a public interface, shared data format, configuration key, or operational behavior, identify who depends on it and which revision is authoritative.

- Inventory direct callers, implementations and tests, then indirect references: runtime registration, string-based lookup, generated clients, build inputs, deployment configuration and independently released consumers. Search results are evidence of matches, not proof that no external consumers exist.
- Check what is actually observable across the boundary: values, errors, side effects, timing assumptions and defaults. An additive field or optional parameter is not automatically compatible with strict readers, older binaries or a changed default.
- Prefer the smallest coherent change. Update callers together where they ship as one unit. For independent rollout, keep the old and new behavior compatible until consumers migrate; agree on removal evidence. Record the decision only when it changes a durable contract or the project requires it.
- Treat generated output as derived from a declared source. Change the source and verify the project's generator or consistency check rather than patching generated output by hand.
- If a material consumer or deployment order is unknown, name the gap and constrain the proposed change. Do not estimate risk from a fixed number of search matches.

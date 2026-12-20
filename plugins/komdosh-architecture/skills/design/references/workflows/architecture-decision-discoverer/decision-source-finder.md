# Decision Source Finder

## Purpose

Find where decisions are stored.
Stay within the authorized project and topic. Record material gaps when a source is unavailable.

## Required Inputs

Require at least one of:

- current repo or path
- architecture task or topic
- related repo, system, service, domain, or context name
- MCP/RAG/memory source available in the session

## Search Order

Start with user-provided sources and the owning repository. Follow references to related repositories or retrieval tools only when needed and in scope. Use prior summaries as leads and confirm decisions in the original records. Avoid including private excerpts in responses.

Look for:

- `adr`, `ADR`, `decision`, `decisions`, `architecture-decision`, `records`
- accepted, superseded, proposed, rejected, and draft decisions
- decision notes embedded in roadmaps, design docs, README files, and planning docs

## Output

Return:

| Source | Location/tool | Match reason | Confidence | Access result |
|--------|---------------|--------------|------------|---------------|

Then list:

- sources searched
- sources not available
- likely ADR locations
- source confidence
- next reading targets

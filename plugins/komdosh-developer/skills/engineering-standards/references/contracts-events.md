# Contracts and delivery semantics

## Contract evolution

Use the last contract actually published or deployed and identify supported consumers, not just the previous local file. Verify old reader with new output and new reader with old output wherever versions can coexist. Include wire or binary compatibility if consumers depend on it. Prefer the repository's authoritative checker and representative fixtures; a structural diff alone is not proof of runtime compatibility.

Keep public errors stable and actionable without exposing internals. For breaking changes, use a supported transition path, identify owners and migration order, and retire the old path only after the agreed evidence or support window. Preserve the observed compatibility mode and coverage in the report.

## Async processing

- Define delivery, ordering and concurrency guarantees rather than assuming them. For retryable delivery, use a stable business or event identity and durable deduplication at the same consistency boundary as the effect. Do not claim exactly-once behavior across independent systems from an in-memory check or a transport guarantee.
- Advance acknowledgement or the consumer checkpoint only after the required durable effect or durable handoff is committed. Where multiple effects cannot be made atomic, choose a reliable handoff or a recoverable workflow; state what a crash can leave behind.
- Separate a transient dependency failure, a permanently invalid message and an uncertain outcome. Bound retries, make terminal failures visible, and do not replay uncertain calls blindly. Retain safe correlation data for authorized investigation.
- Verify duplicate delivery, concurrent processing, restart around the commit/ack boundary, exhausted retries, and recovery or replay. Test ordering only where it is promised.

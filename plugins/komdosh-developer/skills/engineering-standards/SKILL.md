---
name: engineering-standards
description: Apply stack-neutral engineering standards when implementing or reviewing changes that affect callers, contracts, persistent data, async processing, acceptance evidence, or releases. Use for concrete changes, not for technology selection or orchestration.
---

# Engineering standards

Use the repository's existing conventions and tools. Start from the intended outcome, the affected boundary, and evidence from the checked-out revision. Do not prescribe a language, runtime, service layout, testing tool, or delivery platform. Match the depth of the review to the risk; a private mechanical fix does not need a release review.

Choose only the relevant checks:

| Change | Reference |
| --- | --- |
| Public symbol, configuration, integration, or runtime dependency | [Change impact](references/change-impact.md) |
| Public API, event schema, exported package, or async processing | [Contracts and delivery semantics](references/contracts-events.md) |
| Migration, backfill, persistent state, or managed infrastructure | [State and infrastructure](references/state-infrastructure.md) |
| Regression, end-to-end acceptance, or production diagnostics | [Verification and observability](references/verification.md) |
| Promotion, deprecation, or rollback readiness | [Release safety](references/release.md) |
| Credentials, private data, or sensitive diagnostics | [Data protection](references/data-protection.md) |

Use this skill on its own or within an existing implementation workflow. It does not delegate, fetch credentials, or authorize external changes. Keep review-only requests read-only. Report the material risks or outcome, checks actually run with their scope, and anything not verified. Do not report a release or acceptance as complete based on a plan or successful build.

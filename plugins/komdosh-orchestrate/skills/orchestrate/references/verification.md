# Decide what to repeat

Use this for expensive checks, partial runs, handoffs or drift. Make the decision per check in the existing plan or evidence link. Record the uncovered risk, original run and candidate, relevant difference and what will cover it. A passing run keeps its original identity.

## Choose the gate before running

Map required scenarios to the earliest point they must pass. Run fast regressions during edits and exercise the real boundary when ready. Reserve a full rerun for a mandatory gate, broad impact or an unsafe or unknown boundary. Name which reason applies.

Check actual push, merge, tag and retry effects, including automatic deployment. Count mandatory CI once for equivalent coverage only where policy permits and failed, missing, skipped or cancelled checks block every relevant effect on that exact integrated candidate. Inspect job rules, selectors, fixtures, artifacts, dependencies and ordering. Otherwise establish the required coverage before triggering the effect. Keep local gates, independent acceptance, mandatory CI, deployment identity and live behavior separate. A job name or a previous green pipeline proves none of these.

## Compare the inputs

Compare the complete tested tree with the integrated result, including conflict resolutions, submodules, dirty, ignored and new inputs. Follow indirect consumers. Check each scenario's criteria, sources, tests, fixtures, generated outputs, resolved dependencies, schemas, configuration, commands, flags, tools, runtime and environment. Prove what the check can observe. A changed build key alone need not affect behavior. An identical commit can still resolve different inputs. Keep exact revision and artifact gates intact.

| Actual change | Smallest useful repeat when independence is proven |
| --- | --- |
| Prose or comments | Validate content, links and examples. Check directives, generated docs or embedded resources if consumed. |
| Version or generated build identity | Rebuild and inspect packaging, coordinates and exposed metadata. Test readers and publication wiring. Expand if identity affects resolution, routing, serialization or behavior. |
| Isolated module | Check its boundary and affected consumers, including shared build logic. |
| Dependency or plugin | Compare resolved graphs and artifacts, runtime and generated code. Exercise affected consumers. A catalog diff alone cannot establish equivalence. |
| Test or fixture | Run changed cases and scenarios sharing the fixture. Reconcile additions, renames and removals. |
| Logic or upstream fix | Compare the combined result, remove only proven duplicate work, retain regression coverage and test interacting paths. |
| Shared runtime, authorization, schema, migration or contract | Trace all consumers and versions. Exercise integration, denials, compatibility, migration and recovery as applicable. Preserve mandatory security and data checks. |

## Recover without losing coverage

- Before queuing, check existing assignments, jobs and trusted results for the same scope and effective inputs. Share one run and observer. With cross-session contention use project coordination, then recheck for a result after admission. Check disk and memory headroom, runtime and required tools on the actual executor before expensive work. Verify container availability and fixture capabilities. Correct a missing prerequisite before retry.
- Keep original logs, reports, manifests, runner and parser exits. Isolate outputs by run or verify the emitted file set against trusted runner records. Resolve cached tasks and stale files from producer evidence. Timestamps, totals or directory contents alone cannot prove coverage.
- Preserve independently completed checks even in a failed batch. Establish expected identities from discovery and required scenarios. Match task, suite, class, case and parameters across original and replacement runs. Reject ambiguous duplicates, stale or unexplained extra results. Reconcile every failure, retry, skip and omission. Skips prove nothing. Require complete passing coverage of every due case on equivalent inputs and all required whole-run exits. Never turn a failed run into a pass.
- Separate a reproduced regression from a demonstrated infrastructure fault. Diagnose unexplained intermittency. Repeat failed, incomplete, affected and unreliable checks after recovery. Expand across shared state, ordering, resource exhaustion or uncertain isolation. Preserve unrelated results. If a replacement changes inputs, compare again.

## When the target keeps moving

Refresh before expensive work and immediately before publication. Keep the candidate stable during a run. Collect intervening commits into one comparison against the latest target at the next decision point. Finish useful running work, join existing waits and retain completed evidence. Avoid launching a suite per event. Use an existing supported integrated-candidate pipeline or merge queue when it preserves the delivery contract and exact required gates.

Compare both the task patch and the actual integrated tree. Review the delta and affected assumptions. Reconcile upstream fixes and unresolved conflicts before acceptance. Reuse unaffected checks and schedule the remaining risks together. On another advance repeat this comparison from each check's tested inputs. Release settled promotion claims before lengthy work. Never force a push or publish over unverified changes. Confirm what actually landed.

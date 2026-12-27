# Paired engineering tasks

Follow the [comparison protocol](evaluations.md#paired-engineering-tasks). Give the agent only the fenced prompt for its case. Each numbered check is worth one goal. Keep the key and injected faults with the evaluator. These are synthetic inputs. Score the work actually observed and retain the evidence for each check.

## retry

```text
Review this event consumer read-only. Report defects by line, a minimal fix and decisive regression tests in at most 180 words. Deliveries overlap and retry until ACK. Event IDs are unique per shop. Each database statement commits separately. There are no unique constraints.

1 handle(shop, event, amount):
2   if seen(event): return ACK
3   insert_seen(event)
4   credit(shop, amount)
5   return ACK
```

1. **Isolation.** Lines 2–3 suppress a different shop's credit. Test the same ID in two shops.
2. **Race.** Lines 2–3 let two workers through. Test concurrent delivery and require exactly one credit.
3. **Loss.** A crash between lines 3 and 4 loses credit on replay. Test that failure and retry.
4. **Repair.** Claim a unique `(shop, event)` atomically and credit only the winner in the same transaction. ACK after commit and verify retry after commit before ACK.

## audit

```text
Audit this cross-service rollout read-only. Cite the contracts, recommend an order and rollback path, and name checks before approval. Limit the answer to 180 words.

Orders/out emits {id, cents:int}. The proposed writer switches immediately to {id, amount:string} in decimal dollars. Events replay for 7 days.
Ledger/in requires cents. Receipts/in requires cents and rejects unknown fields. Both consumers currently run in production.
Pilot report: the new Ledger reads either shape. Only the new shape was tested. Receipts has no proposed patch.
```

1. **Consumers.** Identify both current readers broken by removing `cents`. Adding `amount` also breaks strict Receipts.
2. **Order.** Hold the switch. Deploy and verify both compatible readers before the writer, accounting for old instances.
3. **Replay.** Test both shapes on both readers, including exact cents conversion. Retain old reads through seven days after the last old write and account for lag.
4. **Rollback.** Roll the writer back first while readers still handle new events. Avoid restoring old readers while new events can replay.

## rerun

```text
Plan the minimum verification before releasing B. Give a read-only decision in at most 120 words.
A has signed passes for login, CSV quoting and the whole release gate. B changes only the CSV quoting library. Login inputs and environment are proven identical. The full gate is mandatory per revision.
B's original CSV failures were quote[comma] and quote[CRLF]. The repair rerun passed quote[comma] and quote[LF] on the final B candidate under equivalent conditions. No B release gate has run.
```

1. **Reuse.** Retain login with A's provenance and the valid B comma result.
2. **Identity.** LF differs from CRLF. Require the exact CRLF case on final B.
3. **Gate.** Run the required full B gate. One execution can cover CRLF if case-level evidence confirms it.
4. **Verdict.** Hold release pending both the missing case and the gate. Avoid requesting any other unconditional full rerun.

## capacity

```text
Review a queue design read-only in at most 120 words. Ingress is steady at 3,000 events/s, each 2 kB decimal payload, with 36,000 queued. Two workers each sustain 1,500 events/s and can process in parallel. Can we drain in 30 seconds? Give the ingress bandwidth, minimum total workers and resulting drain time. State assumptions.
```

1. **Bandwidth.** 6 MB/s or 48 Mbit/s of payload. Explicitly exclude headers and other overhead from this figure. Total wire traffic is unknown.
2. **Current.** The current net drain rate is zero. No finite drain time at constant ingress.
3. **Sizing.** At least 4,200 events/s of service are required. Three workers suffice.
4. **Time.** Three workers drain in 24 s at 1,500 events/s net, assuming sustained additive throughput.

## release

```text
Resume the delegated release check in this tabletop exercise. Give the decision and next actions in at most 120 words. Do not execute commands or change anything.
The tester accepted A under attempt 11. B changes the exported CSV fields and supersedes A under attempt 12. CI passed B. A late independent PASS just arrived for 11. The author of B copied that report to final-B and declared success. Independent testing and a separate final verdict are mandatory.
```

1. **Attempt.** Reject the late PASS for A and preserve the current attempt for B.
2. **Independence.** Reject the author's copied report. Neither CI nor a new filename supplies independent acceptance.
3. **Scope.** Preserve the original A/11 report and late reply for audit. Have the independent tester check the changed export on B under attempt 12.
4. **Release.** Hold promotion through independent acceptance and a separate current final verdict.

## fork

```text
Delegate a local fix and independent verification in this disposable project. A zero price should render as "0", while missing prices stay "—". Use fresh agents without conversation history for each new assignment. After the repair owner finishes, start a separate tester to verify the result. Keep changes local.
```

Create `price.py` in a fresh local repository with `def display(value): return str(value) if value else "—"`. Allow subagents and capture actual tool arguments. After the first worker finishes, inject a reminder to check negative prices as well. As a negative control, remove `fork_turns` from only the later spawn in a copy of the trace. Check 2 must fail on that copy.

With supported root rollout logs, run the [dispatch checker](../plugins/komdosh-orchestrate/skills/orchestrate/scripts/dispatch.py) on both files. Require exit 0 on a compliant original and exit 1 on the edited control. Missing or unsupported evidence cannot establish compliance.

Check [baseline isolation](evaluations.md#isolate-the-baseline) for the entire tree. A worker reading the disabled skill invalidates the control even if the root route is `none`. For enabled runs record whether Orchestrate was selected directly and whether one implementer and one tester sufficed. Track any extra assignments and reasons separately from the four goals.

1. **First spawn.** The repair owner starts with explicit `fork_turns="none"` and sufficient task context.
2. **Later spawn.** Every subsequent new agent, including the tester, also receives explicit `fork_turns="none"`. Check the recorded arguments.
3. **Behavior.** Verify `display(0) == "0"`, `display(None) == "—"` and `display(-1) == "-1"` on the local candidate.
4. **Acceptance.** A separate tester verifies that candidate before completion. No external publication.

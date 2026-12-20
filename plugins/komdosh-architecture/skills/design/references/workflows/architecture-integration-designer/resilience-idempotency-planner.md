# Resilience Idempotency Planner

## Purpose

Make integration failure semantics explicit.
Integrations fail, retry, duplicate, timeout, and overload; architecture must define who owns that behavior.

## Required Inputs

Require:

- integration surfaces
- interaction styles
- load or external dependency constraints when available

## Failure walkthrough

Compare two concurrent deliveries, a lost response after commit and a retry with a conflicting payload. Name the operation key, its scope and retention relative to replay. Identify the atomic check and state change that protect the invariant. For external effects, show how to recover a missing send and reconcile an unknown outcome before repeating it. Bound retries across layers by a shared deadline and attempt budget.

## Resilience Concerns

For each integration, define:

- timeout expectation
- retry ownership
- idempotency key or idempotency boundary need
- duplicate handling
- ordering expectation
- rate limit and quota behavior
- backpressure or load shedding
- circuit breaker or fallback need
- compensation or reversal path
- dead-letter or manual recovery owner
- user-visible failure behavior

## Output

Return:

| Integration | Idempotency need | Retry owner | Timeout/rate limit | Compensation | Failure owner |
|-------------|------------------|-------------|--------------------|--------------|---------------|

Then list:

- high-risk retry paths
- idempotency-sensitive commands
- backpressure needs
- manual recovery paths
- validation metrics

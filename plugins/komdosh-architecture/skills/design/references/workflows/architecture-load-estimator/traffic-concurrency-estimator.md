# Traffic Concurrency Estimator

## Purpose

Convert workload scenarios into traffic and concurrency numbers.
These estimates help architects reason about interaction style, scaling pressure, queues, and latency budgets.

## Required Inputs

Require:

- workload scenarios
- key user actions, commands, queries, events, or jobs
- latency or service-time assumptions when concurrency is estimated

## Estimation Rules

Use simple formulas when useful:

- `average RPS = requests per day / 86,400`
- `peak RPS = average RPS * peak factor`
- `downstream calls/s = actions/s * downstream calls per action`, including retries
- `mean in flight = throughput/s * mean time in system (s)` for a stable flow at the same boundary
- `next backlog = max(0, backlog + (arrivals/s - service capacity/s) * seconds)` for steady rates, no drops and sufficient queue space
- `drain seconds = backlog / (service capacity/s - arrivals/s)` only for positive spare capacity

At 120 arrivals/s and 100 completions/s, a minute adds 1,200 queued items. The queue cannot drain under that load. If arrivals fall to 80/s, those items drain in 60 seconds at the same capacity. For bounded queues account for rejected or deferred work. Use ranges for uncertain inputs and measure peak concurrency separately from the mean.

## Metrics To Cover

- requests per second and per minute
- commands per second
- queries per second
- event publication and consumption rates
- background job rates
- external dependency call rates
- fan-out per user action
- peak concurrency
- queue arrival and service rate
- backlog and drain time
- p95/p99 latency pressure

## Output

Return:

| Flow | Baseline | Peak | Burst | Formula | Decision impact |
|------|----------|------|-------|---------|-----------------|

Then list:

- highest fan-out flows
- concurrency-sensitive flows
- queue/backlog risks
- latency budget risks
- assumptions and validation metrics

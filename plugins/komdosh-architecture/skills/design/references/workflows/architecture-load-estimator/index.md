# Load and capacity

State the decision a number could change. Separate measured values, assumptions and estimates. Include units, ranges, confidence and a way to validate the limiting assumption. Ask for missing inputs if even a range would be arbitrary.

- Define [normal, peak, burst and recovery scenarios](workload-scenario-profiler.md) including retries, background jobs and skew.
- Estimate [throughput, concurrency and queue growth](traffic-concurrency-estimator.md), [storage and bandwidth](data-volume-growth-estimator.md) or [resource limits](resource-capacity-estimator.md) as needed. Keep time windows and units consistent.
- Identify the [first saturation point](bottleneck-saturation-analyzer.md) and compare [optimizations](optimization-decision-advisor.md) against cost, latency, correctness and operational complexity.
- Give a [decision brief](load-decision-brief.md) with an optional [load path diagram](load-diagrammer.md). [Check](load-review-gate.md) the estimate against observed data when available. Reserve benchmark claims for measurements.

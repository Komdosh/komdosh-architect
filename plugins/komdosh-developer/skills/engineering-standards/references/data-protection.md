# Data protection

Scope access to the intended identity, data and environment. Verify authorization at the enforcement boundary, including denial for a valid identity outside its scope. Do not infer safety from a disabled UI option.

Read the minimum needed. Use synthetic fixtures for tests and omit tokens, raw identifiers and sensitive payloads from evidence. Check normal and failure paths: error responses, logs, traces, metrics, generated artifacts and test fixtures. Preserve diagnostic usefulness with bounded, non-sensitive correlation rather than logging the full request.

Keep secrets out of source, generated artifacts and reports. Refer to the project's managed secret mechanism; do not read secret values merely to prove configuration. If an exposure is discovered, report the location and impact without reproducing the value, and follow the authorized incident procedure for revocation, rotation and affected copies. Do not weaken existing protections to make a check pass.

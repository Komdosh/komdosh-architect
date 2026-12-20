# Release safety

- Tie acceptance to a specific immutable artifact and verified revision. Where the release path permits it, promote the tested artifact instead of rebuilding for a higher environment. Review environment-specific configuration, permissions, schema and flags separately.
- Verify the live running artifact, readiness and a representative scenario; distinguish built, published, staged, deployed and accepted. For libraries, assess supported consumers, public API and package artifact rather than claiming a service rollout.
- Increase rollout gates with blast radius. State prerequisites, staged exposure, stop thresholds and ownership. Do not bypass a failing gate just to release. Verify flags in both states if both must be supported, and confirm the intended state in the target environment.
- Write the rollback decision before release: trigger, operator, known-good artifact, flags and configuration that must move with it, data compatibility and checks after reversal. If rollback cannot preserve accepted writes, name the constraint and choose the approved restore, reconciliation or forward-fix path before proceeding.

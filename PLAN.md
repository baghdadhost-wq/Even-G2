# Phase 1 hardware acceptance
1. Establish immutable source inventory, reference memory boundaries and native Cortex-M55 execution.
2. Identify actual silicon/temple topology; reconcile both pinned Blackwall board inventories, no firmware-dependent shortcuts.
3. Implement NVM/boot ROM/reset/interrupts/clocks, real reserved and alias behavior.
4. Implement GPU/display, two-temple link and BLE; sensors/touch/audio; battery and power timing.
5. Boot exact lawful stock firmware from real reset on single board; compare native input/output, faults, timing and resources against physical glasses.
6. Same board, exact other compatible firmware; interrupted virtual update, reset, recovery/stock restoration, negative controls. Independent physical comparison required.
Phase 2: modified OS, gated until all phase 1 milestones verified. No physical installation from CI.

## Executable milestone graph
`milestones.json` is the detailed 19-stage acceptance dependency graph. Run `python3 milestones.py` to validate ordering, recorded evidence and the unchanged synthetic board fingerprint. H01-H13 are hardware stages; O01-O06 are replacement-system stages. Reference-only scoped tests are not physical qualification. Review `task-state.json` and `HANDOFF.md` for legacy checkpoints. Never advance a milestone merely because its prerequisites pass: the actual acceptance evidence is required. Work on independent eligible hardware investigations may proceed without waiting on an unrelated blocked investigation, but a dependent milestone cannot advance early. No installable release is allowed under the current gate.

## Cross-stage execution
See RESUME.md and work-queue.json for 14 independent hardware research tracks, dependencies and physical blockers. CI cross-stage.yml runs scoped regressions concurrently; milestone acceptance remains ordered. The queue is the planning checkpoint, parallel-work.json the scoped implementation evidence, milestones.json the release gate.

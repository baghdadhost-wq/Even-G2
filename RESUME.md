# Resume Even-G2 development

Only write to baghdadhost-wq/Even-G2. Faceclaw-Extended, G2-Virtual-Lab and G2-Development-Hub are strictly read-only sources.

1. Read AGENTS.md, work-queue.json, parallel-work.json, milestones.json, task-state.json, HANDOFF.md and hardware/contract.json at current main; inspect actual HEAD and recent GitHub Actions jobs/logs. Do not trust a pending or stale checkpoint as passing.
2. Run python3 work_queue.py and python3 milestones.py. The first lists independently eligible research/isolated tasks, the second enforces sequential hardware acceptance. Select several ready tracks with disjoint changes; allocate an isolated scope and avoid conflicting writes.
3. Work from the last verified evidence, not from conversation memory. If a lane is blocked, document its exact missing evidence and continue other eligible lanes. Read supporting repositories only; pin source revisions, do not modify them.
4. Before pushing code, record candidate scope, affected files, pending CI and actual blockers. Update HANDOFF.md and work-queue.json; keep the prior proven checkpoint and failures. After CI finishes, record exact commit/run/job, positive and negative results, limitations, and next step in parallel-work.json and work-queue.json. No fake success or physical parity from synthetic tests.
5. Serialize common-board integration and run joint regression. Keep original firmware and resources unchanged; no skipped boot checks or automatic successful device replies. No replacement OS until H13 physical qualification. Never flash from CI.

Latest reviewed code: c5dad0e21789cd3c02525fc9c6a389ba140b2210. Reference regression 145/145 passed. Reconcile integration run 47539046077 (MSPI IRQ/reset, paired UART, stock boundaries) and other pending CI in work-queue.json. Physical parity and OS remain blocked.

```text
Resume Even-G2 from RESUME.md and current main. Review actual CI and logs, reconcile checkpoints, execute multiple independent ready hardware tracks, test and commit only in baghdadhost-wq/Even-G2. Keep supporting repos read-only and hardware specifications unchanged. Preserve scoped evidence and blockers; no OS work before H13.
```

Latest batch: GPU command-list, DSI and IOM DMA reference models verified in host CI; follow their next steps in work-queue.json. Continue independent tracks.

Latest batch: three TCM/errata/BLE host reference lanes passed; inspect pending native alias and joint run status in work-queue.json. Continue the next tasks, not the previously completed reference checks.

Native alias and foundation succeeded. Pending batch: MPU native permission tests, MRAM HAL request constraints, UART config fields. Reconcile current CI before advancing.

Latest batch: STIMER capture and IOM reference verified; reconcile native GPU descriptor and remaining CI, then proceed with next work in queue.

Previous GPU descriptor and foundation passed. NOR and memory power reference tests passed. Check outstanding native MPU XN and other jobs in work-queue.json before promotion.

Latest batch: NOR commands, MPU privilege, DSI configuration. See exact per-lane evidence and outstanding runs in work-queue.json. No physical parity or OS work.

Integration priority: check native MSPI/NOR and stock-boundary diagnostic CI, then extend actual guest-visible controller behavior and resolve stock blockers without guesses. See work-queue.json.

Prior integrated MSPI and exact-stock boundaries passed. New batch MSPI IRQ/reset and paired native UART pending CI; verify actual jobs and preserve blockers.

Paired UART passed. MSPI IRQ link failure corrected with separate exact-size vector linker; check new CI before marking IRQ/reset verified.

IRQ/reset corrected and verified in 47539193612. Next pending MSPI DMA P2M integration; verify actual CI. GPU shader behavior and stock blockers unresolved.

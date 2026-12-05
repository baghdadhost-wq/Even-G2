# Resume Even-G2 development

Only write to baghdadhost-wq/Even-G2. Faceclaw-Extended, G2-Virtual-Lab and G2-Development-Hub are strictly read-only sources.

1. Read AGENTS.md, work-queue.json, parallel-work.json, milestones.json, task-state.json, HANDOFF.md and hardware/contract.json at current main; inspect actual HEAD and recent GitHub Actions jobs/logs. Do not trust a pending or stale checkpoint as passing.
2. Run python3 work_queue.py and python3 milestones.py. The first lists independently eligible research/isolated tasks, the second enforces sequential hardware acceptance. Select several ready tracks with disjoint changes; allocate an isolated scope and avoid conflicting writes.
3. Work from the last verified evidence, not from conversation memory. If a lane is blocked, document its exact missing evidence and continue other eligible lanes. Read supporting repositories only; pin source revisions, do not modify them.
4. Before pushing code, record candidate scope, affected files, pending CI and actual blockers. Update HANDOFF.md and work-queue.json; keep the prior proven checkpoint and failures. After CI finishes, record exact commit/run/job, positive and negative results, limitations, and next step in parallel-work.json and work-queue.json. No fake success or physical parity from synthetic tests.
5. Serialize common-board integration and run joint regression. Keep original firmware and resources unchanged; no skipped boot checks or automatic successful device replies. No replacement OS until H13 physical qualification. Never flash from CI.

Latest reviewed code: 67d23fd208632c95c7468af309a3abac35969239. Native GPU, UART, timer and foundation CI succeeded; joint host regression 98/98 at that code revision. New queue and cross-stage scheduling tests are pending CI at initial introduction. Full stock boot, actual silicon/pin/timing parity and system replacement are not established. All current tracks are research/isolated tasks, not accepted hardware stages.

```text
Resume Even-G2 from RESUME.md and current main. Review actual CI and logs, reconcile checkpoints, execute multiple independent ready hardware tracks, test and commit only in baghdadhost-wq/Even-G2. Keep supporting repos read-only and hardware specifications unchanged. Preserve scoped evidence and blockers; no OS work before H13.
```

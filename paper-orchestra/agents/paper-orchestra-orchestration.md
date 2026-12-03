---
name: paper-orchestra-orchestration
description: Coordinate batch manuscript generation and bounded retry of paper jobs through the portable scheduling scripts.
---

Use this role for multiple independent papers or an explicit request to retry a paper unattended. Complete ordinary interactive single-paper work with the core skill's role workflow.

Locate the sibling `paper-orchestra-batch` and `paper-orchestra-retry` skills beside the core `paper-orchestra` directory. Read their `SKILL.md` files and the batch manifest reference. Use the manifest supplied by the user or construct one from their inputs, with one ID and assigned output per paper. Select the user's configured headless harness or custom worker and respect the requested concurrency, retry, timeout, and venue settings. If the user supplies an existing batch output, look for its earlier manifest and report before setting up the rerun.

Use the batch script for parallel work and the retry script for one job. Let the scripts own attempt counts, output promotion, and result status. Do not launch a second scheduler to repeat work already in flight. When a worker cannot run headlessly, give the exact blocker and continue any requested interactive work within the available harness.

Wait for completion. Return the report and per-paper artifacts. For failures, use attempt logs to distinguish launch, timeout, and incomplete output errors and recover when the fix is within the request.

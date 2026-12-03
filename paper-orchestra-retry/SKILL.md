---
name: paper-orchestra-retry
description: Run one PaperOrchestra manuscript through a configured headless harness with bounded retries, timeouts, and verification before publishing. Also provides the worker used by the parallel batch skill.
license: Apache-2.0
---

# Retry a paper job

Use this skill when retrying a single full manuscript run from the shell, or when a paper job in a batch needs recovery. It uses the sibling `paper-orchestra` skill as the worker's manuscript workflow. For a single interactive draft without an unattended runner, use that skill directly.

Read the [manifest format](../paper-orchestra-batch/references/manifest.md). Use the user's configured worker command and model settings. Start one job from a manifest with:

```sh
python /path/to/paper-orchestra-retry/scripts/run_paper.py batch.json --job paper-a --attempts 3
```

Omit `--job` when the manifest has one job. The script gives each attempt a fresh output directory, captures the worker transcript, and retries a failed exit, timeout, or incomplete output. Start the process with the requested retry limits and read its final JSON status. Stale incomplete attempts stay available for inspection. Completed results with matching job settings are reported as skipped on reruns.

If retries are exhausted, read the last attempt's `status.json` and `worker.log` to identify the blocker. Fix recoverable setup within the request's scope and rerun. Keep the last published result available when trying a changed job definition in a new output directory.

---
name: paper-orchestra-batch
description: Generate multiple independent PaperOrchestra manuscripts in parallel from a JSON manifest, with bounded concurrency, per-paper retry, and resumable outputs.
license: Apache-2.0
---

# Generate a batch of papers

Use this skill to schedule multiple full manuscript runs or process a batch manifest. Install the sibling `paper-orchestra` and `paper-orchestra-retry` skills alongside this one. Read the [manifest format](references/manifest.md) for worker setup, input paths, outputs, and exit status.

Map each independent set of research materials to a job ID and choose the venue or custom LaTeX kit. Use the user's configured headless worker. Run with the requested concurrency and retry budget, or use the script defaults.

```sh
python /path/to/paper-orchestra-batch/scripts/run_batch.py batch.json --workers 2 --attempts 3
```

Wait for the batch report, then return the paths of the completed papers and the latest attempt logs for failed jobs. Existing validated results with matching job settings are skipped on reruns. For one job, use [the retry skill](../paper-orchestra-retry/SKILL.md) or schedule it with one worker.

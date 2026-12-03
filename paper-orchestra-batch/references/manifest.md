# Batch manifest

The same JSON manifest is accepted by the batch and single-job commands.

```json
{
  "worker": ["codex", "exec", "--sandbox", "workspace-write", "{request}"],
  "workspace": ".",
  "output_dir": "./paper_batch",
  "jobs": [
    {"id": "paper-a", "materials": "./research/a", "venue": "cvpr2025"},
    {
      "id": "paper-b",
      "materials": "./research/b",
      "template": "./venue-kit",
      "instructions": "Generate editable figures. Use a literature cutoff of 2025-03.",
      "require_pdf": false
    }
  ]
}
```

- Paths resolve relative to the manifest. `workspace` is the worker's starting directory and defaults to the manifest directory. Set it to the project root when the manifest lives elsewhere. The worker needs access to the core skill, inputs, and assigned output directory.
- `worker` is an argv array run directly. Include a single, separate `{request}` argument for the paper task text, or `{request_file}` if a wrapper accepts the path to a Markdown request. A worker must wait for the manuscript to finish and return its exit status.
- Each `id` is unique and starts with a letter or digit. IDs use up to 64 letters, digits, hyphens, or underscores. `materials` can be a directory or a single consolidated materials file. Omit the venue for the neutral `article` kit, choose `cvpr2025` or `iclr2025`, or specify a custom `template` directory with `template.tex` and `guidelines.md`.
- `instructions` is optional and can request figure generation, a literature cutoff, or other per-paper choices. `require_pdf` defaults to true. Set it to false when the requested deliverable is LaTeX source and run notes.

For Claude Code use `["claude", "-p", "{request}"]`. For Antigravity CLI use `["agy", "-p", "{request}"]`. For Codex outside a Git checkout add `"--skip-git-repo-check"` before `"{request}"` if needed. Configure credentials, model selection, and headless file and command permissions with the chosen harness. A custom harness can use any executable with the same worker contract. For generated figures, make the drawio-skill visible to the worker or set `PAPER_ORCHESTRA_DRAWIO_SKILL` to its installed directory.

## Results and recovery

The scheduler starts at most `--workers` jobs at a time. `--attempts` limits tries per job per invocation and defaults to three. `--timeout` limits seconds per attempt and defaults to 7200. `--retry-delay` defaults to two seconds.

An attempt lives under `output_dir/<id>/attempt-*/` and contains `request.md`, `worker.log`, and the attempt's `status.json`. A successful worker exits zero and produces nonempty `latex_writeup/paper.tex` and `run-notes.md` in its assigned output directory, plus a PDF when required. Generated plots or diagrams listed in the figure manifest must have their editable source files. The runner then publishes the attempt output at `output_dir/<id>/paper/`. A failed attempt leaves any partial work in its own directory.

The batch command prints the path of its `batch-*.json` report and returns 1 if papers failed, 2 for invalid configuration, and 130 if interrupted. Rerunning the same manifest against the same output directory skips matching completed papers. Use a new job ID or output directory when replacing research files in place or otherwise changing the job inputs. If an earlier published directory is damaged, its failure status identifies the conflict so it can be inspected before recovery.

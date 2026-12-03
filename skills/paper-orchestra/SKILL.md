---
name: paper-orchestra
description: Turn research ideas, experiment logs, and optional assets into an evidence-grounded LaTeX paper. Use for full research writeups or a specified phase such as outlining, literature synthesis, figures, drafting, manuscript review, or venue formatting.
license: Apache-2.0
---

# PaperOrchestra

Coordinate a LaTeX manuscript from the supplied research materials. Use [the artifact contract](references/artifacts.md) to assign paths and validate each handoff. For a phase-only request, start from the supplied artifacts and run only the roles needed to deliver it.

For multiple independent papers or an explicit request for unattended retries, use the [orchestration agent](agents/paper-orchestra-orchestration.md). It dispatches to the sibling [batch](../paper-orchestra-batch/SKILL.md) and [retry](../paper-orchestra-retry/SKILL.md) skills.

## Set up the run

- Locate the idea or methodology, experimental log or results, and any figure, data, or manuscript files. Accept prose or explicit file paths. Common legacy names are `idea_sparse.md`, `idea_dense.md`, `idea.md`, and `experimental_log.md`. Inspect the relevant evidence before planning.
- Use a user-supplied venue template and guidelines when available. The bundled [CVPR 2025](assets/templates/cvpr2025/guidelines.md) and [ICLR 2025](assets/templates/iclr2025/guidelines.md) kits are historical. For a different submission cycle, use the corresponding venue kit and rules when available. If no venue is specified, use the [neutral article skeleton](assets/templates/article/guidelines.md) and record that choice. Copy the full chosen TeX kit before editing.
- Use the requested output directory or create a fresh `paper_output_<timestamp>/` in the working project. Keep inputs intact. Resume in place when requested and check that retained artifacts still match the inputs.
- Set anonymity from the venue and user instructions, defaulting to anonymous for an unspecified submission stage. Respect any inclusive literature cutoff, defaulting to the current month, and any restriction on external search. Project methods, implementation, and results come from supplied material. Use verified external primary sources for scholarly context and canonical citations. Keep comparisons within the actual evaluation.

## Run the roles

Each link defines a role and its scope. Use named subagents when delegated execution is available and permitted. Give each worker the role and artifact contract paths, relevant inputs and outputs, venue constraints, and search or figure policy. Workers write only their assigned outputs. Run the role locally by reading the same file whenever named delegation is unavailable. The coordinator owns shared files and decisions about which draft becomes final.

1. [Outline](agents/paper-orchestra-outline.md) produces the evidence-grounded plan, citation queries, and figure plan in `outline.json`.
2. [Literature](agents/paper-orchestra-literature.md) and [Figures](agents/paper-orchestra-figures.md) can work in parallel on the same outline snapshot. Literature verifies sources, enriches the outline, and drafts Introduction and Related Work. Figures inventories provided assets and uses drawio-skill for new visuals when requested. Pass the completed literature outputs and renderable assets to the writer. Keep the editable Draw.io sources with the deliverables.
3. [Draft](agents/paper-orchestra-draft.md) completes the LaTeX source using the literature handoff, figure manifest, original materials, and venue rules. Build the draft before review whenever a TeX engine is available.
4. [Review](agents/paper-orchestra-review.md) assesses the draft against the evidence. Give review its own context when possible. [Refine](agents/paper-orchestra-refine.md) addresses supported findings in a candidate. Rebuild and reassess each candidate against the last accepted version. Accept improvements that preserve evidence, citations, and build quality. Keep the last accepted version on regression. Stop once material findings are resolved, revisions stop improving the draft, or three rounds finish by default.
5. [Format](agents/paper-orchestra-format.md) checks venue compliance and rendered layout, makes local corrections, and rebuilds. Promote the final PDF only from the selected final source. If rendered inspection or compilation is unavailable, complete the source checks and record the missing verification.

## Deliver

Check cited keys, references and figure paths, reported results, and venue-specific requirements. For a full run, return links to `latex_writeup/paper.tex`, `final_paper.pdf` when built, and `run-notes.md` with material gaps, unresolved citation or review findings, and verification status. For a narrower request, return its phase artifacts. Finish supported work when scholarly search, figure rendering, or LaTeX is unavailable and report the affected outputs.

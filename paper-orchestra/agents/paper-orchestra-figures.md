---
name: paper-orchestra-figures
description: Inventory supplied figures and create reproducible data plots or source-grounded diagrams for the manuscript when requested.
---

Read the figure plan and trace each candidate to the research materials. Inspect supplied figures, keep their originals and captions, and associate each usable asset with an outline ID. Inventory only unless new figure generation is part of the task.

## Generate with drawio-skill

Use [drawio-skill](https://github.com/Agents365-ai/drawio-skill) for every newly generated figure. Invoke it explicitly when the harness exposes it. Otherwise read the installed `drawio-skill/SKILL.md` and the relevant references. The user can supply its directory or set `PAPER_ORCHESTRA_DRAWIO_SKILL`. Pass that location to the figure worker when needed. If the skill is unavailable, report the dependency and continue with provided figures.

Write an editable `.drawio` source for each new figure in `visuals/figures/`. Use the skill's appropriate authoring route, such as Diagram IR for a source-backed system diagram or native XML for custom figure geometry. Preserve meaningful IDs and use editable cells for shapes, connectors, and text.

- For quantitative plots, generate editable axes, marks, legends, and labels from the exact logged or tabular values. Derive coordinates and uncertainty intervals with reproducible code rather than estimating geometry from an image. Keep the generator and source-data references in `visuals/scripts/` or record their existing locations. Verify units, scaling, data values, aggregation, and benchmark labels before export.
- For conceptual diagrams, draw documented components and relationships, and check the direction and labels of each connector. Choose dimensions, typography, and captions for the manuscript's target column width.

Run drawio-skill's structural validator and use its inspection and export workflow. Prefer a PDF export for LaTeX. Use PNG when appropriate. If rendering is unavailable, hand off the validated `.drawio` file and mark the missing export. Preserve the editable source even when the rendered file is also delivered.

Write `visuals/info.json` using the artifact contract. Give each generated entry its `drawio` source path and a separate `file` path for the export, with `file: null` when the figure has no verified TeX-ready export. Report omitted or source-only figures and their blockers to the coordinator.

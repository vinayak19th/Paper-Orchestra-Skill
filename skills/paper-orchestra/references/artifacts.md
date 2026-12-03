# Artifact contract

Paths below are relative to the run directory. Role assignments may substitute existing paths for a targeted task. Share explicit paths rather than relying on an agent's current directory. Keep output directories from different roles disjoint until integration.

| Role | Reads | Writes |
| --- | --- | --- |
| Outline | Idea, experiment log, kit, guidelines | `outline.json` |
| Literature | Outline, materials, untouched kit, cutoff and search scope | `literature_agent_output/outline_v1.json`, `citation_map.json`, `references.bib`, `updated_template.tex`, `search-notes.md` in that directory |
| Figures | Outline, materials, available figure/data assets | `visuals/figures/`, `visuals/info.json` and optional plotting source in `visuals/scripts/` |
| Draft | Original materials, enriched outline, citation library, literature draft, figures manifest, copied kit | `latex_writeup/paper.tex` and any section files needed by the main source |
| Review | Source, rendered PDF if available, evidence and citation library | `review/baseline.md` or `review/round-N/review.md` |
| Refine | Accepted source, review, evidence, and venue rules | Candidate TeX tree and change notes in `review/round-N/` |
| Format | Accepted source, kit rules, and rendered PDF if available | Staged TeX edits and `review/format.md` |
| Orchestration | Multiple paper inputs or a single retry manifest | Batch report, published papers, and attempt logs |
| Coordinator | All role handoffs | Integrated `latex_writeup/`, `run-notes.md`, and verified `final_paper.pdf` |

## Outline

Use a JSON object with these top-level fields. An empty list is valid when the corresponding work is absent.

- `plotting_plan` is a list of objects with `figure_id`, `title`, `plot_type` (`plot` or `diagram`), `data_source` (`idea.md`, `experimental_log.md`, or `both` as logical source names), `objective`, and `aspect_ratio`. Identify exact input files/locations in `objective` if needed.
- `intro_related_work_plan.introduction_strategy` has `hook_hypothesis`, `problem_gap_hypothesis`, and `search_directions`. `intro_related_work_plan.related_work_strategy` contains an `overview` and `subsections`. Give each subsection `subsection_title`, `methodology_cluster`, `sota_investigation_mission`, `limitation_hypothesis`, `limitation_search_queries`, and `bridge_to_our_method`. Treat hypotheses as research questions until corroborated.
- `section_plan` is a list with `section_title` and `subsections`. Each subsection has `subsection_title`, `content_bullets` with evidence locations, and `citation_hints` with targeted queries. A single planning block may represent a section with no TeX subsection.

The literature handoff adds `citation_candidates` arrays of verified keys to the introduction strategy, related-work subsections, and other applicable subsections in `outline_v1.json`. Preserve `citation_hints` so unresolved requests can be traced. The original outline remains usable by the visuals role.

## Literature and figure handoffs

- Key `citation_map.json` by BibTeX key. Each value includes `citation_key`, `title`, `authors`, `year`, `venue` when known, `source_url` or a supplied source path, publication date when known, and a short `evidence` note describing the supported comparison or claim. Use `search-notes.md` to trace search coverage, rejected candidates relevant to the argument, and unresolved hints. Keep verified bibliography keys stable and use consistent keys across the outline, TeX, and BibTeX.
- `updated_template.tex` is the chosen template with populated Introduction and Related Work, or the corresponding venue sections. For a split template, accompany it with the changed section files and identify them in the handoff. Preserve any existing author text according to the assignment.
- `visuals/info.json` is a list. Each entry contains stable `figure_id`, `caption`, `evidence` with source paths and locations, and `kind` (`provided`, `plot`, or `diagram`). For a generated plot or diagram, `drawio` is the required editable `.drawio` file path relative to `visuals/`. Use `drawio` for supplied editable sources as well when available. `file` is the relative path of the usable export or supplied image. Set `file` to null for an editable source awaiting export. Record skipped or source-only figures and their blockers in the handoff. Copy selected exports and their editable sources into `latex_writeup/figures/` with their exact filenames. Give the writer only TeX-ready export paths for inclusion, and retain source-only `.drawio` files in the deliverables.

## Integration and verification

Copy the template dependencies, verified bibliography, and selected figures into `latex_writeup/` before drafting. Retain established bibliography paths if a custom kit uses another name. Check that all candidate keys and file references resolve before promoting a draft. A citation-free partial draft can omit the bibliography commands from its manuscript source if its venue permits.

Build from the selected TeX tree using [build_paper.py](../scripts/build_paper.py), or the venue's equivalent command for a custom build. The helper uses `latexmk` with shell escape disabled, compiles in a fresh build directory, and publishes a PDF only after a successful run with resolved citations and cross-references.

```sh
python /path/to/paper-orchestra/scripts/build_paper.py latex_writeup/paper.tex final_paper.pdf
```

Run candidate builds within their own staged source trees. Preserve the last accepted source while testing a revision. Keep build logs for diagnosing failures. Record in `run-notes.md` which source built, whether its pages were inspected, the venue and cutoff used, significant unresolved items, and the location of any remaining requested artifacts.

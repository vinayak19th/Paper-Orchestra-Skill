# PaperOrchestra for agent harnesses

[PaperOrchestra](https://github.com/google-research/paper-orchestra) turns research ideas and experiment logs into LaTeX papers. This port puts the orchestration in one [Agent Skill](skills/paper-orchestra/SKILL.md), with eight [role definitions](skills/paper-orchestra/agents/) that use your harness's model and tools. The core skill contains the manuscript workflow, handoff formats, templates, and a LaTeX build helper. The bundle also includes batch and retry skills and an optional browser launcher.

## Install with npx

From your research project, use Node.js 22.20 or later to install the manuscript, batch, and retry skills. This example targets Claude Code, Codex, and Antigravity. Select the harnesses you use.

```sh
npx skills add MPSLab-ASU/Paper-Orchestra-Skill --skill '*' -a claude-code -a codex -a antigravity -y
```

Use your existing GitHub credentials if the repository requires access. To install from a local checkout, pass its directory to the same command.

```sh
npx skills add /path/to/paper-orchestra-skill --skill '*' -a codex -y
```

Keep the three skills installed together so the batch and retry scripts can find their sibling skills. The core workflow can use its bundled role instructions directly. For native named subagents, run the checkout's installer with `--agents-only` after the project-level npx install. Match the harness argument to the npx targets.

```sh
python /path/to/paper-orchestra-skill/install.py codex --agents-only --project .
```

Use `claude` for Claude Code, `agy` for Antigravity, or `all` if you installed the skills for all three. The checkout also contains the Conda environment files and optional Streamlit app. [Vercel Skills CLI reference](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add)

## Environment

Create and activate the PaperOrchestra Conda environment. The base environment runs the skills, installer, batch scheduler, retries, and Draw.io source validation.

```sh
conda env create -f /path/to/paper-orchestra-skill/environment.yml
conda activate paper-orchestra
```

Add only the components you use. These files extend the same named environment.

| Component | Add to the environment |
| --- | --- |
| PDF build tools and inspection | `conda env update -n paper-orchestra -f /path/to/paper-orchestra-skill/environments/pdf.yml` |
| Automatic layout for large diagrams | `conda env update -n paper-orchestra -f /path/to/paper-orchestra-skill/environments/figures.yml` |
| Optional Streamlit app | `conda env update -n paper-orchestra -f /path/to/paper-orchestra-skill/frontend/environment.yml` |

The PDF layer provides `latexmk` and Poppler. PDF builds use `pdflatex`, `bibtex`, and the venue packages from a full host TeX distribution. You can also use the build tools that came with your existing TeX distribution. [TeX Live](https://tug.org/texlive/)

The Draw.io source workflow uses Python. Native figure export uses Draw.io Desktop for the host platform. Install the harness CLI separately and keep it on PATH in the activated environment. [Draw.io Desktop downloads](https://github.com/jgraph/drawio-desktop/releases)

## Run it

From an agent session with access to the skill and your project, ask the agent to read `/path/to/paper-orchestra-skill/skills/paper-orchestra/SKILL.md` and follow it. This works with any harness that can read the files. A harness with filesystem and command tools can produce the LaTeX files and run the build. Scholarly search, subagents, and figure generation use the tools available in the session.

You can also install the skills and native agent registrations together from a checkout with Python. Run this from the activated environment.

```sh
python /path/to/paper-orchestra-skill/install.py all --project /path/to/research-project
```

Use `claude`, `agy`, or `codex` in place of `all` to install for one harness. The installer copies all three skills and generates the native agent wrappers. Re-running it with identical files is safe. It stops if an existing file differs.

| Harness | Skill directory | Named agents |
| --- | --- | --- |
| Claude Code | `.claude/skills/paper-orchestra/` | `.claude/agents/` |
| Antigravity CLI | `.agents/skills/paper-orchestra/` | `.agents/agents/` |
| Codex | `.agents/skills/paper-orchestra/` | `.codex/agents/` |

See [Claude Code skills and agents](https://code.claude.com/docs/en/skills), [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [Antigravity customizations](https://antigravity.google/docs/customization-discovery/), [Antigravity subagents](https://antigravity.google/docs/subagents?app=cli), [Codex skills](https://learn.chatgpt.com/docs/build-skills), and [Codex subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents) for discovery and tool permissions.

Start a session at the project root and ask for the skill by name. In Claude Code and Antigravity CLI, `/paper-orchestra` invokes it directly. In Codex, use `$paper-orchestra`. Here is a full-run request for any harness.

> Use the paper-orchestra skill to draft an anonymous LaTeX paper from research/idea.md and research/experimental_log.md. Use research/figures/ for existing visuals and the venue kit in research/template/. Save the source and PDF under manuscript/.

For a single phase, name the phase and supply its inputs, for example, ask for the outline or for review of an existing TeX draft against your experiment logs.

## Batch runs and retries

Use the orchestration agent for multiple independent papers or unattended retry. Put the inputs and headless harness command in a [batch manifest](skills/paper-orchestra-batch/references/manifest.md). Run the batch script from a terminal or ask the agent to run it.

```sh
python /path/to/paper-orchestra-skill/skills/paper-orchestra-batch/scripts/run_batch.py batch.json --workers 2 --attempts 3
```

Reruns skip completed papers with matching job settings. For one job, use the [retry skill](skills/paper-orchestra-retry/SKILL.md).

## Editable figures

Generated plots and diagrams use [drawio-skill](https://github.com/Agents365-ai/drawio-skill). Make the skill available to your harness or set `PAPER_ORCHESTRA_DRAWIO_SKILL` to its installed directory. Each new figure has an editable `.drawio` source. With a Draw.io renderer available, it also gets a TeX-ready export. Existing figure assets can be used directly.

## Optional Streamlit interface

The [Streamlit launcher](frontend/README.md) runs the same manuscript worker from a local browser. It has a separate dependency file. Submit research notes and attachments, then download the PDF and source archive.

## Inputs and results

Supply idea or method notes, experiment logs or other result evidence, and optional data, figures, references, or a venue kit. The bundled CVPR 2025 and ICLR 2025 kits are historical. The neutral article template is available for projects without a target venue.

For a full run, the skill writes `latex_writeup/paper.tex`, related source assets, and `run-notes.md` in the output directory. The `final_paper.pdf` build uses `latexmk` and a TeX installation with the venue packages. The skill uses the harness for language-model calls and literature research. It has no separate model SDK or API key requirements.

The port uses harness tools for research and writing and uses staged manuscript review to select revisions. The original benchmark autoraters and SMTP notifications remain available in the upstream repository.

## Attribution

Adapted from [PaperOrchestra by Song, Song, Pfister, and Yoon](https://github.com/google-research/paper-orchestra/tree/290527df7be696e772d2adff1ee257cfe2224bc5). The upstream pipeline is © 2026 Google LLC. The bundled venue kits retain their upstream notices. See the [Apache 2.0 license](skills/paper-orchestra/LICENSE).

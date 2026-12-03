# Optional Streamlit launcher

The local app accepts research notes, experiment logs, and optional figures or data. It submits one manuscript through the same runner as the batch skill. Download the PDF when one was built and a source ZIP with the TeX project and editable figure files.

Create the [base Conda environment](../README.md#environment) first, then add the optional UI packages. Open a shell in your research project before launching so the worker starts in that project's workspace.

```sh
conda env update -n paper-orchestra -f /path/to/paper-orchestra-skill/frontend/environment.yml
conda activate paper-orchestra
export PAPER_ORCHESTRA_WORKER='["codex","exec","--sandbox","workspace-write","{request}"]'
python -m streamlit run /path/to/paper-orchestra-skill/frontend/app.py --server.address 127.0.0.1
```

In PowerShell, set `$env:PAPER_ORCHESTRA_WORKER` instead of using `export`.
The environment variable should contain your configured harness command as a JSON array. The [manifest reference](../skills/paper-orchestra-batch/references/manifest.md) gives equivalents for Claude Code, Antigravity, and custom runners. The launcher's worker uses the selected harness's credentials and local tool permissions. For new figures, make drawio-skill available to that worker and install the Draw.io export tools if you want rendered figures. For a PDF build, use the [PDF Conda layer and a host TeX distribution](../README.md#environment).

Use the **Generate manuscript** form to start a job. Its materials, transcripts, and results are saved in `.paper-orchestra-runs/` under the research project. The app is a local interface to a worker that runs with your account's permissions. For ongoing programmatic runs, use the scripts directly.

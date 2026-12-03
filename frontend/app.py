"""Optional local Streamlit launcher for PaperOrchestra."""

import io
import json
import os
from pathlib import Path, PureWindowsPath
import subprocess
import sys
from tempfile import mkdtemp
import zipfile

import streamlit as st


ROOT = Path(__file__).resolve().parent.parent
BATCH = ROOT / "skills/paper-orchestra-batch/scripts/run_batch.py"
VENUES = {"article": "General article", "cvpr2025": "CVPR 2025", "iclr2025": "ICLR 2025"}
FIGURE_TYPES = {".drawio", ".pdf", ".png", ".jpg", ".jpeg", ".svg"}


def prepare_run(workspace, worker, idea, log, uploads, venue, generate_figures, require_pdf):
    runs = workspace / ".paper-orchestra-runs"
    runs.mkdir(parents=True, exist_ok=True)
    run_dir = Path(mkdtemp(prefix="run-", dir=runs))
    materials = run_dir / "materials"
    materials.mkdir()
    (materials / "idea.md").write_text(idea, encoding="utf-8")
    (materials / "experimental_log.md").write_text(log, encoding="utf-8")
    for upload in uploads:
        name = upload.name
        if name in ("", ".", "..") or PureWindowsPath(name).name != name:
            raise ValueError(f"Invalid attachment filename: {name!r}")
        folder = materials / "figures" if Path(name).suffix.lower() in FIGURE_TYPES else materials
        folder.mkdir(exist_ok=True)
        with (folder / name).open("xb") as attachment:
            attachment.write(upload.getbuffer())
    manifest = {
        "worker": worker,
        "workspace": str(workspace),
        "output_dir": "./results",
        "jobs": [{
            "id": "manuscript",
            "materials": "./materials",
            "venue": venue,
            "instructions": "Generate editable figures with drawio-skill." if generate_figures else "",
            "require_pdf": require_pdf,
        }],
    }
    path = run_dir / "batch.json"
    path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return run_dir, path


def source_archive(paper):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        for root in ("latex_writeup", "visuals"):
            tree = paper / root
            if tree.is_dir() and not tree.is_symlink():
                for file in sorted(tree.rglob("*")):
                    if file.is_file() and not file.is_symlink():
                        archive.write(file, file.relative_to(paper))
        notes = paper / "run-notes.md"
        if notes.is_file() and not notes.is_symlink():
            archive.write(notes, notes.name)
    return buffer.getvalue()


def show_result(run_dir):
    paper = run_dir / "results/manuscript/paper"
    if paper.is_dir():
        st.success("Manuscript ready")
        pdf = paper / "final_paper.pdf"
        if pdf.is_file() and not pdf.is_symlink():
            st.download_button("Download PDF", pdf.read_bytes(), "final_paper.pdf", "application/pdf")
        st.download_button("Download source files", source_archive(paper), "paper-source.zip", "application/zip")
    else:
        st.error("The manuscript job did not complete.")
    st.caption(f"Run files: {run_dir}")
    summary = run_dir / "launcher.log"
    if summary.is_file():
        with st.expander("Run log"):
            st.code(summary.read_text(encoding="utf-8"), language=None)


def main():
    st.set_page_config(page_title="PaperOrchestra")
    st.title("PaperOrchestra")
    workspace = Path.cwd()
    try:
        worker = json.loads(os.environ.get("PAPER_ORCHESTRA_WORKER", "null"))
    except ValueError:
        worker = None
    if not isinstance(worker, list) or not worker:
        st.error("Set PAPER_ORCHESTRA_WORKER to the headless harness command as a JSON array.")
        return
    with st.form("paper"):
        idea = st.text_area("Research idea or methods", height=160)
        experiment = st.text_area("Experiment log", height=160)
        uploads = st.file_uploader("Figures, data, or bibliography", accept_multiple_files=True)
        venue = st.selectbox("LaTeX template", list(VENUES), format_func=VENUES.get)
        generate = st.checkbox("Generate editable Draw.io figures")
        require_pdf = st.checkbox("Require a compiled PDF", value=True)
        submitted = st.form_submit_button("Generate manuscript")

    if submitted:
        if not idea.strip() or not experiment.strip():
            st.error("Enter both the research idea and experiment log.")
        else:
            try:
                run_dir, manifest = prepare_run(
                    workspace, worker, idea, experiment, uploads, venue, generate, require_pdf
                )
                command = [sys.executable, str(BATCH), str(manifest), "--workers", "1"]
                with st.spinner("Generating the manuscript…"), (run_dir / "launcher.log").open("wb") as log:
                    subprocess.run(command, cwd=workspace, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, check=False)
                st.session_state["latest_run"] = run_dir
            except (OSError, ValueError) as error:
                st.error(str(error))

    if "latest_run" in st.session_state:
        show_result(st.session_state["latest_run"])


if __name__ == "__main__":
    main()

"""Run one paper job from a manifest with bounded retries and fresh attempt directories."""

import argparse
from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
from tempfile import mkdtemp
from threading import Event
from time import monotonic


PAPER_SKILL = Path(__file__).resolve().parents[2] / "paper-orchestra"
VENUES = ("article", "cvpr2025", "iclr2025")
REQUEST_TOKENS = ("{request}", "{request_file}")


@dataclass(frozen=True)
class Job:
    id: str
    materials: str
    template: str
    instructions: str
    require_pdf: bool


@dataclass(frozen=True)
class Manifest:
    worker: tuple
    workspace: Path
    output: Path
    jobs: tuple


def path_from(value, base, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be a non-empty path")
    return (base / Path(value).expanduser()).resolve()


def load_manifest(path):
    path = path.resolve()
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError("The manifest must be a JSON object")
    worker = data.get("worker")
    if (
        not isinstance(worker, list)
        or not worker
        or not all(isinstance(arg, str) and arg and "\0" not in arg for arg in worker)
        or worker[0] in REQUEST_TOKENS
        or sum(arg in REQUEST_TOKENS for arg in worker) != 1
    ):
        raise ValueError("worker must be an argv array with one {request} or {request_file} argument")
    workspace = path_from(data.get("workspace", "."), path.parent, "workspace")
    output = path_from(data.get("output_dir", "paper_batch"), path.parent, "output_dir")
    if not workspace.is_dir():
        raise ValueError(f"Workspace does not exist: {workspace}")
    if output.exists() and not output.is_dir():
        raise ValueError(f"Output directory is not a directory: {output}")
    items = data.get("jobs")
    if not isinstance(items, list) or not items:
        raise ValueError("jobs must be a non-empty array")

    jobs = []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Every job must be a JSON object")
        job_id = item.get("id")
        if not isinstance(job_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", job_id):
            raise ValueError(f"Invalid job ID: {job_id!r}")
        if job_id.casefold() in seen:
            raise ValueError(f"Duplicate job ID: {job_id}")
        seen.add(job_id.casefold())
        materials = path_from(item.get("materials"), path.parent, f"{job_id} materials")
        if not materials.exists():
            raise ValueError(f"{job_id} materials do not exist: {materials}")
        if "template" in item:
            if "venue" in item:
                raise ValueError(f"{job_id} must specify at most one of venue or template")
            template = path_from(item["template"], path.parent, f"{job_id} template")
        else:
            venue = item.get("venue", "article")
            if venue not in VENUES:
                raise ValueError(f"{job_id} has an unknown venue: {venue!r}")
            template = PAPER_SKILL / "assets/templates" / venue
        if not all((template / name).is_file() for name in ("template.tex", "guidelines.md")):
            raise ValueError(f"{job_id} kit needs template.tex and guidelines.md: {template}")
        instructions = item.get("instructions", "")
        require_pdf = item.get("require_pdf", True)
        if not isinstance(instructions, str) or not isinstance(require_pdf, bool):
            raise ValueError(f"{job_id} instructions must be text and require_pdf must be a boolean")
        jobs.append(Job(job_id, str(materials), str(template), instructions, require_pdf))
    return Manifest(tuple(worker), workspace, output, tuple(jobs))


def check_figures(directory):
    manifest = directory / "visuals/info.json"
    if not manifest.exists():
        return None
    try:
        figures = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "invalid figure manifest"
    if not isinstance(figures, list) or not all(isinstance(figure, dict) for figure in figures):
        return "invalid figure manifest"
    for figure in figures:
        if figure.get("kind") not in ("plot", "diagram"):
            continue
        identifier = figure.get("figure_id", "unknown")
        source = figure.get("drawio")
        if not isinstance(source, str) or Path(source).suffix.lower() != ".drawio":
            return f"generated figure {identifier} has no .drawio source"
        relative = Path(source)
        if relative.is_absolute() or ".." in relative.parts:
            return f"generated figure {identifier} has an invalid .drawio path"
        path = manifest.parent / relative
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            return f"generated figure {identifier} has a missing or empty .drawio source"
    return None


def check_artifacts(directory, require_pdf):
    if directory.is_symlink() or (directory / "latex_writeup").is_symlink():
        return "manuscript directory is a symlink"
    required = ["latex_writeup/paper.tex", "run-notes.md"]
    if require_pdf:
        required.append("final_paper.pdf")
    for name in required:
        path = directory / name
        if not path.is_file() or path.is_symlink() or not path.stat().st_size:
            return f"missing or empty artifact {name}"
    if require_pdf:
        with (directory / "final_paper.pdf").open("rb") as pdf:
            if pdf.read(5) != b"%PDF-":
                return "final_paper.pdf lacks a PDF header"
    return check_figures(directory)


def check_published(published, job):
    if published.is_symlink():
        return "published directory is a symlink"
    try:
        record = json.loads((published / "job.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return "published directory has no readable job record"
    if record != asdict(job):
        return "published directory belongs to a different job definition"
    return check_artifacts(published, job.require_pdf)


def request_for(job, output):
    pdf = "Build final_paper.pdf." if job.require_pdf else "Deliver the LaTeX source and run notes."
    return (
        f"Use the single-paper workflow in {PAPER_SKILL / 'SKILL.md'}. "
        "Read it directly and complete this paper in this session.\n"
        f"Research materials: {job.materials}\n"
        f"LaTeX kit: {job.template}\n"
        f"Write only under this output directory: {output}\n"
        f"Deliver latex_writeup/paper.tex and run-notes.md. {pdf}\n"
        f"Additional user instructions:\n{job.instructions}\n"
    )


def stop_worker(process):
    try:
        if os.name == "posix":
            os.killpg(process.pid, signal.SIGKILL)
        else:
            process.kill()
    except ProcessLookupError:
        pass
    process.wait()


def execute(command, workspace, log, timeout, cancelled):
    with log.open("wb") as transcript:
        process = subprocess.Popen(
            command,
            cwd=workspace,
            stdin=subprocess.DEVNULL,
            stdout=transcript,
            stderr=subprocess.STDOUT,
            start_new_session=(os.name == "posix"),
        )
        deadline = monotonic() + timeout
        try:
            while not cancelled.is_set():
                remaining = deadline - monotonic()
                if remaining <= 0:
                    return f"worker timed out after {timeout} seconds"
                try:
                    code = process.wait(timeout=min(remaining, 0.5))
                except subprocess.TimeoutExpired:
                    continue
                return f"worker exited with status {code}" if code else None
            return "cancelled"
        finally:
            if process.poll() is None:
                stop_worker(process)


def write_record(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def run_job(manifest, job, attempts, timeout, retry_delay, cancelled):
    job_dir = manifest.output / job.id
    published = job_dir / "paper"
    latest = None

    def result(status, detail=""):
        return {
            "id": job.id,
            "status": status,
            "detail": detail,
            "paper": str(published) if status in ("success", "skipped") else None,
            "attempt": str(latest) if latest else None,
        }

    if cancelled.is_set():
        return result("cancelled")
    try:
        if job_dir.is_symlink():
            return result("failed", f"Job directory is a symlink: {job_dir}")
        if published.exists() or published.is_symlink():
            problem = check_published(published, job)
            return result("failed", problem) if problem else result("skipped")

        job_dir.mkdir(parents=True, exist_ok=True)
        for number in range(1, attempts + 1):
            if cancelled.is_set():
                return result("cancelled")
            latest = Path(mkdtemp(prefix="attempt-", dir=job_dir))
            output = latest / "paper"
            output.mkdir()
            request = request_for(job, output)
            request_file = latest / "request.md"
            request_file.write_text(request, encoding="utf-8")
            arguments = {"{request}": request, "{request_file}": str(request_file)}
            command = [arguments.get(arg, arg) for arg in manifest.worker]
            print(f"{job.id}: attempt {number}/{attempts}", flush=True)
            try:
                problem = execute(command, manifest.workspace, latest / "worker.log", timeout, cancelled)
            except (OSError, ValueError) as error:
                failed = result("failed", f"Could not launch worker: {error}")
                write_record(latest / "status.json", failed)
                return failed

            if cancelled.is_set():
                stopped = result("cancelled")
                write_record(latest / "status.json", stopped)
                return stopped
            problem = problem or check_artifacts(output, job.require_pdf)
            if problem:
                failed = result("failed", problem)
                write_record(latest / "status.json", failed)
                if number < attempts:
                    cancelled.wait(retry_delay)
                continue

            write_record(output / "job.json", asdict(job))
            try:
                # A non-empty published directory cannot be replaced by another attempt.
                output.rename(published)
            except OSError:
                if not published.exists() and not published.is_symlink():
                    raise
                problem = check_published(published, job)
                finished = result("failed", problem) if problem else result("skipped")
            else:
                finished = result("success")
            write_record(latest / "status.json", finished)
            return finished
        return failed
    except OSError as error:
        return result("failed", str(error))


def positive_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("expected a positive integer") from None
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


def add_retry_arguments(parser):
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--attempts", type=positive_int, default=3)
    parser.add_argument("--timeout", type=positive_int, default=7200, help="seconds per attempt")
    parser.add_argument("--retry-delay", type=positive_int, default=2, help="seconds between attempts")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    add_retry_arguments(parser)
    parser.add_argument("--job", help="job ID, required if the manifest contains multiple jobs")
    args = parser.parse_args()
    try:
        manifest = load_manifest(args.manifest)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    jobs = [job for job in manifest.jobs if job.id == args.job or not args.job]
    if len(jobs) != 1:
        parser.error("Choose one existing job with --job")
    try:
        outcome = run_job(manifest, jobs[0], args.attempts, args.timeout, args.retry_delay, Event())
    except KeyboardInterrupt:
        return 130
    print(json.dumps(outcome, indent=2))
    return 0 if outcome["status"] in ("success", "skipped") else 1


if __name__ == "__main__":
    sys.exit(main())

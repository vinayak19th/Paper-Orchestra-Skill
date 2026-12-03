"""Schedule independent PaperOrchestra jobs with bounded concurrency."""

import argparse
from concurrent.futures import as_completed, ThreadPoolExecutor
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from threading import Event


def load_retry_script():
    script = Path(__file__).resolve().parents[2] / "paper-orchestra-retry/scripts/run_paper.py"
    if not script.is_file():
        raise ValueError(f"Install the sibling paper-orchestra-retry skill: {script}")
    spec = importlib.util.spec_from_file_location("paper_orchestra_run_paper", script)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def schedule(retry, manifest, args):
    cancelled = Event()
    outcomes = {}
    with ThreadPoolExecutor(max_workers=min(args.workers, len(manifest.jobs))) as pool:
        futures = {
            pool.submit(retry.run_job, manifest, job, args.attempts, args.timeout,
                        args.retry_delay, cancelled): job
            for job in manifest.jobs
        }
        try:
            for future in as_completed(futures):
                result = future.result()
                outcomes[result["id"]] = result
                print(f"{result['id']}: {result['status']} {result['detail']}".rstrip(), flush=True)
        except KeyboardInterrupt:
            cancelled.set()
            for future, job in futures.items():
                outcome = future.result()
                outcomes[job.id] = outcome
            interrupted = True
        else:
            interrupted = False
    return [outcomes[job.id] for job in manifest.jobs], interrupted


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    try:
        retry = load_retry_script()
    except (OSError, ValueError) as error:
        parser.error(str(error))
    retry.add_retry_arguments(parser)
    parser.add_argument("--workers", type=retry.positive_int, default=2)
    args = parser.parse_args()
    try:
        manifest = retry.load_manifest(args.manifest)
        manifest.output.mkdir(parents=True, exist_ok=True)
        outcomes, interrupted = schedule(retry, manifest, args)
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=manifest.output,
                                prefix="batch-", suffix=".json", delete=False) as report:
            report.write(json.dumps({"jobs": outcomes}, indent=2) + "\n")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(f"Batch report: {report.name}", flush=True)
    if interrupted:
        return 130
    return int(any(result["status"] not in ("success", "skipped") for result in outcomes))


if __name__ == "__main__":
    sys.exit(main())

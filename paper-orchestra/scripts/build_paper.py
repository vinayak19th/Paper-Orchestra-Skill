"""Build a LaTeX paper with latexmk and publish a verified PDF."""

import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def build(source, output):
    latexmk = shutil.which("latexmk")
    if not latexmk:
        raise RuntimeError("latexmk is unavailable. Use the venue's LaTeX build tool.")

    output.parent.mkdir(parents=True, exist_ok=True)
    log = output.with_suffix(".build.log")
    with TemporaryDirectory(prefix=".paper-build-", dir=output.parent) as temp:
        staging = Path(temp)
        command = [
            latexmk,
            "-norc",
            "-pdf",
            "-interaction=nonstopmode",
            "-halt-on-error",
            "-file-line-error",
            "-Werror",
            "-pdflatex=pdflatex -no-shell-escape %O %S",
            f"-outdir={staging}",
            source.name,
        ]
        with log.open("wb") as transcript:
            result = subprocess.run(
                command, cwd=source.parent, stdout=transcript, stderr=subprocess.STDOUT
            )
        candidate = staging / source.with_suffix(".pdf").name
        if result.returncode or not candidate.is_file() or not candidate.stat().st_size:
            raise RuntimeError(f"LaTeX build failed. See {log}")
        candidate.replace(output)
    return log


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="Root .tex file")
    parser.add_argument("output", type=Path, help="Destination .pdf file")
    args = parser.parse_args()
    source = args.source.resolve()
    output = args.output.absolute()
    if source.suffix.lower() != ".tex" or not source.is_file():
        parser.error(f"Source is not a .tex file: {source}")
    if output.suffix.lower() != ".pdf":
        parser.error(f"Output must be a .pdf file: {output}")
    try:
        log = build(source, output)
    except (OSError, RuntimeError) as error:
        parser.exit(1, f"{error}\n")
    print(f"Built {output}\nBuild log {log}")


if __name__ == "__main__":
    main()

"""Run the whole project with one command, from the download to the reports.

    uv run python run_all.py            # download the data, unless today's files exist
    uv run python run_all.py --offline  # use the newest downloads in data/raw

The processed data are deleted first, so that every result comes from this run.
"""

import argparse
import os
import shutil
import subprocess
import sys
import time

from my_project.config import PROCESSED, ROOT

parser = argparse.ArgumentParser(description="Run the project from the download to the reports.")
parser.add_argument("--offline", action="store_true", help="use the newest downloads")
args = parser.parse_args()

quarto = shutil.which("quarto")
if quarto is None:
    raise SystemExit(
        "Quarto was not found. Install it from https://quarto.org and open a new terminal."
    )

STEPS = [
    [sys.executable, "scripts/01_collect.py"] + (["--offline"] if args.offline else []),
    [sys.executable, "scripts/02_build.py"],
    [quarto, "render", "reports/report.qmd"],
    [quarto, "render", "reports/interactive.qmd"],
]

start = time.perf_counter()
shutil.rmtree(PROCESSED, ignore_errors=True)
for command in STEPS:
    print(">", " ".join(command[1:]), flush=True)
    # QUARTO_PYTHON makes Quarto use the Python of this environment.
    subprocess.run(
        command, cwd=ROOT, check=True, env=dict(os.environ, QUARTO_PYTHON=sys.executable)
    )
print(
    f"Done after {time.perf_counter() - start:.0f} seconds: reports/report.pdf and reports/interactive.html"
)

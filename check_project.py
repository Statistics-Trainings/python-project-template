"""Check the project against the requirements of the course that a script can test.

    uv run python check_project.py          # check the files as they are
    uv run python check_project.py --run    # run run_all.py first

[OK] means that a requirement holds and [FAIL] that it does not. [LOOK] marks what a
person has to judge. The number in each line is the number of the requirement on the
Project page of the course website. The script tests only part of the requirements:
the instructor also reads the code and the report.
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
MAX_PAGES = 10
MAX_FILE_MB = 50  # a margin below the limit of GitHub, which refuses files above 100 MiB
PLACEHOLDER = "Replace this"
README_SECTIONS = ["data availability", "legal", "computational requirements", "instructions"]
DATA_SUFFIXES = {
    ".csv", ".tsv", ".parquet", ".feather", ".dta", ".sav", ".sas7bdat", ".rds", ".rdata",
    ".xlsx", ".xls", ".json", ".jsonl", ".sqlite", ".db", ".duckdb", ".zip", ".gz",
}  # fmt: skip
TEXT_SUFFIXES = {
    ".py", ".toml", ".md", ".qmd", ".yml", ".yaml", ".txt", ".cfg", ".ini", ".ipynb", ".example",
}  # fmt: skip
SECRET = re.compile(
    r"""(api[_-]?key|token|secret|password)["']?\s*[:=]\s*["'][^"'\s]{12,}["']"""
    r"|^\s*[A-Z_]*(KEY|TOKEN|SECRET|PASSWORD)[A-Z_]*\s*=\s*[^\s\"'#]{12,}"
    r"|sk-ant-[\w-]{10,}|gh[pousr]_\w{20,}|github_pat_\w{20,}",
    re.IGNORECASE | re.MULTILINE,
)

results: list[str] = []


def report(status: str, name: str, detail: str = "") -> None:
    results.append(status)
    print(f"[{status}] {name}" + (f": {detail}" if detail else ""), flush=True)


def run(command: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(
        command,
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )


def last_line(text: str) -> str:
    lines = [line for line in text.splitlines() if line.strip()]
    return lines[-1].strip() if lines else "no output"


def tracked_files() -> list[Path] | None:
    """Return the files in Git, or None outside a Git repository."""
    process = run(["git", "ls-files", "-z"])
    if process.returncode != 0:
        return None
    return [ROOT / name for name in process.stdout.split("\0") if name]


def python_files() -> list[Path]:
    return [path for folder in ("src", "scripts") for path in (ROOT / folder).rglob("*.py")]


def check_reproducible() -> None:
    missing = [
        name
        for name in ("pyproject.toml", "uv.lock", ".python-version", "README.md", "run_all.py")
        if not (ROOT / name).exists()
    ]
    if missing:
        report("FAIL", "1 Files", "missing " + ", ".join(missing))
    else:
        report("OK", "1 Files", "pyproject.toml, uv.lock, .python-version, README.md, run_all.py")
    uv = shutil.which("uv")
    if uv is None:
        report("LOOK", "1 Lock file", "uv not found, so the lock file was not checked")
        return
    process = run([uv, "lock", "--check"])
    if process.returncode == 0:
        report("OK", "1 Lock file", "uv.lock matches pyproject.toml")
    else:
        report("FAIL", "1 Lock file", "uv.lock does not match pyproject.toml. Run uv lock")


def check_components() -> None:
    code = "\n".join(path.read_text(encoding="utf-8", errors="replace") for path in python_files())
    collection = re.findall(
        r"^\s*(?:import|from)\s+(requests|httpx|playwright|bs4)\b", code, re.MULTILINE
    )
    if collection:
        report("OK", "2 Collection", "uses " + ", ".join(sorted(set(collection))))
    else:
        report("FAIL", "2 Collection", "no requests, httpx, playwright or bs4 in src/ and scripts/")
    report(
        "LOOK",
        "2 Collection",
        "error handling, a pause between requests and a cache or saved raw files",
    )
    engine = re.findall(r"^\s*(?:import|from)\s+(duckdb|polars)\b", code, re.MULTILINE)
    if engine and re.search(r"parquet", code, re.IGNORECASE):
        report("OK", "3 Processing", "Parquet with " + ", ".join(sorted(set(engine))))
    else:
        report("FAIL", "3 Processing", "no step on Parquet files with DuckDB or Polars")
    reshape = re.search(
        r"\b(UNPIVOT|PIVOT|pivot|pivot_table|melt|unpivot|unstack|wide_to_long)\b", code
    )
    if reshape:
        report("OK", "3 Reshape", f"found {reshape.group(1)}")
    else:
        report(
            "FAIL", "3 Reshape", "no PIVOT, UNPIVOT, pivot, melt or unstack in src/ and scripts/"
        )
    report("LOOK", "4 Analysis", "a text component, or the alternative agreed with the instructor")


def check_deliverables() -> None:
    pdf = ROOT / "reports" / "report.pdf"
    if not pdf.exists():
        report("FAIL", "5 Report", "reports/report.pdf not found. Run uv run python run_all.py")
    else:
        try:
            from pypdf import PdfReader

            pages = len(PdfReader(pdf).pages)
        except ImportError:
            report(
                "LOOK", "5 Report", "pypdf is missing, so the pages were not counted. Run uv sync"
            )
        else:
            status = "OK" if pages <= MAX_PAGES else "FAIL"
            report(
                status, "5 Report", f"reports/report.pdf has {pages} pages (at most {MAX_PAGES})"
            )
        sources = [*python_files(), *(ROOT / "reports").glob("*.qmd")]
        if sources and max(path.stat().st_mtime for path in sources) > pdf.stat().st_mtime:
            report(
                "LOOK",
                "5 Report",
                "the code changed after the PDF was rendered. Run run_all.py again",
            )
    pages = [path.name for path in (ROOT / "reports").glob("*.html") if path.name != "report.html"]
    if pages:
        report("OK", "5 Interactive page", ", ".join(sorted(pages)))
        report(
            "LOOK", "5 Interactive page", "it shows aggregated data only, which may be published"
        )
    else:
        report("FAIL", "5 Interactive page", "no HTML page in reports/ besides report.html")


def check_code_quality() -> None:
    process = run([sys.executable, "-m", "ruff", "check", "."])
    if process.returncode == 0:
        report("OK", "6 Ruff", "no problems found")
    elif "No module named ruff" in process.stderr:
        report("FAIL", "6 Ruff", "ruff is not installed. Run uv sync")
    else:
        found = [line for line in process.stdout.splitlines() if line.startswith("Found")]
        summary = found[0] if found else last_line(process.stdout)
        report("FAIL", "6 Ruff", f"{summary} Run uv run ruff check . to see them")
    process = run([sys.executable, "-m", "pytest", "-q"])
    if process.returncode == 0:
        report("OK", "6 Tests", last_line(process.stdout))
    elif process.returncode == 5:
        report("LOOK", "6 Tests", "no tests found in tests/. Tests of your checks are recommended")
    else:
        report("LOOK", "6 Tests", f"{last_line(process.stdout)}. Run uv run pytest to see them")
    readme = ROOT / "README.md"
    text = readme.read_text(encoding="utf-8").lower() if readme.exists() else ""
    headings = "\n".join(line for line in text.splitlines() if line.startswith("#"))
    missing = [section for section in README_SECTIONS if section not in headings]
    if missing:
        report("FAIL", "6 README", "no heading with " + ", ".join(f'"{name}"' for name in missing))
    else:
        report("OK", "6 README", "has the sections for replicators")
    for name in ("README.md", "pyproject.toml", "reports/report.qmd", "docs/plan.md"):
        path = ROOT / name
        if path.exists() and (count := path.read_text(encoding="utf-8").count(PLACEHOLDER)):
            times = "once" if count == 1 else f"{count} times"
            report("FAIL", "6 Template text", f'{name} still contains "{PLACEHOLDER}" {times}')


def check_ai_statement() -> None:
    path = ROOT / "reports" / "report.qmd"
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    if re.search(r"^#+ .*\bAI use\b", text, re.IGNORECASE | re.MULTILINE):
        report("OK", "7 AI use statement", "section found in reports/report.qmd")
    else:
        report("FAIL", "7 AI use statement", 'no section "AI use statement" in reports/report.qmd')


def check_data_and_secrets() -> None:
    files = tracked_files()
    if files is None:
        report("FAIL", "8 Git", "this folder is not a Git repository")
        return
    if ROOT / ".env" in files:
        report(
            "FAIL",
            "8 Secrets",
            ".env is in Git. Remove it with git rm --cached .env and change the keys",
        )
    hits = []
    for path in files:
        if (
            path.suffix.lower() in TEXT_SUFFIXES
            and path.exists()
            and path.stat().st_size < 2_000_000
        ):
            text = path.read_text(encoding="utf-8", errors="replace")
            for match in SECRET.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                hits.append(f"{path.relative_to(ROOT).as_posix()}:{line}")
    if hits:
        report("FAIL", "8 Secrets", "possible key or password in " + ", ".join(hits))
    else:
        report("OK", "8 Secrets", "no keys or passwords found in the files in Git")
    sizes = {path: path.stat().st_size / 1e6 for path in files if path.exists()}
    large = [
        f"{path.relative_to(ROOT).as_posix()} ({mb:.0f} MB)"
        for path, mb in sizes.items()
        if mb > MAX_FILE_MB
    ]
    if large:
        report("FAIL", "8 Large files", ", ".join(large))
    data = [
        f"{path.relative_to(ROOT).as_posix()} ({sizes[path]:.1f} MB)"
        for path in sizes
        if path.suffix.lower() in DATA_SUFFIXES
    ]
    if data:
        report(
            "LOOK",
            "8 Data in Git",
            "check that no file holds restricted data and that the terms allow sharing: "
            + ", ".join(data),
        )
    else:
        report("OK", "8 Data in Git", "no data files")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Check the project against the course requirements."
    )
    parser.add_argument("--run", action="store_true", help="run run_all.py first")
    args = parser.parse_args()
    if args.run:
        process = subprocess.run([sys.executable, "run_all.py"], cwd=ROOT, check=False)
        if process.returncode == 0:
            report("OK", "1 One command", "run_all.py ran without errors")
        else:
            report("FAIL", "1 One command", "run_all.py stopped with an error")
    else:
        report(
            "LOOK", "1 One command", "run uv run python check_project.py --run before you submit"
        )
    check_reproducible()
    check_components()
    check_deliverables()
    check_code_quality()
    check_ai_statement()
    check_data_and_secrets()
    counts = {status: results.count(status) for status in ("OK", "FAIL", "LOOK")}
    print(f"\n{counts['OK']} OK, {counts['FAIL']} FAIL, {counts['LOOK']} LOOK")
    sys.exit(1 if counts["FAIL"] else 0)


if __name__ == "__main__":
    main()

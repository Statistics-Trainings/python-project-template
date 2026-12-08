# Health Spending and Life Expectancy in Europe

Replace this example with the title of your project and a short overview: the research question, the data, the method and the outputs, in a few sentences. The structure of this README follows the template README for replication packages by the data editors of economics journals (version 1.1, <https://doi.org/10.5281/zenodo.7293838>).

The example in this repository downloads two series from Eurostat, builds a panel of countries and years with DuckDB, and writes a PDF report and an interactive chart. Replace each part with your own, step by step, and keep the project running after each step.

## Data availability and provenance

| Data | Source | Access | Downloaded |
| :--- | :--- | :--- | :--- |
| Life expectancy at birth (`demo_mlexpec`) | Eurostat | Public, through the Eurostat API | By `scripts/01_collect.py`, the date is in the name of the folder in `data/raw/eurostat/` |
| Health expenditure per inhabitant in PPS (`hlth_sha11_hf`) | Eurostat | Public, through the Eurostat API | As above |

Replace this table with your sources. For each source, name the provider, the link, the date of your download, how others get the same data, and whether access needs a registration or a key.

## Legal and ethical note

Replace this with your note. Eurostat licenses its data under CC BY 4.0: anybody may reuse them if the source is named and changes are marked. For data collected from websites, state the terms of use, what `robots.txt` allows, the pause between your requests and whether the data contain personal data.

This repository contains no restricted data. The code reads all paths from `config.toml`, and the environment variable `PROJECT_DATA` points it to another data folder.

## Computational requirements

- Python 3.12 with the packages in `uv.lock`, installed with uv (<https://docs.astral.sh/uv/>).
- Quarto 1.11 or later (<https://quarto.org>), which also renders the PDF through Typst.
- The example runs in about one minute on a laptop and needs a connection to the internet for the download. With `--offline` it uses the newest download in `data/raw/`.

## Description of the code

| File | Does |
| :--- | :--- |
| `config.toml` | Settings: the data folder, the first year of the download, the pause between requests and the year of the report |
| `src/my_project/` | Functions: settings and logging (`config.py`), the download (`collect.py`), the build with DuckDB (`build.py`), the checks (`checks.py`), and the figures and tables (`figures.py`) |
| `scripts/01_collect.py` | Downloads the raw data into `data/raw/`, one dated folder for each day |
| `scripts/02_build.py` | Builds the panel in `data/processed/` from the newest downloads and checks it |
| `reports/report.qmd` | The report as PDF |
| `reports/interactive.qmd` | The interactive chart as HTML |
| `run_all.py` | Runs all steps in order |
| `check_project.py` | Checks the project against the requirements of the course |
| `tests/` | Tests of the checks, run with `uv run pytest` |

## Instructions to replicators

```bash
uv sync
uv run python run_all.py
```

The command deletes `data/processed/`, downloads the data unless today's files exist, builds the panel and renders `reports/report.pdf` and `reports/interactive.html`. Each step writes a log to `logs/`.

## List of outputs

| Output | File | Created by |
| :--- | :--- | :--- |
| Figure 1 | `reports/report.pdf` | `figures.spending_plot()` |
| Table 1 | `reports/report.pdf` | `figures.extremes_table()` |
| Interactive chart | `reports/interactive.html` | `figures.spending_chart()` |

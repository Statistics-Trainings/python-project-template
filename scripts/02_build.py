"""Step 2: build the panel of countries and years from the newest downloads and check it.

uv run python scripts/02_build.py
"""

import json

import duckdb

from my_project.build import pivot_wide, stack_series
from my_project.checks import check_panel, check_year
from my_project.collect import EUROSTAT_SERIES, latest_raw
from my_project.config import PROCESSED, RAW, SETTINGS, start_logging

log = start_logging("02_build")

sources = {
    name: latest_raw(RAW / "eurostat", f"{dataset}.csv")
    for name, (dataset, _) in EUROSTAT_SERIES.items()
}
for name, path in sources.items():
    log.info("%s: %s", name, path)

PROCESSED.mkdir(parents=True, exist_ok=True)
long = PROCESSED / "series_long.parquet"
con = duckdb.connect()
log.info("long file: %d rows", stack_series(con, sources, long))

panel = pivot_wide(con, long)
check_panel(panel)
check_year(panel, SETTINGS["report"]["year"])
panel.to_parquet(PROCESSED / "panel.parquet", index=False)
log.info(
    "panel: %d rows, %d countries, %d to %d",
    len(panel),
    panel["geo"].nunique(),
    panel["year"].min(),
    panel["year"].max(),
)

# The reports name the date of each download.
downloads = {
    name: {"dataset": EUROSTAT_SERIES[name][0], "date": path.parent.name}
    for name, path in sources.items()
}
(PROCESSED / "downloads.json").write_text(json.dumps(downloads, indent=2), encoding="utf-8")

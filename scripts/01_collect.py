"""Step 1: download the raw data.

uv run python scripts/01_collect.py            # download, unless today's files exist
uv run python scripts/01_collect.py --offline  # use the newest downloads
"""

import argparse

from my_project.collect import EUROSTAT_SERIES, get_eurostat, latest_raw, make_session
from my_project.config import RAW, SETTINGS, start_logging

parser = argparse.ArgumentParser(description="Download the raw data.")
parser.add_argument("--offline", action="store_true", help="use the newest downloads")
args = parser.parse_args()

log = start_logging("01_collect")
folder = RAW / "eurostat"

if args.offline:
    for dataset, _ in EUROSTAT_SERIES.values():
        log.info("%s: offline, using %s", dataset, latest_raw(folder, f"{dataset}.csv"))
else:
    session = make_session()
    for dataset, key in EUROSTAT_SERIES.values():
        get_eurostat(
            session,
            folder,
            dataset,
            key,
            first_year=SETTINGS["collect"]["first_year"],
            pause=SETTINGS["collect"]["pause"],
        )

"""Download data from web APIs and keep every download as a dated raw file."""

import logging
import time
from datetime import date
from pathlib import Path

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

log = logging.getLogger(__name__)

# Name your project and a way to reach you, so that the operators of a server can.
USER_AGENT = "my-project (PhD course project, University of Hamburg)"

EUROSTAT = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/3.0/data/dataflow/ESTAT"

# Name in the panel: (Eurostat dataset, key of the series)
EUROSTAT_SERIES = {
    "life_exp": ("demo_mlexpec", "A.YR.T.Y_LT1.*"),  # life expectancy at birth, both sexes
    "health_exp": ("hlth_sha11_hf", "A.PPS_HAB.TOT_HF.*"),  # health expenditure, PPS per inhabitant
}


def make_session() -> requests.Session:
    """Return a session that repeats a request after temporary errors and waits longer each time."""
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504])
    session = requests.Session()
    session.headers["User-Agent"] = USER_AGENT
    session.mount("https://", HTTPAdapter(max_retries=retries))
    return session


def raw_path(folder: Path, name: str, day: date | None = None) -> Path:
    """Return the path of a raw file downloaded on a given day (default: today)."""
    return folder / (day or date.today()).isoformat() / name


def latest_raw(folder: Path, name: str) -> Path:
    """Return the newest download of a raw file."""
    paths = sorted(folder.glob(f"*/{name}"))
    if not paths:
        raise FileNotFoundError(
            f"No download of {name} in {folder}. Run the collection online first."
        )
    return paths[-1]


def get_eurostat(
    session: requests.Session, folder: Path, dataset: str, key: str, first_year: int, pause: float
) -> Path:
    """Download one Eurostat series as CSV, unless today's download exists already.

    The file is saved unchanged, so that every later step can be checked against it.
    """
    path = raw_path(folder, f"{dataset}.csv")
    if path.exists():
        log.info("%s: using today's download %s", dataset, path)
        return path
    params = {
        "c[TIME_PERIOD]": f"ge:{first_year}",
        "format": "csvdata",
        "formatVersion": "2.0",
        "compress": "false",
    }
    response = session.get(f"{EUROSTAT}/{dataset}/1.0/{key}", params=params, timeout=60)
    response.raise_for_status()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(response.content)  # the bytes as received, with their line endings
    log.info("%s: saved %s (%d lines)", dataset, path, response.content.count(b"\n"))
    time.sleep(pause)
    return path

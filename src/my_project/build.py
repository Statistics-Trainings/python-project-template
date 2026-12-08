"""Build the analysis data from the raw downloads with DuckDB."""

from pathlib import Path

import duckdb
import pandas as pd


def stack_series(con: duckdb.DuckDBPyConnection, sources: dict[str, Path], out: Path) -> int:
    """Stack the raw series of the countries into one long Parquet file and return its rows.

    The file has the columns series, geo, year and value. Two-letter codes are
    countries, longer codes are aggregates such as EU27_2020.
    """
    selects = [
        f"""
        SELECT '{name}' AS series, geo, CAST(TIME_PERIOD AS INTEGER) AS year, OBS_VALUE AS value
        FROM read_csv('{path.as_posix()}')
        WHERE length(geo) = 2 AND OBS_VALUE IS NOT NULL
        """
        for name, path in sources.items()
    ]
    con.execute(f"COPY ({' UNION ALL '.join(selects)}) TO '{out.as_posix()}' (FORMAT parquet)")
    return con.sql(f"SELECT count(*) FROM '{out.as_posix()}'").fetchall()[0][0]


def pivot_wide(con: duckdb.DuckDBPyConnection, long: Path) -> pd.DataFrame:
    """Reshape the long file to one row per country and year, with one column per series."""
    return con.sql(
        f"""
        PIVOT '{long.as_posix()}'
        ON series
        USING first(value)
        GROUP BY geo, year
        ORDER BY geo, year
        """
    ).df()

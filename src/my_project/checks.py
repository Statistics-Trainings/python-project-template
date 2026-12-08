"""Checks that stop the pipeline when the data violate an assumption of the analysis."""

import pandas as pd


class PanelError(ValueError):
    """The panel violates an assumption of the analysis."""


def check_panel(panel: pd.DataFrame) -> None:
    """Stop if country-year pairs repeat or a value is implausible."""
    if panel.duplicated(["geo", "year"]).any():
        raise PanelError("Some country-year pairs appear more than once")
    life = panel["life_exp"].dropna()
    if not life.between(40, 100).all():
        raise PanelError("Life expectancy outside 40 to 100 years")
    spending = panel["health_exp"].dropna()
    if (spending <= 0).any():
        raise PanelError("Health expenditure of zero or less")


def check_year(panel: pd.DataFrame, year: int, minimum: int = 20) -> None:
    """Stop if fewer than `minimum` countries have both values in the year of the report."""
    both = panel.query("year == @year").dropna(subset=["life_exp", "health_exp"])
    if len(both) < minimum:
        raise PanelError(f"Only {len(both)} countries have both values in {year}")

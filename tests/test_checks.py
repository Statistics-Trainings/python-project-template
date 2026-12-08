"""Tests of the checks in src/my_project/checks.py. Run them with `uv run pytest`."""

import pandas as pd
import pytest

from my_project.checks import PanelError, check_panel, check_year


def make_panel(**changes) -> pd.DataFrame:
    """A small clean panel, with columns replaced by `changes`."""
    columns = {
        "geo": ["AT", "AT", "DE", "DE"],
        "year": [2022, 2023, 2022, 2023],
        "life_exp": [81.1, 81.6, 80.7, 81.2],
        "health_exp": [4800.0, 5000.0, 5300.0, 5500.0],
    }
    return pd.DataFrame(columns | changes)


def test_clean_panel_passes():
    check_panel(make_panel())


def test_repeated_country_year_fails():
    with pytest.raises(PanelError, match="more than once"):
        check_panel(make_panel(year=[2022, 2022, 2022, 2023]))


def test_implausible_life_expectancy_fails():
    with pytest.raises(PanelError, match="Life expectancy"):
        check_panel(make_panel(life_exp=[81.1, 8.16, 80.7, 81.2]))


def test_missing_values_are_allowed():
    check_panel(make_panel(health_exp=[4800.0, None, 5300.0, 5500.0]))


def test_year_with_too_few_countries_fails():
    with pytest.raises(PanelError, match="Only 2 countries"):
        check_year(make_panel(), 2022, minimum=20)

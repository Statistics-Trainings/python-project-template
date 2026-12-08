"""Figures and tables of the reports, in one place for the PDF and the HTML page."""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from great_tables import GT
from plotnine import aes, geom_point, geom_text, ggplot, labs, theme_minimal

COLOR = "#0072B2"
LABELS = {
    "geo": "Country",
    "health_exp": "Health expenditure per inhabitant (PPS)",
    "life_exp": "Life expectancy at birth (years)",
}


def cross_section(panel: pd.DataFrame, year: int) -> pd.DataFrame:
    """Return the countries with both values in one year."""
    return panel.query("year == @year").dropna(subset=["life_exp", "health_exp"])


def spending_chart(data: pd.DataFrame) -> go.Figure:
    """Interactive scatter plot of life expectancy against health expenditure."""
    figure = px.scatter(
        data,
        x="health_exp",
        y="life_exp",
        hover_name="geo",
        labels=LABELS,
        color_discrete_sequence=[COLOR],
        template="simple_white",
    )
    figure.update_traces(marker_size=10)
    return figure


def spending_plot(data: pd.DataFrame) -> ggplot:
    """The same scatter plot as a static figure for the PDF."""
    return (
        ggplot(data, aes("health_exp", "life_exp", label="geo"))
        + geom_point(color=COLOR, size=2.5)
        + geom_text(nudge_y=0.3, size=7, color="#242424")
        + labs(x=LABELS["health_exp"], y=LABELS["life_exp"])
        + theme_minimal()
    )


def extremes_table(data: pd.DataFrame, n: int = 5) -> GT:
    """Table of the countries with the highest and the lowest life expectancy."""
    ranked = data.sort_values("life_exp", ascending=False)
    rows = pd.concat([ranked.head(n), ranked.tail(n)])[["geo", "life_exp", "health_exp"]]
    return (
        GT(rows)
        .cols_label(**LABELS)
        .fmt_number(columns="life_exp", decimals=1)
        .fmt_number(columns="health_exp", decimals=0)
        .tab_source_note("Source: Eurostat, datasets demo_mlexpec and hlth_sha11_hf.")
    )

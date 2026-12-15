"""Charts for the Release monitor tab (Altair, which ships with Streamlit)."""

import altair as alt
import pandas as pd

NAVY = "#1F3A5F"
TEXT = "#1B2430"
MUTED = "#5B6676"
GRID = "#E2E6EC"
# One hue, dark -> light, because Direct > Indirect > Background is an order (checked with a palette validator).
RELEVANCE_ORDER = ["Direct", "Indirect", "Background"]
RELEVANCE_COLORS = ["#1F3A5F", "#4F74A3", "#93AACB"]


def _style(chart: alt.Chart) -> alt.Chart:
    return (chart.configure_view(stroke=None)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domainColor=GRID,
                            tickColor=GRID, labelFontSize=11, titleFontSize=11, titleFontWeight="normal")
            .configure_legend(labelColor=TEXT, titleColor=MUTED, labelFontSize=11, titleFontSize=11,
                              orient="top", direction="horizontal", symbolType="square")
            .configure(font="Inter, sans-serif"))


def action_type_counts(announcements) -> pd.DataFrame:
    df = pd.DataFrame({"Type": [a["action_type"] for a in announcements]})
    return df.value_counts().rename("Releases").reset_index().sort_values("Releases", ascending=False)


def weekly_relevance(announcements) -> pd.DataFrame:
    rows = [{"Week": a["date"].date() - pd.Timedelta(days=a["date"].weekday()),
             "Crypto relevance": a["crypto_relevance"]} for a in announcements if a["date"]]
    if not rows:
        return pd.DataFrame(columns=["Week", "Crypto relevance", "Releases"])
    df = pd.DataFrame(rows).value_counts().rename("Releases").reset_index()
    df["Week"] = pd.to_datetime(df["Week"])
    return df


def action_type_chart(announcements) -> alt.Chart:
    """How many releases of each kind: enforcement, proposed rules, statements…"""
    df = action_type_counts(announcements)
    base = alt.Chart(df).encode(
        y=alt.Y("Type:N", sort="-x", title=None, axis=alt.Axis(labelLimit=220, ticks=False, domain=False)),
        x=alt.X("Releases:Q", title=None, axis=alt.Axis(tickMinStep=1, grid=True, labels=False, ticks=False)),
        tooltip=[alt.Tooltip("Type:N", title="Type of action"), alt.Tooltip("Releases:Q")],
    )
    bars = base.mark_bar(color=NAVY, cornerRadiusEnd=4, height=16)
    labels = base.mark_text(align="left", dx=6, color=TEXT, fontSize=11).encode(text="Releases:Q")
    return _style((bars + labels).properties(height=max(150, 34 * len(df))))


def relevance_timeline_chart(announcements) -> alt.Chart:
    """Releases per week, split by how directly they touch crypto."""
    df = weekly_relevance(announcements)
    chart = alt.Chart(df).mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3, stroke="#FFFFFF",
                                   strokeWidth=2).encode(
        x=alt.X("yearmonthdate(Week):O", title="Week of",
                axis=alt.Axis(format="%b %d", labelAngle=0, grid=False)),
        y=alt.Y("sum(Releases):Q", title=None, axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("Crypto relevance:N", title=None,
                        scale=alt.Scale(domain=RELEVANCE_ORDER, range=RELEVANCE_COLORS)),
        order=alt.Order("rank:Q"),
        tooltip=[alt.Tooltip("Week:T", title="Week of", format="%b %d, %Y"),
                 alt.Tooltip("Crypto relevance:N"), alt.Tooltip("Releases:Q")],
    ).transform_calculate(
        rank="indexof(['Direct','Indirect','Background'], datum['Crypto relevance'])"
    ).properties(height=230)
    return _style(chart)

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


# ---- Dark theme charts for the signal radar --------------------------------------------
DARK_TEXT, DARK_MUTED, DARK_GRID = "#E6EDF3", "#8B949E", "#232A33"


def _dark(chart):
    return (chart.configure_view(stroke=None)
            .configure(background="transparent", font="Inter, sans-serif")
            .configure_axis(labelColor=DARK_MUTED, titleColor=DARK_MUTED, gridColor=DARK_GRID,
                            domainColor=DARK_GRID, tickColor=DARK_GRID, labelFontSize=11, titleFontSize=11,
                            titleFontWeight="normal")
            .configure_legend(labelColor=DARK_TEXT, titleColor=DARK_MUTED, labelFontSize=11, orient="top",
                              direction="horizontal", title=None,
                              symbolFillColor=DARK_TEXT, symbolStrokeColor=DARK_TEXT))


def horizon_chart(events, desks, colors) -> alt.Chart:
    """Upcoming comment deadlines (circles) and start dates (diamonds), by desk."""
    df = pd.DataFrame(events)
    if df.empty:
        df = pd.DataFrame(columns=["date", "event", "title", "desk", "agency", "days_away"])
    df["date"] = pd.to_datetime(df["date"])
    used = [d for d in desks if d in set(df["desk"])] or desks[:1]
    points = alt.Chart(df).mark_point(filled=True, size=120, opacity=0.95, stroke="#0E1116", strokeWidth=1.5).encode(
        x=alt.X("date:T", title=None, axis=alt.Axis(format="%b %d", grid=True, tickCount=6)),
        y=alt.Y("desk:N", sort=used, title=None, axis=alt.Axis(labelLimit=160, ticks=False, domain=False)),
        color=alt.Color("desk:N", scale=alt.Scale(domain=desks, range=[colors[d] for d in desks]), legend=None),
        shape=alt.Shape("event:N", scale=alt.Scale(domain=["Comment deadline", "Takes effect"],
                                                   range=["circle", "diamond"])),
        tooltip=[alt.Tooltip("event:N", title="What"), alt.Tooltip("date:T", title="When", format="%b %d, %Y"),
                 alt.Tooltip("days_away:Q", title="Days away"), alt.Tooltip("title:N", title="Rule"),
                 alt.Tooltip("agency:N", title="Agency")],
    )
    today = alt.Chart(pd.DataFrame({"date": [pd.Timestamp.now().normalize()]})).mark_rule(
        color="#22D3EE", strokeDash=[3, 3], opacity=0.7).encode(x="date:T")
    return _dark((today + points).properties(height=max(180, 38 * len(used))))


def desk_activity_chart(counts: dict, colors) -> alt.Chart:
    """How many new signals each desk has."""
    df = pd.DataFrame({"desk": list(counts), "signals": list(counts.values())})
    base = alt.Chart(df).encode(
        y=alt.Y("desk:N", sort=list(counts), title=None, axis=alt.Axis(labelLimit=160, ticks=False, domain=False)),
        x=alt.X("signals:Q", title=None, axis=alt.Axis(labels=False, ticks=False, grid=False)),
        tooltip=[alt.Tooltip("desk:N", title="Desk"), alt.Tooltip("signals:Q", title="New signals")])
    bars = base.mark_bar(cornerRadiusEnd=4, height=14).encode(
        color=alt.Color("desk:N", scale=alt.Scale(domain=list(colors), range=list(colors.values())), legend=None))
    labels = base.mark_text(align="left", dx=6, color=DARK_TEXT, fontSize=11).encode(text="signals:Q")
    return _dark((bars + labels).properties(height=34 * len(df)))

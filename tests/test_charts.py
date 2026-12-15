from datetime import datetime, timezone

from regintel.charts import action_type_chart, action_type_counts, relevance_timeline_chart, weekly_relevance


def rel(day, kind, relevance):
    return {"date": datetime(2026, 12, day, tzinfo=timezone.utc), "action_type": kind, "crypto_relevance": relevance}


ITEMS = [rel(1, "Enforcement", "Direct"), rel(2, "Enforcement", "Background"),
         rel(9, "Proposed rule", "Direct"), rel(10, "Proposed rule", "Direct")]


def test_counts_by_type():
    df = action_type_counts(ITEMS)
    assert dict(zip(df["Type"], df["Releases"])) == {"Enforcement": 2, "Proposed rule": 2}


def test_weeks_start_on_monday():
    df = weekly_relevance(ITEMS)
    weeks = sorted({d.strftime("%Y-%m-%d") for d in df["Week"]})
    assert weeks == ["2026-11-30", "2026-12-07"]
    week2 = df[df["Week"] == "2026-12-07"]
    assert week2["Releases"].sum() == 2


def test_charts_build():
    assert action_type_chart(ITEMS).to_dict()
    assert relevance_timeline_chart(ITEMS).to_dict()
    assert relevance_timeline_chart([]).to_dict()


def test_dark_charts_build():
    from datetime import date
    from regintel.charts import desk_activity_chart, horizon_chart
    from regintel.signals import DESK_COLORS, DESKS
    ev = [{"date": date(2027, 1, 30), "event": "Comment deadline", "title": "x", "desk": "DCM",
           "agency": "FED", "days_away": 45, "link": ""}]
    assert horizon_chart(ev, DESKS, DESK_COLORS).to_dict()
    assert horizon_chart([], DESKS, DESK_COLORS).to_dict()
    assert desk_activity_chart(dict.fromkeys(DESKS, 1), DESK_COLORS).to_dict()

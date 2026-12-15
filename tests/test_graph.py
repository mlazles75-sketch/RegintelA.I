from datetime import date

from regintel.graph import build_graph, graph_html, layout


def sig(title, desks, agency):
    return {"title": title, "desks": desks, "agency": agency, "kind": "Final rule", "date": date(2026, 12, 1),
            "link": f"https://www.federalregister.gov/{title}"}


SIGNALS = [sig("a", ["M&A"], "FTC"), sig("b", ["M&A", "DCM"], "SEC"), sig("c", ["DCM"], "TREASURY")]


def test_graph_links_signals_to_desks_and_agencies():
    nodes, edges = build_graph(SIGNALS)
    kinds = [n["kind"] for n in nodes]
    assert kinds.count("signal") == 3 and kinds.count("desk") == 2 and kinds.count("agency") == 3
    assert len(edges) == 4 + 3   # one per desk tag (4) + one per agency link (3)


def test_layout_fits_box():
    nodes, edges = build_graph(SIGNALS)
    pos = layout(nodes, edges, iterations=50)
    assert pos.shape == (len(nodes), 2) and pos.min() >= 0 and pos.max() <= 1


def test_html_escapes_titles():
    html = graph_html([sig("</script><b>x", ["M&A"], "FTC")])
    assert html.count("</script>") == 1 and "function esc" in html

from regintel import signals as sig
from regintel.latam import is_latam
from regintel.sources import edgar_live


def test_latam_company_names():
    assert is_latam("America Movil S.A.B. de C.V.")
    assert is_latam("Petroleo Brasileiro SA Petrobras")
    assert is_latam("REPUBLIC OF CHILE")
    assert is_latam("United Mexican States")
    assert is_latam("Banco de Credito del Peru")
    assert not is_latam("Bank of America Corp")
    assert not is_latam("Public Service Co of New Mexico")
    assert not is_latam("Sovereign Bancorp")


def test_latam_desk_from_keywords():
    assert "LATAM & EM" in sig.desks_for("OFAC amends Venezuela sanctions regulations")
    assert "Sanctions & trade" in sig.desks_for("OFAC amends Venezuela sanctions regulations")
    assert "LATAM & EM" in sig.desks_for("Treasury notes on emerging market sovereign debt")
    assert "LATAM & EM" not in sig.desks_for("Utility rate case in New Mexico")
    assert sig.desks_for("Utility rate case in New Mexico") == ["Markets & enforcement"]


def test_latam_filings_get_both_desks():
    rows = [{"company": "Grupo Televisa SAB de CV", "form": "424B5", "filed": "2026-12-15", "desk": "DCM",
             "meaning": "bond offering", "link": "https://www.sec.gov/x"},
            {"company": "Acme Corp", "form": "424B5", "filed": "2026-12-15", "desk": "DCM",
             "meaning": "bond offering", "link": "https://www.sec.gov/y"}]
    latam, other = sig.from_filings(rows)
    assert latam["desks"] == ["DCM", "LATAM & EM"] and other["desks"] == ["DCM"]


def test_latam_desk_has_a_color_and_counts():
    assert sig.DESKS[-1] == "LATAM & EM" and sig.DESK_COLORS["LATAM & EM"].startswith("#")
    assert len(set(sig.DESK_COLORS.values())) == len(sig.DESKS)


def test_deal_search_latam_filter(monkeypatch):
    def fake_latest(form, count=40):
        return [{"form": form, "company": "Banco Santander Chile", "filed": "2026-12-15", "desk": "DCM",
                 "meaning": "m", "link": "l1", "role": "Filer"},
                {"form": form, "company": "Acme Corp", "filed": "2026-12-14", "desk": "DCM",
                 "meaning": "m", "link": "l2", "role": "Filer"}]
    monkeypatch.setattr(edgar_live, "latest_filings", fake_latest)
    out = edgar_live.search_recent_deal_filings("LATAM & EM")
    assert out["results"] and all(r["company"] == "Banco Santander Chile" for r in out["results"])

import socket
import urllib.error

from regintel import linkcheck


def fake_urlopen(exc):
    def _open(*a, **k):
        raise exc
    return _open


def test_404_is_dead(monkeypatch):
    monkeypatch.setattr(linkcheck.urllib.request, "urlopen",
                        fake_urlopen(urllib.error.HTTPError("u", 404, "Not Found", None, None)))
    assert linkcheck.link_status("https://www.sec.gov/made-up") == "dead"


def test_blocked_is_unknown_not_dead(monkeypatch):
    monkeypatch.setattr(linkcheck.urllib.request, "urlopen",
                        fake_urlopen(urllib.error.HTTPError("u", 403, "Forbidden", None, None)))
    assert linkcheck.link_status("https://www.congress.gov/bill/1") == "unknown"


def test_no_such_website_is_dead(monkeypatch):
    monkeypatch.setattr(linkcheck.urllib.request, "urlopen",
                        fake_urlopen(urllib.error.URLError(socket.gaierror("no such host"))))
    assert linkcheck.link_status("https://sec-crypto-rules.example.invalid/x") == "dead"

"""Check whether a link actually works (used by the evaluation to catch made-up URLs)."""

import socket
import urllib.error
import urllib.request

from regintel.config import HEADERS


def link_status(url: str, timeout: int = 10) -> str:
    """'live' if the page loads, 'dead' if it doesn't exist (404/410 or no such site),
    'unknown' if the site refused or timed out (some government sites block automated visits)."""
    try:
        req = urllib.request.Request(url, headers=HEADERS, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return "live" if resp.status < 400 else "unknown"
    except urllib.error.HTTPError as e:
        return "dead" if e.code in (404, 410) else "unknown"
    except urllib.error.URLError as e:
        if isinstance(e.reason, socket.gaierror):   # the website itself doesn't exist
            return "dead"
        return "unknown"
    except (TimeoutError, socket.timeout, ValueError):
        return "unknown"
    except Exception:
        return "unknown"

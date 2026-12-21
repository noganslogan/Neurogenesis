"""Logged retrieval from the Europe PMC REST API (Phase 0.11).

Every request is appended to a retrieval log, failures included, with the UTC
time, purpose, URL, HTTP status, byte count, SHA-256 of the body and the cache
file name. Bodies are cached OUTSIDE the repository (third-party text whose
redistribution rights are not audited); only hashes and short check phrases
enter the evidence tables. The client sends a generic name and no personal
details. Nothing here bypasses a CAPTCHA, proof-of-work page or access control:
only the documented public REST endpoints are called.
"""
import csv
import hashlib
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

BASE = "https://www.ebi.ac.uk/europepmc/webservices/rest"
USER_AGENT = "neurogenesis-research-retrieval/1.0"
COLUMNS = ["utc", "purpose", "url", "http_status", "bytes", "sha256", "content_type", "cache_file", "error"]


def _append(log, row):
    log = Path(log)
    new = not log.exists()
    with log.open("a", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        if new:
            w.writerow(COLUMNS)
        w.writerow([row.get(c, "") for c in COLUMNS])


def fetch(url, purpose, log, cache, timeout=60, pause=0.5):
    """GET url, log the outcome, return (status, bytes or None)."""
    cache = Path(cache)
    cache.mkdir(parents=True, exist_ok=True)
    row = dict(utc=datetime.now(timezone.utc).isoformat(timespec="seconds"), purpose=purpose, url=url)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "*/*"})
    body = None
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read()
            row.update(http_status=resp.status, content_type=resp.headers.get("Content-Type", ""))
    except urllib.error.HTTPError as e:
        row.update(http_status=e.code, error=f"HTTPError {e.reason}", content_type=e.headers.get("Content-Type", "") if e.headers else "")
        body = e.read() if hasattr(e, "read") else None
    except Exception as e:  # network or proxy refusal: keep it visible
        row.update(http_status="", error=f"{type(e).__name__}: {str(e)[:200]}")
    if body is not None:
        digest = hashlib.sha256(body).hexdigest()
        ext = "json" if "json" in row.get("content_type", "") else ("xml" if "xml" in row.get("content_type", "") else "bin")
        name = f"{digest[:16]}.{ext}"
        (cache / name).write_bytes(body)
        row.update(bytes=len(body), sha256=digest, cache_file=name)
    _append(log, row)
    time.sleep(pause)
    return row.get("http_status"), body


def search(query, purpose, log, cache, page_size=25, cursor="*", core=True):
    params = dict(query=query, format="json", pageSize=page_size, cursorMark=cursor,
                  resultType="core" if core else "lite")
    url = f"{BASE}/search?{urllib.parse.urlencode(params)}"
    status, body = fetch(url, purpose, log, cache)
    return status, (json.loads(body) if body and status == 200 else None)


def full_text_xml(pmcid, purpose, log, cache, waits=(5, 15, 30)):
    """Full-text XML. Server-side 5xx and 429 answers are transient, not 'unavailable':
    retry after each wait in `waits`, logging every attempt (Erratum 1 of PROTOCOL.md)."""
    url = f"{BASE}/{pmcid}/fullTextXML"
    status, body = fetch(url, purpose, log, cache)
    for wait in waits:
        if not (isinstance(status, int) and (status >= 500 or status == 429)):
            break
        time.sleep(wait)
        status, body = fetch(url, purpose + f" (retry after {wait} s)", log, cache)
    return status, body


if __name__ == "__main__":
    log, cache = sys.argv[1], sys.argv[2]
    st, js = search("EXT_ID:8525466 AND SRC:MED", "connectivity test with a record already in the Phase 0.10 registry", log, cache, page_size=1)
    print("status", st)
    if js:
        r = js["resultList"]["result"][0]
        print({k: r.get(k) for k in ("id", "pmid", "title", "journalTitle", "pubYear", "isOpenAccess", "doi")})

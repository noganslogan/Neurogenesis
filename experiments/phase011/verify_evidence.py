"""Verify every Phase 0.11 measurement row against the cached full text it was read from.

For each row the printed mean and error must occur as 'mean +/- error' in the text of the
cached JATS XML (any of the usual plus-minus spellings), the printed unit must occur in the
text, and the sha256 of the exact XML used is written to evidence/phase011/sources.tsv.

    PHASE011_CACHE=... python -m experiments.phase011.verify_evidence
"""
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from .evidence import FULLTEXT, MEASUREMENTS, ROOT, cached_fulltext, text_of

OUT = ROOT / "evidence/phase011/sources.tsv"


def fmt(x):
    """Printed spellings of a number: 0.28 may be printed 0.28 or 0.280."""
    return re.escape(str(x))


def main():
    rows = list(csv.DictReader(MEASUREMENTS.open(encoding="utf-8"), delimiter="\t"))
    ok_all = True
    srcs = {}
    lines = []
    for r in rows:
        pm = r["pmcid"]
        body = cached_fulltext(pm)
        if body is None:
            lines.append(f"FAIL {r['source_id']} {r['analyte']}: no cached text")
            ok_all = False
            continue
        text = text_of(ET.fromstring(body))
        mean, err = r["mean"], r["error"]
        pat = rf"{fmt(mean)}\s*(±|\+/-|\+-|\u00b1)\s*{fmt(err)}"
        # numbers were stored as floats; accept the printed spelling with trailing zeros
        alt_mean = {mean, mean.rstrip("0") if "." in mean else mean}
        found = any(re.search(rf"{re.escape(m)}0*\s*(±|\+/-|\+-)\s*{re.escape(e)}0*", text)
                    for m in alt_mean for e in {err, err.rstrip("0") if "." in err else err})
        unit_core = r["unit"].replace("µ", "μ")
        unit_found = r["unit"] in text or unit_core in text or r["unit"].replace("µ", "u") in text
        status = "ok" if found and unit_found else "FAIL"
        if status == "FAIL":
            ok_all = False
        lines.append(f"{status} {r['source_id']:18s} {r['analyte']} {mean} ± {err} {r['unit']}: printed pair {'found' if found else 'NOT FOUND'}; unit {'found' if unit_found else 'NOT FOUND'}")
        s = srcs.setdefault(r["source_id"], dict(source_id=r["source_id"], pmcid=pm, doi=r["doi"], license=r["license"],
                                                   xml_sha256=hashlib.sha256(body).hexdigest(), xml_bytes=len(body),
                                                   aws_metadata=("yes" if (FULLTEXT / f"{pm}.json").exists() else "no")))
    with OUT.open("w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(next(iter(srcs.values()))), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(srcs.values())
    print("\n".join(lines))
    print("ALL VERIFIED" if ok_all else "SOME ROWS NOT VERIFIED")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())

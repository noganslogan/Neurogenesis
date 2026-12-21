"""Check the Phase 0.7 evidence files.

Usage: python -I tools/verify_phase07_sources.py [--jones PATH_TO_PMC19957_HTML]

1. Recomputes every ratio, standard error, interval and band of evidence/phase07/derived.tsv from the
   printed values of evidence/phase07/measurements.tsv and compares them with the stored numbers.
2. With --jones, checks that every measurements.tsv row of source S01 whose check_phrase is not empty is
   found, as printed, in the text of a copy of the article page that the user fetched (the PNAS 1998
   article, PMC19957). The page is untrusted downloaded data: it is only parsed, never executed.
   Unicode minus signs are read as hyphens and white space is collapsed before the comparison.

Rows of the other sources (S02 to S10) were read through the web-fetch tool or as abstract text quoted
by a search tool and have no check phrase; they are listed as not script-verified. Standard library
only. Exit status is 1 when a check fails.
"""
import argparse
import csv
import hashlib
import math
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "phase07"
BLOCK = {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "li", "ul", "ol",
         "figcaption", "figure", "caption", "table", "tr", "br", "header", "footer", "blockquote"}
SKIP = {"script", "style", "noscript", "svg", "nav", "button", "form", "select", "option", "iframe"}


class _Text(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif not self.skip and tag in BLOCK:
            self.out.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and tag in ("td", "th"):
            self.out.append(" | ")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def normalise(text):
    text = text.replace("−", "-").replace("–", "-").replace(" ", " ")
    return re.sub(r"\s+", " ", text).strip()


def page_text(path):
    parser = _Text()
    parser.feed(Path(path).read_text(encoding="utf-8", errors="replace"))
    return normalise("".join(parser.out))


def rows(name):
    with (EVIDENCE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))


def recompute():
    """The derived numbers, from the printed values only. Returns {id: (value, low, high)}."""
    m = {r["id"]: r for r in rows("measurements.tsv")}
    f = lambda key: float(m[key]["value"])
    e = lambda key: float(m[key]["error"])

    def ratio(a, b):
        r = f(b) / f(a)
        se = r * math.sqrt((e(a) / f(a)) ** 2 + (e(b) / f(b)) ** 2)
        return r, se

    out = {}
    r, se = ratio("M04", "M05")
    out["D01"] = (r, r - 2 * se, r + 2 * se, se)
    r, se = ratio("M08", "M09")
    out["D02"] = (r, r - 2 * se, r + 2 * se, se)
    out["D03"] = (f("M02") / f("M01"), None, None, None)
    out["D04"] = (0.409 / 0.648, None, None, None)
    dop_wt, dop_het = f("M11"), f("M12")
    out["D05"] = (dop_het / dop_wt, (dop_het - 0.005) / (dop_wt + 0.005), (dop_het + 0.005) / (dop_wt - 0.005), None)
    hva_wt, hva_het = f("M14"), f("M15")
    out["D06"] = (hva_het / hva_wt, (hva_het - 0.05) / (hva_wt + 0.005), (hva_het + 0.05) / (hva_wt - 0.005), None)
    lo, hi = (dop_wt - 0.005) / (dop_het + 0.005), (dop_wt + 0.005) / (dop_het - 0.005)
    out["D07"] = (dop_wt / dop_het, lo - 0.05, hi + 0.05, None)
    s_j = out["D03"][0]
    out["D08"] = (s_j, 0.7 * s_j, 1.3 * s_j, None)
    out["D09"] = (1.32, 1 + 0.5 * 0.32, 1 + 1.5 * 0.32, None)
    out["D10"] = ((1.30 + 1.53) / 2, 1.30 - 0.15, 1.53 + 0.15, None)
    out["D11"] = (1.0, 0.70, 1.10, None)
    out["D12"] = (1.0, 0.85, 1.15, None)
    out["D13"] = (0.5, 0.0, 0.99, None)
    out["D14"] = (0.7, 0.0, 0.99, None)
    out["D15"] = (1 - 0.50, None, None, None)
    out["D16"] = (1 - 0.70, None, None, None)
    out["D17"] = (1 - 0.59, None, None, None)
    out["D18"] = (1 - 0.30, None, None, None)
    return out


def check_derived(tol=2e-6):
    bad, count = [], 0
    new = recompute()
    for r in rows("derived.tsv"):
        want = new[r["id"]]
        for label, stored, calc in (("value", r["value"], want[0]), ("low", r["low"], want[1]), ("high", r["high"], want[2])):
            if stored == "" and calc is None:
                continue
            count += 1
            if stored == "" or calc is None or abs(float(stored) - calc) > tol:
                bad.append(f"{r['id']} {label}: stored {stored!r}, recomputed {calc}")
    stored_ids = {r["id"] for r in rows("derived.tsv")}
    for missing in sorted(set(new) - stored_ids):
        bad.append(f"{missing} is computed but not stored in derived.tsv")
    return count, bad, new


def check_page(path):
    text = page_text(path)
    bad, count = [], 0
    for r in rows("measurements.tsv"):
        if r["source_id"] != "S01" or not r["check_phrase"]:
            continue
        count += 1
        if normalise(r["check_phrase"]) not in text:
            bad.append(f"{r['id']}: phrase not found: {r['check_phrase']!r}")
    return count, bad


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--jones", help="downloaded copy of https://pmc.ncbi.nlm.nih.gov/articles/PMC19957/")
    args = ap.parse_args(argv)
    failed = False
    n, bad, _ = check_derived()
    print(f"derived.tsv: {n} numbers recomputed from measurements.tsv, {len(bad)} differ")
    for b in bad:
        print("  FAIL", b)
    failed |= bool(bad)
    if args.jones:
        data = Path(args.jones).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        recorded = next(r for r in rows("sources.tsv") if r["source_id"] == "S01")["how_read"]
        print(f"S01 page sha256 {digest}; {'matches' if digest in recorded else 'differs from'} the hash recorded in sources.tsv")
        n, bad = check_page(args.jones)
        print(f"S01: {n} printed phrases checked against the page text, {len(bad)} not found")
        for b in bad:
            print("  FAIL", b)
        failed |= bool(bad)
    else:
        print("S01: page check skipped (no --jones path)")
    unchecked = [r["id"] for r in rows("measurements.tsv") if r["source_id"] != "S01"]
    print(f"{len(unchecked)} rows of sources S02 to S10 are not script-verified (web-fetch tool or search-quoted text)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

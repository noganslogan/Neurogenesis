"""Check evidence/phase06/wang2022_measurements.tsv against a downloaded copy of the article page.

Usage: python -I tools/verify_wang2022.py PATH_TO_PMC9315038_HTML [--tsv PATH] [--source PATH]

The input is untrusted downloaded data and is only parsed, never executed. Every row whose
status is 'printed in text' with a numeric value must appear in the page text as
`value+-pm` (number groups of three digits may be separated by spaces in the source). Direction
rows and protocol rows are checked by short phrases. Standard library only. Exit status is 1
when any check fails. The article is CC BY-NC-ND 4.0; this script reads a copy the user
fetched and stores nothing from it.
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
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
        elif not self.skip and tag in BLOCK:
            self.out.append("\n")

    def handle_data(self, data):
        if not self.skip:
            self.out.append(data)


def page_text(path):
    raw = Path(path).read_bytes()
    parser = _Text()
    parser.feed(raw.decode("utf-8", errors="replace"))
    return hashlib.sha256(raw).hexdigest(), "".join(parser.out)


def squash(text):
    """Remove whitespace of every kind and the markup marks ^ and _, and map every Unicode dash
    to '-', so phrases compare plainly (the source writes 'iron<U+2010>deficient')."""
    text = re.sub("[\u2010\u2011\u2012\u2013\u2212]", "-", text)
    return re.sub(r"[\s^_]+", "", text)


PHRASES = {
    'P01': ["100μMDFOM", "for24h"],
    'P02': ["100μMDFOMfor24h", "24hrescuewithtreatmentof100μMferricammoniumcitrate"],
    'P03': ["5s100mMK+stimulationsolution"],
    'P04': ["every2minforatotalof4stimulation"],
    'P05': ["withoutanystimulationandafter3stimulations"],
    'P06': ["dividingthenumberofexocytoticreleasedmoleculesduringastimulationoverthetotalnumberof"
            "moleculesstoredinsideindividualvesiclesbeforethestimulation"],
    'P07': ["mainlydopamineandasmallfractionofnorepinephrine", "0.003to0.53"],
    'Q01': ["increasessignificantlyatthe4thstimulationincontrolcells"],
    'Q02': ["asignificantdecreaseisobservediniron-deficientcells"],
    'Q03': ["aslightbutnotsignificantincreaseisfoundiniron-replete"],
    'Q04': ["significantlydecreasedafter3repetitivestimulationsincontrolcells"],
    'Q05': ["remainsunaffectediniron-deficientaswellasiron-replete"],
    'Q07': ["significantincreasesinvesicularstorage"],
    'Q08': ["asignificantdecreaseintheaveragenumberofexocytoticeventsisobservediniron-deficientcellsatthe1ststimulation"],
    'Q09': ["significantlyelevatesthenumberofexocytoticevents", "notsufficienttorescue"],
    'Q10': ["allthreegroupsshowasimilarpatternofsignificantreductioninthenumberofexocytoticevents"],
    'Q11': ["significantdecreaseinpeakcurrent"],
    'Q12': ["wassignificantlyincreasedincontrolcells"],
    'Q13': ["butdecreasediniron-deficientcellsfollowingrepetitivestimulation"],
    'Q14': ["noobviouschangeswereobservedfollowingrepetitivestimulationwhenironisrepleted"],
    'Q15': ["enhancedwiththetreatmentofDFOM"],
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("html")
    ap.add_argument("--tsv", default=str(ROOT / "evidence/phase06/wang2022_measurements.tsv"))
    ap.add_argument("--source", default=str(ROOT / "evidence/phase06/wang2022_source.json"))
    args = ap.parse_args()

    digest, text = page_text(args.html)
    flat = squash(text).lower()
    failures, checks = 0, 0
    recorded = json.loads(Path(args.source).read_text(encoding="utf-8"))["retrieval"]["sha256_of_downloaded_html"]
    print(f"sha256 of supplied page {digest}")
    print(f"sha256 recorded         {recorded}  ->", "MATCH" if digest == recorded else
          "DIFFERENT (page markup may have changed; the phrase checks below still apply)")

    with open(args.tsv, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    for row in rows:
        rid = row["id"]
        if re.fullmatch(r"W(0[1-9]|1[0-2])", rid):
            value, pm = row["value"], row["pm"]
            pattern = f"{value}±{pm}".lower()
            ok = pattern in flat
            note = pattern
        elif rid in ("W13", "W14"):
            pct = f"{row['value']}%"
            ok = pct in flat and "numberofvesiclesdecreasedto45%iniron-deficientcellsandpartiallyreversedto66%" in flat
            note = f"{pct} with the sentence on vesicle number"
        elif rid in PHRASES:
            missing = [p for p in PHRASES[rid] if p.lower() not in flat]
            ok = not missing
            note = "phrases " + ("present" if ok else f"missing {missing}")
        else:
            continue
        checks += 1
        failures += (not ok)
        print(f"{'PASS' if ok else 'FAIL'}  {rid:4s} {note}")
    legends = len(re.findall(r"n>18cells", flat))
    ok = legends >= 5
    checks += 1
    failures += (not ok)
    print(f"{'PASS' if ok else 'FAIL'}  legends reading n>18 cells: {legends} (expected at least 5)")
    print(f"{checks - failures} of {checks} checks passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

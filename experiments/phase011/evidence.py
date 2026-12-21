"""Phase 0.11 evidence tool: frozen queries, ordered record lists and screening cards.

The queries are copied verbatim from PROTOCOL.md section 5. This module never chooses
a value: it fetches open-access full text from Europe PMC, applies only the three
automated rejections the protocol allows (no full text, no species term, no HPLC term),
and prints the matching table rows and sentences for a human decision that is then
recorded in evidence/phase011/screening.tsv.

    python -m experiments.phase011.evidence search Q-PFC
    python -m experiments.phase011.evidence cards Q-PFC 0 10
"""
import csv
import html
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from .retrieve import search, full_text_xml

ROOT = Path(__file__).resolve().parents[2]
LOG = ROOT / "results/phase-0.11/retrieval_log.tsv"
LISTS = ROOT / "evidence/phase011/queries"
CACHE = Path(__import__("os").environ.get("PHASE011_CACHE", "/tmp/phase011_cache"))

# Frozen at 3f9697b (PROTOCOL.md section 5). Do not edit; add an erratum instead.
QUERIES = {
    "Q-PFC": '("prefrontal cortex") AND (norepinephrine OR noradrenaline) AND dopamine AND HPLC AND rat AND (tissue OR content) AND ("ng/g" OR "pmol/mg" OR "nmol/g" OR "ng/mg") AND OPEN_ACCESS:y',
    "Q-STRM": '("striatum") AND dopamine AND HPLC AND mouse AND (wild-type OR "wild type" OR control) AND (tissue) AND ("ng/mg" OR "pmol/mg" OR "nmol/g" OR "ng/g") AND OPEN_ACCESS:y',
    "Q-STRR": '("striatum" OR "caudate putamen") AND dopamine AND HPLC AND rat AND (tissue) AND ("ng/mg" OR "pmol/mg" OR "nmol/g" OR "ng/g") AND OPEN_ACCESS:y',
}
SPECIES = {"Q-PFC": r"\brats?\b", "Q-STRM": r"\bmice\b|\bmouse\b", "Q-STRR": r"\brats?\b"}
LIMIT = 60  # records screened at most per query


def clean(text):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", text or ""))).strip()


def list_path(qid):
    return LISTS / f"{qid}.tsv"


def run_search(qid):
    """Fetch the first LIMIT records in returned order and write them down."""
    LISTS.mkdir(parents=True, exist_ok=True)
    rows, cursor = [], "*"
    while len(rows) < LIMIT:
        status, js = search(QUERIES[qid], f"frozen query {qid} page from cursor {cursor}", LOG, CACHE, page_size=25, cursor=cursor)
        if status != 200 or not js:
            print("search failed", status)
            break
        for r in js["resultList"]["result"]:
            rows.append(dict(rank=len(rows) + 1, pmcid=r.get("pmcid", ""), pmid=r.get("pmid", ""), doi=r.get("doi", ""),
                             year=r.get("pubYear", ""), license=r.get("license", ""), is_oa=r.get("isOpenAccess", ""),
                             title=clean(r.get("title", ""))))
            if len(rows) >= LIMIT:
                break
        nxt = js.get("nextCursorMark")
        if not nxt or nxt == cursor or not js["resultList"]["result"]:
            break
        cursor = nxt
    with list_path(qid).open("w", newline="", encoding="utf-8") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0]), delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(qid, "hitCount", js.get("hitCount") if js else None, "records written", len(rows))
    return rows


def load_list(qid):
    with list_path(qid).open(encoding="utf-8") as fp:
        return list(csv.DictReader(fp, delimiter="\t"))


def text_of(el):
    # elements are separated by a space so word-boundary patterns see adjacent cells and sentences
    return clean(" ".join(el.itertext()))


def table_rows(root):
    out = []
    for tw in root.iter("table-wrap"):
        label = text_of(tw.find("label")) if tw.find("label") is not None else ""
        cap = tw.find("caption")
        caption = text_of(cap) if cap is not None else ""
        rows = []
        for tr in tw.iter("tr"):
            cells = [text_of(c) for c in tr if c.tag in ("td", "th")]
            if cells:
                rows.append(cells)
        foot = text_of(tw.find("table-wrap-foot")) if tw.find("table-wrap-foot") is not None else ""
        out.append((label, caption, rows, foot))
    return out


def sentences(text):
    return re.split(r"(?<=[.;])\s+(?=[A-Z(])", text)


def card(rec, qid, region_pat, analyte_pat, max_rows=5):
    """Return (lines, stage1_reject_reason or None)."""
    pmcid = rec["pmcid"]
    if not pmcid:
        return [f"[{rec['rank']}] no PMCID"], "no full text (no PMCID)"
    body = cached_fulltext(pmcid)
    if not body:
        return [f"[{rec['rank']}] {pmcid} no cached full text"], "open-access full text unavailable (failed in every prefetch pass)"
    try:
        root = ET.fromstring(body)
    except ET.ParseError as e:
        return [f"[{rec['rank']}] {pmcid} XML parse error {e}"], "open-access full text unavailable (XML parse error)"
    full = text_of(root)
    head = f"[{rec['rank']}] {pmcid} {rec['year']} {rec['license'] or 'license n/a'} | {rec['title'][:110]}"
    if not re.search(SPECIES[qid], full, re.I):
        return [head], "no species term"
    if not re.search(r"HPLC|chromatograph|LC-MS|liquid chromatography", full, re.I):
        return [head], "no HPLC/chromatography term"
    lines = [head]
    sents = sentences(full)
    pick = lambda pat, n: [s[:230] for s in sents if re.search(pat, s, re.I)][:n]
    lines += ["  animals: " + s for s in pick(r"(Sprague|Wistar|Long.Evans|C57|129|male|female|weeks? old|week.old|body weight|\bg\b.*rats|adult)", 3)]
    lines += ["  assay:   " + s for s in pick(r"HPLC.*(tissue|homogen|dissect)|(tissue|homogen).*HPLC|electrochemical", 2)]
    shown = 0
    lines.append(f"  region-term mentions in full text: {len(re.findall(region_pat, full, re.I))}")
    for label, caption, rows, foot in table_rows(root):
        everything = caption + " " + " ".join(" ".join(r) for r in rows)
        inclusive = re.search(region_pat, everything, re.I) and re.search(analyte_pat, everything, re.I)
        hit = [r for r in rows if re.search(r"\d", " ".join(r)) and (re.search(analyte_pat, " ".join(r), re.I) or inclusive)]
        if inclusive and hit and shown < max_rows:
            lines.append(f"  TABLE {label} {caption[:140]}")
            for r in rows[:2]:
                lines.append("    header: " + " | ".join(r)[:250])
            for r in hit[:4]:
                lines.append("    row:    " + " | ".join(r)[:260])
            if foot:
                lines.append("    foot:   " + foot[:160])
            shown += 1
    for s in [s for s in sents if re.search(region_pat, s, re.I) and re.search(analyte_pat, s, re.I) and re.search(r"(ng/g|ng/mg|pmol/mg|nmol/g|µg/g|ug/g|ng per)", s, re.I)][:3]:
        lines.append("  TEXT: " + s[:260])
    return lines, None


REGION = {"Q-PFC": r"prefrontal|\bPFC\b|\bmPFC\b", "Q-STRM": r"striat|caudate|\bCPu\b", "Q-STRR": r"striat|caudate|\bCPu\b"}
ANALYTE = {"Q-PFC": r"\bDA\b|dopamine|\bNE\b|\bNA\b|norepinephrine|noradrenaline", "Q-STRM": r"\bDA\b|dopamine", "Q-STRR": r"\bDA\b|dopamine"}


FULLTEXT = CACHE / "fulltext"


def cached_fulltext(pmcid):
    p = FULLTEXT / f"{pmcid}.xml"
    return p.read_bytes() if p.exists() else None


AWS = "https://pmc-oa-opendata.s3.amazonaws.com"


def prefetch(qid, passes=3, wait=120, pause=0.3):
    """Fetch full text for every listed record (Errata 3 and 4).

    Primary route: the PMC Open Access Subset on AWS Open Data (NCBI's own distribution of the
    same JATS XML; host family *.amazonaws.com is allowed in this session), versions 1 to 3, with
    the metadata JSON that carries the license code. Fallback: Europe PMC fullTextXML. Failed
    records are tried again in later passes. A record that fails in every pass is unavailable.
    Every attempt is logged. Screening reads only the cache."""
    import time
    from .retrieve import BASE, fetch
    FULLTEXT.mkdir(parents=True, exist_ok=True)
    recs = [r for r in load_list(qid) if r["pmcid"]]
    last = {}
    todo = [r for r in recs if not (FULLTEXT / f"{r['pmcid']}.xml").exists()]
    for ps in range(1, passes + 1):
        failed = []
        for r in todo:
            pm, got = r["pmcid"], False
            for v in (1, 2, 3):
                url = f"{AWS}/{pm}.{v}/{pm}.{v}.xml"
                status, body = fetch(url, f"{qid} prefetch AWS pass {ps} rank {r['rank']} v{v}", LOG, CACHE, pause=pause)
                last[pm] = status
                if status == 200 and body:
                    (FULLTEXT / f"{pm}.xml").write_bytes(body)
                    st2, js = fetch(f"{AWS}/{pm}.{v}/{pm}.{v}.json", f"{qid} prefetch AWS metadata rank {r['rank']} v{v}", LOG, CACHE, pause=pause)
                    if st2 == 200 and js:
                        (FULLTEXT / f"{pm}.json").write_bytes(js)
                    got = True
                    break
                if status != 404:  # 404 means this version does not exist; anything else is a server problem
                    break
            if not got and last.get(pm) in (403, 404):
                # not in the AWS subset: try Europe PMC once in this pass
                status, body = fetch(f"{BASE}/{pm}/fullTextXML", f"{qid} prefetch Europe PMC fallback pass {ps} rank {r['rank']}", LOG, CACHE, pause=pause)
                last[pm] = status
                if status == 200 and body:
                    (FULLTEXT / f"{pm}.xml").write_bytes(body)
                    got = True
            if not got:
                failed.append(r)
        print(f"{qid} pass {ps}: attempted {len(todo)}, failed {len(failed)}", flush=True)
        todo = failed
        if not todo:
            break
        if ps < passes:
            time.sleep(wait)
    with (LISTS / f"{qid}_unavailable.tsv").open("w", encoding="utf-8") as fp:
        fp.write("rank\tpmcid\tlast_status\n")
        for r in todo:
            fp.write(f"{r['rank']}\t{r['pmcid']}\t{last.get(r['pmcid'], '')}\n")
    print(qid, "unavailable after", passes, "passes:", len(todo))


UNITS = r"(ng/g|ng/mg|pmol/mg|nmol/g|µg/g|ug/g|ng per|pg/mg|fmol/mg|nmol/mg|μg/g|ng/ mg)"


def summary_line(rec, qid):
    """One line of feature counts. No decision is made here."""
    pmcid = rec["pmcid"]
    if not pmcid:
        return f"[{rec['rank']}] no PMCID | {rec['title'][:70]}", "no full text (no PMCID)"
    body = cached_fulltext(pmcid)
    if not body:
        return f"[{rec['rank']}] {pmcid} no cached full text | {rec['title'][:70]}", "open-access full text unavailable (failed in every prefetch pass)"
    try:
        root = ET.fromstring(body)
    except ET.ParseError:
        return f"[{rec['rank']}] {pmcid} XML parse error | {rec['title'][:70]}", "open-access full text unavailable (XML parse error)"
    full = text_of(root)
    rat = len(re.findall(r"\brats?\b", full, re.I))
    mouse = len(re.findall(r"\bmice\b|\bmouse\b", full, re.I))
    hplc = bool(re.search(r"HPLC|chromatograph|LC-MS|liquid chromatography", full, re.I))
    reg = len(re.findall(REGION[qid], full, re.I))
    tab_hits = 0
    for label, caption, rows, foot in table_rows(root):
        everything = caption + " " + " ".join(" ".join(r) for r in rows)
        # inclusive: region and analyte anywhere in caption, header or rows, and some digits
        if re.search(REGION[qid], everything, re.I) and re.search(ANALYTE[qid], everything, re.I) and re.search(r"\d+\.?\d*\s*(±|\+/-|\()", everything):
            tab_hits += 1
    txt_hits = sum(1 for x in sentences(full) if re.search(REGION[qid], x, re.I) and re.search(ANALYTE[qid], x, re.I) and re.search(UNITS, x, re.I))
    line = (f"[{rec['rank']}] {pmcid} {rec['year']} rat={rat} mouse={mouse} hplc={int(hplc)} region_mentions={reg} "
            f"value_tables={tab_hits} value_sentences={txt_hits} | {rec['title'][:72]}")
    reject = None
    if not re.search(SPECIES[qid], full, re.I):
        reject = "no species term"
    elif not hplc:
        reject = "no HPLC/chromatography term"
    return line, reject


SCREEN = ROOT / "evidence/phase011/screening.tsv"
SCREEN_COLUMNS = ["query", "rank", "pmcid", "year", "title", "decision", "rule_or_reason", "automated_reject"]


def decide(qid, rank, decision, reason, automated=""):
    """Append one screening decision. Ranks must be logged consecutively (no skipping)."""
    recs = load_list(qid)
    rank = int(rank)
    done = []
    if SCREEN.exists():
        with SCREEN.open(encoding="utf-8") as fp:
            done = [int(r["rank"]) for r in csv.DictReader(fp, delimiter="\t") if r["query"] == qid]
    expected = (max(done) + 1) if done else 1
    if rank != expected:
        raise SystemExit(f"{qid}: next rank to log is {expected}, not {rank}; no skipping or reordering")
    rec = recs[rank - 1]
    new = not SCREEN.exists()
    with SCREEN.open("a", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        if new:
            w.writerow(SCREEN_COLUMNS)
        w.writerow([qid, rank, rec["pmcid"], rec["year"], rec["title"], decision, reason, automated])


MEASUREMENTS = ROOT / "evidence/phase011/measurements.tsv"
MEAS_COLUMNS = ["source_id", "query", "pmcid", "doi", "license", "species", "strain", "sex", "age_or_weight", "region", "method",
                "analyte", "group", "mean", "error", "error_type", "n", "unit", "salt", "locator", "read_level", "check_phrase", "flags"]
READ_LEVELS = ("OA full text (script-extracted, checked)", "abstract (verbatim Europe PMC)")


def add_measurement(**row):
    """Validate and append one measurement row (PROTOCOL.md section 5). Raises on any violation."""
    from .engine import UNITS
    missing = [c for c in MEAS_COLUMNS if c not in row]
    if missing:
        raise ValueError(f"missing fields {missing}")
    if row["query"] not in QUERIES:
        raise ValueError("query must be one of the frozen queries")
    if row["analyte"] not in ("DA", "NE"):
        raise ValueError("analyte must be DA or NE")
    if row["analyte"] == "NE" and row["query"] != "Q-PFC":
        raise ValueError("NE rows are for PFC sources only")
    if row["unit"] not in UNITS:
        raise ValueError(f"unit {row['unit']!r} is not an accepted per-gram wet tissue unit")
    float(row["mean"])
    if row["error_type"] not in ("SEM", "SD", "unstated"):
        raise ValueError("error_type must be SEM, SD or unstated")
    if row["read_level"] not in READ_LEVELS:
        raise ValueError("read_level must be one of " + str(READ_LEVELS))
    if not str(row["locator"]).strip() or not str(row["pmcid"]).strip():
        raise ValueError("locator and pmcid are required")
    if len(str(row["check_phrase"]).split()) > 25:
        raise ValueError("check phrase longer than 25 words")
    if row["species"] not in ("rat", "mouse"):
        raise ValueError("species must be rat or mouse")
    new = not MEASUREMENTS.exists()
    MEASUREMENTS.parent.mkdir(parents=True, exist_ok=True)
    with MEASUREMENTS.open("a", newline="", encoding="utf-8") as fp:
        w = csv.writer(fp, delimiter="\t", lineterminator="\n")
        if new:
            w.writerow(MEAS_COLUMNS)
        w.writerow([row[c] for c in MEAS_COLUMNS])


def main():
    cmd = sys.argv[1]
    qid = sys.argv[2]
    if cmd == "search":
        run_search(qid)
    elif cmd == "prefetch":
        prefetch(qid)
    elif cmd == "lines":
        lo, hi = int(sys.argv[3]), int(sys.argv[4])
        for rec in load_list(qid)[lo:hi]:
            line, reject = summary_line(rec, qid)
            print(line + (f"  >> AUTO-REJECT: {reject}" if reject else ""))
    elif cmd == "decide":
        decide(qid, sys.argv[3], sys.argv[4], sys.argv[5], sys.argv[6] if len(sys.argv) > 6 else "")
        print("logged", qid, sys.argv[3], sys.argv[4])
    elif cmd == "cards":
        lo, hi = int(sys.argv[3]), int(sys.argv[4])
        recs = load_list(qid)[lo:hi]
        for rec in recs:
            lines, reject = card(rec, qid, REGION[qid], ANALYTE[qid])
            print("\n".join(lines))
            if reject:
                print("  >> AUTOMATED REJECT:", reject)
            print()


if __name__ == "__main__":
    main()

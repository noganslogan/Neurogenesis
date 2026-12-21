"""Process human context only. No concentration or kinetic inference."""
import argparse
import csv
import hashlib
import io
from pathlib import Path
import subprocess
import tempfile
import zipfile

import numpy as np

BASE = Path(__file__).resolve().parent
RAW = BASE / "raw"
GENES = {"TH", "DBH", "SLC6A2", "SLC6A3", "SLC18A2", "MAOA", "MAOB", "COMT"}
REGIONS = {"LC", "VTA", "SNC", "Pu", "Acb", "HCd", "BCd", "TCd", "MFG-i", "MFG-s", "SFG-m", "SFG-l"}
MAPS = ["D1_SCH23390_hc13_kaller", "D2_flb457_hc37_smith", "D2_flb457_hc55_sandiego",
        "DAT_fpcit_hc174_dukart_spect", "NAT_MRB_hc77_ding"]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def verify(path, expected):
    if digest(path) != expected:
        raise ValueError(f"SHA256 mismatch for {path}")


def rows(data):
    return list(csv.DictReader(io.StringIO(data.decode("utf-8"))))


def subset(path):
    """Keep original probe IDs, values, flags and sample order without recomputing normalization."""
    with zipfile.ZipFile(path) as z:
        parts = {"SampleAnnot.csv": z.read("SampleAnnot.csv"), "Readme.txt": z.read("Readme.txt")}
        probes = z.read("Probes.csv")
        ids = {r["probe_id"].encode() for r in rows(probes) if r["gene_symbol"] in GENES}
        for name in ["Probes.csv", "MicroarrayExpression.csv", "PACall.csv"]:
            with z.open(name) as stream:
                header = stream.readline() if name == "Probes.csv" else b""
                parts[name] = header + b"".join(line for line in stream if line.partition(b",")[0] in ids)
    # Stored, fixed timestamps for reproducible subset hashes.
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as out:
        for name, data in parts.items():
            member = zipfile.ZipInfo(name)
            member.create_system = 3
            out.writestr(member, data)
    return buf.getvalue()


def acquire(item, scratch, mirror):
    name = item["original"]
    source = mirror / name if mirror else scratch / name
    if not mirror:
        subprocess.run(["curl", "-fsSL", "--max-time", "360", "--retry", "3",
                        "-o", str(source), item["url"]], check=True)
    verify(source, item["original_sha256"])
    out = scratch / "product"
    out.write_bytes(subset(source) if item["donor"] else source.read_bytes())
    verify(out, item["cached_sha256"])
    out.replace(RAW / item["cached"])


def write(name, header, payload):
    with (BASE / name).open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(payload)


def hansen():
    matrix = np.loadtxt(RAW / "receptor_data_scale100.csv", delimiter=",")
    if matrix.shape != (100, 19) or not np.isfinite(matrix).all():
        raise ValueError("Unexpected scale100 matrix")
    d1, a, b, dat, net = [np.loadtxt(RAW / (f + ".csv"), delimiter=",").reshape(100) for f in MAPS]
    def z(arr):
        return (arr - arr.mean(axis=0)) / arr.std(axis=0)
    d2 = (z(a)*37 + z(b)*55)/92
    targets = np.column_stack([d1, d2, dat, net])
    np.testing.assert_allclose(targets, matrix[:, [8,9,10,16]], rtol=1e-10, atol=1e-12)
    write("hansen_summary.csv", ["target", "parcels", "minimum", "median", "maximum", "negative_count"],
          [(label,len(x),x.min(),np.median(x),x.max(),sum(x < 0))
           for label,x in zip(["D1","D2","DAT","NET"],targets.T)])


def allen(items):
    inventory, summaries = [], []
    for item in items:
        donor = item["donor"]
        if not donor:
            continue
        with zipfile.ZipFile(RAW / item["cached"]) as z:
            samples = rows(z.read("SampleAnnot.csv"))
            mapping = {p["probe_id"]:p["gene_symbol"] for p in rows(z.read("Probes.csv"))}
            regions = np.array([s["structure_acronym"] for s in samples])
            matrices = []
            for name in ["MicroarrayExpression.csv", "PACall.csv"]:
                data = z.read(name).decode().splitlines()
                vectors = {k: np.fromstring(v, sep=",") for k,v in (r.split(",",1) for r in data)}
                if len(vectors) != len(data) or set(vectors) != set(mapping):
                    raise ValueError("Probe alignment error")
                if not all(len(x) == len(samples) and np.isfinite(x).all() for x in vectors.values()):
                    raise ValueError("Sample alignment or missing data error")
                matrices.append(vectors)
        expr, flags = matrices
        if set(mapping.values()) != GENES or not np.isin(list(flags.values()), [0,1]).all():
            raise ValueError("Check gene names and PACall flags")
        inventory.append((donor,len(samples),len(mapping),int(np.isin(regions,list(REGIONS)).sum())))
        for region in sorted(REGIONS.intersection(regions)):
            selected = regions == region
            for probe, gene in sorted(mapping.items()):
                x = expr[probe][selected]
                p = flags[probe][selected].astype(bool)
                summaries.append((donor,region,gene,probe,len(x),sum(p),np.median(x),
                                  np.median(x[p]) if p.any() else ""))
    write("allen_inventory.csv",["donor","all_samples","probes","regional_samples"],inventory)
    write("allen_by_probe.csv",["donor","acronym","gene","probe","samples","present",
                               "median_log2_all","median_log2_present"],summaries)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--fetch", action="store_true", help="rebuild the cache via HTTPS")
    parser.add_argument("--mirror", type=Path, help="rebuild from original files already downloaded")
    args = parser.parse_args()
    items = rows((BASE / "sources.csv").read_bytes())
    RAW.mkdir(exist_ok=True)
    for item in items:
        if args.fetch or args.mirror:
            with tempfile.TemporaryDirectory(dir=BASE) as temp:
                acquire(item, Path(temp), args.mirror)
        verify(RAW / item["cached"], item["cached_sha256"])
    hansen()
    allen(items)
    print("Human context verified. No calibration or validation rows.")


if __name__ == "__main__":
    main()

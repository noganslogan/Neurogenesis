"""Record versions, source and data digests for this actual output directory."""
import hashlib
import json
import platform
import subprocess
from importlib.metadata import version
from pathlib import Path
from .engine import OUT

def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    root=Path("experiments/phase05b1")
    sources=[*root.glob("*.py"),root/"step.c",root/"run_all.sh",root/"PROTOCOL.md",root/"inputs.tsv",root/"requirements.txt",
             *Path("neurogenesis").glob("*.py"),*Path("neurogenesis/data").glob("*.tsv"),
             Path("tests/test_phase05b1.py"),Path("evidence/figure_readings.csv"),
             Path("results/phase-0.1/reproduction/traces.csv"),
             *Path("results/phase-0.2C-1").glob("pulses_control_*.csv")]
    manifest=dict(reference_commit="714fec41d8c0d9eb00d9f6f91340873038437112",
        protocol_commit="a9d168a584a8339b908a64b44c7cfba49920c81f",
        versions={k:version(k) for k in ["numpy","scipy","pandas","sympy","matplotlib","openpyxl"]},
        python=platform.python_version(),platform=platform.platform(),compiler=subprocess.check_output(["cc","--version"],text=True).splitlines()[0],
        seeds="deterministic; no random sampling",source_sha256={str(p):digest(p) for p in sorted(sources)},
        output_sha256={p.name:digest(p) for p in sorted(OUT.iterdir()) if p.is_file() and p.name!="manifest.json"})
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
if __name__=="__main__":main()

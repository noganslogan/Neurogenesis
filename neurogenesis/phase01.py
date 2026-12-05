"""Run Phase 0.1 experiments into a fresh directory."""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
from importlib.metadata import version
import json
import platform
from pathlib import Path
import subprocess
import sys

from .reproduce import ROOT

BASELINE = "05b742bf1a5469d0fc60adbc29703a3d2f436369"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def manifest(out, inputs, command, protocol, extra_packages=()):
    packages = ("numpy", "scipy", "matplotlib", *extra_packages)
    info = {
        "started_from_reference": BASELINE,
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(),
        "git_head_at_execution": git("rev-parse", "HEAD"),
        "tracked_and_untracked_status_at_execution": git("status", "--porcelain"),
        "command": command,
        "python": sys.version,
        "platform": platform.platform(),
        "packages": {name: version(name) for name in packages},
        "protocol": protocol,
        "input_sha256": {path: digest(ROOT / path) for path in sorted(inputs)},
        "output_sha256": {p.relative_to(out).as_posix(): digest(p)
                          for p in sorted(out.rglob("*")) if p.is_file() and p.name != "manifest.json"},
    }
    (out / "manifest.json").write_text(json.dumps(info, indent=2) + "\n", encoding="utf-8")


def run(suite, out):
    from . import discrepancy, sensitivity, validation

    experiment = {"discrepancy": discrepancy, "sensitivity": sensitivity, "validation": validation}[suite]
    out.mkdir(parents=True, exist_ok=False)
    experiment.run(out)
    inputs = {
        "neurogenesis/phase01.py", "neurogenesis/model.py", "neurogenesis/protocols.py",
        "neurogenesis/reproduce.py", "neurogenesis/data/parameters.tsv", "neurogenesis/data/states.tsv",
        "requirements-phase01-lock.txt", "requirements-validation.txt", "manifests/experiments.tsv",
        "requirements.txt", f"neurogenesis/{suite}.py", *experiment.INPUTS,
    }
    manifest(out, inputs, ["python", "-m", "neurogenesis.phase01", suite, str(out)],
             experiment.PROTOCOL, experiment.PACKAGES)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=("discrepancy", "sensitivity", "validation"))
    parser.add_argument("out", type=Path, help="New output directory")
    args = parser.parse_args()
    run(args.suite, args.out)

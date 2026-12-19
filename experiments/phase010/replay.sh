#!/usr/bin/env bash
# Run from the repository root. Refuse to overwrite an old run.
set -euo pipefail
dest=${1:?Supply a new destination}
mkdir "$dest"
export OPENBLAS_NUM_THREADS=1
exec > >(tee "$dest/replay.log") 2>&1
python --version
python -m pip list --format=freeze > "$dest/packages.txt"
sha256sum -c manifests/phase09-sha256.txt > "$dest/prior.log"
python -m experiments.phase010.registry "$dest/registry.csv"
cmp "$dest/registry.csv" evidence/phase010/registry.csv
python -m experiments.phase010.run "$dest/raw"
python -m experiments.phase010.score "$dest/raw" "$dest/scores"
python -m experiments.phase010.diagnose "$dest"
python -m experiments.phase010.geometry "$dest"
python - "$dest" <<'PY'
import sys, hashlib
from pathlib import Path
root=Path(sys.argv[1])
files=[p for d in ('raw','scores','diagnostics','anatomy') for p in (root/d).glob('*')]
other=Path('results/phase-0.10')
assert {p.relative_to(root) for p in files}=={p.relative_to(other) for d in ('raw','scores','diagnostics','anatomy') for p in (other/d).glob('*')}
changed=[str(p) for p in files if p.read_bytes()!=(other/p.relative_to(root)).read_bytes()]
print('Compared',len(files),'files. Changed:',changed)
assert not changed, 'Inspect platform, serialization, solver and numerical drift before interpretation'
PY

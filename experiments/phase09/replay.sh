#!/usr/bin/env bash
# Run from repository root. Output must be a fresh directory.
set -euo pipefail
export OPENBLAS_NUM_THREADS=1
out=${1:?provide a new output folder}
mkdir "$out"
for task in benchmark diagnose analysis atlas score attribute fate; do
    args=("$out/$task")
    if [[ $task == score ]]; then args=("$out/scores" atlas); fi
    python -m "experiments.phase09.$task" "${args[@]}" >"$out/$task.log" 2>&1
    echo "completed $task"
done
python -m experiments.phase09.verify "$out" >"$out/verify.log" 2>&1
python - "$out" <<'PY'
import sys, hashlib
from pathlib import Path
archive=Path('results/phase-0.9')
new=Path(sys.argv[1])
def digests(folder):
    return {str(p.relative_to(folder)):hashlib.sha256(p.read_bytes()).hexdigest()
            for p in folder.glob('*/*') if p.suffix in ('.npz','.json')}
old,rerun=digests(archive),digests(new)
print('original',len(old),'replayed',len(rerun))
for k in sorted(old.keys()|rerun.keys()):
    if old.get(k)!=rerun.get(k):
        print('DIFFERENCE',k)
if old!=rerun:
    raise SystemExit(1)
print('identical NPZ and JSON files')
PY

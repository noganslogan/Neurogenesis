#!/usr/bin/env bash
set -euo pipefail
export NG05B1_OUT="${1:-$(mktemp -d)}"
export OPENBLAS_NUM_THREADS=1
mkdir -p "$NG05B1_OUT"
printf 'Run output: %s\n' "$NG05B1_OUT"
run() {
    local logname="$1"
    shift
    "$@" >"$NG05B1_OUT/$logname.log" 2>&1 || { cat "$NG05B1_OUT/$logname.log"; return 1; }
}
run baseline python -m experiments.phase05b1.baseline
run publication python -m experiments.phase05b1.publication
for stage in isolated factorial alternatives; do
    run "$stage" python -m experiments.phase05b1.screen "$stage"
done
for stage in refine diagnostics verify score supplement confirm pairs probes; do
    run "$stage" python -m "experiments.phase05b1.$stage"
done
run tests python -m unittest discover -s tests -v
python -m experiments.phase05b1.manifest
cat "$NG05B1_OUT/hypothesis_verdicts.csv"
tail -n 4 "$NG05B1_OUT/tests.log"

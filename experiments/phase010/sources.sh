#!/usr/bin/env bash
# Run in a disposable working copy. Never overwrite committed source tables.
set -euo pipefail
dest=${1:?Supply a new destination outside the checkout}
mkdir "$dest"
dest=$(realpath "$dest")
root=$PWD
base=experiments/phase010/sources
mkdir -p "$dest/experiments/phase010"
cp -R "$base" "$dest/experiments/phase010/"
ln -s "$root/evidence" "$dest/evidence"
ln -s "$root/results" "$dest/results"
exec > >(tee "$dest/sources.log") 2>&1
cd "$dest/$base"
if [[ -n ${SOURCE_CACHE:-} ]]; then
  for d in anatomy zen dry atlas evoked fate dialysis; do
    mkdir -p "$d/raw"
    cp -R "$SOURCE_CACHE/$d/raw/." "$d/raw/"
  done
  opts=()
else
  opts=(--fetch)
  python prior/acquire.py
fi
python anatomy/anatomy.py
python prior/extract.py
python dialysis/extract.py "${opts[@]}"
python zen/west.py --repo "$root"
python zen/acquire.py
python dry/acquire.py
python dry/analyze.py
python atlas/atlas.py "${opts[@]}"
python atlas/summarize.py
python evoked/evoked.py "${opts[@]}"
python evoked/compare.py "$root"
python fate/process.py "${opts[@]}" --root "$root"
python fate/first_pass.py --root "$root"
for f in anatomy/geometry prior/measurements dialysis/measurements zen/{west_summary,west_animals,kuiper_table6,kuiper_figures,lopez_summary} dry/{optical,photometry,units,mice} atlas/{allen_inventory,allen_by_probe,allen_region_probe,hansen_summary} evoked/{measurements,recovery} fate/{net,phase09,tracer,first_pass}; do
  cmp "$f.csv" "$root/$base/$f.csv"
done
echo 'Matched all 22 numerical source tables'

# Reproduce NE-R1 and CA-R0

Use a full clone with the historical phase-0.5b-1 remote ref. From the repository root in a fresh Python 3.12 environment run

```bash
python -m pip install -r requirements-phase01-lock.txt
export OPENBLAS_NUM_THREADS=1
python -m unittest discover -s tests -v
python -m experiments.phase09.example
bash experiments/phase09/replay.sh /tmp/ca-replay
sha256sum -c manifests/phase09-sha256.txt
```

Choose a new directory on every run. The script rejects existing output folders. On a different runtime the last hash comparison can report numerical or serialization drift. Inspect differences before drawing scientific conclusions. The [register](PROTOCOL.md) was frozen at 7e7916b. The [checkpoint ledger](../../evidence/phase09/checkpoints.tsv) maps the GitHub commits and content trees. Six significant digits suffice for inspecting the contrasts. Scores use full precision.

Individual commands, in dependency order, are

```bash
export OPENBLAS_NUM_THREADS=1
dest=$(mktemp -d)
python -m experiments.phase09.benchmark "$dest/benchmark"
python -m experiments.phase09.diagnose "$dest/diagnose"
python -m experiments.phase09.analysis "$dest/analysis"
python -m experiments.phase09.atlas "$dest/atlas"
python -m experiments.phase09.score "$dest/scores" atlas
python -m experiments.phase09.attribute "$dest/attribute"
python -m experiments.phase09.fate "$dest/fate"
python -m experiments.phase09.verify "$dest"
python -m experiments.phase09.rest
python -m experiments.phase09.figure "$dest" "$dest/contrasts.png"
```

Use the checked-in parameters. The development command python -m experiments.phase09.registry regenerates evidence/phase09/parameters.tsv in place. Solver logs and schemas under results/phase-0.9 reflect the executed local paths. Baseline used Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. Only the uncertainty run draws random values, using NumPy default_rng(190926). Four processes execute independent scenarios. Integration restarts at each drive change. Public segment duration is seconds. The maximum-step argument is seconds. Rates use hours.

## Python API

```python
from neurogenesis_ca import CentralDAModel, CentralNEModel, CoupledCatecholamineModel
from experiments.phase09.common import SUSTAIN
from experiments.phase09.atlas import SCHEDULES
from neurogenesis import model as best

original = best.equilibrium()
ne = CentralNEModel(region="pfc").equilibrium()
m = CoupledCatecholamineModel(region="pfc")
baseline = m.equilibrium()
rates_of_change, fluxes = m.evaluate(baseline, drive=(1, 5))
acute = m.simulate(SUSTAIN, parameters={"net": 0.5}, initial=baseline)
settled = m.changed(net=0.5).simulate(SUSTAIN)
trains = m.simulate(SCHEDULES["spaced"])
print(acute["eda"], settled["rel_d"])
```

A custom region is a mapping with the same four keys as a regional JSON row. All rate overrides are absolute in registry units. The dat and net controls scale carrier ceilings. dat_i and net_i are competitive I/Ki, distinct from substrate Km, capacity or doses. Set cross, corelease and dn to zero for independent dynamics. Regional DAT uses the reference Km to derive the unperturbed capacity. d_dat_v and str_slope are immutable provenance inputs here. An isolated D model retains zero placeholders for N states. Supply a compatible initial vector. Equilibration assumes the configured tonic drives and uses the seed pterin total. Highly perturbed models can lack a steady state.

## Raw records

Each NPZ member is a float64 sample matrix. Use numpy.load with allow_pickle=False and read schema.json beside it. Coupled files use columns 0 seconds, 1–2 drive, 3–24 states, 25–47 rates, 48–70 integrated rates, 71 live amount residual. The first row uses the new drive at its initial state. A switch timestamp stores the preceding segment's rate. Integrated fluxes are solver states, independent of display sampling. Vesicle stores are host-equivalent µM. Multiply by host volume fraction for amount per litre of tissue, divide by ves for lumen µM. Endpoints are sampled, so the frozen peak can underestimate the continuous maximum. Recovery null denotes censoring. Derived delta_d and delta_n are concentration changes. Cumulative amounts are µmol/L tissue. Stored rates, states and drives permit time-varying ratios, net accumulation and recovery recalculation under alternative definitions.

atlas/*single.json includes acute and chronic arms. *combined.json includes compensation. *roots.json retains every attempted bracket point. *protocols.npz holds all additional schedules. Matching parameter dictionaries override the defaults in the registry. Analysis output order and SVD are explicit in sensitivity.json. The paired file columns are signed H5, H6 and H12 contrasts in that order. Fate source coordinates are D terminal DA, N terminal DA and extracellular DA, respectively. Comparisons under attribute, fate, diagnose and rest are post hoc. The original biological targets, risk of overlap and verdicts are preserved separately.

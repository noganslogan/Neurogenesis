# Human verification guide — Noah Logan, personally, on Windows 11

**Status: human verification has NOT occurred yet.** This guide is the script
for doing it. Nothing in here is a claim that you have done it. When you finish
(or stop partway), fill in the template in §9 honestly — a partial verification
recorded accurately is worth more than a complete one recorded loosely.

**What this proves if it passes:** that on your own machine, from a fresh copy
of the code, the numbers in the manuscript come out as reported. That is
*reproducibility of the computation*.

**What it does not prove:** that the model is biologically correct, that the
parameters are the original authors' values, that Figure 7 is resolved (it
isn't — see §7), or anything about ADHD, disease, or clinical use. It also
does not make the work blind or independent: most targets were seen before
the scoring protocol was frozen, and that stays true no matter how cleanly
your rerun goes.

**Windows warning, up front:** every command below was written from the
repository's own documentation, which was produced and tested on Linux.
The PowerShell versions here are **untested on Windows** unless a step says
otherwise. If a Windows-specific step fails, that is a documentation/platform
problem to record — it is not automatically a science problem, and it is not
your fault. Record it in the template (§9) and move on or stop.

---

## 0. The exact thing you are verifying

- Repository: `https://github.com/noganslogan/Neurogenesis`
  (from `CITATION.cff` in the repo).
- Manuscript branch: `publication/phase-1.5` (Phase 1.5 corrections on top of
  `publication/phase-1.3` remote `56b08ab…`). Record the exact HEAD you clone; the numbers below are
  the Phase 1.2/1.3 numbers and Phase 1.5 does not change them.
- Archived software: **v0.3.0**, frozen commit
  `1c408d1ef1946eabc504dac14c61b57fe4ff955b`,
  DOI [10.5281/zenodo.25034987](https://doi.org/10.5281/zenodo.25034987).
  **Phase 1.2, 1.3 and 1.5 analyses are NOT in that DOI.** Do not describe
  the DOI as containing them, ever, including in your verification record.
- Headline numbers you will check:
  - **45/52** printed targets pass prespecified tolerances (7 fail).
  - **25/27** of the targets classified as neither calibration targets nor
    structural/algebraic consequences pass. This is **not** 93% accuracy,
    not 25 independent validations, and not blind prediction. Targets are
    correlated, tolerances differ per target, two passing pterin values
    (bh2 41 µM, bh4 319 µM) may overlap unknown cofactor calibration
    (23 passes lack that caveat), and most targets were examined before
    the protocol froze.
  - **21/23** after a secondary deduplication (removing the qualitative
    target, one duplicate knockout store, the derived bolus ratio, one
    member of the conserved pterin pair), and **18/20** under a stricter
    count that also removes one member of the tyrosine-percentage partition
    and counts each meal range as one unit. Both are post hoc sensitivity
    counts from the manuscript; neither replaces the frozen 45/52 and
    25/27, and neither is an accuracy estimate.
  - **0.489365%** maximum absolute relative deviation across **only the
    four** p. 11 vesicular equilibrium values. Not overall model accuracy.
  - **42 tests** in the archived test suite, all passing.

## 1. Prerequisites

You need, on your Windows 11 PC:

1. **Git** (to clone the repo). Check in PowerShell: `git --version`
   *(untested on Windows)*. If missing, install Git for Windows from the
   official site, then reopen PowerShell.
2. **Python 3.12.** The repo README says "using Python 3.12";
   `requirements-phase01-lock.txt` records the executed environment as
   **Python 3.12.16 on Linux x86-64**; the Phase 1.3 package used Python
   3.12.3; Phase 1.2 manifests record Python 3.13.18 with the same
   numpy/scipy pins. So: use a 3.12.x if you can. If you only have another
   version, you can still run it — just record the exact version in §9,
   because then your run is a slightly different environment than the
   documented one. Check: `py -3.12 --version` or `python --version`
   *(untested on Windows)*.
3. **Internet access** for the clone and for `pip` to download packages.
4. **Disk space:** the repo is small (manuscript ~2.6 MB, Phase 1.2 results
   ~1.4 MB, evidence ~2.3 MB in the copy this guide was written from), but
   the Python packages (numpy/scipy/matplotlib) are a few hundred MB.
5. **Optional: GNU Octave** — needed only for one step
   (`ed_yaokim`, the Yao & Kim cross-implementation, documented with
   Octave 8.4.0). If you don't install it, that one step will fail with a
   missing-`octave-cli` error. That exact failure already happened in the
   Phase 1.3 environment and is preserved in the repo logs; it does not
   invalidate the other steps. Decide before you start whether you're
   verifying with or without Octave, and record the decision.

You do **not** need: admin rights (a per-user Python/Git install is fine),
any paid software, or to edit any code. If a step seems to require editing
code to make numbers match, **stop** — that is a discrepancy to record,
not something to fix silently.

## 2. Clone the correct branch — into a fresh folder

**Why a fresh folder:** the reproduction commands *write into* the repo's
result directories (the manuscript says so explicitly: "reviewers should
use a fresh clone or copy if they wish to preserve committed outputs").
So verify in a throwaway clone, never in a copy you care about, and never
commit/push from it.

In PowerShell *(all untested on Windows)*:

```powershell
cd $HOME
git clone --branch publication/phase-1.5 https://github.com/noganslogan/Neurogenesis.git Neurogenesis-verify
cd Neurogenesis-verify
git rev-parse HEAD
git status
```

- `git rev-parse HEAD` prints the exact commit you are verifying — write it
  in your sign-off record. (The Phase 1.3 predecessor was `56b08ab…`.) If it
  doesn't, **stop and record what it printed** — you may be looking at a
  different state than this guide describes, and the expected numbers
  below may not apply.
- `git status` should say the working tree is clean. If it doesn't, stop
  and record that too.

*What this proves:* you're checking the same code the manuscript describes.
*What it doesn't:* anything about whether that code is right.

## 3. Create the environment and install exact pinned versions

Still in the `Neurogenesis-verify` folder, in PowerShell
*(untested on Windows)*:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python --version
python -m pip install --upgrade pip
python -m pip install -r requirements-phase01-lock.txt
python -m pip install "PyMuPDF==1.26.6" "sympy==1.14.0"
python -m pip freeze
```

Notes, in plain English:

- A "venv" is a private folder of Python packages for this project only,
  so nothing else on your PC is touched. `Activate.ps1` switches your
  PowerShell window to use it; you'll see `(.venv)` at the prompt. If
  PowerShell refuses to run the activation script (execution policy),
  that is a known Windows annoyance — record the error, and either use
  the documented workaround you trust or call the venv Python directly
  as `.\.venv\Scripts\python.exe` in place of `python` below. Either way,
  record what you did. *(Untested on Windows.)*
- `requirements-phase01-lock.txt` is the repo's lock file. It pulls in
  `requirements-validation.txt`, which pulls in `requirements.txt`.
  The exact pins you are installing are:

  | Package | Version | From |
  |---|---|---|
  | numpy | 2.3.5 | `requirements.txt` |
  | scipy | 1.17.0 | `requirements.txt` |
  | matplotlib | 3.10.8 | `requirements.txt` |
  | openpyxl | 3.1.5 | `requirements-validation.txt` |
  | et_xmlfile | 2.0.0 | `requirements-validation.txt` |
  | contourpy | 1.3.3 | `requirements-phase01-lock.txt` |
  | cycler | 0.12.1 | `requirements-phase01-lock.txt` |
  | fonttools | 4.61.1 | `requirements-phase01-lock.txt` |
  | kiwisolver | 1.4.9 | `requirements-phase01-lock.txt` |
  | packaging | 26.4 | `requirements-phase01-lock.txt` |
  | pillow | 13.0.0 | `requirements-phase01-lock.txt` |
  | pyparsing | 3.3.2 | `requirements-phase01-lock.txt` |
  | python-dateutil | 2.9.0.post0 | `requirements-phase01-lock.txt` |
  | six | 1.17.0 | `requirements-phase01-lock.txt` |

- The two extra installs: `docs/PHASE_1_2.md` §12 says the Phase 1.2
  pipeline needs "the lock-file environment plus `pymupdf` and `sympy`".
  The pinned versions above come from the repo itself: PyMuPDF 1.26.6 is
  in `requirements-audit.txt`, and sympy 1.14.0 is in the Phase 1.3
  environment freeze (`manuscript/phase13-logs/pip-freeze.txt`).
  (`requirements-audit.txt` also pins libroadrunner 2.9.0 and
  python-libsbml 5.21.2 for the SBML audit; those are **not** needed for
  the pipeline in §5–§6, so don't install them unless you separately
  decide to verify the SBML audit — if you do, record it.)
- `python -m pip freeze` prints everything actually installed. Copy that
  output into your verification record (§9). If pip installs a different
  version than a pin (it shouldn't), record it — version drift is exactly
  the kind of thing that can move last digits.

*What this proves:* your environment matches the documented one.
*What it doesn't:* that the documented environment is the "right" one —
only that you're comparing like with like.

## 4. Before running anything: snapshot the committed outputs

Because the pipeline overwrites result files in place, take a snapshot
first so you can diff afterwards *(untested on Windows)*:

```powershell
git status --porcelain
```

should print nothing (clean). After the pipeline, running the same command
shows which committed files your rerun changed. Small floating-point
last-digit changes and manifest timestamp/environment fields are expected
(the Phase 1.3 rerun saw exactly those, with no pass/fail changes);
a changed pass/fail count is not expected and is a discrepancy (§10).

## 5. Step 1 — archived tests and equilibrium check

These three commands are from the manuscript's Reproducibility section.
Run them from the repo root, one at a time *(untested on Windows)*:

```powershell
python -m unittest discover -s tests -v
python -m experiments.phase03.reconstruction_check
python -m experiments.phase03.independent_equilibrium
```

**Expected:**

- Tests: ends with `Ran 42 tests in ...s` and `OK`. (The seconds will
  differ on your machine; that's fine. 42 and OK are the numbers that
  matter.) One test prints a "Refusing to overwrite the historical
  archived result…" message — that is the output-guard test working as
  designed, not a failure.
- Equilibrium: the four vesicular stores come out at approximately
  **98.907, 80.966, 59.289, 11.434 µM** against printed 98.9, 81, 59,
  11.4 µM, with maximum absolute relative deviation **0.489365%**
  (the DAT+/− value, 59.288725… µM vs printed 59). Full-precision values
  in `manuscript/data/equilibrium_values.csv`: 98.906886, 80.966213,
  59.288725, 11.433929 µM; deviations +0.006963%, −0.041712%, +0.489365%,
  +0.297624%.
- Note: the wild-type store (81) is classified **calibrated**, so its
  agreement is weaker evidence than the others. All four rounding
  correctly is the claim; 0.489365% is bounded by the printed precision
  (81 and 59 have two significant figures).

*What this proves:* the archived code passes its own tests and reproduces
the four equilibrium values on your machine. *What it doesn't:* the tests
are internal-consistency checks written alongside the code — passing them
is necessary, not sufficient, and says nothing about biology.

## 6. Step 2 — the complete Phase 1.2 pipeline, in order

This is the exact command order from `docs/PHASE_1_2.md` §12, plus the
manuscript-figure command from the manuscript's Reproducibility section.
Run from the repo root, in order, one at a time. Do not skip ahead:
later steps read earlier outputs. *(Commands themselves are the repo's;
running them under PowerShell/Windows is untested.)*

```powershell
python -m experiments.phase12.digitize_fig7
python -m experiments.phase12.ea_targets
python -m experiments.phase12.ea_summary
python -m experiments.phase12.ea_inconsistencies
python -m experiments.phase12.ea_a49_secondary
python -m experiments.phase12.fig7
python -m experiments.phase12.x1_fig7d_exploratory
python -m experiments.phase12.ed_yaokim
python -m experiments.phase12.ee_ablation
python -m experiments.phase12.ee_rank_conservative
python -m experiments.phase12.ng013_correction
python -m experiments.phase12.make_figures
python manuscript/figures/make_phase13_figures.py
```

Timing expectations from the docs: `ee_ablation` takes **~10 minutes**
(that estimate is from the Linux environment; your PC may differ).
Everything else should be much faster. If a step appears hung far beyond
that, record how long you waited before interrupting — don't just kill
it silently.

### Expected output of each step

| Step | What it does, plainly | Numbers to compare |
|---|---|---|
| `digitize_fig7` | Re-reads the Figure 7 curves from the original PDF image | Completes without error; outputs in `results/phase-1.2/digitize/`. (Two earlier digitizer rules failed validation and are preserved as `*_FAILED_rule_v*.csv` — those files existing is correct, not an error.) |
| `ea_targets` | Scores all 52 printed targets | Last line: **`PASS 45/52`**. The 7 failures are exactly **A12, A19, A22, A25, A35, A49, A51**. Spot-check: A44 model 98.906886008, A46 model 59.288725306, A48 model 3.0468338853 (PASS), A49 model 4.7612 (FAIL), A19 model 11.327757919 (FAIL — printed "about 10%", and Best's own Figure 1 labels give 27.3/241 = 11.3%, so this reads as a printed approximation). |
| `ea_summary` | Tallies by evidentiary class | Calibrated 6 pass / 0 fail; Structural 14 / 5; Held-out (exposed) 20 / 1; Held-out (archived, not seen) 4 / 0; Held-out (unexposed) 1 / 1. Total **45 pass, 7 fail**. Non-calibrated/non-structural: **25/27**. |
| `ea_inconsistencies` | Arithmetic audit of the printed paper itself (I1–I14) | Completes; `results/phase-1.2/ea/inconsistencies.csv`. Key values: I2 ratio **13.74** (printed "factor of 10"); I3 **240.99** (printed 244; Figure 1 prints 241); I5 ln2/3.45 = **12.1 min** (printed "15 hr" — unit typo). These are inconsistencies in the printed record, not reconstruction errors — and none implies misconduct. |
| `ea_a49_secondary` | Secondary description of the Figure 11 decline | t90 = **4.76 h** (frozen-rule FAIL vs 9 h ±25%); t95 = 6.2 h, t99 = 9.8 h, 98.6% complete at 9 h. The secondary numbers do **not** rescue the frozen failure. |
| `fig7` | Figure 7 cross-validation + five hypotheses + timing | Fitted factor **s = 0.558939** (0.558938785094…). Held-out peaks **6/11 pass**; claim "all 11 peaks and orderings" **fails**. H1 release amplitude 6/11, rms log 0.419, orderings B ✓ / C ✓ / D ✗, verdict DISFAVOURED; H2 2/11, H3 3/11, H4 2/11, H5 1/11 — all five disfavoured. Leave-one-in: B/C non-KO s ≈ 0.554–0.559, C-KO s = 0.244, D s = 0.99–1.19; CV 38%, stability criterion (<5%) **fails**. Timing: k = 8.88, 4/12 within ±30%, HT10 not supported, HT1 rejected — timing **UNRESOLVED**. |
| `x1_fig7d_exploratory` | **Exploratory, post hoc** panel-D probe (Vmax ×8) | With printed amplitude + Vmax ×8, panel D peaks agree to **+0.5%, +0.4%, 0.0%, +0.8%** and ordering holds; with the B/C factor they fail (−41% to −57%). This was chosen after seeing the data: it is a question for the original authors, **not evidence**. Your rerun reproducing it does not upgrade it. |
| `ed_yaokim` | Cross-implementation vs Yao & Kim's code (**needs Octave**) | If Octave is installed: D1 **PASS**, shared rate laws agree to ≤ **1.1×10⁻¹²** relative; D2 **FAIL**, ratio **99.991%** vs their stated 99.9% (frozen tolerance ±0.05 pp) — unresolved. If Octave is not installed: expect a failure about missing `octave-cli`; record it as "not run — Octave absent", exactly as Phase 1.3 recorded it. Do not record D1/D2 as verified by you if you didn't run it. |
| `ee_ablation` | Breaks one mechanism at a time (~10 min) | Reference: **44/51** targets, **7/8** Fig 7 B/C peaks. No autoreceptors 36, no product inhibition 42, substrate factor = 1 (prose reading) 14, K_TH,bh4 = 13 → 21, NADPH = NADP = 50 → 23, linear DAT 33. No-tyrosine-pool variant: **COMPUTE FAILED** (division by zero in the archived seed) — that failure is the documented result, preserved on purpose. |
| `ee_rank_conservative` | Identifiability (how many parameter directions the printed numbers actually pin down) | Numerical rank **25/39**; conservative count **22/39**, i.e. **17 null directions**. Plain meaning: the printed outputs do not determine all parameters, so parameters must not be read as the authors' values. |
| `ng013_correction` | Masoud et al. whole-tissue correction (NG-013-C1) | Tissue DA per terminal 1.05×, 0.93×, 0.99×, 0.96×; evoked release under DAT blockade 0.75–0.84×; model store 1.222×. Conclusion stands: tissue comparison **directionally untested**, blockade release disagrees in direction (release ≠ store measurement). |
| `make_figures` | Phase 1.2 figures from saved outputs | Completes; figures in `results/phase-1.2/figures/`. |
| `make_phase13_figures.py` | Manuscript figures fig0–fig6 from committed Phase 1.2 outputs | Prints "wrote …" per figure; outputs in `manuscript/figures/`. Note the file numbering vs paper order: fig5 is the Yao & Kim figure, fig4 is the ablation matrix — that's how the repo has it, not a mistake in your run. |

After the pipeline, run `git status --porcelain` again *(untested on
Windows)* and save the output. Expected: modified result/manifest/figure
files with last-digit float changes, timestamps, environment fields, and
figure binary bytes. **Not** expected: any pass/fail count change.

*What this proves:* the full analysis chain, including its failures,
reproduces on your machine. The failures reproducing (45/52 not 52/52,
panel D 0/4 under the B/C factor, D2 fail, no-pool compute failure) is
part of a successful verification — if everything suddenly passes, that
is a discrepancy, not a triumph. *What it doesn't prove:* biological
validity, parameter truth, or that the frozen protocol choices
(tolerances, classifications, operationalizations like A49's t90 rule)
were the only defensible ones. Those are judgement calls you separately
review in the owner checklist, not things a rerun can settle.

## 7. Figure verification checklist

Open each regenerated figure next to the committed one (or the manuscript
PDF) and check by eye. You are checking that the picture says what the
caption/text says — a figure can be numerically right and visually
misleading, and only a human catches that.

- [ ] **fig0 schematic** (`manuscript/figures/fig0_model_schematic.png`):
  nine states; blood tyrosine and fixed NADPH/NADP shown as inputs, not
  states; TH / AADC / MAT−leak / DAT / DRR labelled; extracellular DA
  inhibits TH (autoreceptor).
- [ ] **fig1 printed targets** (`fig1_printed_targets.png`): 51 targets
  plotted (qualitative A52 omitted), colour = evidentiary class, crosses
  = failures. Count the crosses: they should match the 7 failures minus
  any structural/qualitative handling stated in the caption. Caption
  warns targets are correlated — confirm that warning is present.
- [ ] **fig2 Figure 7** (`fig2_fig7_crossvalidation.png`): grey =
  digitized printed peaks, orange = printed protocol, blue = fitted
  factor s. Panel D blue bars fall well short of grey (the −41% to −53%
  failures); green diamonds in panel D are the post hoc exploratory
  variant and are labelled as such. Eyeball the digitized panel-D apexes
  against Figure 7D in `evidence/Best2009.pdf`: **3.04, 3.15, 3.00,
  0.83 µM** (owner-checklist item — these readings drive the panel-D
  failure, so your eyes on them matter).
- [ ] **fig3 hypotheses/timing** (`fig3_hypotheses_timing.png`): all five
  hypotheses shown as disfavoured; timing panel does not claim the
  0.1 s-unit reading as established.
- [ ] **fig5 Yao & Kim** (`fig5_yaokim_crossimplementation.png`): left =
  genotype stores with rounding intervals, full vs reduced model; right =
  shared-rate-law differences. Caption states the right panel does not
  test all nine states — confirm present.
- [ ] **fig4 ablation** (`fig4_ablation_matrix.png`): 51 targets + 8
  Fig 7 B/C peaks; no-pool variant absent from matrix but disclosed in
  text/caption.
- [ ] **fig6 NG-013 correction** (`fig6_ng013_correction.png`): tissue
  ratios divided by four cell-loss fractions; dashed modelled store
  ratio; caption states terminal number tracking somatic survival was
  not measured.
- [ ] No figure reproduces third-party artwork; no Figure 7A panel
  material appears anywhere (its underlying permissions are not
  established — see the archive manifest draft).
- [ ] Every axis has units; every fitted/structural/exploratory element
  is labelled as such in its caption.

## 8. Reading checks that are part of verification (not optional extras)

Running code is half of owner verification. The other half is in
`manuscript/OWNER_VERIFICATION_CHECKLIST.md`, all items currently
**PENDING**. In particular, before you sign anything:

- [ ] You can explain 25/27, 21/23 and 18/20 in your own words, including
  why none of them is an accuracy percentage.
- [ ] You have reviewed calibrated vs structural vs held-out labels,
  especially WT store as calibrated and the A01/A02 unknown cofactor
  overlap. (`experiments/phase12/targets.tsv`, protocol.)
- [ ] Masoud numbers checked against the source: tissue DA 0.67×, release
  0.28×, blockade release 0.54×, cell-loss 36/28/32/30%.
- [ ] Yao & Kim values checked: NADPH/NADP 330/26 µM, tyrpool 910.61,
  HVA 7.69, the 99.9% statement, code provenance.
- [ ] Protocol chronology: freeze commit `2cc0219` predates result files;
  amendments committed before affected results; exposure means not blind.
- [ ] I1–I11 wording reviewed: approximations/typos not overstated as
  errors, no misconduct implied.
- [ ] AI disclosure: exact human/AI roles, tool names, what was
  AI-drafted, what you personally verified. Do not attest to checking
  every result unless true — this guide plus §9 is how "what you
  personally verified" becomes a specific, true list.
- [ ] Funding/conflicts declaration: yours to provide exactly, including
  whether employment, tuition benefits, work time or other support bear
  on the work. Nothing is declared until you declare it; this guide
  invents nothing.
- [ ] Abstract, conclusions, limitations and claim matrix read line by
  line; no ADHD/DDRI/clinical/biological-validation claim intended.

## 9. Documenting your verification — fill-in template

Copy this into a new file (suggested name:
`OWNER_VERIFICATION_RECORD_YYYY-MM-DD.md`, kept wherever you decide —
this guide does not put it in the repo for you). Fill every field; write
"not run" / "not checked" where true. Do not backdate.

```markdown
# Owner verification record — Noah Logan

- Date(s) of verification (local, America/New_York):
- Machine: Windows 11 PC; CPU/RAM (if known):
- Repository cloned from: https://github.com/noganslogan/Neurogenesis
- Branch: publication/phase-1.5
- `git rev-parse HEAD` output:
- Working tree clean before run? (yes/no; paste `git status` summary):
- Python version (`python --version`):
- pip version:
- Packages installed: requirements-phase01-lock.txt + PyMuPDF==1.26.6
  + sympy==1.14.0 (note any deviation):
- `python -m pip freeze` output: [paste in full]
- GNU Octave: installed version ___ / not installed (ed_yaokim not run)
- Windows-specific deviations from the guide (activation, paths, etc.):

## Results, step by step
| Step | Ran? | Result I observed | Matches expected? |
|---|---|---|---|
| Test suite (expect Ran 42, OK) | | | |
| reconstruction_check | | | |
| independent_equilibrium (expect max dev 0.489365%, four values) | | | |
| digitize_fig7 | | | |
| ea_targets (expect PASS 45/52; fails A12 A19 A22 A25 A35 A49 A51) | | | |
| ea_summary (expect 25/27; class tallies as in guide) | | | |
| ea_inconsistencies (I2 13.74, I3 240.99, I5 12.1 min) | | | |
| ea_a49_secondary (t90 4.76 h, frozen FAIL stands) | | | |
| fig7 (s=0.558939, 6/11, all five disfavoured, timing unresolved) | | | |
| x1_fig7d_exploratory (post hoc; +0.5/+0.4/0.0/+0.8% at printed amplitude) | | | |
| ed_yaokim (D1 pass ≤1.1e-12; D2 fail 99.991%) or not run | | | |
| ee_ablation (reference 44/51, 7/8; no-pool COMPUTE FAILED) | | | |
| ee_rank_conservative (rank 25/39; conservative 22/39) | | | |
| ng013_correction (per-terminal 1.05/0.93/0.99/0.96×; blockade 0.75–0.84×) | | | |
| make_figures | | | |
| make_phase13_figures.py | | | |
| Figure checklist (§7) completed? Panel-D apexes eyeballed? | | | |
| Reading checks (§8 / owner checklist) completed? Which items remain? | | | |

## Discrepancies
- Every number that differed, by how much, and in which file/line:
- `git status --porcelain` after pipeline: [paste]
- Anything that failed to run, with the exact error text:

## What I am and am not attesting
- I personally ran the steps marked "Ran" above on the machine and date
  stated, and observed the results recorded.
- I am NOT attesting to steps marked not run / not checked.
- This verification concerns reproducibility of the computation. It does
  not establish biological or clinical validity, and the v0.3.0 DOI
  (10.5281/zenodo.25034987) does not contain the Phase 1.2/1.3/1.5
  analyses verified here.

Signed: Noah Logan    Date:
```

## 10. Troubleshooting — and what to do if numbers differ

**First rule: do not edit code, tolerances, or target classifications to
make a number match.** A mismatch is data. Record it exactly, then
diagnose.

- **`py` / `python` not found, or wrong version:** Python may not be
  installed, or not on PATH, or the Microsoft Store stub may intercept
  `python`. Record `py --list` output *(untested on Windows)* and which
  interpreter you ended up using. Using a non-3.12 Python doesn't void
  the run, but it must be recorded.
- **Activation script blocked:** see §3. Record the error; use
  `.\.venv\Scripts\python.exe` directly if needed.
- **`pip install` fails on a pin:** record the full error. Do not silently
  install a different version and call it the pinned environment — if you
  proceed with a different version, record the substitution in §9 and
  treat last-digit differences as expected-but-noted.
- **`ModuleNotFoundError` for `experiments...` or `neurogenesis`:**
  you are probably not in the repo root, or the venv isn't active.
  The documented invocation is module form (`python -m experiments...`)
  from the repository root; the older path form
  (`python experiments/phase03/reconstruction_check.py`) is known to fail
  without `PYTHONPATH` — that failure is documented in the repo's
  adversarial review, so don't use that form.
- **`ed_yaokim` fails about `octave-cli`:** expected without Octave.
  Record as not run (see §6). It is not a numerical discrepancy.
- **Last digits differ** (e.g. 59.28872531 vs 59.288725306): expected
  across platforms/versions; the Phase 1.3 rerun saw floating-point
  last-digit differences with no pass/fail changes. Record the size of
  the difference. Last digits ≠ discrepancy; changed counts = discrepancy.
- **A pass/fail count differs** (not 45/52, not 25/27, not 42 tests, a
  different failure set): **stop.** Save the full terminal output and the
  changed files (`git status --porcelain`, and copy the differing result
  files aside before rerunning anything). Check, in order: (1) HEAD
  commit is the recorded `publication/phase-1.5` HEAD state; (2) working tree was clean before the
  run — a dirty tree means you verified something else; (3) Python and
  package versions match §3; (4) you ran the steps in order from the
  repo root. If all four check out and the count still differs, that is
  a genuine reproducibility discrepancy: it goes in the record verbatim,
  the manuscript numbers do not get quietly adjusted, and it becomes a
  blocker to resolve before submission — which is the entire point of
  you running this yourself.
- **A step crashes with a traceback:** save the full traceback text.
  Distinguish documented failures (no-pool ablation division by zero;
  missing Octave) from new ones. New crash = discrepancy, same handling
  as a changed count.
- **You run out of time partway:** fill in §9 for what you did, mark the
  rest "not run", sign that. Partial and honest beats complete and
  reconstructed-from-memory.

## 11. What "done" means

Verification is done when §9 is filled in truthfully and signed — whatever
it says. If everything matched, you can then truthfully say you personally
reproduced the computation, and the AI-disclosure/owner-checklist language
can be updated to say exactly that, no more. If something didn't match,
you have found the most valuable thing this process can find, before a
reviewer does. Either way: no journal submission, correspondence, archive
deposit, or merge is authorised by completing this guide — those remain
separate decisions.

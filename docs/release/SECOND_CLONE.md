# Second clean-clone reproduction — result

**Date:** 2026-12-10. **Source:** fresh `git clone` of the finalized local
`release/phase-0.3-verification` branch (commit
`01b26422657d528655354b27d4fd46e608e76998`) into a new directory, fresh
Python 3.12.3 venv, following only the README / documented commands.
Note: this clone was taken from the local repository because the audit
commits had not yet been pushed to GitHub at the time of the pass; it tests
the exact finalized tree, not the older remote state.

| Step (documented command) | Result |
|---|---|
| `pip install -r requirements-phase01-lock.txt` | exit 0; all pinned versions installed (`verification-logs/second-clone-pip-install.log`) |
| `python -m unittest discover -s tests -v` | exit 0; **38 ran, 38 passed** (`second-clone-tests.log`) |
| `python -m experiments.phase03.reconstruction_check` | exit 0; all four values reproduced, max deviation 0.489%; output now carries the NG-011 retraction / NG-013 notice (`second-clone-reconstruction.log`) |
| `python experiments/phase03/independent_equilibrium.py` | exit 0; max deviation 0.489365% (`second-clone-independent-equilibrium.log`) |

**Gap confirmed by this pass (AUDIT_REPORT §3.8):** the documented Phase 0.3
command overwrote `results/phase-0.3/reconstruction_check.csv` in the clone
(`git status` showed it modified), contrary to the repository's own
fresh-destination rule in AGENTS.md. The numerical content was unchanged to
~1e-11 µM, but an external researcher following the docs will dirty a
historical result file. No other instruction gaps blocked reproduction.

---

## Finalization round — second clean-clone confirmation (2026-12-10)

**Source:** fresh `git clone` of the finalized local
`release/phase-0.3-verification` branch at commit
`fdcd8be73a547107477302d0702184a8b951058d` into a new directory
(`~/workspace/neurogenesis-second-clone-final`), fresh Python 3.12.3 venv,
documented commands only. The earlier record above is preserved unedited;
its conclusion (38/38, 0.489365% from commit `01b2642`) is confirmed and
superseded in count only by the added guard tests.

| Step (documented command) | Result |
|---|---|
| `pip install -r requirements-phase01-lock.txt` | exit 0 (`verification-logs/finalization-second-clone-pip-install.log` / `.exit`). A first attempt in `/tmp` failed with `OSError: [Errno 28] No space left on device` because `/tmp` is a 512 MB tmpfs — an environmental failure, preserved as `finalization-second-clone-pip-install-attempt1-failed-tmp-full.log` with an explanatory note, and retried disk-backed. |
| `python -m unittest discover -s tests -v` | exit 0; **42 ran, 42 passed** (38 original + 4 new output-guard tests) (`finalization-second-clone-tests.log`) |
| `python -m experiments.phase03.reconstruction_check` | exit 0; wrote the fresh default `results/phase-0.3/reproduction-rerun.csv`; all four values reproduced, largest relative deviation **0.489%** (0.489365% DAT+/− in the CSV); NG-011 retraction / NG-013 notice present in output (`finalization-second-clone-reconstruction.log`) |
| Historical archive protection | `results/phase-0.3/reconstruction_check.csv` sha256 **identical before and after** the run: `9af3052ac01bc6c8b206ecd5efedd5f4643f22ea0fd1118ffa1109038c6b94b5` (`finalization-second-clone-historical-sha-before/after.txt`); `git status` in the clone stayed clean, because the regenerated rerun CSV is byte-identical to the committed one. The §3.8 overwrite gap from the earlier pass is **closed**. |
| `git archive HEAD` in the clone | Archive listing (`finalization-second-clone-git-archive-listing.txt`) contains the cleared materials `evidence/Best2009.pdf` (CC BY 2.0), `evidence/MODEL1502230000_url.xml` (CC0) and `evidence/validation/West2024-Mouse_Data.xlsx` (CC0), and **zero** files matching the Fig 7A panel patterns export-ignored in `.gitattributes`. The same check on the main audit checkout is in `finalization-git-archive-listing.txt` (generated from commit `fdcd8be`) and `finalization-git-check-attr.txt`. |

**Outcome: CONFIRMED.** An external researcher following only the
documented commands, on a clean clone of the finalized branch, installs
the pinned environment, passes 42/42 tests, reproduces the Phase 0.3
values (max deviation 0.489365%), sees the retraction notice, does not
dirty the historical archived CSV, and receives a release archive with
cleared third-party materials present and uncleared Fig 7A panel
material excluded.

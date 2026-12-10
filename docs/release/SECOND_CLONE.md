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

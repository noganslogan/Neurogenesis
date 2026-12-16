# Phase 0.8 records, reconstruction and checks

Frozen protocol: [PROTOCOL.md](PROTOCOL.md) (freeze commit abc0bc2; Erratum 1 written before the run). Report: [../../docs/PHASE_0_8.md](../../docs/PHASE_0_8.md). The reconstruction of the Goldstein 2019 equilibrium network lives in the separate package `neurogenesis_ne/` and does not import or modify `neurogenesis/`.

```sh
python -m unittest tests.test_phase08_records tests.test_phase08_protocol tests.test_phase08_ne_network tests.test_phase08_reconstruct_score -v
python -m unittest discover -s tests -v                                         # whole suite, log results/phase-0.8/suite_final.log
python -m experiments.phase08.reconstruct --out results/phase-0.8/reconstruction   # gates and scoring (3 s; refuses a non-empty directory)
python -m experiments.phase08.posthoc --run results/phase-0.8/reconstruction --out results/phase-0.8/posthoc
python -I tools/verify_phase08_sources.py --goldstein-html PAGE                   # PAGE: a copy you fetched of https://insight.jci.org/articles/view/130441
sha256sum -c manifests/phase08-sha256.txt                                         # records, code, documents, tests and logs of the phase
```

## Files

| File | Role |
|---|---|
| `PROTOCOL.md` | Selection rubric, specification-sufficiency test, reconstruction acceptance criteria (gates G1 to G8, targets P1 to P4), access rules, and Erratum 1. The text above `## Errata` is hash-checked by `tests/test_phase08_protocol.py`. |
| `reconstruct.py` | The frozen run: gates on the printed constants, P1, P2 and G5 as frozen, P1b, P2b and G5b (rounding-aware), P3, P5, P6; pure scoring functions tested on synthetic arrays. |
| `posthoc.py` | Labelled post hoc analyses written after the verdicts were read: Lewy body kMAO_DA variants, sensitivities, relaxation times. |
| `../../neurogenesis_ne/goldstein2019.py` | The reconstructed network: stoichiometry, rate law, equilibrium, integration with the ring balance, sensitivities, eigenvalues. |
| `../../neurogenesis_ne/data/` | 119 transcribed numbers from Tables 1 to 7 and Appendix 2 with locators, and the source note. |
| `../../evidence/phase08/` | Sources (S01 to S21), the candidate table, the text extract of the article, the central evidence inventory, the human dataset inventory. |
| `../../results/phase-0.8/` | Retrieval log (29 entries with hashes), verification log of the article statements, reconstruction and post hoc outputs, suite logs. |
| `../../tests/test_phase08_*.py` | Verification of the records, the protocol, the engine, the scorer and the documents. They say nothing about norepinephrine biology. |

## What a result here means

An audit and a publication reproduction of a published model of human heart nerves. Facts about papers other than Goldstein 2019 came through a web-fetch tool that returns the first part of a page verbatim and a model-written summary of the rest, or from search-result summaries, and each row says which. Nothing here is independent biological validation or a statement about central neurons or a person.

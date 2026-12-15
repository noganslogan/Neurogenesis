# Phase 0.8 records and checks

Frozen protocol: [PROTOCOL.md](PROTOCOL.md) (freeze commit abc0bc2). Report: [../../docs/PHASE_0_8.md](../../docs/PHASE_0_8.md). No norepinephrine equation exists in this phase; there is nothing to run except the checks of the records.

```sh
python -m unittest tests.test_phase08_records tests.test_phase08_protocol -v   # records, protocol hash, rubric against the table, decision rule, documents
python -m unittest discover -s tests -v                                       # whole suite, log results/phase-0.8/suite_final.log
sha256sum -c manifests/phase08-sha256.txt                                     # records, documents, tests and logs of the phase
```

## Files

| File | Role |
|---|---|
| `PROTOCOL.md` | Selection rubric, specification-sufficiency test, reconstruction acceptance criteria (gates G1 to G8, targets P1 to P4), access rules. The text above `## Errata` is hash-checked by `tests/test_phase08_protocol.py`. |
| `../../evidence/phase08/sources.tsv` | 18 sources with route, extent read, verbatim share, script verification and licence seen. |
| `../../evidence/phase08/model_candidates.tsv` | 12 candidate models coded against 11 mechanisms, hard requirements H0 to H5 and scores S1 to S7. |
| `../../evidence/phase08/goldstein2019_text_extract.tsv` | What the retrieved text of the Goldstein 2019 model states, with retrieval level and a usability flag; tables and supplement not retrieved. |
| `../../evidence/phase08/central_ne_evidence.tsv` | 20 rows of central norepinephrine evidence with charter evidence classes, read levels, gaps and leads. |
| `../../evidence/phase08/human_datasets.json` | Machine-readable inventory of nine human ADHD research datasets. |
| `../../results/phase-0.8/retrieval_log.tsv` | Every retrieval attempt, including refused, redirected, verification-page and permission-denied ones, with hashes. |
| `../../tests/test_phase08_*.py` | Verification of the records and the protocol. They say nothing about norepinephrine biology. |

## What a result here means

An audit and a set of records. Facts about papers were obtained through a web-fetch tool that returns the first part of a page verbatim and a model-written summary of the rest, or from search-result summaries, and each row says which. Nothing here is a reproduction, a validation or a statement about a person.

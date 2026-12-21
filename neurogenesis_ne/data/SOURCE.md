# Source of goldstein2019_tables.tsv

Numeric facts transcribed for a verification and reproduction check of one published model:
Goldstein DS, Pekker MJ, Eisenhofer G, Sharabi Y. Computational modeling reveals multiple abnormalities of myocardial
noradrenergic function in Lewy body diseases. JCI Insight 2019;4(16):e130441, doi 10.1172/jci.insight.130441.

* **How the values were obtained.** Tables 1 to 7 are JPEG images on the publisher's content host; they were read visually
  (image hashes in `results/phase-0.8/retrieval_log.tsv`). Appendix 2 constants were read from the supplement PDF text. Nothing
  was copied as text, and neither the images nor the PDF is stored in this repository.
* **Cross-checks that the transcription passed** (run by `tests/test_phase08_ne_network.py`): the equilibrium identities of the
  nine reactants hold for Tables 4 and 6 within rounding; the amounts of Tables 3 and 5 follow from Table 2 times 545 g; the
  rate constants of Table 7 follow from Tables 3 to 6 within the rounding of the printed digits, with one exception that is a printed
  inconsistency of the source and not a transcription error: Lewy body kMAO_DA, printed 1.10 (re-read at twice the resolution) while
  Tables 5 and 6 imply 0.08.
* **Printed inconsistencies of the source** are listed in experiments/phase08/PROTOCOL.md, Erratum 1, and are not corrected.
* **Licence.** The article page states "Copyright (c) 2019, American Society for Clinical Investigation" and "Free access"; no
  licence is named. The values are facts attributed to the article; the table layout, captions and text are not reproduced.
  Whether this is enough for redistribution is for the owner to confirm; the file can be removed without affecting the model code.

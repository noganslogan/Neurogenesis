# Parameter provenance summary

Source of record: `neurogenesis/data/parameters.tsv` in the frozen release
(commit 1c408d1). All 39 inputs, transcribed without alteration of values.
Evidence classes are the register's own (`kind` column). Full
evidence/conflict notes per parameter are in the TSV; this summary groups
them for the manuscript reader.

## Classes present in the register

| Evidence class (register wording) | Count | Parameters |
|---|---:|---|
| reported_assay_value | 3 | aadc_k, th_kt, th_ki_c |
| selected_from_range | 6 | dat_k, drr_k2, drr_kred, drr_k4, drr_kox, mat_k |
| target_calibrated | 7 | mat_v, leak, tyrin_v, pool_in, pool_out, loss_c, remove |
| model_choice (incl. starred capacities, origin unknown) | 11 | aadc_v, dat_v, drr_f, drr_b, th_k4, th_v, loss_t, cat_v, loss_p, blood, auto_ref |
| author_inference / author_normalization | 4 | th_ki_t, loss_h, sub_gain, auto_weight |
| phenomenological_fit | 3 | auto_amp, auto_power, auto_floor |
| secondary_report_of_measurement | 1 | tyrin_k |
| rounded_assay_proxy | 1 | cat_k |
| model_assumption | 1 | fire |
| model_reference | (counted in model_choice above) | auto_ref |
| later_model_input (NOT from Best 2009) | 2 | nadph (330 µM), nadp (26 µM) — Yao & Kim 2025, §4.1 |

(Counts sum to the 39 register rows; auto_ref is listed once, under
model_choice/model_reference.)

## Provenance warnings a reviewer should see

- **Starred capacities** (aadc_v, dat_v, drr_f, drr_b, th_v, cat_v,
  loss_t, loss_p): the original gives no estimation procedure or fit
  uncertainty. These are model choices, not measurements.
- **th_k4 = 60 µM conflicts with its own cited source**: Best Table 2's
  literature column prints 13, and the primary reference (Royo et al.
  2004, ref 60) gives 13 ± 2 µM for WT. The register records: "No
  numerical justification for 60 located." The reconstruction retains 60
  because it is the printed model value — reproducing the paper means
  reproducing its inconsistencies, disclosed.
- **Target-calibrated values** (mat_v chosen to obtain cytosolic DA
  2–3 µM; remove chosen through trial fits; leak chosen for ~97%
  vesicular storage) embed the original's calibration targets; agreement
  on those targets is partly circular and is treated as such in the
  manuscript.
- **Mixed provenance**: human placental AADC, human recombinant TH,
  rat regional DAT uptake, sheep/human liver DRR, human serum tyrosine,
  bovine granule MAT proxies — assembled into one effective terminal.
  Transfer to the modelled terminal is assumed throughout, as in the
  original.
- **dat_k conflict**: Table 2 uses 0.2 µM (low end of 0.2–2), while
  Figure 7D separately uses 1.6 µM — one of the Figure 7 uncertainty
  contributors.
- **sub_gain normalisation conflict**: at tyr = 126 µM the printed
  substrate factor evaluates to ≈0.3133, contradicting the prose
  normalisation claim (register and `docs/MODEL.md`).
- **Cofactors**: nadph/nadp are the only inputs sourced from a different
  paper (Yao & Kim 2025) rather than from Best et al. or its references.

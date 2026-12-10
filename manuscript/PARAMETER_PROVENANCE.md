# Parameter provenance — Phase 1.3

Source of record: `neurogenesis/data/parameters.tsv`. Values are unchanged from archived v0.3.0. Evidence class counts: author_inference 2, author_normalization 2, later_model_input 2, model_assumption 1, model_choice 10, model_reference 1, phenomenological_fit 3, reported_assay_value 3, rounded_assay_proxy 1, secondary_report_of_measurement 1, selected_from_range 6, target_calibrated 7.

| Parameter | Value | Unit | Class | Locator | Evidence and conflicts |
|---|---:|---|---|---|---|
| `aadc_k` | 130 | µM | reported_assay_value | Table 2 AADC | Human placental recombinant decarboxylase. Model cites 130. BRENDA 653356 indexes 0.13 mM at pH 8 and 37°C. Transfer to terminal assumed. |
| `aadc_v` | 10000 | µM/h | model_choice | Table 2 AADC | Starred capacity. Specific estimation procedure and assay abundance unknown. |
| `dat_k` | 0.2 | µM | selected_from_range | Table 2 DAT and Results D | Rat regional uptake and review. Chosen low end of 0.2 to 2. Figure 7D separately uses 1.6. |
| `dat_v` | 8000 | µM/h | model_choice | Table 2 DAT and Results B | Starred capacity compared to stimulation clearance. No measured per-terminal capacity or fit uncertainty given. |
| `drr_k2` | 100 | µM | selected_from_range | Table 2 DRR | Reported range 4 to 754 across substrates and preparations including synthetic pterins. |
| `drr_kred` | 75 | µM | selected_from_range | Table 2 DRR | Reported 29 to 770. Printed 70-80 includes unrelated studies. Support of individual endpoints unresolved. |
| `drr_f` | 200 | µM/h | model_choice | Table 2 DRR | Starred forward capacity. Experimental origin unknown. |
| `drr_k4` | 10 | µM | selected_from_range | Table 2 DRR | Reported range 1.1 to 17. Sheep and human liver studies. Transfer to terminal untested. |
| `drr_kox` | 75 | µM | selected_from_range | Table 2 DRR | Same printed range 29 to 770 and anomalous references as for NADPH. |
| `drr_b` | 80 | µM/h | model_choice | Table 2 DRR | Starred reverse capacity. Experimental origin unknown. |
| `mat_k` | 3 | µM | selected_from_range | Table 2 MAT | Reported 0.2 to 10. Granule binding and dopamine uptake are different observables. |
| `mat_v` | 7082 | µM/h | target_calibrated | Methods storage and Table 2 | Chosen to obtain cytosolic dopamine 2 to 3 uM. |
| `leak` | 40 | 1/h | target_calibrated | Methods storage and Table 2 | Linear backflux chosen for approximately 97 percent vesicular storage. References support leakage mechanism. |
| `th_kt` | 46 | µM | reported_assay_value | Table 2 TH | Primary ref 60 Table I: wild-type recombinant human TH, 46 ±1 uM. See studies.tsv for assay conditions. |
| `th_k4` | 60 | µM | model_choice | Table 2 TH | Literature column prints 13 followed by a comma. Ref 60 Table I gives 13 ±2 uM for WT. No numerical justification for 60 located. |
| `th_v` | 125 | µM/h | model_choice | Table 2 TH | Starred capacity. Mechanism of estimation unknown. |
| `th_ki_c` | 110 | µM | reported_assay_value | Table 2 TH | Model cites 110. Primary numerical assay conditions unconfirmed. |
| `th_ki_t` | 160 | µM | author_inference | Methods TH and Table 2 | Authors infer 160 from ref 23 Fig 2. Table also lists 46 and text gives 37 to 74 from ref 60. No pooling. |
| `tyrin_k` | 64 | µM | secondary_report_of_measurement | Methods tyrosine and Table 2 | BBB transporter affinity. Reference is a book. Original measurement unresolved. |
| `tyrin_v` | 400 | µM/h | target_calibrated | Methods tyrosine and Table 2 | Model choice anchored to brain import near 4 uM/min. Blood to brain to terminal represented in one step. |
| `pool_in` | 6 | 1/h | target_calibrated | Table 2 and Methods tyrosine | Chosen pool exchange. Equation requires inverse hours despite concentration rate in prose. |
| `pool_out` | 0.6 | 1/h | target_calibrated | Table 2 and Methods tyrosine | Pool-to-tyrosine return. Net equilibrium ratio also depends on pool degradation. |
| `loss_t` | 0.2 | 1/h | model_choice | Table 2 catabolism | Starred first-order tyrosine loss. Original estimate unknown. |
| `loss_c` | 10 | 1/h | target_calibrated | Methods metabolism and Table 2 | Selected for cda catabolism just below synthesis. MAO Km 210 to 230 uM motivates linear form only. |
| `cat_v` | 30 | µM/h | model_choice | Table 2 catabolism | Starred effective extracellular capacity. Experimental origin unknown. |
| `cat_k` | 3 | µM | rounded_assay_proxy | Table 2 catabolism | Human brain membrane-bound COMT dopamine Km 3.3 uM in primary abstract. Model rounds to 3 and lumps enzymes. |
| `loss_h` | 3.45 | 1/h | author_inference | Methods metabolism and Table 2 | Based on approximately 0.2 h HVA half-life. Ref 69 gives approximately 13 min in rat after pargyline. ln(2)/0.2 is 3.466. |
| `loss_p` | 0.2 | 1/h | model_choice | Table 2 catabolism | Starred effective loss from pooled tyrosine. Original estimate unknown. |
| `remove` | 400 | 1/h | target_calibrated | Methods removal and Table 2 | Selected through trial fits. Glial uptake, loss to blood and diffusion lumped. These targets are calibration data. |
| `blood` | 97 | µM | model_choice | Methods tyrosine | Human serum range reported as 39 to 180 with mean near 100. 97 is a model input. |
| `fire` | 1 | 1/h | model_assumption | Methods storage | Baseline fractional release of the store per hour. Comparison with turnover. Printed prose unit is inconsistent. |
| `sub_gain` | 0.56 | 1 | author_normalization | Methods TH equation | As printed. At tyr 126 this factor divided by (1+126/160) does not equal 1. |
| `auto_amp` | 4.5 | 1 | phenomenological_fit | Methods TH equation | Amplitude of feedback allowing upper limit 5 and lower limit 0.5. Ref 63 reports much smaller disinhibition. |
| `auto_weight` | 8 | 1 | author_normalization | Methods TH equation | Denominator coefficient gives unit feedback at reference eda with published amplitude and floor. |
| `auto_ref` | 0.002024 | µM | model_reference | Methods TH equation | Reference concentration in transfer function. Figure 1 reports rounded eda 0.002. |
| `auto_power` | 4 | 1 | phenomenological_fit | Methods TH equation | Exponent selected to approximate Fig 2 of ref 30. No receptor cooperativity measurement implied. |
| `auto_floor` | 0.5 | 1 | phenomenological_fit | Methods TH equation | High-eda limiting activity chosen from synthesis inhibition evidence. |
| `nadph` | 330 | µM | later_model_input | Yao and Kim 2025 section 4.1 after Eq 14 | Not specified in 2009. Fixed chemostat from 2025 reconstruction. Original value unknown. |
| `nadp` | 26 | µM | later_model_input | Yao and Kim 2025 section 4.1 after Eq 14 | Not specified in 2009. Fixed oxidized cofactor from 2025 reconstruction. Original value unknown. |

Warnings: starred capacities have no located estimation procedure; th_k4=60 conflicts with cited 13±2 µM but fits printed outputs better; target-calibrated values create calibration overlap; mixed species/preparations are transferred to one effective terminal; dat_k=0.2 in the reference but 1.6 in Figure 7D; substrate normalization prose conflicts with printed formula; NADPH/NADP are later inputs, not Best et al. values.

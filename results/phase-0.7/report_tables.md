# Phase 0.7 report tables

Built by `experiments/phase07/report_tables.py` from the committed scorer and post hoc outputs; `tests/test_phase07_report_tables.py` checks that this file equals the build.

### T01 Heterozygote claims, primary cell (Jones 1998)

| Claim | Quantity (arm over control) | Frozen band | Class | Prior (primary arm) | `datJ` | `datJ_D2a` | `datJ_D2b` | `datJ_TH41` | `datJ_comp` |
|---|---|---|---|---|---|---|---|---|---|
| J1 | basal extracellular dopamine | 1.41181 to 2.09899 | HELD | 0.03 | 1.356 not met | 1.874 MET | 2.4 not met | 0.9837 not met | 1.777 MET |
| J2 | evoked release per pulse | 0.39375 to 0.73125 | HELD | 0.05 | 0.7664 not met | 1.054 not met | 1.342 not met | 0.5578 MET | 1 not met |
| J3 | extracellular 3-MT | 1.08923 to 2.66077 | HELD | 0.85 | 1.356 MET | 1.873 MET | 2.398 MET | 0.9837 not met | 1.776 MET |
| J4 | tissue DOPAC/dopamine | 1.15385 to 1.54546 | HELD | 0.1 | 0.8336 not met | 1.048 not met | 1.413 MET | 0.7258 not met | 1 not met |
| J5 | tissue HVA/dopamine | 2.63158 to 4.11765 | HELD | 0.02 | 0.8343 not met | 1.049 not met | 1.414 not met | 0.7266 not met | 1.001 not met |
| J6 | tissue dopamine (derived) | 0.597059 to 0.916667 | HELD | 0.8 | 0.7622 MET | 1.055 not met | 1.361 not met | 0.5529 not met | 1 not met |

### T02 Second heterozygote, primary cell (Kramer 2021)

| Claim | Quantity (arm over control) | Frozen band | Class | Prior (primary arm) | `datK` | `datK_D2a` |
|---|---|---|---|---|---|---|
| K1 | single-pulse peak | 1.16 to 1.48 | HELD | 0.12 | 0.8541 not met | 1.218 MET |

### T03 Iron-deficient rat claims, primary cell

| Claim | Quantity (arm over control) | Frozen band | Class | Prior (primary arm) | `datID70` | `datID70_D2a` | `datID70_D2b` | `datID70_comp` | `datID80` | `datID80_D2a` | `datID50` |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 | extracellular dopamine (rat) | 1.15 to 1.68 | HELD | 0.55 | 1.2 MET | 1.684 not met | 2.107 not met | 1.428 MET | 1.119 not met | 1.573 MET | 1.456 MET |
| R2 | tissue dopamine (rat) | 0.7 to 1.1 | HELD | 0.85 | 0.839 MET | 1.183 not met | 1.497 not met | 1 MET | 0.8941 MET | 1.266 not met | 0.7278 MET |
| R3 | K+-evoked fractional release | 0.85 to 1.15 | HELD | 0.92 | 1.001 MET | 0.9949 MET | 0.9921 MET | 0.9977 MET | 1.001 MET | 0.9945 MET | 1.001 MET |
| R4 | fold response to a 50% block (600 s) | 0 to 0.99 | HELD | 0.92 | 1.005 not met | 0.991 not met | 0.979 MET | 1.012 not met | 1.003 not met | 0.9882 MET | 1.007 not met |
| R5 | clearance constant (structural) | 0 to 0.99 | STRUCT | 0.99 | 0.7017 MET | 0.6984 MET | 0.6955 MET | 0.7001 MET | 0.8011 MET | 0.7975 MET | 0.5029 MET |

### T04 Gates

| Gate | Check | Measured | Tolerance | Passed |
|---|---|---|---|---|
| 8 | scorer tests on synthetic arrays (exit status of the unittest run, 0 = all passed) | 0 | 0 | yes |
| 1 | every resting equilibrium has an absolute rate residual below the limit (max, uM/h) | 8.87e-09 | 1e-08 | yes |
| 2 | ref equals the committed Phase 0.6 control (max relative difference of V and E) | 0 | 1e-09 | yes |
| 3 | k_tot of ref equals its algebra from the printed parameters (relative) | 2.22e-16 | 0.001 | yes |
| 4 | ref K+ pool fraction at m = 320 equals the committed Phase 0.6 value (relative) | 0 | 1e-09 | yes |
| 5 | largest total-dopamine balance error (uM-equivalent) and lowest state over all integrations | {"balance": 4.234390615920347e-13, "minimum": 0.0016341142789566652} | {"balance": 1e-06, "minimum": -1e-09} | yes |
| 6 | G of a pulse equals (m - 1) fire V w (largest relative deviation) | 0.01025 | 0.015 | yes |
| 7 | Radau replay of the primary-cell pulses agrees with LSODA on G and peak (max relative) | 2.721e-09 | 1e-06 | yes |
| 9 | store-compensation solves return the control store (max absolute difference, uM) | 5.173e-12 | 1e-08 | yes |

### T05 Pre-run expectations against the frozen run

| Quantity | Audit expectation (interpolated from committed Phase 0.6 rows) | Frozen run |
|---|---|---|
| J1 E ratio (datJ) | 1.358 | 1.3564 |
| J2 evoked ratio (datJ) | 0.767 | 0.7664 |
| J3 3-MT ratio (datJ) | 1.358 | 1.3561 |
| J4 DOPAC index ratio (datJ) | 0.834 | 0.8336 |
| J5 HVA index ratio (datJ) | 0.834 | 0.8343 |
| J6 tissue ratio (datJ) | 0.763 | 0.7622 |
| R1 E ratio (datID70) | 1.202 | 1.2003 |
| R2 tissue ratio (datID70) | 0.840 | 0.8390 |
| R5 clearance ratio (datID70) | 0.702 | 0.7017 |

### T06 Surprise cells

| Arm | Claim | Status | Value | Band | Prior |
|---|---|---|---|---|---|
| datID70 | R4 | NOT MET | 1.005 | 0 to 0.99 | 0.92 |

### T07 Applicability-dependent claims of the primary arms

| Arm and claim | Status at the primary cell | Differs in |
|---|---|---|
| datJ:J2 | NOT MET | bath 10 w=0.05;P=0.25; bath 10 w=0.05;P=0.5; bath 10 w=0.05;P=1; bath 10 w=0.1;P=0.25 ... |
| datID70:R1 | MET | bath 10 |
| datID70:R4 | NOT MET | bath 1 b=0.9;t=600; bath 10 b=0.5;t=1800; bath 10 b=0.5;t=60; bath 10 b=0.5;t=600 ... |

### T08 Log-slope of extracellular dopamine against reciprocal clearance (post hoc)

| Source | Extracellular ratio | Clearance ratio | Log-slope |
|---|---|---|---|
| data: Jones 1998 heterozygote | 1.755 | 0.5625 | 0.978 |
| data: rat, +30 percent, DAT -30 percent | 1.3 | 0.7 | 0.7356 |
| data: rat, +53 percent, DAT -30 percent | 1.53 | 0.7 | 1.192 |
| arm datJ | 1.356 | 0.565 | 0.5339 |
| arm datJ_D2a | 1.874 | 0.5622 | 1.091 |
| arm datJ_D2b | 2.4 | 0.5593 | 1.507 |
| arm datJ_TH41 | 0.9837 | 0.5671 | -0.02901 |
| arm datJ_comp | 1.777 | 0.5627 | 1 |
| arm datK | 1.27 | 0.6333 | 0.5233 |
| arm datK_D2a | 1.772 | 0.6302 | 1.239 |
| arm datID70 | 1.2 | 0.7017 | 0.5153 |
| arm datID70_D2a | 1.684 | 0.6984 | 1.452 |
| arm datID70_D2b | 2.107 | 0.6955 | 2.052 |
| arm datID70_comp | 1.428 | 0.7001 | 1 |
| arm datID80 | 1.119 | 0.8011 | 0.5072 |
| arm datID80_D2a | 1.573 | 0.7975 | 2.002 |
| arm datID50 | 1.456 | 0.5029 | 0.5467 |

### T09 Sustained release, 1 Hz train of 300 pulses, ratio to control at the same pulse (post hoc)

| Arm | Pulse 1 | Pulse 10 | Pulse 100 | Pulse 300 | G300/G1 (arm) | G300/G1 (control) |
|---|---|---|---|---|---|---|
| `datJ` | 0.7664 | 0.7741 | 0.7966 | 0.7782 | 0.8175 | 0.8051 |
| `datJ_comp` | 1 | 0.9977 | 0.9849 | 0.9565 | 0.7701 | 0.8051 |
| `datJ_D2a` | 1.054 | 1.048 | 1.019 | 0.9826 | 0.7509 | 0.8051 |
| `datID70` | 0.8422 | 0.8482 | 0.8701 | 0.86 | 0.8221 | 0.8051 |
| `datID70_comp` | 1 | 0.9989 | 0.9933 | 0.9805 | 0.7894 | 0.8051 |
| `datID70_D2a` | 1.176 | 1.165 | 1.097 | 1.079 | 0.7386 | 0.8051 |

### T10 Sustained release, four 5 s K+ windows, ratio to control (post hoc)

| Arm | Window 1 | Window 2 | Window 3 | Window 4 | G4/G1 (arm) | G4/G1 (control) |
|---|---|---|---|---|---|---|
| `datJ` | 0.7674 | 0.7415 | 0.7189 | 0.6996 | 0.6972 | 0.7648 |
| `datJ_comp` | 0.9964 | 0.9389 | 0.8898 | 0.8487 | 0.6514 | 0.7648 |
| `datJ_D2a` | 1.049 | 0.9857 | 0.9363 | 0.9 | 0.6562 | 0.7648 |
| `datID70` | 0.8432 | 0.8263 | 0.8114 | 0.7986 | 0.7243 | 0.7648 |
| `datID70_comp` | 0.9977 | 0.962 | 0.9313 | 0.9057 | 0.6942 | 0.7648 |
| `datID70_D2a` | 1.17 | 1.114 | 1.071 | 1.038 | 0.6786 | 0.7648 |

### T11 Reuptake-block response against the blocked fraction, 600 s (post hoc, added)

| Arm | Block fraction b | Fold ratio (arm over control) | Absolute increase ratio |
|---|---|---|---|
| `datJ` | 0.25 | 1.006 | 1.393 |
| `datJ` | 0.5 | 1.006 | 1.374 |
| `datJ` | 0.75 | 0.9949 | 1.347 |
| `datJ` | 0.9 | 0.9545 | 1.287 |
| `datJ` | 0.95 | 0.888 | 1.196 |
| `datJ` | 0.99 | 0.671 | 0.9016 |
| `datID70` | 0.25 | 1.004 | 1.223 |
| `datID70` | 0.5 | 1.005 | 1.213 |
| `datID70` | 0.75 | 0.9989 | 1.198 |
| `datID70` | 0.9 | 0.9764 | 1.169 |
| `datID70` | 0.95 | 0.9372 | 1.121 |
| `datID70` | 0.99 | 0.7865 | 0.9391 |
| `datID70_comp` | 0.25 | 1.008 | 1.478 |
| `datID70_comp` | 0.5 | 1.012 | 1.462 |
| `datID70_comp` | 0.75 | 1.01 | 1.448 |
| `datID70_comp` | 0.9 | 0.9973 | 1.424 |
| `datID70_comp` | 0.95 | 0.9661 | 1.377 |
| `datID70_comp` | 0.99 | 0.8062 | 1.146 |

### T12 Michaelis-constant sensitivity (post hoc)

| Arm | Km factor | E ratio | Tissue ratio | G ratio | Peak ratio | Tau ratio | Fold ratio |
|---|---|---|---|---|---|---|---|
| `datJ` | 1 | 1.356 | 0.7622 | 0.7664 | 0.8242 | 1.65 | 1.006 |
| `datJ` | 1.6 | 1.352 | 0.7638 | 0.7679 | 0.7976 | 1.424 | 1.002 |
| `datJ` | 2 | 1.351 | 0.7643 | 0.7685 | 0.7853 | 1.351 | 1 |
| `datK` | 1 | 1.27 | 0.8005 | 0.8043 | 0.8541 | 1.49 | 1.006 |
| `datK` | 1.6 | 1.267 | 0.8022 | 0.8059 | 0.8232 | 1.281 | 1.001 |
| `datK` | 2 | 1.266 | 0.8028 | 0.8065 | 0.8089 | 1.213 | 0.9999 |
| `datID70` | 1 | 1.2 | 0.839 | 0.8422 | 0.8837 | 1.361 | 1.005 |
| `datID70` | 1.6 | 1.197 | 0.8407 | 0.8439 | 0.8481 | 1.165 | 1.001 |
| `datID70` | 2 | 1.196 | 0.8413 | 0.8445 | 0.8317 | 1.101 | 0.9994 |

### T13 Autoreceptor bounds (post hoc, added)

| Bound | Autoreceptor half-point multiplier |
|---|---|
| rat: largest autoreceptor half-point multiplier with tissue ratio <= R2 upper edge | 1.734 |
| rat: largest multiplier with extracellular ratio <= R1 upper edge | 1.99 |
| heterozygote: smallest multiplier with extracellular ratio >= J1 lower edge | 1.105 |
| heterozygote: largest multiplier with tissue ratio <= J6 upper edge | 1.513 |

### T14 Exploratory compatibility window of the heterozygote (post hoc, added)

| Autoreceptor multiplier | E ratio | Tissue ratio | J1, J3, J6 met | g for J2 (low to high) | Feasible |
|---|---|---|---|---|---|
| 1 | 1.356 | 0.7622 | False | 0.5138 to 0.9542 | False |
| 1.1 | 1.409 | 0.792 | False | 0.4947 to 0.9188 | False |
| 1.15 | 1.436 | 0.8071 | True | 0.4856 to 0.9019 | True |
| 1.3 | 1.517 | 0.8527 | True | 0.4601 to 0.8545 | True |
| 1.5 | 1.623 | 0.9128 | True | 0.4304 to 0.7993 | True |
| 1.55 | 1.65 | 0.9277 | False | 0.4237 to 0.7868 | False |
| 2 | 1.874 | 1.055 | False | 0.3737 to 0.6941 | False |

J1, J3 and J6 are met together for autoreceptor multipliers from 1.15 to 1.5; a feasible evoked factor g (at most 1) exists in the same range.

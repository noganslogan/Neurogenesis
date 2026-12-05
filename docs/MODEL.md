# Best, Nijhout and Reed (2009) mathematical reference

The executable reference is the nine-state concentration model in [model.py](../neurogenesis/model.py). This is a reconstruction of the printed Methods equations. Time is in hours, concentrations in µM and fluxes in µM/h in the common normalized volume convention. The complete numeric parameter inventory, units, classifications and source locators are in [parameters.tsv](../neurogenesis/data/parameters.tsv). Procedures and forcing are in [protocols.py](../neurogenesis/protocols.py) and [protocols.tsv](../evidence/protocols.tsv).

## States and initialization

| State, symbol | Meaning | Reference seed (µM) | Equilibrated (µM) |
|---|---|---:|---:|
| bh2, $B_2$ | Dihydrobiopterin in cytosol | 41 | 40.855186 |
| bh4, $B_4$ | Tetrahydrobiopterin in cytosol | 319 | 319.144814 |
| tyr, $T$ | Cytosolic free tyrosine | 126 | 125.702703 |
| ldopa, $L$ | Cytosolic L-DOPA | 0.36 | 0.355861 |
| cda, $C$ | Cytosolic dopamine | 2.65 | 2.646950 |
| vda, $V$ | Vesicular dopamine | 81 | 80.966213 |
| eda, $E$ | Effective extracellular dopamine | 0.002 | 0.002023684 |
| hva, $H$ | Lumped homovanillic acid | 7.686953 | 7.678180 |
| tyrpool, $P$ | Tyrosine reservoir for other uses | 945 | 942.770276 |

The original initial state vector is unknown. The first seven seed values are rounded equilibrium labels in Figure 1. The final two seed values solve their own zero-derivative equations at the other seed values. The total pterin is 360 µM by construction from the figure. NADPH and NADP are fixed inputs of 330 and 26 µM from Yao and Kim (2025), section 4.1. The blood tyrosine input is 97 µM in the tonic reference. [State table](../neurogenesis/data/states.tsv) · [2025 source](https://doi.org/10.1371/journal.pcbi.1013508)

## Rate laws

Use $s(x,K)=x/(K+x)$. Parameter subscripts correspond to the named columns in the implementation. The reference uses both feedback factors.

$$
g_T=\frac{g_{\mathrm{sub}}}{1+T/K_{i,T}},\qquad
g_E=\frac{a_{\mathrm{auto}}}{1+w_{\mathrm{auto}}(E/E_{\mathrm{ref}})^{n_{\mathrm{auto}}}}+f_{\mathrm{auto}}
$$

$$
J_{\mathrm{TH}}=g_Tg_E V_{\mathrm{TH}}
\frac{TB_4}{TB_4+K_{\mathrm{TH},T}B_4+K_{\mathrm{TH},T}K_{\mathrm{TH},4}(1+C/K_{i,C})}
$$

$$
J_{\mathrm{DRR}}=
V_{\mathrm{DRR},f}s(B_2,K_{\mathrm{DRR},2})s(\mathrm{NADPH},K_{\mathrm{red}})
-V_{\mathrm{DRR},b}s(B_4,K_{\mathrm{DRR},4})s(\mathrm{NADP},K_{\mathrm{ox}})
$$

| Flux | Expression | Parameters in code |
|---|---|---|
| $J_{\mathrm{in}}$ | $V_{\mathrm{in}}s(T_{\mathrm{blood}},K_{\mathrm{in}})$ | tyrin_v, blood, tyrin_k |
| $J_{\mathrm{AADC}}$ | $V_{\mathrm{AADC}}s(L,K_{\mathrm{AADC}})$ | aadc_v, aadc_k |
| $J_{\mathrm{MAT}}$ | $V_{\mathrm{MAT}}s(C,K_{\mathrm{MAT}})-k_{\mathrm{leak}}V$ | mat_v, mat_k, leak |
| $J_{\mathrm{DAT}}$ | $V_{\mathrm{DAT}}s(E,K_{\mathrm{DAT}})$ | dat_v, dat_k |
| $J_{\mathrm{rel}}$ | $\mathrm{fire}(t)V$ | fire |
| $J_{\mathrm{cat}}$ | $V_{\mathrm{cat}}s(E,K_{\mathrm{cat}})$ | cat_v, cat_k |
| $J_{\mathrm{rem}}$ | $k_{\mathrm{rem}}E$ | remove |
| $J_{C\mathrm{loss}},J_{H\mathrm{loss}},J_{T\mathrm{loss}},J_{P\mathrm{loss}}$ | $k_CC,\;k_HH,\;k_TT,\;k_PP$ | loss_c, loss_h, loss_t, loss_p |
| $J_{\mathrm{exch}}$ | $k_{\mathrm{in,pool}}T-k_{\mathrm{out,pool}}P$ | pool_in, pool_out |

The saturation denominators share concentration units with their numerator. $V_{\max}$ terms have µM/h, and time and exchange coefficients including fire and leak have inverse hours. The paper's prose occasionally prints incompatible units for first-order coefficients. The two feedback factors are dimensionless. At $T=126$ µM the printed substrate factor evaluates near 0.3133, in conflict with the prose normalization claim. The stored phase-0 reproduction includes alternative protocols when feedback is removed.

## Differential equations

$$
\begin{aligned}
\dot B_2 &= J_{\mathrm{TH}}-J_{\mathrm{DRR}}\\
\dot B_4 &= J_{\mathrm{DRR}}-J_{\mathrm{TH}}\\
\dot T &= J_{\mathrm{in}}-J_{\mathrm{TH}}-J_{\mathrm{exch}}-J_{T\mathrm{loss}}\\
\dot L &= J_{\mathrm{TH}}-J_{\mathrm{AADC}}\\
\dot C &= J_{\mathrm{AADC}}-J_{\mathrm{MAT}}+J_{\mathrm{DAT}}-J_{C\mathrm{loss}}\\
\dot V &= J_{\mathrm{MAT}}-J_{\mathrm{rel}}\\
\dot E &= J_{\mathrm{rel}}-J_{\mathrm{DAT}}-J_{\mathrm{cat}}-J_{\mathrm{rem}}\\
\dot H &= J_{C\mathrm{loss}}+J_{\mathrm{cat}}-J_{H\mathrm{loss}}\\
\dot P &= J_{\mathrm{exch}}-J_{P\mathrm{loss}}
\end{aligned}
$$

The local extracellular space represents an effective well-mixed domain for a terminal. The paper assumes equal vesicular and non-vesicular cytosolic volume and supplies no absolute terminal-associated extracellular volume. Opposite concentration terms across distinct compartments imply a common normalization or unit volume ratios. A physical extensive interpretation would require independent geometry and a calibration linking the model domain to the measurement volume. See the [volume analysis](PHASE_0_1.md#compartment-volume-and-observation-scale).

## Balances and solver

$B_2+B_4$ is conserved. $L+C+V+E+H$ has derivative $J_{\mathrm{TH}}-J_{\mathrm{rem}}-J_{H\mathrm{loss}}$. Including $T+P$ adds $J_{\mathrm{in}}-J_{T\mathrm{loss}}-J_{P\mathrm{loss}}$ and cancels the TH transfer. These checks describe normalized concentration bookkeeping. Under explicit volumes each concentration is multiplied by its own compartment volume before taking the sum.

At equilibrium, $P=k_{\mathrm{in,pool}}T/(k_{\mathrm{out,pool}}+k_P)$, and $V=V_{\mathrm{MAT}}s(C,K_{\mathrm{MAT}})/(k_{\mathrm{leak}}+\mathrm{fire})$. Solve the extracellular balance and pterin balance on the selected conservation plane. The independent reduction is in [checks.py](../neurogenesis/checks.py). The reference solver uses BDF with relative tolerance $10^{-9}$ and absolute tolerance $10^{-12}$ µM, restarts at piecewise forcing boundaries and checks an equilibrium residual below $10^{-8}$ µM/h. A log transformation for L-DOPA is used only during ideal complete TH block, where the original ODE implies strictly positive $L$ at finite time.

## Evidence and context

The model represents an effective mammalian dopamine terminal. Major WT/DAT-altered benchmarks involve mice and striatal preparations, and prolonged stimulation comparisons involve rat striatum. Some rates are constrained with human recombinant TH, serum tyrosine, or liver enzyme assays. The fitted parameters, experimental preparations, mathematical states and tissue-level observables carry different meanings. [Study context](../evidence/studies.tsv) · [Bibliography](../evidence/bibliography.csv) · [Original publication](https://doi.org/10.1186/1742-4682-6-21)

## Scope of the normalization • Phase 0.2A

The autoreceptor term contains auto_weight × (EDA / auto_ref)^auto_power. The 0.002024 µM setpoint normalizes to the model's own rounded WT equilibrium. Agreement at that point partly recovers a calibration choice. It is not an independently measured receptor threshold. At fixed exponent n, the transformation auto_ref → a·auto_ref and auto_weight → a^n·auto_weight leaves the entire feedback curve invariant. Refitting the setpoint for every genotype would erase part of the prediction. All experiments here retain the original normalization.

The release coefficient fire (h⁻¹) is the fractional loss rate of the modeled vesicular pool. Hz counts electrical events per second. Unit conversion gives a fractional rate per second; converting it to spikes requires release probability, available pool fraction and a mapping from stimulation to active terminals. The Fig 10 impulse construction adopts a tonic mean explicitly. It does not calibrate the sustained activity protocols or Fig 7 to a neuronal firing frequency.

The printed MAT law subtracts a linear leak. The archived SBML multiplies two saturations. Its vesicular concentration argument and effective units change the algebra, including the possible sign of net transport. See the Phase 0.1 matched-number probes. Mixed-species and mixed-preparation provenance in parameters.tsv limits interpretation of this single effective compartment. A new equilibrium after changing DAT capacity permits metabolic re-equilibration, while a lifelong BAC genotype may also alter protein abundance and surviving innervation. An acute switch at the old equilibrium is a third, distinct experiment.

# Draft correspondence to original authors — DO NOT SEND

Status: draft only; sending requires Noah Logan's explicit approval. Contact details verified from primary/institutional sources on 2026-12-10 where available: Janet A. Best, Ohio State Mathematics, best.82@osu.edu; H. Frederik Nijhout, Duke Biology, hfn@duke.edu. Michael C. Reed's historical Duke address is reed@math.duke.edu, but current status/address must be re-verified through Duke before any send. Do not use an address without checking it immediately beforehand.

Subject: Independent reconstruction of your 2009 dopamine homeostasis model — clarification questions

Dear Professors Best, Nijhout and Reed,

I am an independent researcher in Ohio. I directed Neurogenesis, an open Python reconstruction of your 2009 nine-state dopamine homeostasis model. The archived v0.3.0 software is at doi:10.5281/zenodo.25034987. Later analyses scored 52 printed targets: 25 of 27 targets classified as neither calibration targets nor structural consequences passed prespecified tolerances, conditional on NADPH/NADP values from Yao & Kim (2025) and a pterin total inferred from Figure 1. Figure 7 remains unresolved: panels B/C are largely consistent with one release-amplitude factor fitted to wild-type B, but that factor fails panel D.

I am writing to ask, without any implication of error beyond the specific printed inconsistencies documented in the draft, whether you can clarify:

1. Does any original computational code, solver configuration, initial state vector or raw simulation output survive and could it be shared?
2. What fixed NADPH/NADP concentrations and pterin total/initial conditions were used?
3. For Figure 7 panels B/C, what release amplitude/protocol convention maps the printed stimulation to the model's fractional release term?
4. For panel D, when DAT Km was increased to 1.6 µM, was DAT Vmax also rescaled (for example by eight to preserve Vmax/Km)?
5. What are the Figure 7 time-axis units and pulse timing conventions?
6. How should the printed statement that basal extracellular dopamine rises tenfold at DAT zero be reconciled with the printed vesicular store, which implies about 13.7-fold under the printed balances?
7. What estimation procedure produced the starred capacity parameters, and was K_TH,BH4 = 60 µM intentional despite the literature value 13 µM?

The project was human-directed and substantially AI-assisted in implementation, analysis and drafting; this is disclosed in the software and manuscript. I would gratefully acknowledge any clarification and can share the draft and discrepancy analyses.

With appreciation,
Noah Logan
Independent Researcher, Ohio, United States
ORCID 0009-0000-4737-2555

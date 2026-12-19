# NE-R1 and CA-R0 • provisional mathematical specification

## What the evidence buys

See [sources](../evidence/phase09/sources.tsv), [inputs](../evidence/phase09/parameters.tsv) and [regional scenarios](../evidence/phase09/regions.json). Search scope on 19 December 2026 included PubMed, PMC and publisher records for cortical synaptosome Km and uptake, transporter substrate specificity, LC stimulation, TH and BH4, VMAT2, DBH cofactors, autoreceptors, extracellular volume, sensors, microdialysis and perturbations. Focused review with abstract-level entries as marked, no systematic completeness claim. No cardiac transfers. The DA entries join by original id to the original bibliography, studies, ranges and conflicts. Q14 includes fixed redox inputs from 10.1371/journal.pcbi.1013508 §4.1. Source rows provide species, region, cells, conditions and methods where known. Unreported metadata are unknown. All design rows are low-confidence thought experiments, no species, assay, source DOI, measured range or biological probability law. Their locator is this specification and the generator. Perturbation envelopes in the protocol are design choices. No kinetic fit.

The NE side is a minimal open terminal with a saturating supply and TH drive, conserved pterin pair (Q7–8), local linear AADC, shared VMAT substrate occupancy (Q9), vesicular conversion (Q10–11), leak, release, recycling, disposal and finite feedback. Round design scales put Tyr and pterin near their half points, enzyme turnover faster than tonic emptying and DBH faster than leakage. These inequalities permit tests of substrate partitioning. Their CNS values are blockers. The gain is a surrogate for activity regulation, without phosphosite dynamics. Cofactor and localization factors are interchangeable effective activity hypotheses. No identified reserve pool, quantal release probability, trafficking, diffusion geometry, extracellular enzyme partition, development or receptor binding kinetics. One pool is deliberately falsifiable by facilitation or tonic/evoked dissociation. VMAT substrate competition and equal kcat on NET are simplified occupancy assumptions. Unequal turnover would require separate catalytic scales.

## Regional derivation

Use 1 L tissue, volumes E, D, N from ecs and the two fractions. Intracellular concentrations use cytosol, **including vesicle content expressed per cytosol**. True lumen concentrations equal store/ves. Vesicle volume is ves times host volume. D,N are effective terminal number density times cytosol volume per terminal. Only products can enter. Both 0.01 anchors are arbitrary normalizations. Hold D fixed to isolate functional DAT changes, attenuate N in dorsal striatum by 90 using Q5 as a sensitivity scenario. M1 is a poor PFC proxy. Repeat with equal N. Never interpret volume as transporter availability.

At DA probe x=0.1 µM let q_r be Q3 uptake, s_r the assumed DAT share. PFC s=0.225 is the midpoint of [0,0.45] if the fraction remaining after NET deletion bounds DAT. Assign the residual entirely to NET in this two-carrier projection. Striatal s=1−0.45(1−0.225)/(90×3.44) assumes the same specific NET activity. This is in tension with the 40% knockout effect. Test alternate shares. DAT scale V=3600×16×0.2 µM ECS/h from M01 and Q14. Set J=EV x/(0.2+x)/s_str. For each region split J q_r/3.44 into s and 1−s then divide by x/(K+x) for each carrier at reference K. This preserves relative assay flux at the probe, with no conversion from protein to tissue and no claim that rat Km proxies and mouse assay values describe one preparation. Q1/Q2 even reverse the affinity ordering of Q6. No regional autoreceptor measurements justify a separate gain. D2 release feedback in PFC is a hypothesis. No new biological validation follows from matching inputs.

## Fluxes and derivatives

Hours and µM. All lowercase intracellular rates below are per host cytosol per hour. Transfer terms U are µmol/L tissue/h. f(z,k)=z/(z+k). Inputs u_D,u_N are independent nonnegative multiples of basal release drive. Sensory states F_D,F_N follow 3600(e−F)/tau, e respective extracellular concentration. Activation A follows 3600(max(u−1,0)/max(1,u)−A)/tau_th. g=1+activation A. Release factors r_D=fire_D u_D/(1+d2 F_D/auto_ref), r_N=fire u_N/(1+alpha F_N/ka). No mapping to spikes assumed.

For each carrier use loads (a,b)=(e_D/d_dat_k,dn e_N/kdn) for DAT and (cross e_D/kx,e_N/kn) for NET. (U_D,U_N)=capacity × (a,b)/(1+I/Ki+a+b), times dat or net. Total occupancy ≤1. DAT NE, off by default, is explicitly disposed to lumped product after uptake (fast sink limit). NET DA enters N cytosol and competes for storage with NE.

NE terminal T,B,L,C,V,H,W are Tyr, BH4, DOPA, DA cytosol, DA store, NE cytosol and NE store. Write
~~~
i = supply f(tyr,kt)
t = th g f(T,kty) f(B,kb)/(1+n_auto F_N/ka)
l = aadc L
(m,p) = acid vm (C,H)/(km+C+H)
b = dbh copper asc local V
T' = i − tloss T − t                     B' = regen (bh−B) − t
L' = t + dopa − l
C' = l + U_NET,D/N + leak V − m − loss C
V' = m − leak V − b − corelease r_N V
H' = U_NET,N/N + leak W − p − loss H
W' = p + b − leak W − r_N W
M' = loss (C+H) − out M
~~~
M lumps cytosolic degradation products. BH2=bh−B. Net D and N synthesis each forms one catechol ring per TH reaction. Redox and oxygen supplied externally. DBH preserves the ring. DA terminal uses [Best equations](MODEL.md) with TH multiplied by g, autoreceptor input F_D, interpolating between no feedback and original factor with d_auto. Replace gross loading by acid times original forward loading, retain passive leak. Replace DAT by U_DAT,D/D, release by r_D V_D and add dopa to DOPA. DA product receives original cytosolic loss plus (E CATAB + U_DAT,N)/D, with original export. Extracellular equations are
~~~
E e_D' = D r_D V_D + N corelease r_N V − U_DAT,D − U_NET,D − E (CATAB + removal)
E e_N' = N r_N W − U_NET,N − U_DAT,N − E clear e_N
~~~
External losses include unresolved dispersion and metabolism (Q12). Total DA+NE amount derivative equals D and N weighted AADC minus cytosolic losses, extracellular losses and DAT NE disposal. Check by integrating this separately. Product states excluded from live catechol balance. Isolated arms drop the absent terms. Suppress cross, dn and corelease together for exact factorization. Equal host/E volumes, original DAT scale, instantaneous synthesis sensing, d2=activation=0 recover Best for D. No such equivalence to cardiac tissue is intended.

Single-population boundary clarification before scoring. Keep the same DA extracellular CATAB and removal sinks with the D population absent, counting them as losses without a D product pool. An isolated N run with both DA routes off thus has a unique zero extracellular DA equilibrium. The first standalone test used no such sinks, which would leave that disconnected concentration arbitrary. Re-tested under the revised convention. The instant switch is a binary TH control. density_d and density_n change host volumes at fixed tissue capacities, allowing separate tests of volume assumptions.

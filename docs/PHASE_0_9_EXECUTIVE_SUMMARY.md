# Principal investigator briefing
## Central norepinephrine and dopamine • December 19, 2026

**Keep the branch for experiments. The model failed the checks needed for biological prediction.** It can now answer a narrower, useful question. Which measurement would change our interpretation most?

### What changed

The software now simulates separate dopamine and norepinephrine terminals in a shared extracellular space. Each has its own supply, storage and release. NET, the transporter that normally takes up norepinephrine, can also capture dopamine. The two molecules compete for the same capacity. Captured dopamine enters the norepinephrine terminal, where it can be degraded, stored, converted to norepinephrine or released. Those fractions are uncertain.

The strongest scientific result is how much that last uncertainty matters. When we halved the capacity of TH, an enzyme both terminals use to make precursor, late dopamine release fell about 28% in the prefrontal scenario. Late norepinephrine release fell only 1%. We then kept uptake running but sent captured dopamine straight to breakdown. **The predicted NE loss grew to 23%.** The first version effectively lets the norepinephrine terminal draw heavily on dopamine supplied by its neighbor. We do not know how much that happens in living cortex.

![Simulated release contrasts](../results/phase-0.9/contrasts.png)

### What survived and what failed

* Four of twelve primary criteria were met. NET affected the dopamine peak, the regional contrast was large, the two transmitters responded differently to a shared synthesis change, and coupling changed the size of the DAT effect. The regional ordering partly follows from how we built the transport scenarios.
* Eight missed their thresholds. These included the primary tests of hidden dysfunction, DBH effects, extra damage from mild combined deficits, delayed feedback, matched turnover, selective restoration and compensated DAT loss. Some showed smaller effects. All eight remain recorded as unsupported.
* The original recycling question is still open. Halving DAT cut late dopamine release by about 11% with coupling versus 41% with the routes disabled in the prefrontal scenario. The coupled control already released much less. Calling that protection would be misleading. In the striatal scenario coupling barely changed the DAT result.
* Matching resting levels concealed a large striatal release deficit in one secondary compensation experiment. The first response was already about half normal because compensation changed the release coefficient. That misses the original idea of normal onset followed by a selective fade. No development was modeled.

### Why confidence is limited

The numerical checks and clean replay passed. Five of nine coarse experimental comparisons met their criteria. That leaves serious misses. Simulated resting striatal dopamine was 0.108 nM versus 6.95 nM in a mouse study. A later comparison with conscious rats also put both simulated prefrontal transmitters well below the measured means. The assumed terminal volumes, tonic release and uptake scale need independent measurements in the same preparation. A solver can reproduce the same wrong baseline perfectly.

These runs cannot establish a cause of ADHD, a developmental iron effect, a patient subgroup or a medication response. Human transporter imaging measures binding, and the NET studies disagree. This is an instrument for testing assumptions about chemistry. It has no circuit model of attention.

### The most useful next experiment

Measure where dopamine goes after NET captures it in a matched cortical preparation. Distinguish labeled dopamine, norepinephrine and breakdown products chemically. Measure uptake, terminal density, resting concentrations and release during a train in the same preparation. If uptake is strong but little captured dopamine becomes releasable NE, discard the strong conversion explanation. If the route is substantial, test whether its measured size actually predicts recovery under reduced synthesis in independent samples.

[Technical report](PHASE_0_9.md) · [Reproduction guide](../experiments/phase09/README.md) · [Human evidence](PHASE_0_9_HUMAN.md)

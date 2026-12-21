"""Frozen constants of the Phase 0.6 protocol (experiments/phase06/PROTOCOL.md).

Every value here is mirrored in PROTOCOL.md by a table or a sentence; tests/test_phase06_protocol.py
checks that each constant appears there and that the data-derived values equal those computed from
evidence/phase06/wang2022_measurements.tsv. A change after the freeze commit is a dated erratum in
PROTOCOL.md, not an edit of this file alone.

Units: seconds for time, hours where the name says so, dimensionless ratios for everything compared
with the paper.
"""
import math

from experiments.phase06.arms import (AUTO_GRID, BATH_GRID, D_GRID, D_SENSITIVITY, KM_GRID,  # noqa: F401
                                      LEAK_GRID, TH_GRID, VMAT_GRID)

# ---------------------------------------------------------------- schedule and drive mapping
N_STIM = 4
STIM_S = 5.                           # duration of each stimulation
PERIOD_PRIMARY = 120.                 # onset-to-onset spacing, reading 'every 2 min'
PERIOD_ALT = 125.                     # reading with a 120 s gap between end and next onset
M_GRID = (20., 40., 80., 160., 320., 640.)      # evoked fire multiplier on the printed baseline
K6_CENTRE = 0.805                     # centre of the K6 band; the drive multiplier is calibrated on it
CONDITIONS = ('C', 'I', 'R')          # control, iron deficient, iron replete

# ---------------------------------------------------------------- data-derived inputs (W07 to W14)
FRACTION_1 = {'C': 0.56, 'I': 0.61, 'R': 0.54}       # fraction of release, 1st stimulation
FRACTION_4 = {'C': 0.87, 'I': 0.44, 'R': 0.57}       # fraction of release, 4th stimulation
CONTENT_RATIO = {'C': 1., 'I': 1.2485, 'R': 1.0888}  # per-vesicle content, unstimulated, ratio to control (D04, D05)
AGGREGATE_RATIO = {'I': 0.5618, 'R': 0.7186}         # vesicle number x content, ratio to control (D20, D21)
N_RATIO_A = {'C': 1., 'I': 0.45, 'R': 0.66}          # mapping A vesicle number (rough, authors)
TARGET_P = {'I': 1.2485}                             # store ratio the store-setter families are solved to (mapping P)
TARGET_A = {'I': 0.5618}                             # same under mapping A
F4_OVER_F1 = {'C': 1.5536, 'I': 0.7213, 'R': 1.0556}  # D10 to D12, targets of the pore calibration

# ---------------------------------------------------------------- store-setter calibration (rule R1)
FAMILY_BOUNDS = {'dat': (0.05, 1.0), 'th': (0.05, 4.0), 'auto': (1.0, 16.0),
                 'vmat': (0.1, 4.0), 'km': (0.1, 16.0), 'leak': (0.1, 16.0)}
STORE_TOL = 1e-6                      # relative tolerance of the store-ratio root find
DAT_COMBO_D = (0.75, 0.5)             # DAT capacities of the combination arms

# ---------------------------------------------------------------- extension C4 (hazard, availability, pore)
RHO_0 = 1.                            # releasable fraction at rest, by definition (N counts releasable vesicles)
TAU_P_GRID = (900., 3600., 14400.)    # re-priming time of releasable vesicles, s
TAU_P_CENTRAL = 3600.
TAU_S_GRID = (300., 1800.)            # memory of the pore state, s
TAU_S_CENTRAL = 1800.
AVAIL_SLOW = (1., 4.)                 # multiplier of the re-priming time in the iron-deficient group (arm C4c)
KAPPA_H_GRID = (0.25, 0.5, 2.)        # fusion-hazard multiplier of the iron-deficient group (arm C4a)
Q_DEPLETE = 1.                        # releasable vesicles consumed per fusion event when availability is on
EPS_BOUNDS = (-5., 5.)                # log-odds rate during a stimulation, 1/s, for the pore root find
EXT_TOL = 1e-9                        # tolerance of the pore and onset root finds

# ---------------------------------------------------------------- restoration, persistence and rescue
RESTORATION_GRID = (0., 0.25, 0.5, 0.75, 1.)         # common restoration fraction sweep
R_INTERIOR = (0.25, 0.5, 0.75)
T_OBS_H = (0.25, 0.5, 1., 2., 4., 8., 24.)           # D6: hours between the parameter step and the first stimulation
TAU_PARAM_H = (2., 6., 12., 24., 48., 96.)           # D6b: first-order recovery time of the parameters, h
OBSERVE_H = 24.                                      # repletion duration in the paper
RESCUE_FULL = 0.8                                    # rescue fraction at which an observable counts as restored
RESCUE_MIN_DEV = 0.02                                # smaller deviations are not rescuable
RESCUE_DEGENERATE = 0.2                              # rescue vectors closer than this in every observable are degenerate

# ---------------------------------------------------------------- claim bands, point +/- 2 SE of the SEM reading
BANDS = {
    'K1': (1.05, 1.51),               # store ratio I / C, mapping P; lower end clipped to exclude the null
    'K1A': (0.44, 0.68),              # store ratio I / C, mapping A
    'K2': (0.93, 1.25),               # fraction of release ratio I / C, 1st stimulation
    'K3': (0.77, 1.16),               # fraction of release ratio R / C, 1st stimulation
    'K4': (1.40, 1.71),               # control F4 / F1
    'K5': (0.61, 0.84),               # iron-deficient F4 / F1
    'K6': (0.66, 0.95),               # control store before the 4th over before the 1st stimulation
    'K6c': (1.05, math.inf),          # (V4/V1 of I) / (V4/V1 of C)
    'K7': (0.77, 1.23),               # iron-deficient store before the 4th over before the 1st
    'K7R': (0.77, 1.23),              # iron-replete store before the 4th over before the 1st
    'K8': (0.0, 0.84),                # iron-deficient signature index S
    'K9': (0.55, 0.76),               # F4(R) / F4(C)
    'K10': (0.81, 1.30),              # iron-replete F4 / F1
    'K11': (0.88, 1.30),              # store ratio R / C, mapping P
    'K11A': (0.58, 0.86),             # store ratio R / C, mapping A
    'K12': (0.0, 0.95),               # events before the 4th over events in the 1st stimulation, every group
    'K13': (0.90, 1.10),              # structural bound on F4 / F1 of the reference arms, every condition
}
DATA_CLAIMS = ('K1', 'K2', 'K3', 'K4', 'K5', 'K6', 'K6c', 'K7', 'K7R', 'K8', 'K9', 'K10', 'K11', 'K12')
DATA_CLAIMS_A = tuple('K1A' if k == 'K1' else 'K11A' if k == 'K11' else k for k in DATA_CLAIMS)  # mapping A arms

# analyst priors that a claim is MET, by arm class; None marks a claim that is a calibration target or
# not representable for the class (see PROTOCOL.md section 'Frozen claims')
PRIORS = {
    'K1': dict(REF=0.01, a=0.01, b=0.01, c=0.01, d=0.01),
    'K1A': dict(REF=0.30, a=0.01, b=0.01, c=0.01, d=0.01),
    'K2': dict(REF=0.85, a=None, b=None, c=None, d=None),
    'K3': dict(REF=0.90, a=None, b=None, c=None, d=None),
    'K4': dict(REF=0.02, a=0.02, b=None, c=0.02, d=None),
    'K5': dict(REF=0.02, a=0.02, b=None, c=0.02, d=None),
    'K6': dict(REF=0.75, a=0.70, b=0.70, c=0.70, d=0.70),
    'K6c': dict(REF=0.10, a=0.35, b=0.45, c=0.35, d=0.45),
    'K7': dict(REF=0.75, a=0.80, b=0.80, c=0.80, d=0.80),
    'K7R': dict(REF=0.75, a=0.80, b=0.80, c=0.80, d=0.80),
    'K8': dict(REF=0.02, a=0.10, b=None, c=0.70, d=None),
    'K9': dict(REF=0.03, a=0.03, b=0.70, c=0.03, d=0.70),
    'K10': dict(REF=0.85, a=0.85, b=0.70, c=0.85, d=0.70),
    'K11': dict(REF=0.60, a=0.95, b=0.95, c=0.95, d=0.95),
    'K11A': dict(REF=0.40, a=0.01, b=0.01, c=0.01, d=0.01),
    'K12': dict(REF=None, a=0.85, b=0.02, c=0.90, d=0.90),
    'K13': dict(REF=0.90, a=None, b=None, c=None, d=None),
}

# ---------------------------------------------------------------- penalties and tolerances
PENALTY_GRID = (0., 0.25, 0.5, 1.)    # lambda in score - lambda x fitted parameters
TIE_CLAIMS = 0.5                      # arms within this many claims are 'not distinguished'
BALANCE_TOL = 1e-6
STATE_MIN_TOL = -1e-9
REPLAY_TOL = 1e-5                     # Radau and BDF replays against LSODA, relative
SOLVER = dict(method='LSODA', rtol=2e-9, atol=1e-12)

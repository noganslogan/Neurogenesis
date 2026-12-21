"""Every frozen constant of Phase 0.7 (experiments/phase07/PROTOCOL.md, freeze commit c0f4a9c).

Bands come from evidence/phase07/derived.tsv by the rules recorded there; tests/test_phase07_protocol.py
checks them against the printed protocol and the evidence files. Nothing here is fitted to a model result.
"""
FREEZE_COMMIT = 'c0f4a9c'
PROTOCOL = 'experiments/phase07/PROTOCOL.md'

# lesion scales (PROTOCOL section 2)
S_J = 9. / 16.
S_K = 0.409 / 0.648
S_ID70, S_ID80, S_ID50 = 0.70, 0.80, 0.50
D2_A, D2_B = 1. / 0.5, 1. / 0.3          # auto_ref multipliers for remaining D2 fractions 0.5 and 0.3
TH_PROTEIN = 0.41

# arm id -> (lesion, store compensation, preparation, hypothesized or free parameters P)
ARMS = {
    'ref':          dict(lesion={}, comp=False, prep='ref', P=0),
    'datJ':         dict(lesion={'dat': S_J}, comp=False, prep='J', P=0),
    'datJ_D2a':     dict(lesion={'dat': S_J, 'auto': D2_A}, comp=False, prep='J', P=1),
    'datJ_D2b':     dict(lesion={'dat': S_J, 'auto': D2_B}, comp=False, prep='J', P=1),
    'datJ_TH41':    dict(lesion={'dat': S_J, 'th': TH_PROTEIN}, comp=False, prep='J', P=0),
    'datJ_comp':    dict(lesion={'dat': S_J}, comp=True, prep='J', P=1),
    'datK':         dict(lesion={'dat': S_K}, comp=False, prep='K', P=0),
    'datK_D2a':     dict(lesion={'dat': S_K, 'auto': D2_A}, comp=False, prep='K', P=1),
    'datID70':      dict(lesion={'dat': S_ID70}, comp=False, prep='R', P=0),
    'datID70_D2a':  dict(lesion={'dat': S_ID70, 'auto': D2_A}, comp=False, prep='R', P=0),
    'datID70_D2b':  dict(lesion={'dat': S_ID70, 'auto': D2_B}, comp=False, prep='R', P=0),
    'datID70_comp': dict(lesion={'dat': S_ID70}, comp=True, prep='R', P=1),
    'datID80':      dict(lesion={'dat': S_ID80}, comp=False, prep='R', P=0),
    'datID80_D2a':  dict(lesion={'dat': S_ID80, 'auto': D2_A}, comp=False, prep='R', P=0),
    'datID50':      dict(lesion={'dat': S_ID50}, comp=False, prep='R', P=1),
}
PRIMARY_ARM = {'J': 'datJ', 'K': 'datK', 'R': 'datID70'}
J_ARMS = tuple(a for a, d in ARMS.items() if d['prep'] == 'J')

# claims: id -> (observable, low, high, class, prior of the primary arm, preparations)
CLAIMS = {
    'J1': dict(obs='E',        lo=1.411806, hi=2.098986, cls='HELD',   prior=0.03, preps=('J',)),
    'J2': dict(obs='G',        lo=0.393750, hi=0.731250, cls='HELD',   prior=0.05, preps=('J',)),
    'J3': dict(obs='CATAB',    lo=1.089232, hi=2.660768, cls='HELD',   prior=0.85, preps=('J',)),
    'J4': dict(obs='DOPAC',    lo=1.153846, hi=1.545455, cls='HELD',   prior=0.10, preps=('J',)),
    'J5': dict(obs='HVA',      lo=2.631579, hi=4.117647, cls='HELD',   prior=0.02, preps=('J',)),
    'J6': dict(obs='TISSUE',   lo=0.597059, hi=0.916667, cls='HELD',   prior=0.80, preps=('J',)),
    'K1': dict(obs='PEAK',     lo=1.160000, hi=1.480000, cls='HELD',   prior=0.12, preps=('K',)),
    'R1': dict(obs='E',        lo=1.150000, hi=1.680000, cls='HELD',   prior=0.55, preps=('R',)),
    'R2': dict(obs='TISSUE',   lo=0.700000, hi=1.100000, cls='HELD',   prior=0.85, preps=('R',)),
    'R3': dict(obs='F1',       lo=0.850000, hi=1.150000, cls='HELD',   prior=0.92, preps=('R',)),
    'R4': dict(obs='FOLD',     lo=0.000000, hi=0.990000, cls='HELD',   prior=0.92, preps=('R',)),
    'R5': dict(obs='KTOT',     lo=0.000000, hi=0.990000, cls='STRUCT', prior=0.99, preps=('R',)),
}
HELD_RAT = ('R1', 'R2', 'R3', 'R4')

# applicability variants (PROTOCOL section 6)
BATHS = (1.0, 0.1, 10.0)
PRIMARY_BATH = 1.0
PULSES = ((0.1, 0.5), (0.05, 0.25), (0.05, 0.5), (0.05, 1.0), (0.1, 0.25), (0.1, 1.0), (0.3, 0.25), (0.3, 0.5), (0.3, 1.0))
PRIMARY_PULSE = (0.1, 0.5)
KPLUS_M = (320., 160., 640.)
PRIMARY_KPLUS = 320.
BLOCKS = ((0.5, 600.), (0.9, 600.), (0.5, 60.), (0.5, 1800.))
PRIMARY_BLOCK = (0.5, 600.)
PULSE_T_END = 2.0                          # s, observation after the pulse starts

# numerical rules (PROTOCOL section 7)
SOLVER = dict(method='LSODA', rtol=2e-9, atol=1e-12)
BALANCE_TOL = 1e-6
STATE_MIN_TOL = -1e-9
RESIDUAL_TOL = 1e-8
COMP_BRACKET = (-3., 3.)                   # log of the th_v multiplier
COMP_XTOL = 1e-12
GATE_TOLERANCE = dict(g2=1e-9, g3=1e-3, g4=1e-9, g6=0.015, g7=1e-6, g9=1e-8)
PHASE06_CONTROL = dict(V=80.96621304812626, E=0.0020236842793727263)

# decision rows (PROTOCOL section 8)
Q1_WORDING = {(True, True): 'Reproduced: J1 and J2 met',
              (True, False): 'Partly reproduced: J1 met, J2 not met',
              (False, True): 'Partly reproduced: J2 met, J1 not met',
              (False, False): 'Not reproduced: neither J1 nor J2 met'}
Q2_CONFIRMED = 'Structural gap confirmed: no arm meets J1 and J2 together'
Q2_NOT_CONFIRMED = 'Structural gap not confirmed'
ROW_WORDING = {'P-i': 'premise compatible', 'P-ii': 'premise partly compatible', 'P-iii': 'premise not reproduced'}

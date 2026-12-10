"""POST HOC diagnostic, Phase 0.5 Stage A3. Not a registered prediction. Changes no verdict.

Why this exists. PB2 (POSTHOC.md) printed the pulse-10 peak-excess change of the capacity-block form at four
drive multipliers m: +0.6968 (0.03), +0.5728 (0.1), +2.7483 (0.3), +0.4264 (1). The jump at m = 0.3 was not
predicted, is not monotone, and was left "unexplored" in the register. AGENTS.md asks that an unexpected value be
checked for a numerical artefact and inspected in the actual trace. This script does both and nothing else. It was
written after PB2 had been seen, so it is a diagnostic and not a test of a frozen claim.

What it does. For the wild type (V0 equilibrium, parameter replacement only), at drive multipliers
m in (0.1, 0.2, 0.3, 0.5, 1) and for the unblocked and the capacity-blocked (b = 0.5) systems, it runs 10 pulses of
the T1 schedule (0.3 s pulse, 1 s onset interval) with the production LSODA settings and again with Radau, and prints
per-pulse gross release, peak excess and the extracellular excess at pulse offset. It also prints the DAT capacity
per 1 s cycle (dat_v (1 - b) / 3600, in the model's normalised common volume where a change of concentration equals
a change of amount) beside the gross release per cycle, because a threshold where release per cycle exceeds the
blocked capacity per cycle is the accumulation account to be looked at. The account is read from the trace; it is
not assumed.

Units. Model rates are per hour; the engine divides by HOUR = 3600, so one 1 s cycle moves a quantity of
rate / 3600 in uM-equivalent. dat_v is 8000 uM/h, so a saturated DAT clears at most 8000/3600 = 2.222 uM per cycle
unblocked and 1.111 uM per cycle at b = 0.5.
"""
import sys

from experiments.phase05.engine import HOUR
from experiments.phase05a3 import engine as E

DRIVE_M = (0.1, 0.2, 0.3, 0.5, 1.0)
PULSES = 10
B = 0.5


def trace(p, y, q, m, method):
    cols, _, _, _ = E.run_train(y, q, pulses=PULSES, drive=E.DRIVE * m, method=method)
    return cols


def main():
    p, _, y, _ = E.build(E.Spec('x'))
    cap_unblocked = p.dat_v / HOUR
    cap_blocked = p.dat_v * (1. - B) / HOUR
    print('POST HOC diagnostic of the PB2 capacity-block jump (not a registered prediction; changes no verdict)')
    print(f'python {sys.version.split()[0]}; DAT capacity per 1 s cycle: unblocked {cap_unblocked:.4f}, '
          f'b = {B} capacity {cap_blocked:.4f} uM-equivalent')
    print(f'dP is the pulse-10 peak excess of the blocked system over the unblocked system at the same drive, minus 1')
    print()
    summary = []
    for m in DRIVE_M:
        runs = {}
        for method in ('LSODA', 'Radau'):
            runs[method] = {label: trace(p, y, q, m, method)
                            for label, q in (('unblocked', p), ('capacity', E.blocked_params(p, 'capacity', B)))}
        print(f'm = {m:g} (drive {E.DRIVE * m:.1f} per hour)')
        print('   pulse                  1       2       3       4       5       6       7       8       9      10')
        for label in ('unblocked', 'capacity'):
            c = runs['LSODA'][label]
            print(f'   {label:9s} gross    ' + ' '.join(f'{c["gross"][i]:7.4f}' for i in range(PULSES)))
            print(f'   {label:9s} peak     ' + ' '.join(f'{c["peak_excess"][i]:7.4f}' for i in range(PULSES)))
            print(f'   {label:9s} eda_off  ' + ' '.join(f'{c["eda_offset"][i]:7.4f}' for i in range(PULSES)))
        dp = {}
        for method in ('LSODA', 'Radau'):
            dp[method] = (runs[method]['capacity']['peak_excess'][PULSES - 1]
                          / runs[method]['unblocked']['peak_excess'][PULSES - 1] - 1.)
        g_un = runs['LSODA']['unblocked']['gross'][PULSES - 1]
        g_cap = runs['LSODA']['capacity']['gross'][PULSES - 1]
        print(f'   dP LSODA {dp["LSODA"]:+.4f}   dP Radau {dp["Radau"]:+.4f}   '
              f'difference {abs(dp["LSODA"] - dp["Radau"]):.2e}')
        print(f'   pulse-10 gross release per cycle: unblocked {g_un:.4f}, blocked {g_cap:.4f}; '
              f'blocked DAT capacity per cycle {cap_blocked:.4f}')
        print()
        summary.append((m, dp['LSODA'], dp['Radau'], g_un, g_cap))
    print('summary: m, dP (LSODA), dP (Radau), pulse-10 gross unblocked, pulse-10 gross capacity-blocked')
    for row in summary:
        print('   ' + ', '.join(f'{v:.6g}' for v in row))
    worst = max(abs(a - b) / max(abs(a), 1e-12) for _, a, b, _, _ in summary)
    print(f'worst relative LSODA-Radau difference in dP: {worst:.2e}')


if __name__ == '__main__':
    main()

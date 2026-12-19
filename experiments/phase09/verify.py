"""Independent reconstruction of the host budgets and frozen metrics from raw arrays."""

import json
from pathlib import Path
import sys
import numpy as np
from .common import REGIONS


def check(root):
    root = Path(root)
    for reg in REGIONS:
        raw = {}
        for file in sorted((root / "atlas").glob(reg + "_*.npz")):
            with np.load(file) as f:
                assert not set(f.files) & raw.keys()
                raw.update({k: f[k] for k in f.files})
        d, n, e = 0.01, (0.01 if reg == "pfc" else 0.01 / 90), 0.21
        worst = 0.0
        for key, arr in raw.items():
            assert arr.shape[1] == 72 and np.isfinite(arr).all()
            y = arr[:, 3:25]
            assert y.min() >= -1e-10
            delta = y - y[0]
            j = arr[:, 48:71].T
            errors = [
                d * (delta[:, 16] + delta[:, 17]) - j[14] - j[18] + j[17] + j[20],
                n * delta[:, 3:7].sum(axis=1)
                - j[1]
                - j[9]
                - j[10]
                + j[7]
                + j[8]
                + j[11],
                e * delta[:, 11] - j[7] - j[17] + j[9] + j[18] + j[21] + j[22],
                e * delta[:, 8] - j[8] + j[10] + j[19] + j[12],
                delta[:, 12] + delta[:, 13],
            ]
            # The product has export, so compare only live pools and pterin.
            worst = max(worst, np.abs(errors[:4]).max())
            assert np.abs(errors[-1]).max() < 1e-8
        assert worst < 1e-8
        print(reg, len(raw), "max separate host or ECS balance discrepancy", worst)

        def late(k, j=17):
            t = raw[k][:, 0]
            a = raw[k][:, 48 + j]
            v = np.interp([600, 900], t, a)
            return 12 * (v[1] - v[0])

        def peak(k):
            a = raw[k]
            return max(a[a[:, 0] <= 900, 14])

        expected = json.loads((root / "scores" / (reg + ".json")).read_text())
        fields = {
            5: [peak("net") / peak("wt")],
            6: [[late("th_half", i) / late("wt", i) for i in [17, 8]]],
            12: [late("dat") / late("wt"), late("dat_offroutes") / late("uncoupled")],
        }
        for i, v in fields.items():
            np.testing.assert_allclose(v, expected[f"H{i}"]["values"], rtol=1e-9)
        control = json.loads((root / "attribute" / (reg + ".json")).read_text())
        for key, alt in [
            ("wt", "reference_wt"),
            ("dat", "reference_dat"),
            ("net", "reference_net"),
            ("th_half", "reference_th"),
            ("uncoupled", "off_wt"),
            ("dat_offroutes", "off_dat"),
            ("turnover", "turnover"),
            ("compensate", "compensate"),
        ]:
            np.testing.assert_allclose(
                [late(key), late(key, 8), peak(key)],
                [control[alt][k] for k in ("late_d", "late_n", "peak_d")],
                rtol=1e-5,
                atol=1e-9,
            )
        print("raw ratios", fields, "matched 8 independent Radau reruns")


if __name__ == "__main__":
    check(sys.argv[1])

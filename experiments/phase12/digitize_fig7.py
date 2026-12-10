"""Frozen digitizer (PROTOCOL.md section 5, as amended by Amendments 1-2) for Best 2009 Figure 7 panels B, C, D.
Model panels only (Figure 7A, third-party data, is not read). Run before any panel-D simulation.
Run from repository root:  python -m experiments.phase12.digitize_fig7
"""
import csv

import numpy as np
import pymupdf

from experiments.phase12.common import OUT, ROOT, manifest, write_csv

ZERO = {"B": 495, "C": 832, "D": 1144}
X0 = {"B": [82, 182, 284, 403], "C": [80, 181, 283, 401], "D": [78, 178, 280, 400]}
PX_PER_UM = {"B": 72.0, "C": (832 - 587) / 0.20, "D": 61.25}
PX_PER_UNIT = {"B": (759 - 474) / 160, "C": (718 - 560) / 80, "D": (717 - 479) / 120}
GENOS = ["TG", "WT", "HET", "KO"]


def raster():
    with pymupdf.open(ROOT / "evidence/Best2009.pdf") as pdf:
        page = pdf[11]
        rect = page.get_image_rects(page.get_images()[0][0])[0]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=rect)
        rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)[:, :, :3].astype(int)
    assert rgb.shape[:2] == (1229, 789), rgb.shape
    return rgb


def read_all():
    rgb = raster()
    blue = (rgb[:, :, 2] > 140) & (np.max(rgb[:, :, :2], axis=2) < 100)
    out = {}
    for panel, z in ZERO.items():
        xs = X0[panel] + [789]
        for k, g in enumerate(GENOS):
            cols = []  # (x, top edge, median row)   -- Amendment 1: no steep-column skip
            for x in range(xs[k], xs[k + 1] - 1):
                yy = np.flatnonzero(blue[z - 270:z + 3, x]) + z - 270
                if len(yy):
                    cols.append((x, float(yy.min()), float(np.median(yy))))
            cols = np.array(cols)
            span = np.array([0.0] * len(cols))
            for i, (x, t, m) in enumerate(cols):
                yy = np.flatnonzero(blue[z - 270:z + 3, int(x)])
                span[i] = np.ptp(yy)
            flat = span <= 6
            h = float(np.median(cols[flat, 2] - cols[flat, 1]))      # Amendment 2
            top_min = cols[:, 1].min()
            ax = float(cols[cols[:, 1] == top_min, 0].mean())
            pre = cols[(cols[:, 0] < ax) & flat]
            if span[0] > 6 or len(pre) == 0:
                base_top = z - h                                      # baseline hidden by axis
            else:
                base_top = float(np.median(pre[:8, 1]))
            ay = top_min + h
            base = base_top + h
            onset = next(x for x, t, _ in cols if t <= base_top - 2)
            half_top = (top_min + base_top) / 2
            after = [x for x, t, _ in cols if x > ax and t >= half_top]
            hx = after[0] if after else np.nan
            u = PX_PER_UNIT[panel]
            out[(panel, g)] = dict(
                apex_uM=(z - ay) / PX_PER_UM[panel], base_uM=(z - base) / PX_PER_UM[panel],
                uM_per_px=1 / PX_PER_UM[panel], apex_row=ay, base_row=base,
                onset_units=(onset - X0[panel][k]) / u, apex_units=(ax - X0[panel][k]) / u,
                rise_units=(ax - onset) / u, decay_half_units=(hx - ax) / u, units_per_px=1 / u,
                n_columns=len(cols))
    return out


def main():
    out = OUT / "digitize"
    m = manifest(out, "digitize_fig7", {"pymupdf": pymupdf.__version__})
    r = read_all()
    rows = [(p, g, *[v[k] for k in ("apex_uM", "base_uM", "uM_per_px", "onset_units", "apex_units",
                                     "rise_units", "decay_half_units", "units_per_px", "n_columns")])
            for (p, g), v in r.items()]
    write_csv(out / "fig7_digitized.csv", ["panel", "genotype", "apex_uM", "baseline_uM", "uM_per_px",
                                           "onset_axis_units", "apex_axis_units", "rise_axis_units",
                                           "decay_half_axis_units", "axis_units_per_px", "columns_read"], rows)
    # validation against frozen Phase 0.1 readings (B, C)
    archived = {r_["series"]: float(r_["read_value"]) for r_ in csv.DictReader(open(ROOT / "evidence/figure_readings.csv"))
                if r_["series"].startswith(("7B_", "7C_"))}
    val, ok = [], True
    for (p, g), v in r.items():
        key = f"7{p}_{g}"
        if key in archived:
            dpx = (v["apex_uM"] - archived[key]) / v["uM_per_px"]
            ok &= abs(dpx) <= 1.5 + 1e-9  # exact-boundary float tolerance (values are multiples of 1/2 px)
            val.append((p, g, archived[key], v["apex_uM"], dpx))
    write_csv(out / "digitizer_validation.csv", ["panel", "genotype", "phase01_apex_uM", "phase12_apex_uM",
                                                 "difference_px"], val)
    for row in rows:
        print("%s %-3s apex %.4f uM  base %.4f  onset %.2f apex %.2f rise %.2f decay1/2 %.2f units (%.3f units/px)" %
              (row[0], row[1], row[2], row[3], row[5], row[6], row[7], row[8], row[9]))
    for v in val:
        print("validation %s %s archived %.4f  new %.4f  diff %.12f px" % v)
    print("DIGITIZER VALIDATION (|diff| <= 1.5 px for all B/C):", "PASS" if ok else "FAIL")


if __name__ == "__main__":
    main()

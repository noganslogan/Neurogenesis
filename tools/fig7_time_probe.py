"""Estimate KO timing from Fig. 7 raster coordinates without rescaling its axis."""
import argparse
from pathlib import Path

import numpy as np
import pymupdf

from neurogenesis.model import BASE, EDA, equilibrium, integrate
from neurogenesis.protocols import SEC
from neurogenesis.reproduce import ROOT, write_csv

# Figure image coordinates at 2 pixels per PDF point. Time tick centers
# and ordinate origin chosen on the archived panel's KO subplot.
CALIBRATION = {"B": (403, 474, 495, 760, 900),
               "C": (402, 481, 831, 759, 90),
               "D": (400, 479, 1144, 759, 900)}


def run(path):
    with pymupdf.open(ROOT/"evidence/Best2009.pdf") as pdf:
        page = pdf[11]
        rect = page.get_image_rects(page.get_images()[0][0])[0]
        pix = page.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=rect)
        rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
    blue = (rgb[:, :, 2] > 140) & (np.max(rgb[:, :, :2], axis=2) < 100)
    rows = []
    for panel, (x0, x40, y0, xend, fire) in CALIBRATION.items():
        bottom = y0-103
        points = []
        for x in range(x0, xend):
            y = np.flatnonzero(blue[bottom:y0+2, x])+bottom
            if len(y):
                points.append((x, np.median(y)))
        baseline = np.median([y for x,y in points if x < x0+12])
        apex_x, apex_y = min(points, key=lambda point: point[1])
        half_y = (apex_y+baseline)/2
        onset_x = next(x for x,y in points if y < baseline-2)
        half_x = next(x for x,y in points if x > apex_x and y >= half_y)
        per_pixel = 40/(x40-x0)

        p = BASE._replace(dat_v=0, dat_k=1.6 if panel == "D" else 0.2)
        initial = equilibrium(p)
        peak = integrate(initial, 0.3/SEC, p._replace(fire=fire)).y[:, -1]
        half_conc = (initial[EDA]+peak[EDA])/2

        def half_excess(t, y, *_):
            return y[EDA]-half_conc

        solution = integrate(peak, 20/SEC, p, events=half_excess)
        model_half = solution.t_events[0][0]*SEC
        read_half = (half_x-apex_x)*per_pixel
        rows.append((panel, x0, x40, y0, baseline, onset_x, apex_x, half_x, per_pixel,
                     (apex_x-onset_x)*per_pixel, read_half, model_half, read_half/model_half))
    write_csv(path, ["panel", "time_0_x_px", "time_40_x_px", "axis_0_y_px",
                     "prestim_y_px", "onset_x_px", "apex_x_px", "half_x_px", "axis_units_per_px",
                     "rise_axis_units", "decay_half_axis_units", "simulation_decay_half_seconds",
                     "axis_to_simulation_half_ratio"], rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    run(parser.parse_args().out)

"""Additional archive replays for synthesis homeostasis, including meal and firing controls."""
from tempfile import TemporaryDirectory
from pathlib import Path
import numpy as np
import pandas as pd
from neurogenesis.reproduce import run
from .engine import OUT

def main():
    reference=Path("results/phase-0.1/reproduction")
    with TemporaryDirectory() as d:
        run(Path(d))
        produced=pd.read_csv(Path(d)/"traces.csv")
        old=pd.read_csv(reference/"traces.csv")
        names=["Fig 3 TH","Fig 3 vda","Fig 5","Fig 9 TH","Fig 9 fire","Fig 11"]
        traces=produced[produced.figure.isin(names)].merge(old[old.figure.isin(names)],on=["figure","series","x","x_units","y_units"],
                      suffixes=("","_archive"),validate="one_to_one")
        traces["abs_archive_difference"]=abs(traces.y-traces.y_archive)
        assert len(traces)==len(old[old.figure.isin(names)])
        traces.to_csv(OUT/"publication_replay.csv.gz",index=False,float_format="%.12g",compression={"method":"gzip","mtime":0})
        scores=pd.read_csv(Path(d)/"curve_scores.csv")
        selected=scores[scores.run.str.startswith(tuple(n+" " for n in names))]
        selected.to_csv(OUT/"publication_raster.csv",index=False)
        print(traces.groupby(["figure","series"]).abs_archive_difference.agg(["count","max"]).to_string())
        assert traces.abs_archive_difference.max()<1e-5
if __name__=="__main__":main()

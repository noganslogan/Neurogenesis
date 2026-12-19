import json
import sys
import platform
from pathlib import Path
import numpy as np
import scipy
from neurogenesis_ca import CoupledCatecholamineModel as Model, FLUX

REGIONS = ("pfc", "striatum")
SUSTAIN = [(30, 25, 25, 30), (870, 25, 25, 29), (1800, 1, 1, 60)]


def folder():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=False)
    print(
        "python",
        platform.python_version(),
        "numpy",
        np.__version__,
        "scipy",
        scipy.__version__,
        sys.argv,
    )
    save(
        out / "schema.json",
        dict(
            states=Model.names,
            flux=FLUX,
            units="s, uM except act_* dimensionless, rates uM tissue/h, integrals and error uM tissue",
            solver="LSODA rtol 2e-8 atol 2e-11. Rest 2e-9 2e-12 + root, max rate <1e-8",
        ),
    )
    return out


def save(path, obj):
    path.write_text(
        json.dumps(obj, indent=2, allow_nan=False, default=lambda v: v.tolist()) + "\n"
    )


def archive(path, traces):
    # One array per run. Column order documented in README.
    np.savez_compressed(
        path,
        **{
            k: np.column_stack(
                (v.seconds, v.drive, v.states, v.rates, v.cumulative, v.balance)
            )
            for k, v in traces.items()
        },
    )

"""Phase 0.6 mechanism arms as parameter replacements of the unchanged reference model.

Every lesion multiplies printed `Params` values of `neurogenesis.model.BASE`; no equation is
added or changed. A lesion is a dict {component: multiplier}; absent components are 1.

    component   printed parameter   what the multiplier means
    dat         dat_v               reuptake capacity            J_DAT = d dat_v E/(dat_k + E)
    th          th_v                TH catalytic capacity x abundance (one printed parameter)
    auto        auto_ref            autoreceptor half-point; > 1 lowers sensitivity, so the
                                    feedback factor at rest exceeds 1 (disinhibition)
    vmat        mat_v               vesicular loading capacity   J_MAT = mat_v C/(mat_k + C) - leak V
    km          mat_k               loading half-saturation constant
    leak        leak                vesicular leak rate constant
    bath        remove              first-order extracellular removal; > 1 stands for an open bath

Partial restoration moves a multiplier a fraction r of the way back to 1 on the value scale:
m_eff = 1 + (1 - r)(m - 1). TH abundance and catalytic capacity per enzyme enter the reference
only as the product th_v, so they are not separately identifiable in the reference structure
(docs/PHASE_0_6_AUDIT.md section 4); a TH lesion here is the product.

Protocol: experiments/phase06/PROTOCOL.md.
"""
from neurogenesis.model import BASE

COMPONENTS = {'dat': 'dat_v', 'th': 'th_v', 'auto': 'auto_ref', 'vmat': 'mat_v',
              'km': 'mat_k', 'leak': 'leak', 'bath': 'remove'}

# Frozen severity grids (multipliers). The DAT grid keeps the Stage A3 values 0.75, 0.6, 0.5 and
# adds 0.4 and 0.25; values above 1 are a sensitivity (an over-expressed transporter is not
# an insufficiency).
D_GRID = (0.75, 0.6, 0.5, 0.4, 0.25)
D_SENSITIVITY = (1.25, 1.5)
TH_GRID = (0.25, 0.5, 0.75, 1.25, 1.5, 2.0)
AUTO_GRID = (1.5, 2.0, 4.0, 8.0)
VMAT_GRID = (0.5, 0.75, 1.5, 2.0)
KM_GRID = (0.5, 2.0, 4.0)
LEAK_GRID = (0.5, 2.0, 4.0)
BATH_GRID = (1.0, 10.0, 100.0)


def lesion_params(lesion=None):
    """Printed Params with the lesion's multipliers applied."""
    lesion = lesion or {}
    unknown = set(lesion) - set(COMPONENTS)
    if unknown:
        raise KeyError(f'unknown component {sorted(unknown)}')
    return BASE._replace(**{COMPONENTS[k]: getattr(BASE, COMPONENTS[k]) * float(v)
                            for k, v in lesion.items()})


def restored(lesion, components, r):
    """Lesion with the named components moved a fraction r of the way back to 1 (r = 1: fully)."""
    out = dict(lesion)
    for k in components:
        if k in out:
            out[k] = 1. + (1. - r) * (out[k] - 1.)
    return out


def single_component_grid():
    """Every single-component lesion of the frozen grids, as (label, lesion)."""
    grids = (('dat', D_GRID + D_SENSITIVITY), ('th', TH_GRID), ('auto', AUTO_GRID),
             ('vmat', VMAT_GRID), ('km', KM_GRID), ('leak', LEAK_GRID))
    rows = [('control', {})]
    for comp, values in grids:
        rows += [(f'{comp}x{v:g}', {comp: v}) for v in values]
    return rows

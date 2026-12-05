"""Read the unmodified BioModels revision with libSBML and run it with CVODE."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import libsbml
import roadrunner

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT/'evidence/MODEL1502230000_url.xml'


def audit(out):
    out.mkdir(exist_ok=True,parents=True)
    doc=libsbml.readSBMLFromFile(str(SOURCE))
    doc.checkConsistency()
    m=doc.getModel()
    report=dict(source=SOURCE.name,sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                libsbml=libsbml.getLibSBMLDottedVersion(),roadrunner=roadrunner.__version__,
                level=doc.getLevel(),version=doc.getVersion(),
                initial={s.getId():s.getInitialConcentration() for s in m.getListOfSpecies()},
                units={u.getId():libsbml.UnitDefinition.printUnits(u)
                       for u in m.getListOfUnitDefinitions()},
                rules={r.getVariable():libsbml.formulaToL3String(r.getMath())
                       for r in m.getListOfRules()},
                reactions={r.getId():libsbml.formulaToL3String(r.getKineticLaw().getMath())
                           for r in m.getListOfReactions()},
                functions={f.getId():libsbml.formulaToL3String(f.getMath())
                           for f in m.getListOfFunctionDefinitions()},
                diagnostics=[dict(id=doc.getError(i).getErrorId(),severity=doc.getError(i).getSeverityAsString(),
                                  message=doc.getError(i).getMessage()) for i in range(doc.getNumErrors())])
    rr=roadrunner.RoadRunner(str(SOURCE))
    rr.integrator.relative_tolerance=1e-9
    rr.integrator.absolute_tolerance=1e-12
    names=['time']+['['+s.getId()+']' for s in m.getListOfSpecies()]+[r.getId() for r in m.getListOfReactions()]
    # Native units; the deposit declares micromoles per millilitre.
    result=rr.simulate(0.,1.,101,names)
    with (out/'sbml_unmodified.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(names)
        w.writerows(result)
    # Cross-implementation numerical expression probe. Use a separate in-memory
    # instance; the unmodified trajectory above is the deposited model as read.
    import sys
    sys.path.insert(0,str(ROOT))
    from neurogenesis.model import BASE, STATES, equilibrium, fluxes
    probe=roadrunner.RoadRunner(str(SOURCE))
    eq=equilibrium()
    mapping={'VTH':'TH','VDRR':'DRR','VAADC':'AADC','VDAT':'DAT',
             'VCATAB':'CATAB','VMAT':'MAT'}
    with (out/'sbml_expression_probe.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow(['state_scale','rate','archive_numeric','python_numeric','difference_native_numbers'])
        for factor in [.3,1.,2.]:
            state=eq*factor
            for name,value in zip(STATES,state):
                probe['['+('l_dopa' if name=='ldopa' else name)+']']=value
            probe['[NADPH]']=BASE.nadph
            probe['[NADP]']=BASE.nadp
            j=fluxes(state)
            for name,key in mapping.items():
                archived=probe[name]
                w.writerow([factor,name,archived,j[key],archived-j[key]])
    report.update(integrator='CVODE',rtol=1e-9,atol=1e-12,duration_native_hours=1)
    (out/'sbml_audit.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out',type=Path,default=Path('results'))
    audit(parser.parse_args().out)

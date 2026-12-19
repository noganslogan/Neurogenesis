"""Assemble an offline analysis snapshot using tracked files and the original manifest."""
from pathlib import Path
from hashlib import sha256
import subprocess,sys,zipfile

base=Path('manifests/phase09-sha256.txt')
files=set(s.split('  ',1)[1] for s in base.read_text().splitlines())
files.add(str(base))
files.update(['evidence/phase07/measurements.tsv','evidence/phase07/sources.tsv',
              'results/phase-0.1/validation/animal_predictions.csv',
              'evidence/validation/West2024-Mouse_Data.xlsx','docs/REDISTRIBUTION.md',
              'SCIENTIFIC_CHARTER.md','DISCOVERIES.md','CHECKPOINT.md'])
files.update(subprocess.check_output(['git','ls-files','experiments/phase010','results/phase-0.10',
    'evidence/phase010','docs/PHASE_0_10*','tests/test_phase010.py'],text=True).splitlines())
assert not any('/sources/' in f and '/raw/' in f for f in files)
manifest=Path('manifests/phase010-sha256.txt')
checks=''.join(sha256(Path(f).read_bytes()).hexdigest()+'  '+f+'\n' for f in sorted(files))
if not manifest.exists():
    manifest.write_text(checks)
assert manifest.read_text()==checks, 'Mismatch with frozen phase manifest'
files.add(str(manifest))
intro="""Neurogenesis Phase 0.10    |    Experimental biological data integration

Start with docs/PHASE_0_10_PI.pdf and docs/PHASE_0_10.html.
Open evidence/phase010/registry.xlsx for study details and numerical tables.
Use experiments/phase010/README.md to rerun the calculations from this folder.
The HTML report uses relative links, so extract the ZIP before opening it.

This offline subset includes the unchanged Phase 0.9 manifest and all of its
inputs. Full prior project history and the history-dependent tests require
the complete Git checkout. Earlier project-wide documents may point outside
this subset. Third-party data and summaries retain their individual terms.
See the registry and docs/REDISTRIBUTION.md before reuse. This is a research
analysis. No clinical inference or parameter adoption is supported.
"""
with zipfile.ZipFile(sys.argv[1],'x',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    z.writestr('Phase010/START_HERE.txt',intro)
    for f in sorted(files):
        z.write(f,'Phase010/'+f)
with zipfile.ZipFile(sys.argv[1]) as z:
    assert z.testzip() is None
    print(len(z.namelist()),'ZIP members verified.')

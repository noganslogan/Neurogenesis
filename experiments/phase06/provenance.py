"""Provenance records for Phase 0.6 outputs written after the frozen run (post hoc analyses and figures).

Verification infrastructure only: it records what was executed (command), with which code, inputs and package
versions, and the hashes of what it wrote. It computes nothing about the model and changes no verdict.
"""
import hashlib
import json
import platform
import subprocess
from pathlib import Path

CODE_PATHS = ('neurogenesis', 'experiments', 'tests', 'evidence')


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git_state():
    """Commit the working tree started from, and the paths under code directories that differ from it."""
    head = subprocess.run(['git', 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    status = subprocess.run(['git', 'status', '--short', '--'] + list(CODE_PATHS), capture_output=True, text=True).stdout
    return head, [line.strip() for line in status.splitlines()]


def versions():
    import numpy
    import scipy
    rec = dict(python=platform.python_version(), numpy=numpy.__version__, scipy=scipy.__version__,
               platform=platform.platform())
    try:
        import matplotlib
        rec['matplotlib'] = matplotlib.__version__
    except ImportError:
        pass
    return rec


def hashes(paths):
    return {str(p): sha256(p) for p in sorted(map(Path, paths)) if p.is_file()}


def write_manifest(path, module, argv, sources, inputs, outputs, extra=None):
    """Write `path` (JSON) and return the record. `module` and `argv` rebuild the command line."""
    head, changes = git_state()
    rec = dict(command=' '.join(['python', '-m', module] + [str(a) for a in argv]), git_head=head,
               uncommitted_in_code_paths=changes or 'none', versions=versions(),
               source_sha256=hashes(sources), input_sha256=hashes(inputs), output_sha256=hashes(outputs))
    rec.update(extra or {})
    Path(path).write_text(json.dumps(rec, indent=1, sort_keys=True) + '\n')
    return rec

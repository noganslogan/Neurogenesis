"""Render the quantitative report from the repository root. Requires pandoc."""
from pathlib import Path
import subprocess
body=subprocess.check_output(['pandoc','-f','gfm','-t','html5','docs/PHASE_0_10.md'],text=True)
css=Path(__file__).with_name('report.css').read_text()
Path('docs/PHASE_0_10.html').write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Neurogenesis Phase 0.10 | Quantitative discrepancy report</title>
<style>{css}</style></head><body><main>{body}</main></body></html>
""")

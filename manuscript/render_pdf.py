"""Render local review PDF from paper.md via Pandoc Typst output + Typst.
Journal submission source remains paper.md/metadata.yaml/paper.bib."""
import subprocess, sys
from pathlib import Path
import pypandoc, typst
root=Path(__file__).resolve().parent
pandoc=pypandoc.get_pandoc_path()
subprocess.run([pandoc,'paper.md','--citeproc','--bibliography=paper.bib','-t','typst','-o','paper.typ'],cwd=root,check=True)
s=(root/'paper.typ').read_text().replace('\\(','(').replace('\\)',')')
pre='''#set document(title: "Computational Reconstruction and Partial Replication of the Best, Nijhout and Reed (2009) Model of Dopamine Homeostasis", author: "Noah Logan")
#set page(paper: "a4", margin: (x: 18mm, y: 18mm), numbering: "1")
#set text(font: "DejaVu Serif", size: 9.5pt)
#set par(justify: true, leading: 0.65em)
#show heading.where(level: 1): set text(size: 13pt)
#show heading.where(level: 2): set text(size: 11pt)
#show table: set text(size: 7.5pt)
#show figure.caption: set text(size: 8pt)
#show figure.where(kind: table): set block(breakable: true)
#align(center)[
  #text(size: 16pt, weight: "bold")[Computational Reconstruction and Partial Replication of the Best, Nijhout and Reed (2009) Model of Dopamine Homeostasis]
  #v(0.6em)
  Noah Logan #linebreak()
  Independent Researcher, Ohio, United States #linebreak()
  ORCID 0009-0000-4737-2555 #linebreak()
  10 December 2026
]
#v(1em)
'''
(root/'paper_render.typ').write_text(pre+s)
typst.compile(str(root/'paper_render.typ'),output=str(root/'paper.pdf'))
print('wrote',root/'paper.pdf')

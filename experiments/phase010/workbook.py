"""Create a reader workbook from the machine-readable source and score files."""
from pathlib import Path
from textwrap import wrap
import sys
from openpyxl import Workbook,load_workbook
from openpyxl.styles import Font, Alignment, PatternFill
from openpyxl.utils import get_column_letter
import pandas as pd
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
SOURCE=HERE/'sources'
RESULTS=ROOT/'results/phase-0.10'
INK='112F44'
TEAL='06695F'
AMBER='9B4A27'

def sheet(book,title,frame,accent,widths=None,frozen='B2'):
    ws=book.create_sheet(title)
    ws.sheet_view.showGridLines=False
    ws.sheet_view.zoomScale=85
    ws.sheet_properties.pageSetUpPr.fitToPage=True
    ws.sheet_properties.tabColor=accent
    ws.freeze_panes=frozen
    ws.auto_filter.ref='A1:'+get_column_letter(len(frame.columns))+str(len(frame)+1)
    widths=widths or {}
    for j,col in enumerate(frame.columns,1):
        w=widths.get(col, min(54,max(15,len(col)+3,max(len(str(x)) for x in frame[col])+1)))
        ws.column_dimensions[get_column_letter(j)].width=w
    for i,vals in enumerate([frame.columns,*frame.itertuples(index=False,name=None)],1):
        height=29 if i==1 else 22
        for j,v in enumerate(vals,1):
            if pd.isna(v): v=None
            if i==1: v=v.replace('_',' ')
            cell=ws.cell(i,j,v)
            url=isinstance(v,str) and v.startswith('https://')
            if url: cell.hyperlink=v
            cell.font=Font(name='Calibri',size=11,bold=(i==1 or j==1),
                           color='FFFFFF' if i==1 else ('036B80' if url else INK))
            fill=accent if i==1 else ('EAF2F5' if i%2==0 else 'FFFFFF')
            cell.fill=PatternFill('solid',fgColor=fill)
            cell.alignment=Alignment(wrap_text=True, vertical='center')
            if isinstance(v,float):cell.number_format='0.0000##'
            if isinstance(v,str):
                line=int(ws.column_dimensions[get_column_letter(j)].width*.91)
                height=max(height,16*len(wrap(v,line))+8)
        ws.row_dimensions[i].height=min(height,360)
    return ws

def main(out):
    book=Workbook()
    book.remove(book.active)
    df=pd.read_csv(ROOT/'evidence/phase010/registry.csv',keep_default_na=False)
    items=[
        ('Decision','No independent quantitative validation. Preserve Phase 0.9. Do not adopt the inverse volumes.'),
        ('Registry',f'{len(df)} evidence entries include the six requested resources. Rows are not independent cohorts. Filter by allocation, requested or module. URLs open primary sources or metadata.'),
        ('Calibration','PAN95 conscious Sprague-Dawley mPFC. Both DA and NE must be within a factor of two. Previous Phase 0.9 exposure.'),
        ('External transfer','ENG06 male outbred Wistar mPFC DA, excluded from estimation. Known aggregate. Unknown error type and no same-strain replication.'),
        ('Scale','Predicted / reported between 0.5 and 2 inclusive. Printed means within one reported ± value. Empty cohorts are indeterminate.'),
        ('Default','Extracellular concentrations in nM. Error is prediction minus reported mean. J98 and West were already used. SAM96 descriptive only.'),
        ('Pairs','Forward and PC12 vary transferred inputs. Inverse solves for D and N effective host fractions. ECS is extracellular fraction. f enters the NE host. DA, NE and str DA in nM. kn in µM.'),
        ('Mechanisms','H5 peak DA ratio after half NET ≥1.20. H10 cortical minus striatal ratio ≥0.20. H6 half-TH late NE minus DA retention ≥0.10. H12 coupled minus uncoupled late DA retention after half DAT ≥0.10. Counts describe grid points.'),
        ('Flux','Tissue µmol/L/h. Target fixed release clamps extracellular values. Target sensors settled changes the two sensed concentrations as well. Neither is a new equilibrium.'),
        ('Fate','Conditional competing exits at rest before recapture. Fractions refer to NET-captured DA. Label NE in Pairs instead refers to the fraction of NE from D-terminal synthesis.'),
        ('Sources','Machine-readable files are relative to experiments/phase010/sources. See linked publication IDs, module READMEs, source terms and full figure locators there.'),
        ('Rights','For research use. Atlas derivatives retain source terms, including Hansen CC BY-NC-SA 4.0 and Allen noncommercial terms. Review per-record rights before sharing.')]
    sheet(book,'Read me',pd.DataFrame(items,columns=['Neurogenesis 0.10','How to use the evidence']),INK,
          {'Neurogenesis 0.10':27,'How to use the evidence':108})
    cols=['id','allocation','requested','species','region','numerical_evidence','limitations','constraints',
          'units','preparation','access','license','publication','url','module','source_file','methods','role']
    sheet(book,'Registry',df[cols],TEAL,{'url':40,'id':21,'region':30,'species':30,'publication':62,'source_file':32},'C2')
    for title, path in [('Default','scores/default'),('Counts','scores/counts'),('Pairs','scores/pairs'),
                        ('Flux','scores/flux'),('Volume stress','anatomy/results'),('Timing','diagnostics/onset'),('Regional DAT','diagnostics/paired')]:
        sheet(book,title,pd.read_csv(RESULTS/(path+'.csv')),INK)
    for title,path in [('Microdialysis','dialysis/measurements'),('Prior inputs','prior/measurements'),
        ('Fate','fate/first_pass'),('Tracer','fate/tracer'),('NET','fate/net'),('Evoked','evoked/measurements'),
        ('Recovery','evoked/recovery'),('West','zen/west_summary'),('Anatomy','zen/lopez_summary'),('Boutons','anatomy/geometry'),
        ('DANDI','dry/mice'),('Optical','dry/optical'),('Hansen','atlas/hansen_summary'),
        ('Allen','atlas/allen_inventory')]:
        sheet(book,title,pd.read_csv(SOURCE/(path+'.csv')),AMBER)
    book.save(out)
    b=load_workbook(out)
    assert b['Registry'].max_row==len(df)+1 and b['Pairs'].max_row==127
    assert all(b['Registry'][f'N{i}'].hyperlink for i in range(2,len(df)+2))
    print(out,len(b.worksheets),'sheets',len(df),'registry entries',len(df),'live source links')

if __name__=='__main__':
    main(Path(sys.argv[1]))

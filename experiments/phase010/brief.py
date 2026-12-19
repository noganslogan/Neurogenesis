"""Generate PI decision brief from the saved scores, with legible static comparisons."""
import math, sys, csv
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
from matplotlib import get_data_path

R=Path(__file__).resolve().parents[2]/'results/phase-0.10'
def rows(file):
    with (R/file).open() as f:
        return list(csv.DictReader(f))
for name,file in [('R','DejaVuSans.ttf'),('B','DejaVuSans-Bold.ttf')]:
    fm.registerFont(TTFont(name,str(Path(get_data_path())/'fonts/ttf'/file)))
C=canvas.Canvas(sys.argv[1],pagesize=(792,612),invariant=1)
C.setTitle('Neurogenesis • Phase 0.10 • PI briefing')
ink='#123447'
muted='#476071'
light='#E4ECEF'
teal='#006E67'
rust='#A53D1B'
white='#FFFFFF'
def box(x,t,w,h,fill):
    C.setFillColor(HexColor(fill))
    C.rect(x,612-t-h,w,h,stroke=0,fill=1)
def text(x,t,msg,size=11,font='R',color=ink,align='left'):
    C.setFont(font,size)
    C.setFillColor(HexColor(color))
    fun={'left':C.drawString,'right':C.drawRightString,'center':C.drawCentredString}[align]
    fun(x,612-t,msg)
def para(x,t,w,msg,size=11,lead=16,color=ink):
    lines=simpleSplit(msg,'R',size,w)
    for i,s in enumerate(lines):text(x,t+i*lead,s,size,'R',color)
    return t+len(lines)*lead
def page(n,section,title,subtitle):
    box(0,0,792,6,teal)
    text(42,35,'NEUROGENESIS     /     PHASE 0.10      •      PI BRIEFING',10,'B',teal)
    text(750,35,section,10,'B',muted,'right')
    text(42,78,title,24,'B')
    para(42,104,705,subtitle,12,17,muted)
    box(42,570,708,1,light)
    text(42,590,'Experimental data integration     /     CA-R0 at 4c9ce8d     /     19 December 2026',9,'R',muted)
    text(750,590,f'{n}    /    3',9,'B',muted,'right')
def note(t,h,title,msg):
    box(42,t,708,h,'#EDF6F4')
    box(42,t,4,h,teal)
    text(58,t+22,title,11,'B',teal)
    end=para(58,t+42,675,msg,10.7,15)
    assert end-11<t+h
def dot(x,t,color):
    C.setFillColor(HexColor(color))
    C.circle(x,612-t,4.5,fill=1,stroke=0)
def cell(x,t,msg):text(x,t,msg,9,'B',muted)

page(1,'01    /    DECISION','Keep the model exploratory',
     'Phase 0.9 underestimates resting extracellular dopamine and norepinephrine. No tested set of measured or transferred inputs supports quantitative use across preparations.')
cell(42,154,'RESTING CONCENTRATION   /   nM')
dot(439,150,rust)
text(451,154,'Model',10)
dot(518,150,teal)
text(530,154,'Study mean',10)
text(750,154,'Mean / model',10,'B',muted,'right')
x=lambda v:246+math.log10(v/.1)*196
for v in [.1,.2,.5,1,2,5,10]:
    box(x(v),173,.6,150,light)
    text(x(v),338,str(v),9,'R',muted,'center')
obs=rows('scores/default.csv')
for i,(row,lab) in enumerate(zip(obs,['Rat mPFC • DA   /   PAN95','Rat mPFC • NE   /   PAN95','Rat mPFC • DA   /   ENG06','Mouse striatum • DA   /   J98'])):
    y=189+i*40
    a,b=map(float,[row['pred_nM'],row['obs_nM']])
    text(42,y+4,lab,10.4,'B' if i==2 else 'R')
    box(x(a),y-1,x(b)-x(a),2,'#B4C9CD')
    dot(x(a),y,rust)
    dot(x(b),y,teal)
    text(x(a)+8,y-6,f'{a:.3f}',9,'B',rust)
    text(x(b)+7,y-6,f'{b:.2f}',9,'B',teal)
    text(750,y+4,f'{b/a:.1f}×',12,'B',ink,'right')
para(42,361,708,'Logarithmic scale. Points are no-net-flux means. Printed uncertainties and strain differences are in the report.',9.5,13,muted)
note(380,85,'The separate Wistar study exposed a transfer failure',
     'The original cortical prediction was 0.331 nM against 4.80 nM. The Sprague-Dawley calibration gave 2.38 nM, just below the frozen 2.40 nM cutoff. That narrow miss is sensitive to rounding and biological variation. No independent NE test was available.')
text(42,490,'Why a volume adjustment is unconvincing',12,'B')
para(42,512,705,'Matching both cortical means at fixed carrier capacity required effective DA cytosol occupying 23–31% of tissue and NE cytosol 2.4–11.9%. Independent adult rat histology implies much smaller bouton volumes under simple geometry. The fitted fractions cannot be read as anatomy. Keep the original parameters.',11,16)
C.showPage()

page(2,'02    /    MECHANISMS','Which Phase 0.9 effects survived?',
     'Counts show how often each effect kept its original direction and size. Each grid point is a model scenario. No grid passed both the cortical and striatal concentration checks.')
groups=['forward','PC12','inverse']
vals={r['panel']:r for r in rows('scores/counts.csv') if r['cohort']=='all'}
cell(42,157,'PHASE 0.9 CONTRAST')
for j,l in enumerate(['Primary grid','Cell assay Kₘ','Volume solution']):
    text(418+j*129,157,l,10,'B',muted,'center')
for i,(k,lab) in enumerate([('H5','Peak DA rises ≥20% after half NET'),('H10','PFC exceeds striatal change by ≥20 pp'),('H6','Late NE exceeds DA retention by ≥10 pp'),('H12','DA retention gap with coupling ≥10 pp')]):
    t=176+i*40
    text(42,t+17,k,11,'B',teal)
    text(85,t+17,lab,10.7)
    for j,g in enumerate(groups):
        a=int(float(vals[g][k]))
        b=int(vals[g]['n'])
        left=362+j*129
        box(left,t,112,25,'#EDF1F3')
        box(left,t,112*a/b,25,'#B1DFD6')
        text(left+56,t+17,f'{a} / {b}',11,'B',ink,'center')
para(42,350,701,'pp = percentage points. H6 uses half shared tyrosine hydroxylase activity. H12 compares half DAT with and without coupling. The cell assay supplies human NET affinities in PC12 cells. The volume solution is diagnostic.',9.5,14,muted)
note(391,86,'The apparent peak effect depends on the timing of the perturbation',
     'At the original transport split and full mixing, halving NET after a volume solution raised the finely sampled cortical peak by 9.6% after equilibration versus 25.7% acutely. Re-equilibration reduced initial DA release. The original 20% criterion therefore depends on the preparation history.')
text(42,504,'Clearance can dominate without identifying a faulty rate',12,'B')
para(42,526,702,'At measured concentrations, modeled removal exceeded baseline supply by 6.84× for cortical DA, 3.63× for cortical NE and 62.0× for striatal DA. Uptake accounted for more than 96% of each sink. Independent slice kinetics argue against reducing every transporter capacity by the same factor.',10.5,15)
C.showPage()

page(3,'03    /    TRACER EVIDENCE','Capture, conversion and release differ',
     'Labelled dopamine can become norepinephrine. None of the reviewed experiments tracked the complete fate of dopamine taken up through NET in identified cortical terminals.')
cell(42,150,'MODEL ONLY    /    FIRST EXIT AFTER NET CAPTURE AT REST IN PFC')
fate=[r for r in rows('../../experiments/phase010/sources/fate/first_pass.csv') if r['region']=='pfc' and float(r['f']) in (1,.05)]
for i,r in enumerate(reversed(fate)):
    y=169+i*41
    text(42,y+15,'Full mixing' if i==0 else '5% mixing',10.5,'B')
    release=float(r['NE_release'])
    lost=float(r['NE_loss'])
    box(151,y,439,21,light)
    box(151,y,439*release,21,teal)
    box(151+439*release,y,439*lost,21,'#79B7AE')
    text(747,y+15,f'{release*100:.2f}% exit as NE',11,'B',teal,'right')
for j,(c,label) in enumerate([(teal,'NE released'),('#79B7AE','NE metabolized'),(light,'Other outcomes, including diversion')]):
    x0=[151,272,412][j]
    box(x0,249,9,9,c)
    text(x0+14,258,label,9.4,'R',muted)
para(42,283,705,'Under full mixing, 94.5% converts before first exit and 62.1% exits as NE. The earlier 85.9% estimate instead describes the share of the NE pool originating from DA-terminal synthesis. All three are conditional model calculations.',10.7,15)
text(42,348,'What the isotope experiments establish',12,'B')
para(42,369,705,'Rat whole-brain tracer experiments detected labelled NE. In isolated rat pituitary, 30% of the retained labelled catecholamines was NE, and desipramine prevented its formation. These results lack the cortical NET uptake denominator and a matched measurement of released NE.',10.7,15)
note(419,86,'Priority for the next decision',
     'Seek a matched cortical series with chemically resolved DA, NE and metabolites, a measured NET-specific uptake denominator, and recovery after stimulation. Pair tonic values with release and clearance in the same preparation before changing the equations.')
para(42,529,705,'Sources include Pan & Lai 1995, Engleman et al. 2006, Jones et al. 1998, Hashizume et al. 1977 and Racké & Muscholl 1983. See the registry for rights and study details. Dryad and Zenodo access gaps are recorded in the report.',9.6,14,muted)
C.showPage()
C.save()

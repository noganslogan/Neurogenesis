"""Optional re-extraction from the pinned PDF. PyMuPDF is only needed here.

Rasterize at 2 pixels per PDF point.
Coordinates below are (column,row), in the image's PDF bounding box.
Axis ticks were selected by visual inspection, independently of the simulation.
Only colored model curves are sampled. Exclude legends and discontinuities.
"""
import csv
from pathlib import Path

import numpy as np
import pymupdf

ROOT = Path(__file__).resolve().parents[1]
pdf = pymupdf.open(ROOT / "evidence/Best2009.pdf")
rows = []


def mask(page, index, color):
    p = pdf[page - 1]
    rect = p.get_image_rects(p.get_images()[index][0])[0]
    pix = p.get_pixmap(matrix=pymupdf.Matrix(2, 2), clip=rect)
    rgb = np.frombuffer(pix.samples, np.uint8).reshape(pix.height, pix.width, pix.n)
    c = "rgb".index(color)
    return (rgb[:,:,c] > 140) & (np.max(np.delete(rgb[:,:,:3], c, axis=2), axis=2) < 100)


def trace(tag, panel, color, xaxis, yaxis, samples, ybounds):
    selected = mask(*panel, color)
    x0, x1, start, stop = xaxis
    y0, y1, low, high = yaxis
    for x in samples:
        col = round(x0 + (x-start)*(x1-x0)/(stop-start))
        yy = np.flatnonzero(selected[:, col])
        yy = yy[(yy >= ybounds[0]) & (yy <= ybounds[1])]
        if not len(yy) or np.ptp(yy) > 14:  # crossing, legend overlap or steep edge
            continue
        val = low + (np.median(yy)-y0)*(high-low)/(y1-y0)
        rows.append((tag, x, val, abs((high-low)/(y1-y0)), int(len(yy))))


for col, mode in [('b','on'),('r','matched')]:
    xs = [3,6,9,11,14,16,19,22,26,30,33,35,38,40,43,46,47]
    trace('3_TH_'+mode,(10,0),col,(77,569,0,48),(708,449,23,28),xs,(442,696))
    trace('3_vda_'+mode,(10,0),col,(77,569,0,48),(1050,742,75,83),xs,(760,1046))
for col, name in [('r','WT'),('b','KO')]:
    trace('5_'+name,(11,1),col,(60,469,0,180),(290,17,0,100),
          [10,20,30,45,60,75,90,120,150,165,175],(5,289))
    trace('6_'+name,(11,2),col,(61,469,0,6),(329,44,0,1000),
          [.10,.15,.2,.3,.4,.5,.8,1,2,3,4,5,5.8],(41,324))
trace('4_paper',(11,0),'b',(54,470,0,40),(315,43,0,40),range(1,40),(40,318))
for col, name in [('r','on'),('b','off')]:
    trace('9_TH_'+name,(16,0),col,(62,466,50,200),(330,53,10,60),
          range(55,200,5),(75,319))
    trace('9_fire_'+name,(16,0),col,(62,466,50,200),(699,421,40,200),
          range(55,200,5),(425,690))
for n, cal in [(5,(322,43,0,10)),(15,(600,322,0,10))]:
    trace('10_'+str(n),(16,1),'g',(52,459,0,600),cal,
          [40,80,115,150,180,225,245,270,315,340,375,405,445,475,515,550,585],
          (165,321) if n==5 else (357,597))
for c,name in [('g','eda'),('b','vda')]:
    trace('11_'+name,(17,0),c,(60,460,0,10),(322,43,0,10),[0.5,1.1,1.5,2,3,4,5,6,8,9.5],(89,284))
for c,name in [('b','MM'),('r','uncompetitive'),('g','competitive scenario')]:
    trace('2_'+name,(7,0),c,(61,469,0,500),(329,44,0,140),
          [25,50,75,100,125,150,200,250,300,400,490],(44,253))
# Peak heights in Fig 7. Restrict to each trace's rising edge and apex.
for panel, pairs, scale in [
    ('B',[(97,112),(198,213),(300,317),(423,447)],(495,279,0,3)),
    ('C',[(96,109),(196,213),(298,315),(422,447)],(831,648,0,.15)),
    ('D',[(95,109),(196,211),(297,312),(422,447)],(1144,960,0,3))]:
    m = mask(12,0,'b')
    y0,y1,lo,hi = scale
    floor={'B':249,'C':614,'D':913}[panel]
    for (a,b),genotype in zip(pairs,['TG','WT','HET','KO']):
        yy=np.where(m[floor:y0+1,a:b+1])[0]
        top = floor + yy.min()
        rows.append(('7'+panel+'_'+genotype,0,(top-y0)*(hi-lo)/(y1-y0),
                     abs((hi-lo)/(y1-y0)),1))
# Figure 8 model markers, measured at their horizontal centers on the
# two right-side panels. Rasterized coordinates use the same 2x transform.
p=pdf[13]
rect=p.get_image_rects(p.get_images()[0][0])[0]
pix=p.get_pixmap(matrix=pymupdf.Matrix(2,2),clip=rect)
rgb=np.frombuffer(pix.samples,np.uint8).reshape(pix.height,pix.width,pix.n)
for panel,x0,y0,y_tick,step in [('B',423,332,258,.1),('D',424,651,576,1.)]:
    for percent in range(10,101,10):
        col=round(x0+(653-x0)*percent/100)
        a,b=(175,267) if panel=='B' else (455,636)
        ypix=np.flatnonzero(np.max(rgb[a:b,col,:3],axis=1)<80)+a
        if not len(ypix):
            raise ValueError(f'missing Fig 8{panel} marker at {percent}')
        val=(y0-np.median(ypix))*step/(y0-y_tick)
        rows.append(('8'+panel,percent/100,val,step/(y0-y_tick),len(ypix)))
with (ROOT/'evidence/figure_readings.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['series','x_axis_value','read_value','y_units_per_pixel','colored_pixels_in_column'])
    w.writerows(rows)

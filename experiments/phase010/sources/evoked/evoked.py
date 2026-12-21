"""Replay article-derived observations and Ducrot raw data. Caches remain local."""
import argparse
import csv
from hashlib import sha256
from pathlib import Path
import statistics
import urllib.request
import xml.etree.ElementTree as ET
from openpyxl import load_workbook

D = Path(__file__).resolve().parent
RAW = D/'raw'
PMC = {}
REG = []
VALUES = []
RESTRICTED = 'PMC manuscript allows text mining and fair use. No general reuse grant verified.'

def write(name, columns, records):
    with (D/name).open('w', newline='', encoding='utf-8') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split(','))
        w.writerows(records)


def read(fetch):
    RAW.mkdir(exist_ok=True)
    with (D/'manifest.csv').open() as f:
        for row in csv.DictReader(f):
            dest = RAW/row['file']
            if fetch and not dest.exists():
                with urllib.request.urlopen(row['url'],timeout=45) as resp:
                    data = resp.read()
                if sha256(data).hexdigest() != row['sha256']:
                    raise RuntimeError('Source drift: review new bytes for '+row['url'])
                dest.write_bytes(data)
            data = dest.read_bytes()
            if sha256(data).hexdigest() != row['sha256']:
                raise RuntimeError('Changed input: '+str(dest))
            print('verified', row['file'],len(data),row['sha256'])
            if dest.suffix=='.xml':
                root=ET.fromstring(data)
                doi=root.find('.//article-id[@pub-id-type="doi"]').text
                name=root.find('.//contrib/name/surname').text
                title=' '.join(''.join(root.find('.//article-title').itertext()).split())
                year=root.find('.//pub-date/year').text
                PMC[int(dest.stem[3:])] = (doi, f'{name} et al. ({year}). {title}. {doi}', ' '.join(''.join(root.itertext()).split()))


def paper(key, pmc, license, species, region, prep, units, result, limit, constrain, anchors=()):
    doi,citation,text=PMC[pmc]
    if not all(a in text for a in anchors):
        raise ValueError((key,'context missing',[a for a in anchors if a not in text]))
    REG.append([key, f'https://pmc.ncbi.nlm.nih.gov/articles/PMC{pmc}/',
                'PMC XML acquired and inspected'+(' plus raw Fig 4 XLSX' if key=='DUC23' else ''),
                license,citation,species,region,prep,units,result,limit,constrain,'context',
                'raw/PMC%d.xml'%pmc + (' and raw/fig4.xlsx' if key=='DUC23' else '')])
    print(key, doi, result)


def check(key, pmc, location, group, measure, unit, mean, err, kind, n, join=' ± '):
    # Exact source strings preserve printed precision, group assignments are curated.
    if str(mean)+join+str(err) not in PMC[pmc][2]:
        raise ValueError((key,location,measure,mean,err))
    VALUES.append([key,location,group,measure,unit,mean,err,kind,n])


def main(fetch):
    read(fetch)
    paper('ZHU16',5330645,RESTRICTED,'male F344 rat','PFC and striatum',
          'Control synaptosomes, [3H]DA 1–1000 nM, Michaelis–Menten fit, PFC NET/SERT blockers, striatal nomifensine subtraction',
          'nM, pmol/mg protein/min','Figs 1–2, PFC then striatum Km 75 and 41, Vmax 0.8 and 17.8, Vmax ratio 22.25, Vmax/Km ratio %.3f'%((17.8/41)/(0.8/75)),
          'Assay selectivity differs. PFC paroxetine concentration inconsistent. No protein-to-volume conversion or individual pairing.',
          'Apparent d_dat_k and conditional regional DAT capacity ratio. No direct tissue Vmax.',
          ['F344 rats','desipramine','nomifensine','Michaelis-Menten'])
    for region,loc,k,v,err in [('PFC','Fig 1',75,0.8,0.04),('striatum','Fig 2',41,17.8,1.89)]:
        check('ZHU16',5330645,loc,region,'DAT Km','nM',k,3.9,'SEM','5 experiments per caption')
        check('ZHU16',5330645,loc,region,'DAT Vmax','pmol/mg/min',v,err,'SEM','5 experiments per caption')

    paper('DEAL18',5762836,'CC BY 4.0','male Long Evans rat','nucleus accumbens core',
          'Nonstressed ethanol-naive slices, single 350 µA 4 ms pulse, FSCV post-calibrated in 1 µM DA',
          'nM per pulse, nM/s','Fig 3a,b control fitted DA/pulse 504.4 ±49.4 and Vmax 1251 ±162 (SEM)',
          'Fixed Km 0.16–0.20 µM. Fig 3 n=10 versus methods n=7 for controls. Evoked excess and kinetics depend on stimulation.',
          'Joint pulse increment and uptake capacity under slice-specific mapping only.',
          ['350 µA','0.16–0.20','naïve nonstressed: n = 10'])
    for metric,unit,v,e in [('DA/pulse','nM/pulse',504.4,49.4),('Vmax','nM/s',1251,162)]:
        check('DEAL18',5762836,'Fig 3','naive nonstress',metric,unit,v,e,'SEM','10 by caption')

    paper('SHN14',4293045,RESTRICTED,'adult male Sprague-Dawley rat','medial PFC',
          'Urethane, VTA stimulation 24 pulses at 60 Hz 125 µA, FSCV, post-calibrated or estimated gain',
          'nM','Fig 1 baseline in saline group 122 ±7 nM, ethanol-assigned group 87 ±14 nM',
          'Stimulation and pharmacology support DA assignment. Voltammetry cannot chemically resolve DA from NE. Estimated gain for damaged electrodes.',
          'Evoked catecholamine peak only after stimulation mapping, excluded from absolute baseline.',
          ['24 pulses','urethane','122±7nM','87±14nM'])
    for group,v,e,n in [('saline',122,7,6),('ethanol',87,14,7)]:
        check('SHN14',4293045,'Fig 1 baseline',group,'DA-assigned peak','nM',v,e,'SEM',n,'±')

    paper('PARK09',2852115,RESTRICTED,'adult male Sprague-Dawley rat','ventral bed nucleus of stria terminalis (vBNST)',
          'Urethane, 60 pulses at 60 Hz in ventral or dorsal noradrenergic bundle, post-calibrated FSCV before drug',
          's','Results before drugs, vBNST t1/2 VNB 2.45 ±0.19 and DNB 2.19 ±0.16 (SEM)',
          'NE identity pharmacologically supported. DA interference possible. Region and electrical train differ from CA-R0.',
          'Net evoked clearance half-time for regional NE-dominated signal, insufficient for kn or NET Vmax alone.',
          ['t1/2 of 2.45','60 Hz, 60 pulses'])
    for group,v,e,n in [('VNB',2.45,0.19,8),('DNB',2.19,0.16,9)]:
        check('PARK09',2852115,'Results vBNST predrug',group,'evoked half-life','s',v,e,'SEM',n)

    paper('OMI13',3596796,'CC BY-NC-ND 3.0','CD-1 mice','striatum',
          'Isolated vesicles, electrochemical cytometry, 20331 vesicles across 3 isolations',
          'molecules/vesicle','Results mean 33000 ±300. Another passage gives ±100. 5.48e-20 mol per vesicle.',
          'Cargo reflects detected vesicles. No complete fusion or vesicle density assumption. Nested data, error discrepancy.',
          'Predominantly DA assigned by tissue context. Content per vesicle only. Mapping to vda_d requires vesicle count and host volume.',
          ['33,000 ± 300','33,000 ± 100','20,331','3 isolation experiments'])
    VALUES.append(['OMI13','Results','control','DA cargo','molecules/vesicle',33000,'300 or 100','conflict','3 isolations'])

    paper('COL26',13345462,'CC BY 4.0 article','Wistar rat P14','hindlimb somatosensory cortex',
          'Fixed tissue, TH-immunoreactive varicosities, optical fractionator, shrinkage correction',
          'varicosities/1000 µm³','Table 3 layers 1–6 means 0.42, 0.24, 0.24, 0.28, 0.23, 0.21',
          'Mixed TH-positive axons, developmental stage and region mismatch, varicosity does not establish release competence.',
          'Local catecholaminergic anatomy, cannot identify separate DA or NE host volumes.',
          ['optical fractionator','TH-ir fibers','Wistar rats'])
    for l,(v,e) in enumerate([(0.42,0.19),(0.24,0.04),(0.24,0.06),(0.28,0.03),(0.23,0.02),(0.21,0.05)],1):
        check('COL26',13345462,'Table 3','layer '+str(l),'TH-ir varicosity density','per 1000 µm³',v,e,'SD','11 rats overall')

    paper('ARV14',4055716,'CC BY 4.0','C57/Bl6J mice','dorsal striatum',
          'Urethane, in vivo chronoamperometry 1 Hz, six local KCl challenges 120 s apart, seventh after 900 s',
          'µM evoked amplitude','Fig 2 adult females 15.33→3.77→11.10 vs adult males 7.76→4.07→2.46 for stimulations 1,6,7',
          'Local chemical depolarization, age and sex effects. Electrochemical amplitude is a net excursion. No gross store measurement.',
          'Depletion and recovery of evoked excess only under matched observation and stimulation protocol.',
          ['15-minute resting period','120 mM KCl'])
    rec=[]
    for group,n,series in [('adult female',8,[('15.33','1.02'),('3.77','0.75'),('11.10','2.12')]),
                           ('adult male',6,[('7.76','1.52'),('4.07','0.58'),('2.46','0.25')]),
                           ('young female',8,[('9.55','0.63'),('1.88','0.50'),('5.72','0.78')]),
                           ('young male',7,[('3.40','0.72'),('0.47','0.15'),('1.04','0.36')])]:
        for pulse,(v,e) in zip([1,6,7],series):
            check('ARV14',4055716,'Fig 2',group,'amplitude '+str(pulse),'µM',v,e,'printed ± unspecified',n,'±')
        a,b,c=[float(s[0]) for s in series]
        rec.append([group,n,a,b,c,b/a,c/a,c/b])
    write('recovery.csv','group,n,a1_uM,a6_uM,a7_uM,a6_a1,a7_a1,a7_a6',rec)

    ws=load_workbook(RAW/'fig4.xlsx',data_only=True).worksheets[0]
    sums=[]
    for region,start,stop in [('ventral',10,62),('dorsal',65,116)]:
        for col,kind,unit,scale in [('I','peak','nM',1000),('M','tau','s',1),('Q','increment ratio','ratio',1)]:
            if ws[col+str(start-1)].value!='WT':
                raise ValueError('WT header')
            vals=[ws[col+str(i)].value for i in range(start,stop+1)]
            vals=[v*scale for v in vals if v is not None]
            if len(vals)!=(12 if col=='Q' else 48):
                raise ValueError('observation count')
            u=statistics.mean(vals)
            sums.append(u)
            VALUES.append(['DUC23',f'Fig 4 {col}{start}:{col}{stop}',region,kind,unit,u,statistics.stdev(vals),'observational SD',len(vals)])
    paper('DUC23',10409506,'CC BY 4.0 article. Linked source data carry no separate terms seen.','mouse DAT::Nrxns WT P90–150','ventral and dorsal striatum',
          '300 µm acute slices, 32 °C, single and paired 400 µA 1 ms pulses, FSCV calibrated with 1 µM DA pre and post slice',
          'nM, s, ratio','Fig 4 WT ventral and dorsal means peak/tau/increment ratio %.2f/%.4f/%.4f and %.2f/%.4f/%.4f'%tuple(sums),
          '48 observations for peak and tau, 12 for ratio per region. Animal clusters unresolved. Panel H region caption conflicts with workbook label.',
          'Evoked excess, decay and short-term depression under aligned protocols. No resting concentration or intrinsic VMAT rate.',
          ['1.33 ± 0.05','100 ms','calibrated with 1 µM DA'])
    write('measurements.csv','id,locator,group,observable,unit,mean,spread,spread_type,n',VALUES)
    write('registry.csv','id,url,access,license,publication,species,region,preparation,units,numerical_evidence,limitations,constraints,role,source_file',REG)
    print(len(REG),'studies,',len(VALUES),'measurements')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--fetch',action='store_true',help='Download missing inputs by pinned SHA-256')
    main(parser.parse_args().fetch)

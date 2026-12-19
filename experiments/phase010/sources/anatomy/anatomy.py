"""Recreate the adult rat bouton-volume diagnostic from Europe PMC abstracts."""
import csv, hashlib, json, math, urllib.parse, urllib.request
from pathlib import Path

D=Path(__file__).resolve().parent
raw=D/'raw'
raw.mkdir(exist_ok=True)
query='AUTH:Descarries AND (dopamine OR noradrenaline) AND varicosities'
url='https://www.ebi.ac.uk/europepmc/webservices/rest/search?'+urllib.parse.urlencode(
    dict(query=query,format='json',resultType='core',pageSize=60))
path=raw/'q0.json'
if not path.exists():
    path.write_bytes(urllib.request.urlopen(url,timeout=90).read())
articles={r['pmid']:r for r in json.loads(path.read_bytes())['resultList']['result']}
rows=[]
def record(pmid,region,method,unit,value,anchor,limit,measure):
    a=articles[pmid]
    text=a['abstractText']
    if anchor not in text:
        raise ValueError((pmid,'source drift',anchor))
    print(pmid,a['doi'],hashlib.sha256(text.encode()).hexdigest(),value,unit)
    citation=a['authorString'].split(',')[0]+f" et al. ({a['pubYear']}). "+a['title']+' '+a['doi']
    rows.append(['AN'+pmid,'https://pubmed.ncbi.nlm.nih.gov/'+pmid+'/',
        'Europe PMC indexed primary abstract, full text unverified',
        a.get('license') or 'No open license confirmed. Numerical facts only.',citation,'adult rat',
        region,method,unit,str(value)+' '+unit+' '+measure,
        limit+' No sample size or uncertainty verified from abstract.',
        'Approximate bouton geometry only. Does not determine active release sites, entire axon volume, extracellular concentration or captured DA fate.',
        'context', 'raw/q0.json PMID '+pmid])
    return value

ds=record('3627435','anteromedian prefrontal cortex',
    'DMI-protected [3H]DA uptake autoradiography, corrected thickness and stereology',
    'million/mm³',1.0,'anteromedian "prefrontal" cortex (1.0 X 10(6))',
    'Truncated abstract. Uptake-dependent labeling. Historical parcellation.',
    'DA varicosity density')
dd=record('3359247','deep anteromedial and suprarhinal PFC',
    'Anti-DA electron microscopy, single and serial ultrathin sections',
    'µm',0.7,'both regions averaged 0.7 micron in diameter',
    'Deep layers and two regions. No size distribution.',
    'DA varicosity mean diameter')
ns=record('2464617','seven rostral cortical areas including Cg3 and Cg2',
    '[3H]NA uptake with benztropine, corrected light autoradiography',
    'million/mm³',1.2,'1.2 million varicosities/mm3',
    'Truncated abstract. Overall mean across laminae and areas.',
    'NE varicosity density')
nd=record('2116602','upper frontal, parietal and occipital cortex',
    'Anti-NA electron microscopy in serial sections',
    'µm',0.65,'0.65 microns in diameter',
    'Superficial layers and three regions. No size distribution.',
    'NE varicosity mean diameter')

with (D/'registry.csv').open('w',newline='') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow('id,url,access,license,publication,species,region,preparation,units,numerical_evidence,limitations,constraints,role,source_file'.split(','))
    w.writerows(rows)
with (D/'geometry.csv').open('w',newline='') as stream:
    w=csv.writer(stream,lineterminator='\n')
    w.writerow('analyte,region,density_per_um3,diameter_um,sphere_um3,fraction,percent,model_0p01_divided_by_fraction,diameter_for_0p01_um'.split(','))
    for tx,density,diameter in [('DA',ds,dd),('NE',ns,nd)]:
        rho=density/1000
        v=math.pi/6*diameter**3
        f=rho*v
        region="anteromedian prefrontal cortex" if tx=="DA" else "seven rostral cortical areas including Cg3 and Cg2"
        row=[tx,region,rho,diameter,v,f,100*f,.01/f,(.01/rho*6/math.pi)**(1/3)]
        w.writerow(row)
        print(*row)

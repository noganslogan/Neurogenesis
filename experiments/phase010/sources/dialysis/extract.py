"""Rebuild rat microdialysis aggregate facts from public bibliographic abstracts and PMC."""
from pathlib import Path
import argparse
import csv
import hashlib
import json
import re
import urllib.parse
import urllib.request

from bs4 import BeautifulSoup

BASE = Path(__file__).resolve().parent
SOURCES = dict(PAN95=8525466, ENG06=16762687, SAM96=8779439, DEV20=33071798,
               PER20=32710782, GER03=14550918, GLI94=8158149, BRO17=28571714)
PMC = dict(DEV20="PMC7538903", PER20="PMC7710918", BRO17="PMC5544352")
FACTS = "id,region,condition,analyte,compartment,nM,plus_minus_nM,uncertainty,n,recovery_pct,plus_minus_pct,role"
REGISTRY = "id,url,access,license,publication,species,region,preparation,units,numerical_evidence,limitations,constraints,role,source_file"
ROWS, REG, HASH = [], [], []
args = argparse.ArgumentParser()
args.add_argument("--fetch", action="store_true", help="Fetch missing articles and abstracts to local cache")
args.add_argument("--raw", type=Path, default=BASE/"raw")
args.add_argument("--out", type=Path, default=BASE)
opt = args.parse_args()


def read(file, url):
    path = opt.raw / file
    if opt.fetch and not path.exists():
        opt.raw.mkdir(parents=True, exist_ok=True)
        with urllib.request.urlopen(url, timeout=45) as f:
            data = f.read()
        if "html" in file:
            assert b"<article" in data and len(data)>30000
        else:
            assert json.loads(data)["hitCount"] == 1
        path.write_bytes(data)
    data = path.read_bytes()
    HASH.append([file, hashlib.sha256(data).hexdigest(), url])
    return data


def article(key, doi, species, region, prep, units, evidence, limits, constraints, role):
    pmid = str(SOURCES[key])
    query = urllib.parse.urlencode(dict(query=f"EXT_ID:{pmid} AND SRC:MED", format="json",
                                        resultType="core", pageSize=100))
    url = "https://www.ebi.ac.uk/europepmc/webservices/rest/search?" + query
    info, = json.loads(read(key.lower()+".json", url))["resultList"]["result"]
    assert info["id"] == pmid and info["doi"].lower() == doi
    publication = f'{info["authorString"]} {info["pubYear"]}. {info["title"]} doi:{doi} PMID:{pmid}'
    access = "Public MED abstract via Europe PMC only"
    rights = "Europe PMC isOpenAccess=N, no open license verified, abstract excluded from distribution"
    text = info["abstractText"]
    if key in PMC:
        assert info['pmcid'] == PMC[key]
        url = "https://pmc.ncbi.nlm.nih.gov/articles/"+PMC[key]+"/"
        access = "Full PMC article + MED record"
        soup = BeautifulSoup(read(PMC[key]+".html", url), "html.parser")
        text = ' '.join(soup.get_text(' ').split())
        assert doi in text.lower() and (key == "BRO17" or "Creative Commons Attribution" in text)
        rights = {"BRO17":"Public author manuscript, no open license verified, excluded from distribution", "DEV20":"Article CC BY", "PER20":"Article CC BY-NC 4.0"}[key]
        assert info.get("license") == {"BRO17":None,"DEV20":"cc by","PER20":"cc by-nc"}[key]
        if key == "PER20":
            assert "creativecommons.org/licenses/by-nc/4.0" in text
    else:
        assert info['isOpenAccess'] == 'N' and not info.get("license")
    if key == "BRO17":
        publication = publication.replace("Brodnik ZD, Brodnik ZD,", "Brodnik ZD,")
    REG.append([key,url,access,rights,publication,species,region,prep,units,evidence,
                limits,constraints,role,"dialysis/measurements.csv" if key not in {"GER03","GLI94"}
                else "dialysis/README.md"])
    return text if key != "DEV20" else soup


def fact(key, region, condition, analyte, value, err, recovery="", recerr="", role="context",
         compartment="extracellular", n="", uncertainty="unspecified"):
    ROWS.append([key,region,condition,analyte,compartment,value,err,uncertainty,n,recovery,recerr,role])


pan = article("PAN95","10.1002/syn.890210112","adult male Sprague-Dawley rat","medial PFC",
              "in vivo zero-net-flux microdialysis, conscious vs chloral hydrate vs pentobarbital",
              "nM and % in vivo recovery","conscious DA 2.38 ± 0.70, NE 1.59 ± 0.37 nM, 41/51% recovery",
              "Truncated abstract, n and error statistic unavailable, paired animal status unknown. Phase 0.9 post hoc.",
              "Joint tonic extracellular DA and NE scale (eda and ene), no individual rate","calibration (conscious only)")
assert "zero-net flux" in pan and "Sprague-Dawley" in pan
vals = re.findall(r"(\d+\.\d+) \+/- (\d+\.\d+) nM",pan)
rec = re.findall(r"(\d+) \+/- (\d+)%",pan)
assert vals == [('2.38','0.70'),('1.51','0.55'),('2.81','1.20'),('1.59','0.37'),('4.38','1.39'),('3.67','0.90')]
assert rec == [('41','6'),('41','9'),('42','4'),('51','8'),('16','2'),('27','5')]
for i, (v,r) in enumerate(zip(vals,rec)):
    fact("PAN95","pfc",("conscious","chloral hydrate","pentobarbital")[i%3],
         "DA" if i<3 else "NE",*v,*r,role="context" if i%3 else "calibration")

eng = article("ENG06","10.1016/j.alcohol.2006.03.001","male outbred Wistar and alcohol-preferring (P) rats",
              "medial PFC","Exp 1 no-net-flux microdialysis, loop probes, 0.5 µL/min aCSF, HPLC/EC, 20 min samples",
              "nM and % extraction","P 2.0 ± 0.4 vs Wistar 4.8 ± 0.4 nM DA, 69/65% extraction",
              "Strain transfer, n, error statistic and consciousness unconfirmed in abstract. Exp 2 excluded.",
              "Basal extracellular DA scale only, no recovery rescaling","validation (Wistar transfer only)")
assert "no-net-flux" in eng and "P rats compared to Wistar rats (2.0+/-0.4 vs. 4.8+/-0.4 nM" in eng
assert "P and Wistar groups (69+/-3 vs. 65+/-3%" in eng
for strain, value, recovery in [("P",2.0,69),("Wistar",4.8,65)]:
    fact("ENG06","pfc",strain,"DA",value,0.4,recovery,3,
         role="validation" if strain=="Wistar" else "context")

sam = article("SAM96","10.1021/ac950754+","male Wistar rat","striatum",
              "in vivo zero-net-flux across six flow rates 0.3 to 1.6 µL/min","nM","DA 6.5 ± 0.11 nM",
              "Across-flow mean, n, consciousness and error statistic unavailable in abstract. Region coarse.",
              "Descriptive striatal DA scale only","reserve")
assert "zero net flux" in sam and "6.5 nM +/- 0.11" in sam
fact("SAM96","striatum","Wistar","DA",6.5,0.11,role="reserve")
dev = article("DEV20","10.3389/fphar.2020.588160","male Sprague-Dawley rat","medial PFC",
              "freely moving, in vivo microdialysis, 4 mm membrane, 1.1 µL/min aCSF, HPLC-EC",
              "pg/20 µL dialysate, nM dialysate derived",
              "Table 1 controls NE 2.9 and DA 1.9 pg, Table 2 local nisoxetine/control NE 15.4/2.19 and DA 5.36/1.96 pg",
              "Uncorrected, independent groups in Table 2. Phase 0.8 reference CE08. No inference of transmitter origin or fate.",
              "NET challenge direction only, conditional on recovery","context")
for table, i, name, n in [("T1",0,"Control",26),("T2",0,"CONTR",9),("T2",1,"NIS",11)]:
    section = dev.select_one("#"+table)
    cols = section.select("tbody tr")[i].select("td")
    assert cols[0].get_text().strip() == name
    assert [h.get_text().strip() for h in section.select("thead th")][-3:] == ["NE","DA","DOPAC"]
    for cell, analyte, mw in zip(cols[-3:-1],("NE","DA"),(169.18,153.18)):
        # pg per 20 µL ÷ molar mass in g/mol × 1000 → nM in collected fluid.
        v, err = map(float, re.fullmatch(r"([0-9.]+) ± ([0-9.]+)\**",cell.get_text().strip()).groups())
        fact("DEV20","pfc",table+" "+name,analyte,round(v*50/mw,8),round(err*50/mw,8),
             compartment="dialysate",n=n,uncertainty="SEM")

per = article("PER20","10.1093/ijnp/pyaa053","male Sprague-Dawley rat","dorsolateral striatum",
              "adult urethane anesthesia, adolescent vehicle or WIN, no-net-flux at 0/5/10/20/40 nM DA",
              "nM and % extraction","Fig 3 vehicle DA dialysate 0.55 vs extracellular 1.51 nM, extraction 38%",
              "Anesthesia and exposure context. No inferential transfer to conscious rat.",
              "Observation model check and striatal DA sensitivity","context")
for tag in ["0.55 ± 0.11","1.00 ± 0.12","0.38 ± 0.07","0.42 ± 0.06","1.51 ± 0.13","2.42 ± 0.35"]:
    assert tag + (", n = 6" if tag.startswith(("0.38","0.42")) else " nM, n = 6") in per
for arm, d, e, x in [("vehicle",(0.55,0.11),(38,7),(1.51,0.13)),("WIN",(1,0.12),(42,6),(2.42,0.35))]:
    for matrix, obs in [("dialysate",d),("extracellular",x)]:
        fact("PER20","striatum",arm,"DA",*obs,*e,compartment=matrix,n=6,uncertainty="SEM")

bro = article("BRO17","10.1016/j.neuropharm.2017.05.030","male Sprague-Dawley rat","medial PFC and striatum",
              "in vivo, either site, 4 mm membranes, 1.3 µL/min, three 30 min pre-treatment samples",
              "nM dialysate","Table 1 medial PFC DA 0.31, NE 0.315 and striatal DA 3.5",
              "No in vivo analyte recovery established, regional groups separate. NE error retained as printed.",
              "Relative regional dialysate scale conditional on recovery","context")
assert "0.315 ± 0.3" in bro and "3.5 ± 0.3" in bro and re.search("0.31 ?± 0.02",bro)
for region, analyte, value, err in [("pfc","DA",0.31,0.02),("pfc","NE",0.315,0.3),("striatum","DA",3.5,0.3)]:
    fact("BRO17",region,"baseline",analyte,value,err,compartment="dialysate")

ger = article("GER03","10.1016/s0304-3940(03)00912-1","rat","frontal cortex and hypothalamus",
              "freely moving, simultaneous dual-probe no-net-flux","% NE extraction","72 and 54%, respectively",
              "Not mPFC-specific. No extracellular intercept in abstract.",
              "Regional variation in sampling and clearance, no direct kinetic rate","context")
assert "72 and 54%" in ger
gli = article("GLI94","10.1046/j.1471-4159.1994.62052017.x","rat","striatum and nucleus accumbens",
              "freely moving, 3 mm probes, in vitro calibration vs no-net-flux",
              "correlation r","In vitro vs in vivo recovery r 0.1 to 0.3 for DA and DOPAC",
              "Abstract truncated, analyte-specific r unresolved.",
              "Exclude in vitro recovery correction as absolute calibration","context")
assert "r = 0.1-0.3" in gli

assert len(ROWS)==22 and sum(r[-1]=="validation" for r in ROWS)==1
assert all(r[4]=="extracellular" or r[-1]=="context" for r in ROWS)
opt.out.mkdir(exist_ok=True,parents=True)
for name, header, rows in [("registry",REGISTRY,REG),("measurements",FACTS,ROWS),
                           ("downloads","file,sha256,url",HASH)]:
    with (opt.out/(name+".csv")).open("w",encoding="utf8",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)
    print(name,len(rows))

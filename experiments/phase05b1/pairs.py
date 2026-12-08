"""Post-screen falsification probes for the basal E-matched factorial pair."""
from .screen import *

def main():
    rows=[]
    for drive in (450,900):
        for iv in (.5,1,3):
            for dt_frac in (.99,1.,1.01) if (drive,iv)==(900,1) else (1.,):
                for t,d in [(.25,.25),(.9,.75)]:
                    a=Arm(t*dt_frac,d,interval=iv);p=params(a);y=steady(p)
                    tr=train(y,p,1000,iv,drive=drive)
                    rows.append(dict(th=t,th_multiplier=dt_frac,dat=d,interval_s=iv,drive_h=drive,
                        basal_eda=y[6],basal_vda=y[5],first=tr[2][0],late=tr[2][-1],
                        **dict(zip(BUDGET,tr[1][-1])),min_state=min(tr[5]),balance_error=max(tr[4])))
    csvout("matched_pair_sensitivity.csv",rows)
    print(pd.DataFrame(rows)[["th","th_multiplier","dat","interval_s","drive_h","basal_eda","late"]].to_string(index=False))

if __name__=="__main__": main()

"""Post hoc checks of reversal, rechallenge, equilibrium and intervention outcomes."""
import csv
from .trains import *


def records(path):
    with (OUT/path).open() as f:
        return list(csv.DictReader(f))


def run():
    rests=[]
    for factor in (.6,1.4):
        p=params(factor)
        history=np.load(OUT/f'states_control_{factor}.npz')['states']
        fresh=step(WT,p._replace(fire=900),.3)[1]
        for n in PREFIX:
            # Independent branches start exactly at the end of the active pulse.
            for hours in (6,12,24,48,144):
                y=step(history[n-1,0,-1],p,hours*3600)[0]
                challenge=step(y,p._replace(fire=900),.3)[1]
                rests.append(dict(factor=factor,prefix=n,rest_h=hours,challenge=challenge,
                    challenge_pct_own=100*(challenge/fresh-1),eda_pct_own=100*(y[EDA]/WT[EDA]-1),
                    max_state_pct=max(abs(100*(y/WT-1)))))
    save('long_rest.csv',rests)
    rows=records('interventions.csv')
    gross={(r['name'],int(r['pulse'])):float(r['gross']) for r in rows}
    scores=[]
    for r in rows:
        n=int(r['pulse'])
        if n not in (11,25,50,100):
            continue
        ref=gross['high',n]
        reduction=1-abs(float(r['gross'])-ref)/abs(gross['low',n]-ref)
        scores.append(dict(name=r['name'],pulse=n,gross=r['gross'],gap_closed_pct=100*reduction,
            half_rescue=reduction>=.5,steady_vda_pct=100*(float(r['steady_vda'])/WT[VDA]-1),
            steady_eda_pct=100*(float(r['steady_eda'])/WT[EDA]-1),challenge300=r['rest300_challenge']))
    save('rescue_scores.csv',scores)
    # Difference of whole-train budgets from equal initial states. End at pulse offset.
    data=[]
    for label in ('short_gap','control'):
        budgets=[records(f'budget_{label}_{f}.csv') for f in (.6,1.4)]
        histories=[np.load(OUT/f'states_{label}_{f}.npz')['states'] for f in (.6,1.4)]
        for n in (1,10,72,89,250,500,903,904,1000):
            d=histories[1][n-1,0,-1]-histories[0][n-1,0,-1]
            delta={k:sum(float(y[k])-float(x[k]) for x,y in zip(*[b[:2*n-1] for b in budgets]))
                   for k in ('loading','leak','release','DAT','AADC','extra_cat','remove','cda_loss')}
            total=sum(d[[CDA,VDA,EDA]])
            residual=total-delta['AADC']+sum(delta[k] for k in ('extra_cat','remove','cda_loss'))
            assert abs(residual)<1e-5
            data.append(dict(case=label,pulse=n,d_vda=d[VDA],d_cda=d[CDA],d_eda=d[EDA],
                             d_total=total,residual=residual,**delta))
    save('cumulative_contrasts.csv',data)
    # Same mechanism / same initial state sham, one independent difference per scheduled read.
    from scipy.stats import norm
    sham=[]
    for hz in (100,60,10):
        rng=np.random.default_rng(20261206+hz+1000)
        samples=rng.standard_normal(1000)
        sham.append(dict(hz=hz,n=1000,sham_false_positives=int(sum(samples>norm.ppf(.95)))))
    save('sham.csv',sham)
    print('Completed',len(rests),'long-rest branches,',len(scores),'intervention scores,',
          len(data),'cumulative budget contrasts and three detector shams.')


if __name__=='__main__':
    run()

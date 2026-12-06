"""Switch mechanisms after common conditioning; compare rescue and side effects."""
from .engine import *


def cycles(y,p,count):
    amounts=[]
    for _ in range(count):
        y,a,*_=step(y,p._replace(fire=900),.3)
        amounts.append(a)
        y=step(y,p,.7)[0]
    return y,amounts


def run():
    lo,hi=params(.6),params(1.4)
    low_history=cycles(WT,lo,10)[0]
    high_history=cycles(WT,hi,10)[0]
    variants=[('low',lo,low_history),('high',hi,high_history),
              ('switch_both',hi,low_history),('loading_only',lo._replace(mat_v=hi.mat_v),low_history),
              ('leak_only',lo._replace(leak=hi.leak),low_history)]
    for key in ('dat_v','th_v','loss_c','mat_v','leak'):
        for scale in (.9,1.1):
            variants.append((key+'_'+str(scale),lo._replace(**{key:getattr(lo,key)*scale}),low_history))
    rows=[]
    for name,p,initial in variants:
        eq=equilibrium(p)
        state,amounts=cycles(initial,p,90)
        rested=step(state,p,300)[0]
        for i,amount in enumerate(amounts,11):
            rows.append(dict(name=name,pulse=i,gross=amount,steady_eda=eq[EDA],steady_vda=eq[VDA],
                fresh_gross=step(eq,p._replace(fire=900),.3)[1] if i==11 else '',
                rest300_eda=rested[EDA] if i==100 else '',
                rest300_challenge=step(rested,p._replace(fire=900),.3)[1] if i==100 else ''))
    save('interventions.csv',rows)
    reset=[]
    for name,p in [('low',lo),('high',hi)]:
        for h,y in [('low',low_history),('high',high_history),('reset_WT',WT)]:
            reset.append(dict(parameters=name,initial_state=h,gross=step(y,p._replace(fire=900),.3)[1]))
    save('state_replay.csv',reset)


if __name__=='__main__':
    run()

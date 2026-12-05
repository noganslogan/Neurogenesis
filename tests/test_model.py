import math
import unittest
import numpy as np
from neurogenesis.model import (BASE, PARAMETERS, STATES, EDA, Feedback, derivative,
                               equilibrium, fluxes, integrate, seed, table)
from neurogenesis.protocols import GENOTYPES, decay, impulses, meals, pulse
from neurogenesis.checks import benchmarks, reduced_equilibrium


class Quantity:
    """Minimal dimensional algebra for concentration C and time T in the actual RHS."""
    def __init__(self, value, dim=(0,0)):
        self.value,self.dim=value,dim

    @staticmethod
    def wrap(x):
        return x if isinstance(x,Quantity) else Quantity(x)

    def __add__(self,x):
        x=self.wrap(x)
        if self.dim!=x.dim:
            raise ValueError(f'cannot add {self.dim} and {x.dim}')
        return Quantity(self.value+x.value,self.dim)
    __radd__=__add__

    def __neg__(self):
        return Quantity(-self.value,self.dim)

    def __sub__(self,x):
        return self+-self.wrap(x)

    def __rsub__(self,x):
        return self.wrap(x)+(-self)

    def __mul__(self,x):
        x=self.wrap(x)
        return Quantity(self.value*x.value,tuple(a+b for a,b in zip(self.dim,x.dim)))
    __rmul__=__mul__

    def __truediv__(self,x):
        return self*(self.wrap(x)**-1)

    def __rtruediv__(self,x):
        return self.wrap(x)/self

    def __pow__(self,x):
        x=self.wrap(x)
        if x.dim!=(0,0):
            raise ValueError('exponent must be dimensionless')
        return Quantity(self.value**x.value,tuple(a*x.value for a in self.dim))


class Verification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.eq=equilibrium()

    def test_units_every_rate_and_ode(self):
        dims={'uM':(1,0),'1/h':(0,-1),'uM/h':(1,-1),'1':(0,0)}
        p=type(BASE)(*(Quantity(float(r['value']),dims[r['unit']]) for r in PARAMETERS))
        y=[Quantity(v,(1,0)) for v in self.eq]
        for rate in list(fluxes(y,p).values())+derivative(0,y,p):
            self.assertEqual(rate.dim,(1,-1))
        with self.assertRaises(ValueError):
            derivative(0,y,p._replace(fire=Quantity(1,(1,-1))))

    def test_metadata_complete(self):
        self.assertEqual(len(set(STATES)),9)
        for rec in PARAMETERS:
            for key in rec:
                self.assertTrue(rec[key].strip())
            self.assertTrue(math.isfinite(float(rec['value'])))

    def test_equilibrium_and_independent_reduction(self):
        self.assertLess(max(abs(np.array(derivative(0,self.eq)))),1e-8)
        np.testing.assert_allclose(self.eq,reduced_equilibrium(),atol=2e-7,rtol=1e-9)
        shifted=self.eq.copy()
        shifted[[0,1]]=[150,210]
        shifted[2:]*=.6
        np.testing.assert_allclose(equilibrium(initial=shifted),self.eq,rtol=5e-9,atol=3e-8)

    def test_publication_at_printed_precision(self):
        for rec,x in zip(table('states.tsv'),self.eq):
            s=rec['figure1_uM']
            if not s:
                continue
            places=len(s.split('.')[1]) if '.' in s else 0
            self.assertAlmostEqual(x,float(s),delta=.5*10**(-places))

    def test_balances_off_equilibrium(self):
        rng=np.random.default_rng(2009)
        for _ in range(40):
            y=self.eq*rng.uniform(.05,8,len(self.eq))
            db2,db4,dt,dl,dc,dv,de,dh,dp=derivative(0,y)
            j=fluxes(y)
            self.assertAlmostEqual(db2+db4,0,places=11)
            self.assertAlmostEqual(dc+dv+de,j['AADC']-j['cda_loss']-j['CATAB']-j['removal'],places=9)
            self.assertAlmostEqual(dt+dp,j['TYRin']-j['TH']-j['tyr_loss']-j['pool_loss'],places=9)
            self.assertAlmostEqual(dt+dp+dl+dc+dv+de+dh,j['TYRin']-j['tyr_loss']-j['pool_loss']-j['removal']-j['hva_loss'],places=9)

    def test_inward_vector_field_on_zero_faces(self):
        for g in [BASE,BASE._replace(th_v=0),BASE._replace(dat_v=0)]:
            for i in range(9):
                y=self.eq.copy()
                y[i]=0
                self.assertGreaterEqual(derivative(0,y,g)[i],0)
            self.assertTrue(np.all(np.array(derivative(0,np.zeros(9),g))>=0))

    def test_nonnegativity_and_invariant_in_protocols(self):
        for factor in GENOTYPES.values():
            p=BASE._replace(dat_v=BASE.dat_v*factor)
            y=equilibrium(p)
            for yy in [pulse(y,p,900)[1],decay(y,p)[0].y,decay(y,p,True)[0].y]:
                self.assertGreaterEqual(yy.min(),0)
                np.testing.assert_allclose(yy[0]+yy[1],360.,rtol=0,atol=1e-8)
        for yy in [meals(BASE,Feedback())[1],impulses(15,self.eq)[1]]:
            self.assertGreaterEqual(yy.min(),0)
            np.testing.assert_allclose(yy[0]+yy[1],360.,rtol=0,atol=1e-8)

    def test_tolerance_and_cross_integrator_agreement(self):
        rows=benchmarks()
        errors=[r[-1] for r in rows if r[1]=='max trajectory difference vs Radau']
        self.assertLess(errors[-1],errors[0]/10)
        self.assertLess(errors[-2],2e-6)
        peaks=[r[-1] for r in rows if r[1]=='peak difference vs tight Radau']
        self.assertLess(peaks[0],1e-6)

    def test_bolus_event_uses_baseline_subtraction(self):
        wt,ko=[decay(equilibrium(p),p,True)[1] for p in [BASE,BASE._replace(dat_v=0)]]
        self.assertLess(wt[0],wt[1])
        self.assertLess(ko[0],ko[1])
        self.assertAlmostEqual(wt[0]*3600,.067,delta=.001)
        self.assertAlmostEqual(ko[0]*3600,6.,delta=.2)

    def test_spike_transfer_conserves_total_dopamine(self):
        t,yy=impulses(15,self.eq)
        jumps=np.flatnonzero(abs(np.diff(t))<1e-9)
        self.assertEqual(len(jumps),6)
        for i in jumps:
            delta=yy[:,i+1]-yy[:,i]
            self.assertGreater(delta[EDA],0)
            self.assertAlmostEqual(delta[4:7].sum(),0,places=12)

    def test_block_ldopa_analytic_decay(self):
        # Exact integrated MM identity for L>0 under complete synthesis block.
        from neurogenesis.model import LDOPA
        sol,_=decay(self.eq,BASE)
        l0=self.eq[LDOPA]
        ld=sol.y[LDOPA]
        self.assertGreater(ld.min(),0)
        np.testing.assert_allclose((l0-ld)+BASE.aadc_k*np.log(l0/ld),
                                   BASE.aadc_v*sol.t,atol=2e-5,rtol=2e-9)

    def test_substrate_factor_conflict_is_preserved(self):
        self.assertAlmostEqual(BASE.sub_gain/(1+126/BASE.th_ki_t),.3132867133,places=8)
        self.assertLess(fluxes(self.eq)['TH'],fluxes(self.eq,feedback=Feedback(fixed_substrate_factor=1))['TH'])

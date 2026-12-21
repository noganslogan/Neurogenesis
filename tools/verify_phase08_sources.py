"""Check the Phase 0.8 statements about the Goldstein 2019 model against a copy of the publisher's article page.

Usage: python -I tools/verify_phase08_sources.py --goldstein-html PATH_TO_ARTICLE_HTML

PATH_TO_ARTICLE_HTML is a copy that the user fetched of https://insight.jci.org/articles/view/130441 . The page is third-party
content and untrusted data: it is only parsed (standard library), never executed, and it is not redistributed with the
repository. The script prints the SHA-256 of the page, checks that every phrase of evidence/phase08/goldstein2019_text_extract.tsv
that is marked "verbatim (script, publisher page)" is found in the visible text (white space and typographic characters
normalized), and prints arithmetic checks on the printed numbers. A phrase that is not found, or a page that is not the article,
gives exit status 1. Arithmetic findings (a printed number that does not follow from the printed inputs) are reported as
FINDING and do not change the exit status: they are properties of the source, not of this check.
"""
import argparse
import hashlib
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

PHRASES = [
    ('E01a', 'A multicompartment model was constructed depicting 17 reactions involving 9 reactants in cardiac sympathetic nerves'),
    ('E01b', 'The model we used describes rates of 17 intraneuronal, catecholamine-related reactions and amounts of 9 intraneuronal reactants'),
    ('E03', 'Differential equations presuming equilibrium conditions were used to calculate rate constants for each of the intraneuronal reactions in controls and patients with Lewy body disease (see Supplemental Appendix 1'),
    ('E04', 'in controls the calculated rate constant for TH (kTH) was 1.9% of that for LAAAD'),
    ('E05', 'kVMAT_DA was about 7 times kMAO_DA'),
    ('E06', 'kVMAT_NE was about 11 times kMAO_NE'),
    ('E07', 'The rate constant for neuronal uptake of NE from the extracellular fluid (kU1) was about 11 times that for loss of extracellular fluid NE from the tissue (kNE_Loss)'),
    ('E07b', 'the rate constant for U1 was 11.5 times the rate constant for loss of extracellular NE from the tissue'),
    ('E08', 'from about 0.00020/min for kTH to almost 20/min for kU1'),
    ('E10', 'the rate constant for vesicular leakage was set at 1.14% per minute in controls, based on previously published data (28)'),
    ('E10b', 'this value was increased in the Lewy body disease group because of previously published accelerated loss of myocardial 18F-dopamine'),
    ('E11', 'the calculated rate constant for NE leakage was about 5 times that of exocytotic NE release'),
    ('E12', 'kU1 (2% of control), kLAAAD (8%), kTH (30%), kNE_Loss (19%), kMAO_DA (27%), kVMAT_NE (28%), kMAO_NE (35%), and kVMAT_DA (74%)'),
    ('E13', 'kDBH (320%), kLeak_DA (208%), kLeak_NE (205%), and kNE_Release (141%)'),
    ('E14a', 'the product of the percentages of control was 1.9%, meaning a 98.1% decrease in synthesis and vesicular uptake of cytoplasmic dopamine'),
    ('E14b', 'which agrees with the empirical value of 98% (1 - [0.0031/0.140]; Table 2)'),
    ('E15', 'could have reflected a 25.4% drop in the rate constant for vesicular uptake and 208% increase in the rate constant for leakage'),
    ('E15b', 'but could also have reflected a 53.2% drop (25.4% x 208%) in vesicular uptake and no change in the rate constant for vesicular leakage'),
    ('E16', 'myocardial tissue contents of NE (by 96% from controls) and dopamine (by 95%)'),
    ('E17', 'NE (by 86% from control), DHPG (the main neuronal metabolite of NE) (by 97%), DOPAC (the main neuronal metabolite of dopamine) (by 84%), and DOPA (the precursor of the catecholamines) (by 98%)'),
    ('E18a', 'myocardial NE content was decreased by 99% in the PD group'),
    ('E18b', 'DHPG/NE in the PD group averaged 9.8 times, DOPAC/NE 11.2 times, and DOPAC/DA 14.8 times control'),
    ('E18c', 'DOPA/DOPAC, Cys-DOPA/DOPAC, and (DOPA + Cys-DOPA)/DOPAC in the PD group averaged 5.1, 3.5, and 5.0 times control'),
    ('E18d', 'Myocardial epinephrine in the PD group averaged 14.2% that in the controls'),
    ('E19', 'NE: control, n = 11; PD, n = 11. DA: control, n = 11; PD, n = 7. DHPG: control, n = 11; PD, n = 7. DOPA: control, n = 11; PD, n = 7.'),
    ('E20', 'Data about rates of reactions in controls were obtained from a previously published study by Eisenhofer et al. in 1996 (28), except for a minor adjustment in the calculated rate of NE production to obey conservation of mass'),
    ('E21', 'Rates of reactions in patients with Lewy body disease were from publications about the rate of appearance of endogenous NE in coronary sinus plasma (spillover) and arterial-coronary sinus differences in plasma concentrations of DHPG, DOPAC, and DOPA'),
    ('E22', 'The higher rate constant in the present model could reflect the use of an assumed NE amount of 0.14 nmol in the extracellular fluid. This was calculated indirectly from a published microdialysate NE concentration in rat myocardium (0.001 nmol/mL)'),
    ('E22b', 'Regarding U1 we previously estimated a much lower rate constant, 0.55/min'),
    ('E22c', 'The value for kTH in the model agreed well with that calculated from data published by Nagatsu, Levitt, and Udenfriend'),
    ('E23', 'transcardiac kinetic studies of tracer-labeled catecholamines during cardiac catheterization in 45 control subjects and 13 patients with Lewy body diseases (7 PAF, 6 PD with orthostatic hypotension'),
    ('E24a', 'Spillover rates and (mean values'),
    ('E24b', 'Myocardial catechol concentrations (mean values'),
    ('E24c', 'Reactant amounts under equilibrium conditions in control subjects'),
    ('E24d', 'Reaction rates under equilibrium conditions in control subjects'),
    ('E24e', 'Reactant amounts under equilibrium conditions in Lewy body disease patients'),
    ('E24f', 'Reaction rates under equilibrium conditions in Lewy body disease patients'),
    ('E24g', 'Calculated rate constants (in per minute units) for the model of the cardiac sympathetic nervous system in healthy humans and patients with Lewy body disease'),
    ('E26', 'After tyrosine (TYR) uptake, cytoplasmic TYR (TYRc) is converted to 3,4-dihydroxyphenylalanine (DOPA) via tyrosine hydroxylase (TH)'),
    ('E27', 'Cytoplasmic DOPA (DOPAc) is converted to DA via aromatic l-amino acid decarboxylase (LAAAD) or undergoes spontaneous oxidation to form 5-S-cysteinyldopa (Cys-DOPA)'),
    ('E28', 'is converted to 3,4-dihydroxyphenylacetaldehyde (DOPAL) via monoamine oxidase (MAO), undergoes spontaneous oxidation to form 5-S-cysteinylDA, or is taken up into vesicles via the vesicular monoamine transporter (VMAT)'),
    ('E29', 'DA in vesicles is converted to NE via dopamine-'),
    ('E30', 'NE in the extracellular fluid (NEe) is taken up into the nerve by Uptake-1 (U1), spills over into the cardiac venous drainage, or is removed by extraneuronal uptake (Uptake-2)'),
    ('E31', 'Tables 3 and 4 list reaction rates and amounts in the control and Lewy body nOH groups'),
    ('E32', 'Copyright: © 2019, American Society for Clinical Investigation.'),
    ('E33', 'Free access'),
]


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.skip = [], 0

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'style', 'noscript', 'svg'):
            self.skip += 1
        if tag in ('p', 'div', 'br', 'li', 'tr', 'h1', 'h2', 'h3', 'h4', 'section', 'article'):
            self.out.append('\n')

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'noscript', 'svg') and self.skip:
            self.skip -= 1

    def handle_data(self, d):
        if not self.skip:
            self.out.append(d)


def norm(s):
    s = s.replace('×', 'x').replace('–', '-').replace('—', '-').replace('−', '-').replace('’', "'").replace('‘', "'")
    s = s.replace('β', 'beta')
    return re.sub(r'\s+', ' ', s).strip()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument('--goldstein-html', required=True, help='copy of https://insight.jci.org/articles/view/130441')
    args = ap.parse_args(argv)
    raw = Path(args.goldstein_html).read_bytes()
    print('page sha256', hashlib.sha256(raw).hexdigest(), 'bytes', len(raw))
    p = Text()
    p.feed(raw.decode('utf-8', errors='replace'))
    text = norm(''.join(p.out))
    print('visible characters', len(text))
    bad = 0
    if 'Computational modeling reveals multiple abnormalities of myocardial noradrenergic function in Lewy body diseases' not in text:
        print('FAIL not the article page (title not found)')
        return 1
    for k, ph in PHRASES:
        ok = norm(ph) in text
        bad += (not ok)
        print(('PASS' if ok else 'FAIL'), k, '|', ph[:90])
    print('phrases', len(PHRASES), 'failed', bad)
    # arithmetic on printed numbers (properties of the source, not of this check)
    prod = 0.30 * 0.08 * 0.74
    print(f'CHECK product of printed percentages 0.30 x 0.08 x 0.74 = {prod:.4f}; printed 1.9 percent (rounding of the inputs: range {0.295*0.075*0.735:.4f} to {0.305*0.085*0.745:.4f})')
    print(f'CHECK 1 - 0.0031/0.140 = {1 - 0.0031/0.140:.4f}; printed 98 percent')
    lo, hi = 0.2535 * 2.075, 0.2545 * 2.085
    print(f'CHECK 25.4 percent x 208 percent = {0.254*2.08:.4f} (rounding range {lo:.4f} to {hi:.4f}); printed 53.2 percent')
    if not (lo <= 0.532 <= hi):
        print('FINDING the printed 53.2 percent lies outside the range implied by the printed inputs (25.4 percent x 208 percent)')
    print(f'CHECK vesicular uptake: printed 74 percent of control (a {100-74} percent drop) against a printed 25.4 percent drop in the Discussion')
    print(f'CHECK 0.55/0.0002 = {0.55/0.0002:.0f}; printed 2750-fold')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())

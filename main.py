"""
main.py — ABS Waterfall Tranche Pricing & Stress Testing
=========================================================
Usage: python main.py
"""

import numpy as np
from pool_model import AutoLoanPool
from default_model import HazardRateModel
from waterfall_engine import WaterfallEngine, Tranche
from tranche_pricing import TranchePricing
from scenario_analysis import run_all, SCENARIOS, STRUCTURE, run_scenario

SEP = '─' * 65


def main():
    pool = AutoLoanPool(n_loans=500, seed=42)
    s = pool.summary()

    print('\n' + '=' * 65)
    print('  ABS WATERFALL — TRANCHE PRICING & STRESS TESTING')
    print('=' * 65)
    print(f"\n  Pool  |  Loans: {s['n_loans']}  |  Balance: ${s['total_balance']:,.0f}")
    print(f"         |  WA-FICO: {s['wa_fico']:.0f}  |  WA-LTV: {s['wa_ltv']:.2%}  |  WA-Rate: {s['wa_rate']:.2%}")

    print(f'\n  Capital Structure')
    print(SEP)
    print(f"  {'Tranche':<12} {'Size':>8}  {'Coupon':>8}  {'Enhancement'}")
    print(SEP)
    for n, f, c, _ in STRUCTURE:
        print(f"  {n:<12} {f*100:>7.0f}%  {c*100:>7.2f}%")
    print(f"  {'Equity':<12} {'3':>7}%  {'first-loss buffer':>8}")

    results = run_all(pool)

    for scenario, res in results.items():
        p = SCENARIOS[scenario]
        print(f'\n  Scenario: {scenario.upper()}  '
              f'[CDR: {p["cdr_mult"]*2:.0f}%  CPR: {p["cpr"]*100:.0f}%  '
              f'Recovery: {p["recovery"]*100:.0f}%]')
        print(SEP)
        print(f"  {'Tranche':<12} {'WAL':>6}  {'Yield':>8}  {'Spread':>10}  {'Recovery':>10}")
        print(SEP)
        for name, m in res.items():
            flag = ' ⚠' if m['Recovery_pct'] < 99.0 else ''
            print(f"  {name:<12} {m['WAL']:>5.2f}y  {m['Yield']:>7.3f}%  "
                  f"{m['Spread_bps']:>8.1f}bps  {m['Recovery_pct']:>8.1f}%{flag}")

    # Break-even CDR for Class A
    print(f'\n  Class A Breakeven CDR Analysis')
    print(SEP)
    print(f"  {'CDR':>8}  {'Class A Recovery':>18}  {'Status'}")
    print(SEP)
    for mult in [1, 2, 4, 6, 8, 10, 12]:
        params = {'cdr_mult': mult, 'cpr': 0.10, 'recovery': 0.50}
        r = run_scenario(params, pool)
        rec = r['Class A']['Recovery_pct']
        status = 'Full recovery' if rec >= 99.9 else f'LOSS — {100-rec:.1f}% impaired'
        print(f"  {mult*2:>6.0f}%    {rec:>16.1f}%  {status}")

    print('\n' + '=' * 65)
    print('  Done')
    print('=' * 65 + '\n')


if __name__ == '__main__':
    main()

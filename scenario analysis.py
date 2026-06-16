"""
scenario_analysis.py
====================
Runs three default scenarios through the ABS waterfall and returns
tranche metrics: IRR, WAL, spread, and principal recovery.
"""

import numpy as np
from pool_model import AutoLoanPool
from default_model import HazardRateModel
from waterfall_engine import WaterfallEngine, Tranche
from tranche_pricing import TranchePricing

SCENARIOS = {
    'Base':   {'cdr_mult': 1.0, 'cpr': 0.12, 'recovery': 0.60},
    'Stress': {'cdr_mult': 3.0, 'cpr': 0.08, 'recovery': 0.45},
    'Severe': {'cdr_mult': 6.0, 'cpr': 0.05, 'recovery': 0.30},
}

STRUCTURE = [
    ('Class A', 0.80, 0.055, True),
    ('Class B', 0.10, 0.075, False),
    ('Class C', 0.07, 0.095, False),
]

BENCHMARK = 0.05
MAX_MONTHS = 72


def run_scenario(params: dict, pool: AutoLoanPool) -> dict:
    s = pool.summary()
    pb = pool.total_balance

    tranches = [Tranche(n, f * pb, c, sr) for n, f, c, sr in STRUCTURE]
    init_bal = {t.name: t.balance for t in tranches}

    dm = HazardRateModel(base_cdr=0.02 * params['cdr_mult'],
                         lgd_base=1 - params['recovery'],
                         cpr=params['cpr'])
    wf = WaterfallEngine(tranches)
    pr = TranchePricing()

    current_pool = pb
    mr = s['wa_rate'] / 12
    smm = dm.get_smm()

    for month in range(1, MAX_MONTHS + 1):
        if current_pool < 1000:
            break
        mdr = dm.get_mdr(s['wa_fico'], s['wa_ltv'], month)
        lgd = dm.get_lgd(s['wa_ltv'])
        defaults = current_pool * mdr
        losses = defaults * lgd
        prepays = (current_pool - defaults) * smm
        interest = current_pool * (1 - mdr) * mr
        rem_term = s['wa_term'] - month
        if rem_term > 0:
            sched_p = max(0, current_pool * (1 - mdr) * mr /
                         (1 - (1 + mr) ** (-rem_term)) - interest)
        else:
            sched_p = current_pool * (1 - mdr)
        collections = interest + sched_p + prepays + defaults * params['recovery']
        wf.run_period(current_pool, collections, losses, month)
        current_pool = max(0, current_pool - losses - prepays - sched_p)

    results = {}
    for t in tranches:
        h = wf.history[t.name]
        i_arr = np.array(h['interest'])
        p_arr = np.array(h['principal'])
        wal = pr.compute_wal(p_arr)
        irr = pr.compute_irr(init_bal[t.name], 100.0, i_arr, p_arr)
        rec = p_arr.sum() / init_bal[t.name] * 100
        results[t.name] = {
            'WAL': round(wal, 2),
            'Yield': round(irr * 100, 3),
            'Spread_bps': round(pr.spread_to_benchmark(irr, BENCHMARK), 1),
            'Recovery_pct': round(rec, 1),
        }
    return results


def run_all(pool: AutoLoanPool):
    all_results = {}
    for name, params in SCENARIOS.items():
        all_results[name] = run_scenario(params, pool)
    return all_results

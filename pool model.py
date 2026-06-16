"""
pool_model.py
=============
Synthetic auto loan pool generator for ABS modelling.

In practice this data comes from the collateral tape provided
by the deal arranger. Here we generate a realistic synthetic
pool using statistical distributions observed in auto ABS deals.
"""

import numpy as np
import pandas as pd


class AutoLoanPool:
    """Generates a synthetic auto loan collateral pool."""

    def __init__(self, n_loans: int = 500, seed: int = 42):
        self.n_loans = n_loans
        self.seed = seed
        self.loans = self._generate()

    def _generate(self) -> pd.DataFrame:
        np.random.seed(self.seed)
        n = self.n_loans

        fico = np.clip(np.random.normal(680, 70, n), 520, 800).astype(int)
        ltv = np.clip(0.90 - 0.0003 * (fico - 580) + np.random.normal(0, 0.05, n), 0.5, 1.15)
        balance = np.random.uniform(15000, 50000, n)
        term = np.random.choice([48, 60, 72], n, p=[0.2, 0.6, 0.2])
        rate = np.clip(0.035 + (800 - fico) * 0.0003 + np.random.normal(0, 0.005, n), 0.03, 0.18)
        seasoning = np.random.randint(0, 13, n)

        return pd.DataFrame({
            'fico': fico,
            'ltv': ltv,
            'balance': balance,
            'term': term,
            'rate': rate,
            'seasoning': seasoning
        })

    @property
    def total_balance(self):
        return self.loans['balance'].sum()

    def summary(self) -> dict:
        l = self.loans
        return {
            'n_loans': len(l),
            'total_balance': self.total_balance,
            'wa_rate': float(np.average(l['rate'], weights=l['balance'])),
            'wa_fico': float(np.average(l['fico'], weights=l['balance'])),
            'wa_ltv': float(np.average(l['ltv'], weights=l['balance'])),
            'wa_term': float(np.average(l['term'], weights=l['balance'])),
        }

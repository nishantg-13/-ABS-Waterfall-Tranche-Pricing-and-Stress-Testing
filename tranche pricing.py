"""
tranche_pricing.py
==================
Computes IRR (yield) and WAL per tranche.

WAL: time-weighted average of principal payments in years.
IRR: annualised internal rate of return via Newton-Raphson.
"""

import numpy as np


class TranchePricing:

    def compute_wal(self, principal_flows: np.ndarray) -> float:
        total = np.sum(principal_flows)
        if total < 1.0:
            return 0.0
        t = np.arange(1, len(principal_flows) + 1)
        return float(np.sum(t * principal_flows) / total / 12.0)

    def compute_irr(self, initial_balance: float, price_pct: float,
                    interest_flows: np.ndarray,
                    principal_flows: np.ndarray) -> float:
        """Annualised IRR via Newton-Raphson. Returns NaN if no principal paid."""
        total_principal = np.sum(principal_flows)
        if total_principal < 1.0:
            return float('nan')

        purchase = price_pct / 100.0 * initial_balance
        cf = interest_flows + principal_flows
        r = 0.004  # Initial guess ~5% annual

        for _ in range(300):
            t = np.arange(1, len(cf) + 1, dtype=float)
            try:
                disc = (1.0 + r) ** t
                npv = -purchase + np.sum(cf / disc)
                d_npv = -np.sum(t * cf / ((1.0 + r) ** (t + 1.0)))
                if abs(d_npv) < 1e-12:
                    break
                r_new = r - npv / d_npv
                r_new = max(-0.99, min(r_new, 10.0))  # Clamp to avoid overflow
                if abs(r_new - r) < 1e-9:
                    r = r_new
                    break
                r = r_new
            except (OverflowError, FloatingPointError):
                break

        return r * 12.0

    def spread_to_benchmark(self, irr: float, benchmark: float = 0.05) -> float:
        if np.isnan(irr):
            return float('nan')
        return (irr - benchmark) * 10_000.0

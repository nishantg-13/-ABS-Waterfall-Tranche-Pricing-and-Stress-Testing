"""
waterfall_engine.py
===================
Sequential-pay ABS waterfall with credit enhancement.

Cash flow priority each month:
  1. Senior fees
  2. Interest to all tranches
  3. Principal sequentially (Class A fully paid before Class B, etc.)
  4. Reserve fund replenishment
  5. Residual to equity

Credit Enhancements:
  Subordination        : junior tranches absorb losses before senior
  Overcollateralisation: pool balance > note balance provides a buffer
  Reserve fund         : cash account funded at closing
"""

import numpy as np
from dataclasses import dataclass
from typing import List


@dataclass
class Tranche:
    name: str
    balance: float
    coupon: float
    is_senior: bool = True

    def __post_init__(self):
        self.current_balance = self.balance


class WaterfallEngine:

    def __init__(self, tranches: List[Tranche],
                 reserve_pct: float = 0.01,
                 oc_target: float = 1.05):
        self.tranches = tranches
        self.total_notes = sum(t.balance for t in tranches)
        self.reserve_fund = reserve_pct * self.total_notes
        self.reserve_target = self.reserve_fund
        self.oc_target = oc_target
        self.history = {t.name: {'balance': [], 'interest': [], 'principal': []}
                        for t in tranches}
        self.history['losses'] = []
        self.history['pool_balance'] = []

    def _oc_ratio(self, pool_balance: float) -> float:
        notes = sum(t.current_balance for t in self.tranches)
        return pool_balance / notes if notes > 0 else 99.0

    def _apply_losses(self, loss: float):
        remaining = loss
        for tranche in reversed(self.tranches):
            if remaining <= 0:
                break
            absorbed = min(remaining, tranche.current_balance)
            tranche.current_balance -= absorbed
            remaining -= absorbed

    def run_period(self, pool_balance: float, collections: float,
                   loss: float, month: int) -> dict:

        # Reset per-period trackers
        interest_paid = {t.name: 0.0 for t in self.tranches}
        principal_paid = {t.name: 0.0 for t in self.tranches}

        pool_after_loss = max(0.0, pool_balance - loss)
        self._apply_losses(loss)
        available = max(0.0, collections)

        # Senior fees (10bps annualised)
        available -= min(pool_balance * 0.001 / 12.0, available)

        # Interest to all tranches (in priority order)
        for t in self.tranches:
            if available <= 0:
                break
            due = t.current_balance * t.coupon / 12.0
            paid = min(due, available)
            interest_paid[t.name] = paid
            available -= paid

        # Principal sequentially
        oc = self._oc_ratio(pool_after_loss)
        for t in self.tranches:
            if available <= 0 or t.current_balance <= 0:
                continue
            if t.is_senior or oc >= self.oc_target:
                paid = min(t.current_balance, available)
                principal_paid[t.name] = paid
                t.current_balance -= paid
                available -= paid

        # Reserve fund top-up
        top_up = min(max(0.0, self.reserve_target - self.reserve_fund), available)
        self.reserve_fund += top_up
        available -= top_up

        # Record history
        for t in self.tranches:
            self.history[t.name]['balance'].append(t.current_balance)
            self.history[t.name]['interest'].append(interest_paid[t.name])
            self.history[t.name]['principal'].append(principal_paid[t.name])

        self.history['losses'].append(loss)
        self.history['pool_balance'].append(pool_after_loss)

        return {'month': month, 'pool_balance': pool_after_loss,
                'oc_ratio': oc, 'equity_dist': available}

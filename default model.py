"""
default_model.py
================
Hazard rate default model for auto loan ABS.

CDR (Conditional Default Rate): annualised default rate
MDR (Monthly Default Rate)    : 1 - (1 - CDR)^(1/12)
LGD (Loss Given Default)      : fraction of defaulted balance lost after recovery
Net Loss = MDR x Balance x LGD
"""

import numpy as np


class HazardRateModel:
    """Monthly default and prepayment rates for an auto loan pool."""

    def __init__(self, base_cdr: float = 0.02,
                 lgd_base: float = 0.40,
                 cpr: float = 0.12):
        self.base_cdr = base_cdr
        self.lgd_base = lgd_base
        self.cpr = cpr

    def _fico_mult(self, fico: float) -> float:
        return np.exp(-0.015 * (fico - 680))

    def _ltv_mult(self, ltv: float) -> float:
        return 1.0 + 2.0 * max(0.0, ltv - 0.80)

    def _seasoning_curve(self, month: int) -> float:
        if month <= 18:
            return 0.3 + 0.7 * (month / 18)
        return max(0.4, 1.0 - 0.03 * (month - 18))

    def get_cdr(self, wa_fico: float, wa_ltv: float, month: int) -> float:
        cdr = self.base_cdr * self._fico_mult(wa_fico) * self._ltv_mult(wa_ltv) * self._seasoning_curve(month)
        return min(cdr, 0.30)

    def get_mdr(self, wa_fico: float, wa_ltv: float, month: int) -> float:
        return 1.0 - (1.0 - self.get_cdr(wa_fico, wa_ltv, month)) ** (1.0 / 12.0)

    def get_smm(self) -> float:
        return 1.0 - (1.0 - self.cpr) ** (1.0 / 12.0)

    def get_lgd(self, wa_ltv: float) -> float:
        return min(self.lgd_base * (1.0 + max(0.0, wa_ltv - 0.80) * 2.0), 0.90)

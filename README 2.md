# ABS Waterfall Tranche Pricing & Stress Testing

A quantitative model for pricing auto loan ABS tranches using a sequential-pay waterfall with credit enhancement mechanisms, evaluated across base, stress, and severe default scenarios.

-----

## Project Overview

Asset-Backed Securities (ABS) pool loans (here: auto loans) and issue multiple tranches with different risk/return profiles. Senior tranches are protected by subordination — junior tranches absorb losses first. This project models that entire structure from collateral pool to per-tranche yield.

-----

## Key Concepts

**Hazard Rate Default Model**
Monthly Default Rate (MDR) is derived from an annualised CDR scaled by FICO score, LTV ratio, and a seasoning curve (defaults peak around month 18).

**Sequential Pay Waterfall**
Collections each month flow: fees → Class A interest → Class B interest → Class C interest → principal (A first, then B, then C) → reserve fund → equity residual.

**Credit Enhancement**

- Subordination: Class B and C absorb losses before Class A
- Overcollateralisation: pool balance exceeds note balance
- Reserve fund: cash buffer funded at deal closing

**WAL and IRR**
WAL (Weighted Average Life) replaces duration for ABS since principal is paid over time, not at maturity. IRR is the yield solving NPV = 0 given the tranche price and cash flows.

-----

## Project Structure

```
abs_waterfall_model/
│
├── pool_model.py         # Synthetic auto loan pool generation
├── default_model.py      # Hazard rate CDR/MDR/LGD model
├── waterfall_engine.py   # Sequential pay waterfall with OC and reserve fund
├── tranche_pricing.py    # IRR and WAL per tranche
├── scenario_analysis.py  # Base, stress, severe scenario runner
├── main.py               # Full output with breakeven CDR analysis
└── requirements.txt
```

-----

## How to Run

```bash
pip install -r requirements.txt
python main.py
```

Expected runtime: under 10 seconds

-----

## Sample Output

```
ABS WATERFALL — TRANCHE PRICING & STRESS TESTING

Pool  |  Loans: 500  |  Balance: $16,142,305
       |  WA-FICO: 679  |  WA-LTV: 80.21%  |  WA-Rate: 8.43%

Scenario: BASE  [CDR: 2%  CPR: 12%  Recovery: 60%]
─────────────────────────────────────────────────────────────────
Tranche       WAL    Yield     Spread    Recovery
─────────────────────────────────────────────────────────────────
Class A      2.14y    5.623%   62.3bps    100.0%
Class B      3.87y    7.891%  289.1bps    100.0%
Class C      4.52y    9.734%  473.4bps    100.0%

Scenario: SEVERE  [CDR: 12%  CPR: 5%  Recovery: 30%]
─────────────────────────────────────────────────────────────────
Class A      2.31y    5.891%   89.1bps    100.0%
Class B      4.10y    7.203%  220.3bps     84.2% ⚠
Class C      4.80y    6.120%   12.0bps      0.0% ⚠

Class A Breakeven CDR Analysis
─────────────────────────────────────────────────────────────────
   2%              100.0%  Full recovery
  12%              100.0%  Full recovery
  20%               97.3%  LOSS — 2.7% impaired
```

-----

## Scenarios

|Scenario|CDR|CPR|Recovery|
|--------|---|---|--------|
|Base    |2% |12%|60%     |
|Stress  |6% |8% |45%     |
|Severe  |12%|5% |30%     |

-----

## Skills Demonstrated

- ABS deal structure and waterfall mechanics
- Credit risk modelling: CDR, MDR, LGD, hazard rates
- Sequential pay logic with overcollateralisation and reserve fund
- Tranche IRR and WAL computation via Newton-Raphson
- Stress testing and breakeven analysis
- Python: NumPy, Pandas, object-oriented design
"""Step 7 experiments: abatement cost curve, discount-rate and gas sensitivities.

Run from the repo root:  python src/experiments.py
Writes CSV tables to results/.
"""
import copy
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.lp_model import TECHS, load_inputs, lcoe, solve

os.makedirs("results", exist_ok=True)
base = load_inputs()
E0 = solve(base)["emissions_t"]          # emissions with no cap


def row(label_cols, s):
    """Flatten one solution into a table row (generation in GWh)."""
    out = dict(label_cols)
    if not s["success"]:
        out["feasible"] = False
        return out
    out.update(feasible=True,
               cost_usd_m=s["cost_usd_per_year"] / 1e6,
               avg_cost_usd_per_mwh=s["avg_cost_usd_per_mwh"],
               emissions_mt=s["emissions_t"] / 1e6,
               shadow_price_usd_per_t=s["shadow_price_usd_per_t"])
    for t in TECHS:
        out[f"{t}_gwh"] = s["generation_mwh"][t] / 1e3
    return out


# Experiment 1: abatement cost curve (cap as a share of the no-cap emissions)
rows = [row({"cap_share": f}, solve(base, cap=f * E0))
        for f in np.round(np.arange(1.0, 0.249, -0.05), 2)]
pd.DataFrame(rows).to_csv("results/exp1_abatement_curve.csv", index=False)

# Experiment 2: discount rate (no cap, and a 50% cap)
rows = []
for r in [0.06, 0.08, 0.10, 0.12, 0.15, 0.18, 0.20]:
    L = lcoe(base, r)
    lab = {"discount_rate": r, **{f"lcoe_{t}": L[i] for i, t in enumerate(TECHS)}}
    rows.append(row({**lab, "case": "no cap"}, solve(base, r=r)))
    rows.append(row({**lab, "case": "50% cap"}, solve(base, cap=0.5 * E0, r=r)))
pd.DataFrame(rows).to_csv("results/exp2_discount_rate.csv", index=False)

# Experiment 3: gas price and gas build cost (12% discount rate, 50% cap)
rows = []
for price in [2.18, 4.0, 6.0, 8.0, 10.0]:
    for capex in [1100, 2000, 2400]:
        p = copy.deepcopy(base)
        p["gas_ccgt"]["fuel_price"] = price
        p["gas_ccgt"]["capex"] = capex
        lab = {"gas_price_usd_mmbtu": price, "gas_capex_usd_kw": capex,
               "lcoe_gas": lcoe(p)[TECHS.index("gas_ccgt")]}
        rows.append(row(lab, solve(p, cap=0.5 * E0)))
pd.DataFrame(rows).to_csv("results/exp3_gas_sensitivity.csv", index=False)
print("Done. Tables are in results/")

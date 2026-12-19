"""Step 10: sensitivity to the assumed build limits and to renewable build costs.

Run from the repo root:  python src/sensitivity.py
Writes results/exp4_share_limits.csv and results/exp5_renewable_capex.csv.
"""
import copy
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.lp_model import TECHS, load_inputs, solve

base = load_inputs()
E0 = solve(base)["emissions_t"]          # no-cap emissions (gas does not depend on these tests)
CAP = 0.5 * E0
D = base["system"]["demand"] * 1000


def summary(labels, s):
    out = dict(labels)
    if not s["success"]:
        out["feasible"] = False
        return out
    out.update(feasible=True,
               avg_cost_usd_per_mwh=s["avg_cost_usd_per_mwh"],
               shadow_price_usd_per_t=s["shadow_price_usd_per_t"],
               emissions_mt=s["emissions_t"] / 1e6)
    for t in TECHS:
        out[f"{t}_share_pct"] = 100 * s["generation_mwh"][t] / D
    return out


# Experiment 4: build limits on wind and solar (each) and on hydropower, 50% cap
rows = []
for vre in [0.10, 0.20, 0.30, 0.40]:
    for hydro in [0.20, 0.30, 0.40]:
        p = copy.deepcopy(base)
        p["solar_pv"]["max_share"] = vre
        p["onshore_wind"]["max_share"] = vre
        p["hydropower"]["max_share"] = hydro
        rows.append(summary({"wind_solar_limit": vre, "hydro_limit": hydro,
                             "max_possible_cut_pct": 100 * min(1.0, 2 * vre + hydro)},
                            solve(p, cap=CAP)))
pd.DataFrame(rows).to_csv("results/exp4_share_limits.csv", index=False)

# Experiment 5: renewable build costs scaled up (wind, solar, hydropower), 50% cap
rows = []
for mult in [1.0, 1.25, 1.5, 2.0]:
    p = copy.deepcopy(base)
    for t in ["solar_pv", "onshore_wind", "hydropower"]:
        p[t]["capex"] *= mult
    rows.append(summary({"renewable_capex_multiplier": mult}, solve(p, cap=CAP)))
pd.DataFrame(rows).to_csv("results/exp5_renewable_capex.csv", index=False)
print("Done. Tables are in results/")

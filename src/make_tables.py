"""Step 9: paper-ready tables (CSV) built from the model and the results files.

Run from the repo root (after src/experiments.py):  python src/make_tables.py
"""
import os
import sys

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.lp_model import TECHS, crf, lcoe, load_inputs, solve

NAME = {"solar_pv": "Solar PV", "onshore_wind": "Onshore wind",
        "hydropower": "Hydropower", "gas_ccgt": "Gas (CCGT)"}
p = load_inputs()
r = p["system"]["discount_rate"]
hours = p["system"]["hours_per_year"]
L = lcoe(p)

# Table 1: technology inputs and levelised cost at the base discount rate
rows = []
for i, t in enumerate(TECHS):
    q = p[t]
    rows.append({"Technology": NAME[t], "Capex (USD/kW)": q["capex"],
                 "Fixed O&M (USD/kW-yr)": q["fixed_om"],
                 "Fuel + variable O&M (USD/MWh)": q["variable_om"] + q.get("heat_rate", 0) * q.get("fuel_price", 0),
                 "Capacity factor": q["capacity_factor"], "Life (years)": q["lifetime"],
                 "Emissions (tCO2/MWh)": q["emissions"], "CRF at 12%": crf(r, q["lifetime"]),
                 "LCOE (USD/MWh)": L[i]})
pd.DataFrame(rows).round(3).to_csv("results/table1_technologies.csv", index=False)

# Table 2: optimal mix and cost at selected emissions caps
E0 = solve(p)["emissions_t"]
D = p["system"]["demand"] * 1000
base_cost = solve(p)["avg_cost_usd_per_mwh"]
rows = []
for share, label in [(None, "No cap"), (0.9, "90% of no-cap"), (0.7, "70%"), (0.5, "50%"), (0.3, "30% (tightest feasible)")]:
    s = solve(p, cap=None if share is None else share * E0)
    row = {"Emissions cap": label}
    for t in TECHS:
        row[f"{NAME[t]} share (%)"] = max(0.0, 100 * s["generation_mwh"][t] / D)
    row.update({"Emissions (Mt CO2)": s["emissions_t"] / 1e6,
                "Annual cost (USD m)": s["cost_usd_per_year"] / 1e6,
                "Average cost (USD/MWh)": s["avg_cost_usd_per_mwh"],
                "Cost increase vs no cap (%)": 100 * (s["avg_cost_usd_per_mwh"] / base_cost - 1),
                "Shadow price (USD/t)": s["shadow_price_usd_per_t"]})
    rows.append(row)
pd.DataFrame(rows).round(1).to_csv("results/table2_optimal_mix.csv", index=False)

# Table 3: summary of the sensitivity results
e = pd.read_csv("results/exp2_discount_rate.csv")
e = e[e["case"] == "50% cap"].set_index("discount_rate")
g = pd.read_csv("results/exp3_gas_sensitivity.csv")


def gas(price, capex):
    m = g[(g.gas_price_usd_mmbtu == price) & (g.gas_capex_usd_kw == capex)]
    return m["shadow_price_usd_per_t"].iloc[0]


hr = p["gas_ccgt"]["heat_rate"]
breakeven = p["gas_ccgt"]["fuel_price"] + (L[TECHS.index("onshore_wind")] - L[TECHS.index("gas_ccgt")]) / hr
rows = [
    ("Shadow price at 50% cap, discount rate 6%", f"{e.loc[0.06, 'shadow_price_usd_per_t']:.0f} USD/t"),
    ("Shadow price at 50% cap, discount rate 12% (base)", f"{e.loc[0.12, 'shadow_price_usd_per_t']:.0f} USD/t"),
    ("Shadow price at 50% cap, discount rate 20%", f"{e.loc[0.2, 'shadow_price_usd_per_t']:.0f} USD/t"),
    ("Gas price at which wind becomes cheaper than gas (no cap)", f"{breakeven:.2f} USD/MMBtu"),
    ("Shadow price at 50% cap, gas capex 1,100 USD/kW", f"{gas(2.18, 1100):.0f} USD/t"),
    ("Shadow price at 50% cap, gas capex 2,400 USD/kW", f"{gas(2.18, 2400):.0f} USD/t"),
    ("Shadow price at 50% cap, gas price 4 USD/MMBtu", f"{gas(4.0, 2000):.0f} USD/t"),
    ("Shadow price at 50% cap, gas price 6 USD/MMBtu", f"{gas(6.0, 2000):.0f} USD/t"),
]
pd.DataFrame(rows, columns=["Sensitivity", "Result"]).to_csv("results/table3_sensitivity_summary.csv", index=False)
print("Done. Tables are in results/")

"""Step 8: make the paper's figures from the results tables.

Run from the repo root (after src/experiments.py):  python src/make_figures.py
Writes PNG files to figures/.
"""
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.lp_model import TECHS, load_inputs, solve

os.makedirs("figures", exist_ok=True)
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"
COL = {"solar_pv": "#257de0", "onshore_wind": "#f47230",
       "hydropower": "#00b894", "gas_ccgt": "#f2a600"}
NAME = {"solar_pv": "Solar PV", "onshore_wind": "Onshore wind",
        "hydropower": "Hydropower", "gas_ccgt": "Gas (CCGT)"}
plt.rcParams.update({"font.size": 10, "axes.edgecolor": MUTED, "axes.labelcolor": INK,
                     "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
                     "axes.axisbelow": True})


def save(fig, name):
    fig.savefig(f"figures/{name}.png", dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# Figure 1: marginal abatement cost curve (the shadow price at each level of cut)
p = load_inputs()
E0 = solve(p)["emissions_t"]
cuts = np.arange(0.25, 70, 0.5)          # % emissions reduction, mid-points
price = [solve(p, cap=E0 * (1 - c / 100))["shadow_price_usd_per_t"] for c in cuts]
fig, ax = plt.subplots(figsize=(7, 4))
ax.step(cuts, price, where="mid", color=COL["onshore_wind"], lw=2)
for x, y, t in [(10, 33, "Wind"), (30, 41, "Solar"), (55, 89, "Hydropower")]:
    ax.text(x, y + 3, t, ha="center", color=INK)
ax.axvline(70, color=MUTED, ls="--", lw=1)
ax.text(69, 8, "Infeasible beyond 70%\n(gas must supply 30%)", ha="right", color=MUTED)
ax.set_xlabel("Reduction in CO$_2$ emissions from the no-cap level (%)")
ax.set_ylabel("Shadow price of carbon (USD per tonne)")
ax.set_xlim(0, 72); ax.set_ylim(0, 105)
save(fig, "fig1_abatement_cost_curve")

# Figure 2: generation mix at each emissions cap
d = pd.read_csv("results/exp1_abatement_curve.csv")
d = d[d["feasible"]].copy()
fig, ax = plt.subplots(figsize=(7, 4))
x = np.arange(len(d)); bottom = np.zeros(len(d))
for t in ["gas_ccgt", "hydropower", "solar_pv", "onshore_wind"]:
    share = d[f"{t}_gwh"].values / 37094 * 100
    ax.bar(x, share, bottom=bottom, color=COL[t], edgecolor="white", linewidth=1.5,
           width=0.8, label=NAME[t])
    bottom += share
ax.set_xticks(x); ax.set_xticklabels([f"{int(round(v*100))}" for v in d["cap_share"]])
ax.set_xlabel("Emissions cap (% of the no-cap level)")
ax.set_ylabel("Share of annual generation (%)")
ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.12))
ax.grid(axis="x", visible=False)
save(fig, "fig2_generation_mix")

# Figure 3: effect of the discount rate
e = pd.read_csv("results/exp2_discount_rate.csv")
e50 = e[e["case"] == "50% cap"]
fig, (a, b) = plt.subplots(1, 2, figsize=(10, 4))
for t in TECHS:
    a.plot(e50["discount_rate"] * 100, e50[f"lcoe_{t}"], color=COL[t], lw=2)
    a.text(20.3, e50[f"lcoe_{t}"].iloc[-1], NAME[t], color=INK, va="center", fontsize=9)
a.set_xlim(6, 24); a.set_xticks([6, 8, 10, 12, 14, 16, 18, 20]); a.set_xlabel("Discount rate (%)"); a.set_ylabel("LCOE (USD per MWh)")
a.set_title("(a) Cost of each technology on its own", loc="left", fontsize=10)
b.plot(e50["discount_rate"] * 100, e50["shadow_price_usd_per_t"], color=COL["onshore_wind"],
       lw=2, marker="o", ms=5)
for r, v in zip(e50["discount_rate"] * 100, e50["shadow_price_usd_per_t"]):
    if r in (6, 12, 20):
        b.text(r, v + 7, f"{v:.0f}", ha="center", color=INK)
b.set_ylim(0, 180); b.set_xlabel("Discount rate (%)")
b.set_ylabel("Shadow price of carbon (USD per tonne)")
b.set_title("(b) Cost of carbon at a 50% emissions cap", loc="left", fontsize=10)
save(fig, "fig3_discount_rate")

# Figure 4: gas price and gas build cost
g = pd.read_csv("results/exp3_gas_sensitivity.csv")
fig, ax = plt.subplots(figsize=(7, 4))
for capex, c in zip([1100, 2000, 2400], [COL["solar_pv"], COL["onshore_wind"], COL["hydropower"]]):
    s = g[g["gas_capex_usd_kw"] == capex]
    ax.plot(s["gas_price_usd_mmbtu"], s["shadow_price_usd_per_t"], color=c, lw=2,
            marker="o", ms=5, label=f"Gas capex USD {capex:,}/kW")
ax.legend(frameon=False)
ax.set_xlim(2, 10.5); ax.set_ylim(-5, 150)
ax.set_xlabel("Gas price (USD per MMBtu)")
ax.set_ylabel("Shadow price of carbon (USD per tonne)")
save(fig, "fig4_gas_sensitivity")
print("Done. Figures are in figures/")

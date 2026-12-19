"""Linear programme for renewable energy investment under a carbon cap.

Decision variables for each technology i:
    K_i : capacity built (MW)
    g_i : electricity generated per year (MWh)

Minimise annual cost, subject to demand, resource and carbon limits.
"""
import numpy as np
import pandas as pd
from scipy.optimize import linprog

TECHS = ["solar_pv", "onshore_wind", "hydropower", "gas_ccgt"]


def load_inputs(path="data/inputs.csv"):
    """Read inputs.csv into a nested dict: params[technology][parameter]."""
    df = pd.read_csv(path)
    params = {}
    for _, row in df.iterrows():
        params.setdefault(row["technology"], {})[row["parameter"]] = float(row["value"])
    return params


def crf(r, life):
    """Capital recovery factor: spreads capital cost over the plant's life."""
    return r * (1 + r) ** life / ((1 + r) ** life - 1)


def unit_costs(params, r=None):
    """Annual capacity cost (USD per MW-year) and variable cost (USD per MWh)."""
    r = params["system"]["discount_rate"] if r is None else r
    cap_cost, var_cost, emis, cf = [], [], [], []
    for t in TECHS:
        p = params[t]
        annual = (p["capex"] * crf(r, p["lifetime"]) + p["fixed_om"]) * 1000  # USD/kW -> USD/MW
        fuel = p.get("heat_rate", 0.0) * p.get("fuel_price", 0.0)
        cap_cost.append(annual)
        var_cost.append(p["variable_om"] + fuel)
        emis.append(p["emissions"])
        cf.append(p["capacity_factor"])
    return np.array(cap_cost), np.array(var_cost), np.array(emis), np.array(cf)


def lcoe(params, r=None):
    """Levelised cost of electricity for each technology (USD per MWh)."""
    cap_cost, var_cost, _, cf = unit_costs(params, r)
    hours = params["system"]["hours_per_year"]
    return cap_cost / (cf * hours) + var_cost


def solve(params, cap=None, r=None, demand=None):
    """Solve the LP.

    cap    : emissions limit in tonnes CO2 per year (None = no limit)
    r      : discount rate (None = value in the inputs file)
    demand : MWh per year (None = value in the inputs file, converted from GWh)

    Each technology may supply at most max_share of annual demand.
    """
    cap_cost, var_cost, emis, cf = unit_costs(params, r)
    hours = params["system"]["hours_per_year"]
    D = params["system"]["demand"] * 1000 if demand is None else demand
    n = len(TECHS)

    # variables: [K_1..K_n, g_1..g_n]
    c = np.concatenate([cap_cost, var_cost])

    A_ub, b_ub = [], []
    for i in range(n):                       # g_i - CF_i * hours * K_i <= 0
        row = np.zeros(2 * n)
        row[i] = -cf[i] * hours
        row[n + i] = 1.0
        A_ub.append(row); b_ub.append(0.0)
    for i, t in enumerate(TECHS):            # g_i <= max_share_i * D
        share = params[t].get("max_share", 1.0)
        if share < 1.0:
            row = np.zeros(2 * n); row[n + i] = 1.0
            A_ub.append(row); b_ub.append(share * D)
    row = np.zeros(2 * n); row[n:] = -1.0    # -sum(g) <= -D  (demand)
    A_ub.append(row); b_ub.append(-D)
    carbon_row = None
    if cap is not None:                      # sum(e_i * g_i) <= cap
        row = np.zeros(2 * n); row[n:] = emis
        A_ub.append(row); b_ub.append(cap)
        carbon_row = len(A_ub) - 1

    res = linprog(c, A_ub=np.array(A_ub), b_ub=np.array(b_ub),
                  bounds=[(0, None)] * (2 * n), method="highs")
    if not res.success:
        return {"success": False, "message": res.message}

    K, g = res.x[:n], res.x[n:]
    out = {
        "success": True,
        "cost_usd_per_year": res.fun,
        "capacity_mw": dict(zip(TECHS, K)),
        "generation_mwh": dict(zip(TECHS, g)),
        "emissions_t": float(emis @ g),
        "avg_cost_usd_per_mwh": res.fun / D,
        "shadow_price_usd_per_t": None,
    }
    if carbon_row is not None:
        # linprog reports the dual of a <= constraint as <= 0 for a minimisation
        out["shadow_price_usd_per_t"] = -float(res.ineqlin.marginals[carbon_row])
    return out

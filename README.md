# Mathematical Optimisation of Renewable Energy Investment under Carbon Emission Constraints

A linear programming model of Nigeria's power plant mix under an emissions cap. It finds the cheapest mix of solar PV, onshore wind, hydropower and gas, reports the shadow price of carbon, and tests how the results change with the cost of capital, fuel prices and build costs.

**Author:** Saleem Agboola Sulyman

## Summary

The model chooses plant capacity and generation to minimise total annual cost, subject to meeting demand, resource limits, build limits and an emissions cap. Capital costs are spread over plant lives with the capital recovery factor, so the discount rate enters directly. The dual value of the emissions cap is the shadow price of carbon.

## Main results (base case: 12% discount rate, 37.1 TWh demand)

- With no cap, gas is cheapest (USD 52.9 per MWh) and emits 12.2 million tonnes of CO2 a year.
- As the cap tightens, wind, solar and hydropower enter in turn. The shadow price of carbon rises in steps: USD 33, USD 41 and USD 89 per tonne.
- Emissions can fall by at most 70% under the assumed build limits. A 50% cap raises the average cost of electricity by 14.8%.
- At a 50% cap, the shadow price is USD 45 per tonne at a 6% discount rate and USD 155 at 20%.
- Wind becomes cheaper than gas without a cap once gas costs more than about USD 3.95 per MMBtu.

## Repository structure

- `paper/` : the paper (PDF and Word)
- `docs/model.md` : the model specification
- `data/inputs.csv` : every input, with unit, source and note
- `src/` : the model (`lp_model.py`) and the scripts that run the experiments, sensitivity tests, figures and tables
- `tests/test_hand_example.py` : checks the solver against a hand-solved example
- `results/` : result tables
- `figures/` : figures used in the paper

## How to reproduce

```
pip install numpy pandas scipy matplotlib
python tests/test_hand_example.py
python src/experiments.py
python src/sensitivity.py
python src/make_figures.py
python src/make_tables.py
```

Run the commands from the repository root. The test should print a success message. The other scripts rebuild the tables in `results/` and the figures in `figures/`.

## Data sources

- Technology costs and capacity factors: IRENA, Renewable Power Generation Costs (2024 and 2025 editions).
- Running costs, plant lives and gas plant parameters: NREL Annual Technology Baseline, IRENA and United States utility planning documents (each labelled in `data/inputs.csv`).
- Gas price: domestic base price for the power sector from 1 April 2026.
- Demand: grid generation reported by the Nigerian Electricity Regulatory Commission for 2024.

## Limitations

This is an annual energy model. It does not represent hourly variation, storage, transmission or reliability, and it ignores the existing plant fleet. Several inputs are global or regional averages or United States figures used as proxies, and the wind and solar build limits are assumptions. The results show the economics of the plant mix and are not an engineering plan.

## How to cite

Sulyman, S. (2026). *Mathematical optimisation of renewable energy investment under carbon emission constraints: A modelling approach* [Computer software]. GitHub. https://github.com/sulymansaleem04-source/renewable-energy-carbon-optimisation

## Licence

MIT. See the `LICENSE` file.

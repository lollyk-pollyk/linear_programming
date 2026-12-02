import numpy as np
from .model import solve_model


def run_scenarios(stations, demand):
    scenarios = [
        ("base", np.ones(len(stations)), 1.0),
        ("coal_capacity_minus_20pct", np.array([.8 , 1, 1, 1, 1]), 1.0),
        ("stress_demand_plus_10pct_and_nuclear_coal_minus_20pct",
         np.array([.8, .8, 1, 1, 1]), 1.1),
    ]
    rows, details = [], {}
    for name, cap_factor, demand_factor in scenarios:
        result, plan, params = solve_model(stations, demand, cap_factor, demand_factor)
        rows.append({"scenario": name, "status": "optimal" if result.success else result.message,
                     "objective_rub": float(result.fun) if result.success else None})
        details[name] = {"result": result, "plan": plan, "params": params}
    return rows, details

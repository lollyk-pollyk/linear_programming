import numpy as np
import pandas as pd
from scipy.optimize import linprog


def solve_model(stations: pd.DataFrame, demand: pd.DataFrame,
                capacity_factor: np.ndarray | None = None,
                demand_factor: float = 1.0):
    """Решает LP: x[i,h] — выработка станции i в час h, МВт·ч."""
    n, t = len(stations), len(demand)
    costs = stations["cost_rub_mwh"].to_numpy(dtype=float)
    power = stations["max_power_mw"].to_numpy(dtype=float)
    daily = stations["daily_limit_mwh"].to_numpy(dtype=float)
    need = demand["demand_mwh"].to_numpy(dtype=float) * demand_factor
    if capacity_factor is None:
        capacity_factor = np.ones(n)
    capacity = power * capacity_factor

    c = np.repeat(costs, t)
    a_ub, b_ub = [], []

    a_eq, b_eq = [], []
    for h in range(t):
        row = np.zeros(n * t)
        for i in range(n):
            row[i * t + h] = 1
        a_ub.append(-row)
        b_ub.append(-need[h])

    for i in range(n):
        row = np.zeros(n * t)
        row[i * t:(i + 1) * t] = 1
        a_ub.append(row)
        b_ub.append(daily[i])
    bounds = [(0, capacity[i]) for i in range(n) for _ in range(t)]
    result = linprog(c, A_ub=np.asarray(a_ub), b_ub=np.asarray(b_ub),
                     bounds=bounds, method="highs")
    if result.success:
        x = result.x.reshape(n, t)
        plan = pd.DataFrame(x, index=stations["station"], columns=demand["hour"])

        marginals = result.ineqlin.marginals

        # Теневые цены ограничений
        demand_shadow_prices = -marginals[:t]
        daily_shadow_prices = marginals[t:t + n]
        capacity_shadow_prices = result.upper.marginals.reshape(n, t)

    else:
        plan = None
        demand_shadow_prices = None
        daily_shadow_prices = None
        capacity_shadow_prices = None

    return result, plan, {
        "demand": need,
        "capacity": capacity,
        "daily": daily,
        "costs": costs,
        "n": n,
        "t": t,
        "demand_shadow_prices": demand_shadow_prices,
        "daily_shadow_prices": daily_shadow_prices,
        "capacity_shadow_prices": capacity_shadow_prices    
    }

    
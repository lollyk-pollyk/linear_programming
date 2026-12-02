import numpy as np


def validate_solution(plan, params: dict) -> dict:
    """Независимо проверяет решение NumPy, не используя объект солвера."""
    if plan is None:
        return {"feasible": False, "reason": "Нет плана: задача не решена оптимально."}
    x = plan.to_numpy(dtype=float)
    hourly = x.sum(axis=0)
    daily = x.sum(axis=1)
    lower_violation = max(0.0, float(-x.min()))
    upper_violation = max(0.0, float((x - params["capacity"][:, None]).max()))
    demand_shortfall = max(0.0, float((params["demand"] - hourly).max()))
    daily_violation = max(0.0, float((daily - params["daily"]).max()))
    tol = 1e-7
    return {
        "feasible": max(lower_violation, upper_violation, demand_shortfall, daily_violation) <= tol,
        "tolerance": tol,
        "max_lower_bound_violation": lower_violation,
        "max_hourly_capacity_violation": upper_violation,
        "max_hourly_demand_shortfall": demand_shortfall,
        "max_daily_limit_violation": daily_violation,
        "objective_recomputed_rub": float((x * params["costs"][:, None]).sum()),
        "total_generation_mwh": float(x.sum()),
        "total_demand_mwh": float(params["demand"].sum()),
    }

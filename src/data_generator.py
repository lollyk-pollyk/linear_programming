from pathlib import Path
import numpy as np
import pandas as pd

SEED = 10225
STATIONS = ["АЭС", "Угольная ТЭС", "Газовая ТЭС", "ГЭС", "ВЭС"]


def generate_data(output_dir: Path, seed: int = SEED) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Создаёт CSV с параметрами станций и спросом на 24 часа."""
    rng = np.random.default_rng(seed)
    stations = pd.DataFrame({
        "station": STATIONS,
        "cost_rub_mwh": [18, 42, 75, 12, 8],
        "max_power_mw": [300, 400, 180, 160, 120],
        "daily_limit_mwh": [6900, 6000, 2600, 2300, 2200],
    })
    hours = np.arange(24)
    demand = 620 + 115 * np.sin((hours - 7) * np.pi / 12) + 70 * np.sin((hours - 16) * np.pi / 12)
    demand += rng.normal(0, 18, size=24)
    demand = np.maximum(demand, 430)
    hourly = pd.DataFrame({"hour": hours + 1, "demand_mwh": np.round(demand, 3)})
    output_dir.mkdir(parents=True, exist_ok=True)
    stations.to_csv(output_dir / "stations.csv", index=False)
    hourly.to_csv(output_dir / "hourly_demand.csv", index=False)
    return stations, hourly

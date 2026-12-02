from pathlib import Path
import json
import logging
import pandas as pd
from src.data_generator import generate_data, SEED
from src.model import solve_model
from src.validation import validate_solution
from src.scenarios import run_scenarios
from src.visualization import save_plots

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"


def main():
    RESULTS.mkdir(exist_ok=True)
    logging.basicConfig(filename=RESULTS / "solver.log", level=logging.INFO,
                        format="%(asctime)s %(levelname)s %(message)s", force=True)
    stations, demand = generate_data(DATA, SEED)
    result, plan, params = solve_model(stations, demand)
    logging.info("Base solver status: %s", result.message)
    if result.success:
        plan.to_csv(RESULTS / "base_solution.csv", index_label="station")
        validation = validate_solution(plan, params)
        (RESULTS / "validation.json").write_text(json.dumps(validation, ensure_ascii=False, indent=2), encoding="utf-8")
        save_plots(plan, demand, RESULTS / "plots")
        marginals = result.ineqlin.marginals
        shadow_rows = []
        for h, marginal in enumerate(marginals[:len(demand)], start=1):
            shadow_rows.append({"constraint": f"demand_hour_{h}", "shadow_price_rub_mwh": -float(marginal)})
        for i, marginal in enumerate(marginals[len(demand):], start=0):
            shadow_rows.append({"constraint": f"daily_limit_{stations.iloc[i]['station']}", "shadow_price_rub_mwh": -float(marginal)})
        pd.DataFrame(shadow_rows).to_csv(RESULTS / "shadow_prices.csv", index=False)
        print(f"Статус: optimal\nЦелевая функция: {result.fun:.2f} руб.")
        print(plan.sum(axis=1).round(2).to_string())
        print("\nТеневые цены почасового спроса:")
        for hour, price in zip(demand["hour"], params["demand_shadow_prices"]):
            print(f"Час {hour}: {price:.6f} руб./МВт·ч")

        print("\nТеневые цены суточных ограничений:")
        for station, price in zip(stations["station"], params["daily_shadow_prices"]):
            print(f"{station}: {price:.6f}")

        print("\nТеневые цены ограничений почасовой мощности:")
        for i, station in enumerate(stations["station"]):
            print(f"{station}: {params['capacity_shadow_prices'][i].round(6)}")
        
        print("Независимая проверка:", validation)
    else:
        print("Базовая задача не решена:", result.message)
    rows, details = run_scenarios(stations, demand)
    pd.DataFrame(rows).to_csv(RESULTS / "scenarios.csv", index=False)
    print("\nСценарии:")
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()

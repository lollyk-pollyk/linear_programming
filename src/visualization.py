from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np


def save_plots(plan, demand, output_dir: Path):
    output_dir.mkdir(parents=True, exist_ok=True)
    if plan is None:
        return
    ax = plan.T.plot.area(figsize=(11, 5), linewidth=0)
    ax.set_xlabel("Час")
    ax.set_ylabel("Выработка, МВт·ч")
    ax.set_title("Почасовой план выработки электростанций")
    plt.tight_layout()
    plt.savefig(output_dir / "generation_by_hour.png", dpi=160)
    plt.close()
    plt.figure(figsize=(11, 4))
    plt.plot(demand["hour"], demand["demand_mwh"], marker="o", label="Спрос")
    plt.plot(plan.columns, plan.sum(axis=0).to_numpy(), marker=".", label="Выработка")
    plt.xlabel("Час")
    plt.ylabel("МВт·ч")
    plt.title("Спрос и суммарная выработка")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output_dir / "demand_vs_generation.png", dpi=160)
    plt.close()

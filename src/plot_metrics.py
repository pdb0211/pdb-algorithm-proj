import csv
import os
from typing import Dict, List
import matplotlib

matplotlib.use("Agg")  # GUI 창 없이 이미지 파일로 바로 저장
import matplotlib.pyplot as plt
import numpy as np

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(PROJECT_DIR, "results", "benchmark_results.csv")
FIG_DIR = os.path.join(PROJECT_DIR, "results", "figures")

MAP_TYPES = ["grid_road", "random_obstacle", "maze"]
MAP_TITLES = {
    "grid_road": "Grid Road (Congestion Zones)",
    "random_obstacle": "Random Obstacles (22%)",
    "maze": "Maze (Backtracking)",
}
SIZES = ["20x20", "100x100", "300x300"]
ALGOS = ["BFS", "Dijkstra", "A*"]
COLORS = {"BFS": "#4C78A8", "Dijkstra": "#F58518", "A*": "#54A24B"}


def load_results(csv_path: str) -> List[Dict[str, str]]:
    with open(csv_path, "r", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def find_result(
    rows: List[Dict[str, str]],
    map_type: str,
    size: str,
    algo: str,
) -> Dict[str, str]:
    for row in rows:
        if (
            row.get("map_type") == map_type
            and row.get("size") == size
            and row.get("algorithm") == algo
        ):
            return row
    raise ValueError(
        f"결과가 없습니다: map_type={map_type}, size={size}, algorithm={algo}"
    )


def plot_metric(
    rows: List[Dict[str, str]],
    metric_key: str,
    ylabel: str,
    suptitle: str,
    filename: str,
    std_key: str = "",
) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(16, 4.8), dpi=200)
    x = np.arange(len(SIZES))
    width = 0.25

    for idx, map_type in enumerate(MAP_TYPES):
        ax = axes[idx]
        for a_idx, algo in enumerate(ALGOS):
            vals = []
            errs = []
            for size in SIZES:
                matched = find_result(rows, map_type, size, algo)
                vals.append(float(matched[metric_key]))
                if std_key:
                    errs.append(float(matched[std_key]))

            offset = (a_idx - 1) * width
            bars = ax.bar(
                x + offset,
                vals,
                width,
                label=algo,
                color=COLORS[algo],
                yerr=errs if std_key else None,
                capsize=3 if std_key else 0,
                edgecolor="white",
                linewidth=0.7,
            )

            # 막대 상단 수치 표시
            for bar, v in zip(bars, vals):
                label_txt = f"{v:.1f}" if v < 100 else f"{int(round(v)):,}"
                ax.annotate(
                    label_txt,
                    xy=(bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 3),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=7.5,
                    rotation=25 if v >= 1000 else 0,
                )

        ax.set_title(MAP_TITLES[map_type], fontsize=11, fontweight="bold", pad=10)
        ax.set_xticks(x)
        ax.set_xticklabels(SIZES, fontsize=9.5)
        ax.set_xlabel("Map Scale", fontsize=9.5)
        if idx == 0:
            ax.set_ylabel(ylabel, fontsize=10, fontweight="bold")
        ax.grid(axis="y", linestyle="--", alpha=0.45)
        ax.set_axisbelow(True)
        ax.margins(y=0.18)

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(
        handles,
        labels,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.96),
        ncol=3,
        frameon=True,
        fontsize=10,
    )
    fig.suptitle(suptitle, fontsize=13, fontweight="bold", y=1.03)
    plt.tight_layout()

    out_path = os.path.join(FIG_DIR, filename)
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"저장 완료: {out_path}")


def main() -> None:
    if not os.path.exists(CSV_PATH):
        raise FileNotFoundError(
            f"'{CSV_PATH}' 파일이 없습니다. 먼저 'python src/benchmark.py'를 실행하세요."
        )

    os.makedirs(FIG_DIR, exist_ok=True)
    rows = load_results(CSV_PATH)

    plot_metric(
        rows,
        metric_key="avg_time_ms",
        std_key="std_time_ms",
        ylabel="Execution Time (ms)",
        suptitle="Comparison of Average Execution Time (30 Runs)",
        filename="fig1_exec_time.png",
    )
    plot_metric(
        rows,
        metric_key="avg_visited_nodes",
        ylabel="Visited Nodes (Count)",
        suptitle="Comparison of Explored / Visited Nodes",
        filename="fig2_visited_nodes.png",
    )
    plot_metric(
        rows,
        metric_key="avg_max_queue_size",
        ylabel="Max Queue Size (Nodes)",
        suptitle="Comparison of Peak Memory Load (Max Queue Size)",
        filename="fig3_max_queue_size.png",
    )
    plot_metric(
        rows,
        metric_key="avg_total_cost",
        ylabel="Total Path Cost (Weight Sum)",
        suptitle="Comparison of Path Quality (Lower Cost is Better)",
        filename="fig4_total_cost.png",
    )


if __name__ == "__main__":
    main()

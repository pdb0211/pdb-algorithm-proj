import csv
import os
import statistics
from typing import List

try:
    from .algorithms import SearchResult, run_astar, run_bfs, run_dijkstra
    from .map_generator import create_map
except ImportError:
    from algorithms import SearchResult, run_astar, run_bfs, run_dijkstra
    from map_generator import create_map

MAP_TYPES = ["grid_road", "random_obstacle", "maze"]
SCALES = [20, 100, 300]  # 소규모(20x20), 중규모(100x100), 대규모(300x300)
REPEATS = 30
BASE_SEED = 2026
PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV_PATH = os.path.join(PROJECT_DIR, "results", "benchmark_results.csv")


def run_benchmark() -> None:
    os.makedirs(os.path.dirname(CSV_PATH), exist_ok=True)

    algorithms = [
        ("BFS", run_bfs),
        ("Dijkstra", run_dijkstra),
        ("A*", run_astar),
    ]

    summary_rows = []

    print(
        f"{'Map Type':<17} | {'Size':<7} | {'Algo':<9} | {'Time(ms)':>9} |"
        f" {'Visited':>9} | {'MaxQueue':>9} | {'AvgCost':>9}"
    )
    print("-" * 82)

    for map_type in MAP_TYPES:
        for size in SCALES:
            start = (0, 0)
            goal = (size - 1, size - 1)
            records = {name: [] for name, _ in algorithms}

            # 워밍업 실행 (초기 캐시/인터프리터 지연 제거)
            warmup_grid = create_map(map_type, size, BASE_SEED)
            for _, func in algorithms:
                func(warmup_grid, start, goal)

            # 30회 반복 측정
            for i in range(REPEATS):
                grid = create_map(map_type, size, BASE_SEED + i)
                for name, func in algorithms:
                    res: SearchResult = func(grid, start, goal)
                    assert res.found, f"경로 탐색 실패: {map_type}, {size}, seed={BASE_SEED + i}"
                    records[name].append(res)

            for name, _ in algorithms:
                res_list: List[SearchResult] = records[name]
                avg_time = statistics.mean(r.exec_time_ms for r in res_list)
                std_time = statistics.stdev(r.exec_time_ms for r in res_list)
                avg_visited = statistics.mean(r.visited_nodes for r in res_list)
                avg_queue = statistics.mean(r.max_queue_size for r in res_list)
                avg_cost = statistics.mean(r.total_cost for r in res_list)

                print(
                    f"{map_type:<17} | {f'{size}x{size}':<7} | {name:<9} | "
                    f"{avg_time:>9.3f} | {avg_visited:>9.1f} | {avg_queue:>9.1f} | {avg_cost:>9.1f}"
                )

                summary_rows.append(
                    {
                        "map_type": map_type,
                        "size": f"{size}x{size}",
                        "algorithm": name,
                        "avg_time_ms": round(avg_time, 4),
                        "std_time_ms": round(std_time, 4),
                        "avg_visited_nodes": round(avg_visited, 2),
                        "avg_max_queue_size": round(avg_queue, 2),
                        "avg_total_cost": round(avg_cost, 2),
                    }
                )
        print("-" * 82)

    with open(CSV_PATH, "w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)

    print(f"\n벤치마크 완료. 결과가 '{CSV_PATH}'에 저장되었습니다.")


if __name__ == "__main__":
    run_benchmark()

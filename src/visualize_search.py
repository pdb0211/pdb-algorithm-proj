from collections import deque
import heapq
import os
from typing import Dict, List, Optional, Set, Tuple

import matplotlib

matplotlib.use("Agg")
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch
import matplotlib.pyplot as plt
import numpy as np

try:
    from .map_generator import Coord, Grid, create_map
except ImportError:
    from map_generator import Coord, Grid, create_map

PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(PROJECT_DIR, "results", "figures")
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


def _reconstruct(
    came_from: Dict[Coord, Optional[Coord]], start: Coord, goal: Coord
) -> List[Coord]:
    path = [goal]
    curr = goal
    while curr != start:
        parent = came_from.get(curr)
        if parent is None:
            return []
        curr = parent
        path.append(curr)
    path.reverse()
    return path


def trace_search(
    algo: str, grid: Grid, start: Coord, goal: Coord
) -> Tuple[Set[Coord], List[Coord], int]:
    """탐색된 전체 노드 집합, 최종 경로, 총 경로 비용을 반환합니다."""
    if algo not in {"BFS", "Dijkstra", "A*"}:
        raise ValueError(f"지원하지 않는 알고리즘입니다: {algo}")

    rows, cols = len(grid), len(grid[0])
    explored: Set[Coord] = set()
    came_from: Dict[Coord, Optional[Coord]] = {start: None}

    if algo == "BFS":
        q = deque([start])
        seen = {start}
        while q:
            curr = q.popleft()
            explored.add(curr)
            if curr == goal:
                break
            r, c = curr
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                nxt = (nr, nc)
                if (
                    0 <= nr < rows
                    and 0 <= nc < cols
                    and grid[nr][nc] != -1
                    and nxt not in seen
                ):
                    seen.add(nxt)
                    came_from[nxt] = curr
                    q.append(nxt)
    else:
        h0 = abs(start[0] - goal[0]) + abs(start[1] - goal[1]) if algo == "A*" else 0
        pq: List[Tuple[int, int, Coord]] = [(h0, 0, start)]
        g_score: Dict[Coord, int] = {start: 0}
        while pq:
            _, curr_g, curr = heapq.heappop(pq)
            if curr_g > g_score.get(curr, float("inf")):
                continue
            explored.add(curr)
            if curr == goal:
                break
            r, c = curr
            for dr, dc in DIRS:
                nr, nc = r + dr, c + dc
                if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != -1:
                    nxt = (nr, nc)
                    tentative_g = curr_g + grid[nr][nc]
                    if tentative_g < g_score.get(nxt, float("inf")):
                        g_score[nxt] = tentative_g
                        came_from[nxt] = curr
                        h = abs(nr - goal[0]) + abs(nc - goal[1]) if algo == "A*" else 0
                        heapq.heappush(pq, (tentative_g + h, tentative_g, nxt))

    path = _reconstruct(came_from, start, goal)
    total_cost = sum(grid[r][c] for r, c in path[1:]) if path else -1
    return explored, path, total_cost


def render_map_comparison(map_type: str, title_prefix: str, size: int = 35, seed: int = 2026) -> None:
    grid = create_map(map_type, size, seed)
    start, goal = (0, 0), (size - 1, size - 1)

    # 배경 지형 레이어 인코딩: 0=장애물(-1), 1=일반도로(1~2), 2=중간비용(3~5), 3=혼잡구간(6~10)
    bg = np.zeros((size, size), dtype=int)
    for r in range(size):
        for c in range(size):
            w = grid[r][c]
            if w == -1:
                bg[r, c] = 0
            elif w <= 2:
                bg[r, c] = 1
            elif w <= 5:
                bg[r, c] = 2
            else:
                bg[r, c] = 3

    bg_cmap = ListedColormap(["#2B2D42", "#F8F9FA", "#FFE8CC", "#FFB5A7"])
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.2), dpi=200)

    for idx, algo in enumerate(["BFS", "Dijkstra", "A*"]):
        ax = axes[idx]
        explored, path, cost = trace_search(algo, grid, start, goal)

        ax.imshow(bg, cmap=bg_cmap, vmin=0, vmax=3)

        # 탐색(방문)한 영역을 반투명 파란색 레이어로 표시
        exp_mask = np.zeros((size, size, 4))
        for r, c in explored:
            exp_mask[r, c] = [0.22, 0.55, 0.88, 0.42]
        ax.imshow(exp_mask)

        # 최종 경로 빨간색 실선 표시
        if path:
            pr = [p[0] for p in path]
            pc = [p[1] for p in path]
            ax.plot(pc, pr, color="#D90429", linewidth=2.3, label="Final Path")

        # 출발지(S) 및 목적지(G) 마커
        ax.scatter([start[1]], [start[0]], color="#2B9348", s=70, zorder=5, edgecolors="white")
        ax.scatter([goal[1]], [goal[0]], color="#FFBE0B", marker="*", s=130, zorder=5, edgecolors="black")

        ax.set_title(
            f"{algo}\nVisited: {len(explored)} nodes | Path Cost: {cost}",
            fontsize=10.5,
            fontweight="bold",
            pad=8,
        )
        ax.set_xticks([])
        ax.set_yticks([])

    legend_items = [
        Patch(facecolor="#2B2D42", label="Obstacle (-1)"),
        Patch(facecolor="#F8F9FA", edgecolor="#CCCCCC", label="Low Cost (1~2)"),
        Patch(facecolor="#FFE8CC", edgecolor="#CCCCCC", label="Mid Cost (3~5)"),
        Patch(facecolor="#FFB5A7", edgecolor="#CCCCCC", label="Congestion (6~10)"),
        Patch(facecolor=(0.22, 0.55, 0.88, 0.5), label="Explored Area"),
    ]
    fig.legend(
        handles=legend_items,
        loc="upper center",
        bbox_to_anchor=(0.5, 0.96),
        ncol=5,
        fontsize=8.8,
        frameon=True,
    )
    fig.suptitle(
        f"Search Area & Path Comparison — {title_prefix} ({size}x{size})",
        fontsize=13,
        fontweight="bold",
        y=1.03,
    )
    plt.tight_layout()

    out_path = os.path.join(FIG_DIR, f"search_viz_{map_type}.png")
    plt.savefig(out_path, bbox_inches="tight")
    plt.close(fig)
    print(f"저장 완료: {out_path}")


def main() -> None:
    os.makedirs(FIG_DIR, exist_ok=True)
    render_map_comparison("grid_road", "Grid Road with Congestion Zones")
    render_map_comparison("random_obstacle", "Random Obstacle Map")
    render_map_comparison("maze", "Maze Map")


if __name__ == "__main__":
    main()

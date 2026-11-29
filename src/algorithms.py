from collections import deque
from dataclasses import dataclass
import heapq
import time
from typing import Dict, List, Optional, Tuple

Grid = List[List[int]]
Coord = Tuple[int, int]
DIRS = [(-1, 0), (1, 0), (0, -1), (0, 1)]


@dataclass
class SearchResult:
    algorithm: str
    found: bool
    exec_time_ms: float
    visited_nodes: int
    max_queue_size: int
    total_cost: int
    path_length: int


def _validate_search_input(grid: Grid, start: Coord, goal: Coord) -> None:
    if not grid or not grid[0]:
        raise ValueError("grid는 비어 있을 수 없습니다")
    cols = len(grid[0])
    if any(len(row) != cols for row in grid):
        raise ValueError("grid는 직사각형이어야 합니다")
    rows = len(grid)
    for name, coord in (("start", start), ("goal", goal)):
        r, c = coord
        if not (0 <= r < rows and 0 <= c < cols):
            raise ValueError(f"{name} 좌표가 grid 범위를 벗어났습니다")
        if grid[r][c] == -1:
            raise ValueError(f"{name} 좌표는 장애물 위에 있을 수 없습니다")


def _reconstruct_path(
    came_from: Dict[Coord, Optional[Coord]], start: Coord, goal: Coord
) -> List[Coord]:
    path = []
    curr: Optional[Coord] = goal
    while curr is not None:
        path.append(curr)
        if curr == start:
            break
        curr = came_from.get(curr)
    path.reverse()
    return path


def _calculate_path_cost(grid: Grid, path: List[Coord]) -> int:
    """출발지를 제외한 경로상 각 칸의 진입 가중치 합을 계산합니다."""
    if len(path) <= 1:
        return 0
    return sum(grid[r][c] for r, c in path[1:])


def run_bfs(grid: Grid, start: Coord, goal: Coord) -> SearchResult:
    _validate_search_input(grid, start, goal)
    rows, cols = len(grid), len(grid[0])
    start_time = time.perf_counter()

    queue = deque([start])
    visited = {start}
    came_from: Dict[Coord, Optional[Coord]] = {start: None}

    visited_nodes = 0
    max_queue_size = 1
    found = False

    while queue:
        max_queue_size = max(max_queue_size, len(queue))
        curr = queue.popleft()
        visited_nodes += 1

        if curr == goal:
            found = True
            break

        r, c = curr
        for dr, dc in DIRS:
            nr, nc = r + dr, c + dc
            nxt = (nr, nc)
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] != -1
                and nxt not in visited
            ):
                visited.add(nxt)
                came_from[nxt] = curr
                queue.append(nxt)

    exec_time_ms = (time.perf_counter() - start_time) * 1000.0
    path = _reconstruct_path(came_from, start, goal) if found else []
    total_cost = _calculate_path_cost(grid, path) if found else -1

    return SearchResult(
        algorithm="BFS",
        found=found,
        exec_time_ms=exec_time_ms,
        visited_nodes=visited_nodes,
        max_queue_size=max_queue_size,
        total_cost=total_cost,
        path_length=len(path),
    )


def run_dijkstra(grid: Grid, start: Coord, goal: Coord) -> SearchResult:
    _validate_search_input(grid, start, goal)
    rows, cols = len(grid), len(grid[0])
    start_time = time.perf_counter()

    pq: List[Tuple[int, Coord]] = [(0, start)]
    g_score: Dict[Coord, int] = {start: 0}
    came_from: Dict[Coord, Optional[Coord]] = {start: None}

    visited_nodes = 0
    max_queue_size = 1
    found = False

    while pq:
        max_queue_size = max(max_queue_size, len(pq))
        curr_g, curr = heapq.heappop(pq)

        # 이미 더 짧은 경로로 확정된 노드(stale entry)는 건너뜀
        if curr_g > g_score.get(curr, float("inf")):
            continue

        visited_nodes += 1

        if curr == goal:
            found = True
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
                    heapq.heappush(pq, (tentative_g, nxt))

    exec_time_ms = (time.perf_counter() - start_time) * 1000.0
    path = _reconstruct_path(came_from, start, goal) if found else []
    total_cost = g_score[goal] if found else -1

    return SearchResult(
        algorithm="Dijkstra",
        found=found,
        exec_time_ms=exec_time_ms,
        visited_nodes=visited_nodes,
        max_queue_size=max_queue_size,
        total_cost=total_cost,
        path_length=len(path),
    )


def _manhattan(a: Coord, b: Coord) -> int:
    # 최소 가중치가 1이므로 맨해튼 거리는 허용적(Admissible) 휴리스틱을 만족함
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def run_astar(grid: Grid, start: Coord, goal: Coord) -> SearchResult:
    _validate_search_input(grid, start, goal)
    rows, cols = len(grid), len(grid[0])
    start_time = time.perf_counter()

    # (f_score, g_score, coord) 형태로 삽입하여 동점 시 g_score가 작은 노드 우선 탐색
    pq: List[Tuple[int, int, Coord]] = [(_manhattan(start, goal), 0, start)]
    g_score: Dict[Coord, int] = {start: 0}
    came_from: Dict[Coord, Optional[Coord]] = {start: None}

    visited_nodes = 0
    max_queue_size = 1
    found = False

    while pq:
        max_queue_size = max(max_queue_size, len(pq))
        _, curr_g, curr = heapq.heappop(pq)

        if curr_g > g_score.get(curr, float("inf")):
            continue

        visited_nodes += 1

        if curr == goal:
            found = True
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
                    f_score = tentative_g + _manhattan(nxt, goal)
                    heapq.heappush(pq, (f_score, tentative_g, nxt))

    exec_time_ms = (time.perf_counter() - start_time) * 1000.0
    path = _reconstruct_path(came_from, start, goal) if found else []
    total_cost = g_score[goal] if found else -1

    return SearchResult(
        algorithm="A*",
        found=found,
        exec_time_ms=exec_time_ms,
        visited_nodes=visited_nodes,
        max_queue_size=max_queue_size,
        total_cost=total_cost,
        path_length=len(path),
    )

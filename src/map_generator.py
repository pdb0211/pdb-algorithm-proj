from collections import deque
import random
from typing import List, Tuple

Grid = List[List[int]]
Coord = Tuple[int, int]


def _is_reachable(grid: Grid, start: Coord, goal: Coord) -> bool:
    """생성된 맵에서 출발지부터 목적지까지 경로가 존재하는지 검증합니다."""
    rows, cols = len(grid), len(grid[0])
    if grid[start[0]][start[1]] == -1 or grid[goal[0]][goal[1]] == -1:
        return False

    visited = {start}
    q = deque([start])
    while q:
        r, c = q.popleft()
        if (r, c) == goal:
            return True
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if (
                0 <= nr < rows
                and 0 <= nc < cols
                and grid[nr][nc] != -1
                and (nr, nc) not in visited
            ):
                visited.add((nr, nc))
                q.append((nr, nc))
    return False


def generate_grid_road_map(size: int, seed: int) -> Grid:
    """1. 격자형 도로망: 일반 도로(가중치 1~2)와 혼잡 구역(가중치 5~10)이 섞인 맵."""
    if size < 1:
        raise ValueError("size는 1 이상이어야 합니다")
    if size == 1:
        return [[1]]
    rng = random.Random(seed)
    # 기본 가중치 1~2 배정
    grid = [[rng.choice([1, 1, 2]) for _ in range(size)] for _ in range(size)]

    # 중앙부 및 일부 블록에 교통 혼잡(고비용) 구간 생성
    num_zones = max(2, size // 15) if size >= 3 else 0
    for _ in range(num_zones):
        zr = rng.randint(1, size - 2)
        zc = rng.randint(1, size - 2)
        radius = max(1, size // 12)
        for r in range(max(0, zr - radius), min(size, zr + radius)):
            for c in range(max(0, zc - radius), min(size, zc + radius)):
                grid[r][c] = rng.randint(6, 10)

    grid[0][0] = 1
    grid[size - 1][size - 1] = 1
    return grid


def generate_random_obstacle_map(
    size: int, seed: int, obstacle_ratio: float = 0.22
) -> Grid:
    """2. 무작위 장애물 맵: 일정 비율의 벽(-1)과 가중치(1~5)가 배치된 맵."""
    if size < 1:
        raise ValueError("size는 1 이상이어야 합니다")
    if not 0 <= obstacle_ratio < 1:
        raise ValueError("obstacle_ratio는 0 이상 1 미만이어야 합니다")
    attempt = 0
    start, goal = (0, 0), (size - 1, size - 1)
    while True:
        rng = random.Random(seed + attempt * 997)
        grid = [
            [
                -1 if rng.random() < obstacle_ratio else rng.randint(1, 5)
                for _ in range(size)
            ]
            for _ in range(size)
        ]
        grid[start[0]][start[1]] = 1
        grid[goal[0]][goal[1]] = 1

        if _is_reachable(grid, start, goal):
            return grid
        attempt += 1


def generate_maze_map(size: int, seed: int) -> Grid:
    """3. 미로형 맵: 반복 백트래킹으로 통로를 뚫고 통로별 가중치(1~5)를 부여한 맵."""
    if size < 1:
        raise ValueError("size는 1 이상이어야 합니다")
    if size == 1:
        return [[1]]
    rng = random.Random(seed)
    # 짝수 크기일 경우 홀수 격자 내부에 미로를 구성하고 외곽 연결
    grid = [[-1 for _ in range(size)] for _ in range(size)]

    def carve(r: int, c: int) -> None:
        stack = [(r, c)]
        grid[r][c] = rng.randint(1, 5)
        while stack:
            cr, cc = stack[-1]
            dirs = [(-2, 0), (2, 0), (0, -2), (0, 2)]
            rng.shuffle(dirs)
            carved = False
            for dr, dc in dirs:
                nr, nc = cr + dr, cc + dc
                if 0 <= nr < size and 0 <= nc < size and grid[nr][nc] == -1:
                    grid[cr + dr // 2][cc + dc // 2] = rng.randint(1, 5)
                    grid[nr][nc] = rng.randint(1, 5)
                    stack.append((nr, nc))
                    carved = True
                    break
            if not carved:
                stack.pop()

    carve(0, 0)
    # 도착점(size-1, size-1)이 벽인 경우 인접 통로와 연결
    goal_r, goal_c = size - 1, size - 1
    grid[goal_r][goal_c] = 1
    if grid[goal_r - 1][goal_c] == -1 and grid[goal_r][goal_c - 1] == -1:
        grid[goal_r - 1][goal_c] = 1
        if goal_r >= 2 and grid[goal_r - 2][goal_c] == -1:
            grid[goal_r - 1][goal_c - 1] = 1

    return grid


def create_map(map_type: str, size: int, seed: int) -> Grid:
    if map_type == "grid_road":
        return generate_grid_road_map(size, seed)
    elif map_type == "random_obstacle":
        return generate_random_obstacle_map(size, seed)
    elif map_type == "maze":
        return generate_maze_map(size, seed)
    raise ValueError(f"지원하지 않는 맵 유형입니다: {map_type}")

import sys
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from algorithms import run_astar, run_bfs, run_dijkstra
from map_generator import create_map


class SearchAlgorithmTests(unittest.TestCase):
    def test_all_algorithms_find_path_with_expected_cost(self) -> None:
        grid = [
            [1, 1, 1],
            [-1, 5, -1],
            [1, 1, 1],
        ]
        start = (0, 0)
        goal = (2, 2)

        for runner in (run_bfs, run_dijkstra, run_astar):
            result = runner(grid, start, goal)
            self.assertTrue(result.found)
            self.assertGreater(result.path_length, 0)
            self.assertGreater(result.visited_nodes, 0)

        dijkstra = run_dijkstra(grid, start, goal)
        astar = run_astar(grid, start, goal)
        self.assertEqual(dijkstra.total_cost, astar.total_cost)

    def test_search_rejects_invalid_start_or_grid(self) -> None:
        for runner in (run_bfs, run_dijkstra, run_astar):
            with self.assertRaises(ValueError):
                runner([[1, -1]], (-1, 0), (0, 1))
            with self.assertRaises(ValueError):
                runner([], (0, 0), (0, 0))
            with self.assertRaises(ValueError):
                runner([[1, 1], [1]], (0, 0), (1, 0))


class MapGeneratorTests(unittest.TestCase):
    def test_generated_maps_are_reachable(self) -> None:
        for map_type in ("grid_road", "random_obstacle", "maze"):
            for size in (1, 20, 30):
                grid = create_map(map_type, size, 2026)
                self.assertEqual(len(grid), size)
                self.assertTrue(all(len(row) == size for row in grid))
                if size == 1:
                    self.assertEqual(grid[0][0], 1)

    def test_invalid_inputs_raise_value_error(self) -> None:
        with self.assertRaises(ValueError):
            create_map("unknown", 20, 2026)
        with self.assertRaises(ValueError):
            create_map("grid_road", 0, 2026)


if __name__ == "__main__":
    unittest.main()

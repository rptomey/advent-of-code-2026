import sys
import os
import time
import re
import copy
from collections import deque

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions, if needed
from aoc_utils.grid_methods import parse_grid, in_bounds

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

# Don't forget to use `copy.copy(thing)` or `copy.deepcopy(thing)`
# to make changes to a thing without impacting the original version.

BASE_PRINT_TIME = {"|": 2, "-": 3, "F": 5, "7": 7, "L": 11, "J": 13}

# y grows downward, so N is y - 1 and S is y + 1.
# Each direction maps to (dx, dy, shapes that would connect back toward us from that side).
DIRECTIONS = {
    "N": (0, -1, {"|", "F", "7"}),
    "E": (1, 0, {"-", "J", "7"}),
    "S": (0, 1, {"|", "L", "J"}),
    "W": (-1, 0, {"-", "F", "L"}),
}

# Every trace connects in exactly two directions, so each pair names one shape.
PAIR_TO_SHAPE = {
    frozenset({"N", "E"}): "L",
    frozenset({"N", "S"}): "|",
    frozenset({"N", "W"}): "J",
    frozenset({"E", "S"}): "F",
    frozenset({"E", "W"}): "-",
    frozenset({"S", "W"}): "7",
}

def _print_time(x, y, ch):
    """
    Base print time times the position factor.
    Position factor: 1, plus 1 per row from the top, plus 1000 per column from the left.
    Obstructions and damaged traces cost nothing.
    """
    return BASE_PRINT_TIME.get(ch, 0) * (1 + y + 1000 * x)

def _deduce_shape(grid, x, y, max_x, max_y):
    """
    Try to work out what the damaged trace at (x, y) must be.

    Each side is one of:
    - connected: the neighbor is a trace pointing at us, so we must point back
    - blocked: edge of board, obstruction, or a trace pointing elsewhere
    - unknown: the neighbor is also damaged, so it could go either way

    Returns (shape or None, list of damaged neighbors).
    """
    connected = set()
    blocked = set()
    damaged_neighbors = []

    for direction, (dx, dy, connects_back) in DIRECTIONS.items():
        nx, ny = x + dx, y + dy

        if not in_bounds(nx, ny, max_x, max_y):
            blocked.add(direction)
            continue

        match grid[(nx, ny)]:
            case ".":
                damaged_neighbors.append((nx, ny))
            case ch if ch in connects_back:
                connected.add(direction)
            case _:
                blocked.add(direction)

    # Two sides must connect: those are the two directions.
    if len(connected) == 2:
        return PAIR_TO_SHAPE[frozenset(connected)], damaged_neighbors

    # Two sides are blocked: the other two are the only options left.
    if len(blocked) == 2:
        return PAIR_TO_SHAPE[frozenset(DIRECTIONS) - blocked], damaged_neighbors

    return None, damaged_neighbors

def parse(file_name):
    """Parse input"""
    grid = parse_grid(file_name)

    return grid

def part1(data):
    """Solve part 1: deduce damaged traces until nothing changes, then total the print time."""
    grid = copy.copy(data["grid"])
    max_x = data["max_x"]
    max_y = data["max_y"]

    # Start with every damaged trace. When one gets solved, its damaged neighbors
    # have new information, so check them again.
    queue = deque(pt for pt, ch in grid.items() if ch == ".")

    while queue:
        x, y = queue.popleft()
        if grid[(x, y)] != ".":
            continue    # already solved from an earlier visit

        shape, damaged_neighbors = _deduce_shape(grid, x, y, max_x, max_y)
        if shape is not None:
            grid[(x, y)] = shape
            queue.extend(damaged_neighbors)

    return sum(_print_time(x, y, ch) for (x, y), ch in grid.items())

def part2(data):
    """Solve part 2."""
    pass

def solve(puzzle_input):
    """Solve the puzzle for the given input."""
    solution1 = part1(puzzle_input)
    solution2 = part2(puzzle_input)

    return solution1, solution2

if __name__ == "__main__":
    time_start = time.perf_counter()
    for path in sys.argv[1:]:
        print(f"{path}:")
        puzzle_input = parse(path)
        solutions = solve(puzzle_input)
        print("\n".join(str(solution) for solution in solutions))
        print(f"Solved in {time.perf_counter()-time_start:.5f} seconds")

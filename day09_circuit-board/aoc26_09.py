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

# Reverse of PAIR_TO_SHAPE: shape → the directions it connects to
SHAPE_DIRS = {shape: set(pair) for pair, shape in PAIR_TO_SHAPE.items()}
OPPOSITE = {"N": "S", "S": "N", "E": "W", "W": "E"}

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

def _options(grid, x, y, max_x, max_y):
    """Every shape the damaged tile at (x, y) could still be."""
    possible = []
    for shape, dirs in SHAPE_DIRS.items():
        fits = True
        for direction, (dx, dy, _) in DIRECTIONS.items():
            nx, ny = x + dx, y + dy
            neighbor = grid[(nx, ny)] if in_bounds(nx, ny, max_x, max_y) else "#"
            if neighbor == ".":
                continue                     # unknown neighbor: no information

            we_point = direction in dirs
            they_point_back = neighbor in SHAPE_DIRS and OPPOSITE[direction] in SHAPE_DIRS[neighbor]
            if we_point != they_point_back:
                fits = False
                break
        if fits:
            possible.append(shape)
    return possible

def _propagate(grid, todo, max_x, max_y, filled):
    """Fill in every forced tile, starting from the points in `todo`. False if a contradiction is found."""
    queue = deque(todo)
    while queue:
        x, y = queue.popleft()
        if grid[(x, y)] != ".":
            continue

        possible = _options(grid, x, y, max_x, max_y)
        if not possible:             # nothing fits
            return False
        if len(possible) == 1:       # exactly one fits
            grid[(x, y)] = possible[0]
            filled.append((x, y))
            queue.extend(
                (x + dx, y + dy)
                for dx, dy, _ in DIRECTIONS.values()
                if in_bounds(x + dx, y + dy, max_x, max_y)
            )
    return True

def _loop_length(grid, start, seen):
    """Follow the trace from start. Return the loop's length if it closes, else None."""
    prev, cur, length = None, start, 0
    while True:
        seen.add(cur)
        length += 1

        # cur connects to exactly two points; step to the one we didn't just come from
        x, y = cur
        for direction in SHAPE_DIRS[grid[cur]]:
            dx, dy, _ = DIRECTIONS[direction]
            next_pt = (x + dx, y + dy)
            if next_pt != prev:
                break

        if grid.get(next_pt) not in SHAPE_DIRS:
            return None              # ran into a damaged tile: not closed yet
        prev, cur = cur, next_pt
        if cur == start:
            return length

def _closes_small_loop(grid, filled, total_traces):
    """True if any tile just filled in is part of a closed loop that doesn't cover every trace."""
    seen = set()
    for pt in filled:
        if pt not in seen:
            length = _loop_length(grid, pt, seen)
            if length is not None and length < total_traces:
                return True
    return False

def _search(grid, max_x, max_y, total_traces):
    """Return a fully solved grid, or None if this branch is a dead end."""
    unknown = [pt for pt, ch in grid.items() if ch == "."]
    if not unknown:
        return grid

    # Guess at the tile with the fewest options; that keeps the search small
    x, y = min(unknown, key=lambda pt: len(_options(grid, pt[0], pt[1], max_x, max_y)))

    for shape in _options(grid, x, y, max_x, max_y):
        attempt = copy.copy(grid)    # a fresh copy per guess, so undoing is free
        attempt[(x, y)] = shape
        neighbors = [
            (x + dx, y + dy)
            for dx, dy, _ in DIRECTIONS.values()
            if in_bounds(x + dx, y + dy, max_x, max_y)
        ]
        filled = [(x, y)]            # every tile this guess sets, directly or by propagation
        if not _propagate(attempt, neighbors, max_x, max_y, filled):
            continue
        if _closes_small_loop(attempt, filled, total_traces):
            continue

        result = _search(attempt, max_x, max_y, total_traces)
        if result is not None:
            return result
    return None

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
    """Solve part 2: guess and backtrack until the whole board is one loop."""
    grid = copy.copy(data["grid"])
    max_x = data["max_x"]
    max_y = data["max_y"]
    total_traces = sum(1 for ch in grid.values() if ch != "#")

    damaged = [pt for pt, ch in grid.items() if ch == "."]
    _propagate(grid, damaged, max_x, max_y, [])
    solved = _search(grid, max_x, max_y, total_traces)

    return sum(_print_time(x, y, ch) for (x, y), ch in solved.items())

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

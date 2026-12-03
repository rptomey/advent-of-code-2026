import sys
import os
import time
import re
import copy

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions
from aoc_utils.grid_methods import in_bounds, find_points

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

def parse(file_name):
    """Parse input into tree coordinates and inclusive max bounds."""
    found = find_points(file_name, target_char="#")

    return {
        "trees": found["points"],
        "max_x": found["max_x"],
        "max_y": found["max_y"]
    }

def part1(data):
    """Solve part 1: count grid-aligned squares with '#' at all 4 corners."""
    counter = 0
    tree_set = data["trees"]
    max_x = data["max_x"]
    max_y = data["max_y"]

    for tree in tree_set:
        t_x, t_y = tree
        # Figure out the diagonal distance from the tree's coordinates to the grid edge
        max_d = min(max_x - t_x, max_y - t_y)

        for d in range(1, max_d + 1):
            # Step 1: check opposite (SE) corner first
            if (t_x + d, t_y + d) in tree_set:
                # Step 2: check remaining (NE and SW) corners
                if (t_x + d, t_y) in tree_set and (t_x, t_y + d) in tree_set:
                    counter += 1

    return counter

def part2(data):
    """Solve part 2: count all squares (grid-aligned or rotated) with '#' corners."""
    tree_set = data["trees"]
    max_x = data["max_x"]
    max_y = data["max_y"]
    unique_squares = set()

    # Sort trees so we can filter pairs to only move right/down (or same x with larger y).
    # Note: because each square has two diagonals, both diagonals can pass this filter,
    # so storing canonical 4-corner frozensets in `unique_squares` prevents double-counting.
    trees = sorted(tree_set)
    num_trees = len(trees)

    # Work with all combinations of trees assuming each pair could be opposite corners
    # of a square, like we did in our Step 1 test in part1.
    # We'll refer to them as t1 and t2 since we don't have clean compass orientation,
    # and we'll need to find/test t3 and t4.
    for i in range(num_trees):
        t1 = trees[i]
        x1, y1 = t1
        for j in range(i + 1, num_trees):
            t2 = trees[j]
            x2, y2 = t2

            # Test only pairs where t2 is not left or up from t1.
            # Both diagonals of a square can still pass, so `unique_squares`
            # (`frozenset` of corners) handles any duplicate hits.
            if x2 < x1 or y2 < y1:
                continue

            # Since we're on a grid, the math is going to involve rise/run.
            # Figure those out first.
            dx = x2 - x1
            dy = y2 - y1

            # Treating t1=(x1, y1) and t2=(x2, y2) as opposite corners:
            # the other two corners t3 and t4 sit perpendicular from the midpoint
            # by swapping and flipping the run/rise (dx, dy) halfway out.
            # Odd (dx + dy) means t3 and t4 wouldn't land on integer grid points.
            if (dx + dy) % 2 != 0:
                continue

            t3x = (x1 + x2 - dy) // 2
            t3y = (y1 + y2 + dx) // 2
            t4x = (x1 + x2 + dy) // 2
            t4y = (y1 + y2 - dx) // 2

            # Fast grid boundary check before doing set lookups.
            if not in_bounds(t3x, t3y, max_x, max_y):
                continue
            if not in_bounds(t4x, t4y, max_x, max_y):
                continue

            t3 = (t3x, t3y)
            t4 = (t4x, t4y)

            if t3 in tree_set and t4 in tree_set:
                square_corners = frozenset({t1, t2, t3, t4})
                unique_squares.add(square_corners)

    return len(unique_squares)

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
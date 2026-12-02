import sys
import os
import time
import re
import copy

# Add the parent directory to sys.path so we can find aoc_utils
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

# Import my helper functions, if needed
from aoc_utils.span_methods import merge_spans
from aoc_utils.distance_methods import point_to_point_distance as p_dist

# To run, go to the folder in the terminal, and enter:
# python <code-filename.py> <input-filename.txt>

# Don't forget to use `copy.copy(thing)` or `copy.deepcopy(thing)`
# to make changes to a thing without impacting the original version.

def get_waypoint_distance(start_point, end_point):
    """
    This is my clunky way of doing something like base-6 math.
    """
    val_lookup = {
        "r": 1,
        "o": 2,
        "y": 3,
        "g": 4,
        "b": 5,
        "v": 6
    }

    start_val = val_lookup[start_point]
    end_val = val_lookup[end_point]

    delta = end_val - start_val

    if delta < 1:
        delta += 6

    return delta

def get_ranked_sorting(data):
    """
    Knowing we start on red and that the max distance is from a point to itself,
    the next longest distance is to the preceding color, and so on, then we really
    just need to always sort the list in a backwards cycle starting from red.

    That is: rvbgyo
    """
    val_lookup = {
        "r": 1,
        "v": 2,
        "b": 3,
        "g": 4,
        "y": 5,
        "o": 6
    }

    sorted_data = sorted(data, key=val_lookup.get)
    return sorted_data

def parse(file_name):
    """Parse input"""
    data = []

    # First just get the stuff out of the file
    with open(file_name) as f:
        for line in f:
            if line != "\n":
                cleaned = line.strip()
                data = list(cleaned)
    
    return data

def part1(data):
    """Solve part 1: figure out the distance traveled based on the default waypoint order."""
    total = 0
    start = "r"
    for waypoint in data:
        end = waypoint
        total += get_waypoint_distance(start_point=start, end_point=end)
        start = end
    return total

def part2(data):
    """Solve part 2: figure out the distance traveled based on the maximized waypoint order."""
    total = 0
    start = "r"
    data = get_ranked_sorting(data)
    for waypoint in data:
        end = waypoint
        total += get_waypoint_distance(start_point=start, end_point=end)
        start = end
    return total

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